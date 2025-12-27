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
            return get_all_brands()
        elif method == "PUT":
            if not brand_id:
                raise bad_request_error("Brand ID is required")
            return update_brand(brand_id, event)
        elif method == "DELETE":
            if not brand_id:
                raise bad_request_error("Brand ID is required")
            return delete_brand(brand_id, event)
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
        status_code=201,
        method="POST"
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
        status_code=200,
        method="GET"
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
        status_code=200,
        method="PUT"
    )


def delete_brand(brand_id, event):
    """DELETE /admin/brands/{id} - Soft delete brand"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    flag_value = data.get("flag_soft_lock")
    
    if flag_value not in [True, False]:
        raise bad_request_error("flag_soft_lock must be True or False")
    
    query = """
        UPDATE brands
        SET flag_soft_lock = %s
        WHERE brand_id = %s
        RETURNING brand_id;
    """
    
    rows = execute_query(query, [flag_value, brand_id])
    
    if not rows:
        raise not_found_error("Brand not found")
    
    return ok_response(
        message="Brand deleted successfully",
        status_code=200,
        method="DELETE"
    )
