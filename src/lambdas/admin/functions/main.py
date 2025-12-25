import json
import logging

from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for functions table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        print("check the event --->>>>",event)  
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        function_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_function(event)
        elif method == "GET":
            if function_id:
                return get_function_by_id(function_id)
            else:
                return get_all_functions()
        elif method == "PUT":
            if not function_id:
                raise bad_request_error("Function ID is required")
            return update_function(function_id, event)
        elif method == "DELETE":
            if not function_id:
                raise bad_request_error("Function ID is required")
            return delete_function(function_id)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_function(event):
    """POST /admin/functions - Create new function"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("function_type"):
        raise bad_request_error("function_type is required")
    if not data.get("function_name"):
        raise bad_request_error("function_name is required")
    if not data.get("description"):
        raise bad_request_error("description is required")
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO functions ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    function = rows[0] if rows else None
    
    return ok_response(
        data=function,
        message="Function created successfully",
        status_code=201
    )


def get_all_functions():
    """GET /admin/functions - Get all functions"""
    query = """
        SELECT 
            function_id,
            function_type,
            function_name,
            description,
            flag_soft_lock
        FROM functions
        WHERE flag_soft_lock = FALSE
        ORDER BY function_id DESC;
    """
    
    functions = execute_query(query) or []
    
    return ok_response(
        data=functions,
        status_code=200
    )


def get_function_by_id(function_id):
    """GET /admin/functions/{id} - Get single function"""
    query = """
        SELECT 
            function_id,
            function_type,
            function_name,
            description,
            flag_soft_lock
        FROM functions
        WHERE function_id = %s
          AND flag_soft_lock = FALSE;
    """
    
    rows = execute_query(query, [function_id])
    
    if not rows:
        raise not_found_error("Function not found")
    
    return ok_response(
        data=rows[0],
        status_code=200
    )


def update_function(function_id, event):
    """PUT /admin/functions/{id} - Update function"""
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
    params = list(data.values()) + [function_id]
    
    query = f"""
        UPDATE functions
        SET {set_sql}
        WHERE function_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error("Function not found")
    
    return ok_response(
        data=rows[0],
        message="Function updated successfully",
        status_code=200
    )


def delete_function(function_id):
    """DELETE /admin/functions/{id} - Soft delete function"""
    query = """
        UPDATE functions
        SET flag_soft_lock = TRUE
        WHERE function_id = %s
        RETURNING function_id;
    """
    
    rows = execute_query(query, [function_id])
    
    if not rows:
        raise not_found_error("Function not found")
    
    return ok_response(
        message="Function deleted successfully",
        status_code=200
    )
