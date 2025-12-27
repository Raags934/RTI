import json
import logging

from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for franchises table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        franchise_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_franchise(event)
        elif method == "GET":
            return get_all_franchises()
        elif method == "PUT":
            if not franchise_id:
                raise bad_request_error("Franchise ID is required")
            return update_franchise(franchise_id, event)
        elif method == "DELETE":
            if not franchise_id:
                raise bad_request_error("Franchise ID is required")
            return delete_franchise(franchise_id, event)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_franchise(event):
    """POST /admin/franchises - Create new franchise"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("franchise_name"):
        raise bad_request_error("franchise_name is required")
    if not data.get("franchise_code"):
        raise bad_request_error("franchise_code is required")
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO franchises ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    franchise = rows[0] if rows else None
    
    return ok_response(
        data=franchise,
        message="Franchise created successfully",
        status_code=201,
        method="POST"
    )


def get_all_franchises():
    """GET /admin/franchises - Get all franchises"""
    query = """
        SELECT 
            franchise_id,
            franchise_name,
            franchise_code,
            flag_soft_lock
        FROM franchises
        WHERE flag_soft_lock = FALSE
        ORDER BY franchise_id DESC;
    """
    
    franchises = execute_query(query) or []
    
    return ok_response(
        data=franchises,
        status_code=200,
        method="GET"
    )



def update_franchise(franchise_id, event):
    """PUT /admin/franchises/{id} - Update franchise"""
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
    params = list(data.values()) + [franchise_id]
    
    query = f"""
        UPDATE franchises
        SET {set_sql}
        WHERE franchise_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error("Franchise not found")
    
    return ok_response(
        data=rows[0],
        message="Franchise updated successfully",
        status_code=200,
        method="PUT"
    )


def delete_franchise(franchise_id, event):
    """DELETE /admin/franchises/{id} - Soft delete franchise"""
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
        UPDATE franchises
        SET flag_soft_lock = %s
        WHERE franchise_id = %s
        RETURNING franchise_id;
    """
    
    rows = execute_query(query, [flag_value, franchise_id])
    
    if not rows:
        raise not_found_error("Franchise not found")
    
    return ok_response(
        message="Franchise deleted successfully",
        status_code=200,
        method="DELETE"
    )
