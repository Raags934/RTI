import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_PRODUCT_BRAND_ID_REQUIRED,
    ERR_PRODUCT_ID_REQUIRED,
    ERR_PRODUCT_NAME_REQUIRED,
    ERR_PRODUCT_NOT_FOUND,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_PRODUCT_CREATED,
    MSG_PRODUCT_DELETED,
    MSG_PRODUCT_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for products table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        product_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_product(event)
        elif method == "GET":
            return get_all_products()
        elif method == "PUT":
            if not product_id:
                raise bad_request_error(ERR_PRODUCT_ID_REQUIRED)
            return update_product(product_id, event)
        elif method == "DELETE":
            if not product_id:
                raise bad_request_error("Product ID is required")
            return delete_product(product_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_product(event):
    """POST /admin/products - Create new product"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("product_name"):
        raise bad_request_error(ERR_PRODUCT_NAME_REQUIRED)
    if not data.get("brand_id"):
        raise bad_request_error(ERR_PRODUCT_BRAND_ID_REQUIRED)
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO products ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    product = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if product:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="products",
            entity_id=product["product_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=2
        )
    
    return ok_response(
        data=product,
        message=MSG_PRODUCT_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_all_products():
    """GET /admin/products - Get all products"""
    query = """
        SELECT 
            p.product_id,
            p.product_name,
            p.product_type,
            p.flag_soft_lock,
            
            -- Nested brand object
            json_build_object(
                'brand_id', b.brand_id,
                'brand_name', b.brand_name,
                'ta_id', b.ta_id,
                'flag_soft_lock', b.flag_soft_lock
            ) AS brand
            
        FROM products p
        LEFT JOIN brands b ON b.brand_id = p.brand_id
        WHERE p.flag_soft_lock = FALSE
        ORDER BY p.product_id DESC;
    """
    
    products = execute_query(query) or []
    
    return ok_response(
        data=products,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )



def update_product(product_id, event):
    """PUT /admin/products/{id} - Update product"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    if not data:
        raise bad_request_error(ERR_NO_UPDATE_FIELDS)
    
    # Build UPDATE query
    set_parts = [f"{col} = %s" for col in data.keys()]
    set_sql = ", ".join(set_parts)
    params = list(data.values()) + [product_id]
    
    query = f"""
        UPDATE products
        SET {set_sql}
        WHERE product_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_PRODUCT_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="products",
        entity_id=product_id,
        changed_fields=data,
        action=METHOD_PUT,
        changed_by=2
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_PRODUCT_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_product(product_id, event):
    """DELETE /admin/products/{id} - Soft delete product"""
    query = """
        UPDATE products
        SET flag_soft_lock = True
        WHERE product_id = %s
        RETURNING product_id;
    """
    
    rows = execute_query(query, [product_id])
    
    if not rows:
        raise not_found_error(ERR_PRODUCT_NOT_FOUND)
    
    # Parse body to capture who performed the delete
    body = {}
    body_str = event.get("body")
    if body_str:
        try:
            body = json.loads(body_str)
        except json.JSONDecodeError:
            pass  # Ignore invalid JSON; fall back to default user

    # Log audit entry with only the changed field
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="products",
        entity_id=product_id,
        changed_fields={"flag_soft_lock": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_PRODUCT_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
