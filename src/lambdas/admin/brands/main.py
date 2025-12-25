import json
import logging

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
            if brand_id:
                return get_brand_by_id(brand_id)
            else:
                return get_all_brands()
        elif method == "PUT":
            if not brand_id:
                raise bad_request_error("Brand ID is required")
            return update_brand(brand_id, event)
        elif method == "DELETE":
            if not brand_id:
                raise bad_request_error("Brand ID is required")
            return delete_brand(brand_id)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_brand(event):
    """POST /admin/brands - Create new brand"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("brand_name"):
        raise bad_request_error("brand_name is required")
    if not data.get("ta_id"):
        raise bad_request_error("ta_id is required")
    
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
    
    return ok_response(
        data=brand,
        message="Brand created successfully",
        status_code=201
    )


def get_all_brands():
    """GET /admin/brands - Get all brands"""
    query = """
        SELECT 
            brand_id,
            brand_name,
            flag_soft_lock,
            ta_id
        FROM brands
        WHERE flag_soft_lock = FALSE
        ORDER BY brand_id DESC;
    """
    
    brands = execute_query(query) or []
    
    return ok_response(
        data=brands,
        status_code=200
    )


def get_brand_by_id(brand_id):
    """GET /admin/brands/{id} - Get single brand"""
    query = """
        SELECT 
            brand_id,
            brand_name,
            flag_soft_lock,
            ta_id
        FROM brands
        WHERE brand_id = %s
          AND flag_soft_lock = FALSE;
    """
    
    rows = execute_query(query, [brand_id])
    
    if not rows:
        raise not_found_error("Brand not found")
    
    return ok_response(
        data=rows[0],
        status_code=200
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
        raise bad_request_error("No fields provided for update")
    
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
        raise not_found_error("Brand not found")
    
    return ok_response(
        data=rows[0],
        message="Brand updated successfully",
        status_code=200
    )


def delete_brand(brand_id):
    """DELETE /admin/brands/{id} - Soft delete brand"""
    query = """
        UPDATE brands
        SET flag_soft_lock = TRUE
        WHERE brand_id = %s
        RETURNING brand_id;
    """
    
    rows = execute_query(query, [brand_id])
    
    if not rows:
        raise not_found_error("Brand not found")
    
    return ok_response(
        message="Brand deleted successfully",
        status_code=200
    )


if __name__ == "__main__":
    # Test CREATE
    print("\n=== CREATE ===")
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"brand_name": "Systane", "ta_id": 1})
    }
    print(lambda_handler(event, None))
    
    # Test GET ALL
    print("\n=== GET ALL ===")
    event = {"httpMethod": "GET", "pathParameters": None}
    print(lambda_handler(event, None))
