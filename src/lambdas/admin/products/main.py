import json
import logging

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
            if product_id:
                return get_product_by_id(product_id)
            else:
                return get_all_products()
        elif method == "PUT":
            if not product_id:
                raise bad_request_error("Product ID is required")
            return update_product(product_id, event)
        elif method == "DELETE":
            if not product_id:
                raise bad_request_error("Product ID is required")
            return delete_product(product_id)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_product(event):
    """POST /admin/products - Create new product"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("product_name"):
        raise bad_request_error("product_name is required")
    if not data.get("brand_id"):
        raise bad_request_error("brand_id is required")
    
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
    
    return ok_response(
        data=product,
        message="Product created successfully",
        status_code=201
    )


def get_all_products():
    """GET /admin/products - Get all products"""
    query = """
        SELECT 
            product_id,
            product_name,
            product_type,
            flag_soft_lock,
            brand_id
        FROM products
        WHERE flag_soft_lock = FALSE
        ORDER BY product_id DESC;
    """
    
    products = execute_query(query) or []
    
    return ok_response(
        data=products,
        status_code=200
    )


def get_product_by_id(product_id):
    """GET /admin/products/{id} - Get single product"""
    query = """
        SELECT 
            product_id,
            product_name,
            product_type,
            flag_soft_lock,
            brand_id
        FROM products
        WHERE product_id = %s
          AND flag_soft_lock = FALSE;
    """
    
    rows = execute_query(query, [product_id])
    
    if not rows:
        raise not_found_error("Product not found")
    
    return ok_response(
        data=rows[0],
        status_code=200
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
        raise bad_request_error("No fields provided for update")
    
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
        raise not_found_error("Product not found")
    
    return ok_response(
        data=rows[0],
        message="Product updated successfully",
        status_code=200
    )


def delete_product(product_id):
    """DELETE /admin/products/{id} - Soft delete product"""
    query = """
        UPDATE products
        SET flag_soft_lock = TRUE
        WHERE product_id = %s
        RETURNING product_id;
    """
    
    rows = execute_query(query, [product_id])
    
    if not rows:
        raise not_found_error("Product not found")
    
    return ok_response(
        message="Product deleted successfully",
        status_code=200
    )


if __name__ == "__main__":
    # Test CREATE
    print("\n=== CREATE ===")
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "product_name": "Systane Balance",
            "product_type": "Eye Drops",
            "brand_id": 1
        })
    }
    print(lambda_handler(event, None))
    
    # Test GET ALL
    print("\n=== GET ALL ===")
    event = {"httpMethod": "GET", "pathParameters": None}
    print(lambda_handler(event, None))
