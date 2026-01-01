import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_BRAND_ID_REQUIRED,
    ERR_BRAND_NAME_REQUIRED,
    ERR_BRAND_NOT_FOUND,
    ERR_BRAND_TA_ID_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_BRAND_CREATED,
    MSG_BRAND_DELETED,
    MSG_BRAND_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for brands table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        brand_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_brand(event)
        elif method == "GET":
            return get_all_brands()
        elif method == "PUT":
            if not brand_id:
                raise bad_request_error(ERR_BRAND_ID_REQUIRED)
            return update_brand(brand_id, event)
        elif method == "DELETE":
            if not brand_id:
                raise bad_request_error("Brand ID is required")
            return delete_brand(brand_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_brand(event):
    """POST /admin/brands - Create new brand"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("brand_name"):
        raise bad_request_error(ERR_BRAND_NAME_REQUIRED)
    if not data.get("ta_id"):
        raise bad_request_error(ERR_BRAND_TA_ID_REQUIRED)
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO brands ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    brand = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if brand:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="brands",
            entity_id=brand["brand_id"],
            changed_fields=data,
            action="POST",
            changed_by=2
        )
    
    return ok_response(
        data=brand,
        message=MSG_BRAND_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_all_brands():
    """GET /admin/brands - Get all brands"""
    query = """
        SELECT 
            b.brand_id,
            b.brand_name,
            b.flag_soft_lock,
            
            -- Nested therapeutic area object
            json_build_object(
                'ta_id', ta.ta_id,
                'ta_name', ta.ta_name,
                'franchise_id', ta.franchise_id,
                'flag_soft_lock', ta.flag_soft_lock
            ) AS therapeutic_area
            
        FROM brands b
        LEFT JOIN therapeutic_areas ta ON ta.ta_id = b.ta_id
        WHERE b.flag_soft_lock = FALSE
        ORDER BY b.brand_id DESC;
    """
    
    brands = execute_query(query) or []
    
    return ok_response(
        data=brands,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )



def update_brand(brand_id, event):
    """PUT /admin/brands/{id} - Update brand"""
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
    params = list(data.values()) + [brand_id]
    
    query = f"""
        UPDATE brands
        SET {set_sql}
        WHERE brand_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_BRAND_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="brands",
        entity_id=brand_id,
        changed_fields=data,
        action="PUT",
        changed_by=2
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_BRAND_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_brand(brand_id, event):
    """DELETE /admin/brands/{id} - Soft delete brand"""
    query = """
        UPDATE brands
        SET flag_soft_lock = True
        WHERE brand_id = %s
        RETURNING brand_id;
    """
    
    rows = execute_query(query, [brand_id])
    
    if not rows:
        raise not_found_error(ERR_BRAND_NOT_FOUND)
    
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
        entity_type="brands",
        entity_id=brand_id,
        changed_fields={"flag_soft_lock": True},
        action="DELETE",
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_BRAND_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
