import json
import logging

from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for therapeutic_areas table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        ta_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_therapeutic_area(event)
        elif method == "GET":
            if ta_id:
                return get_therapeutic_area_by_id(ta_id)
            else:
                return get_all_therapeutic_areas()
        elif method == "PUT":
            if not ta_id:
                raise bad_request_error("Therapeutic area ID is required")
            return update_therapeutic_area(ta_id, event)
        elif method == "DELETE":
            if not ta_id:
                raise bad_request_error("Therapeutic area ID is required")
            return delete_therapeutic_area(ta_id)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_therapeutic_area(event):
    """POST /admin/therapeutic-areas - Create new therapeutic area"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("ta_name"):
        raise bad_request_error("ta_name is required")
    if not data.get("franchise_id"):
        raise bad_request_error("franchise_id is required")
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO therapeutic_areas ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    ta = rows[0] if rows else None
    
    return ok_response(
        data=ta,
        message="Therapeutic area created successfully",
        status_code=201
    )


def get_all_therapeutic_areas():
    """GET /admin/therapeutic-areas - Get all therapeutic areas"""
    query = """
        SELECT 
            ta_id,
            ta_name,
            flag_soft_lock,
            franchise_id
        FROM therapeutic_areas
        WHERE flag_soft_lock = FALSE
        ORDER BY ta_id DESC;
    """
    
    tas = execute_query(query) or []
    
    return ok_response(
        data=tas,
        status_code=200
    )


def get_therapeutic_area_by_id(ta_id):
    """GET /admin/therapeutic-areas/{id} - Get single therapeutic area"""
    query = """
        SELECT 
            ta_id,
            ta_name,
            flag_soft_lock,
            franchise_id
        FROM therapeutic_areas
        WHERE ta_id = %s
          AND flag_soft_lock = FALSE;
    """
    
    rows = execute_query(query, [ta_id])
    
    if not rows:
        raise not_found_error("Therapeutic area not found")
    
    return ok_response(
        data=rows[0],
        status_code=200
    )


def update_therapeutic_area(ta_id, event):
    """PUT /admin/therapeutic-areas/{id} - Update therapeutic area"""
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
    params = list(data.values()) + [ta_id]
    
    query = f"""
        UPDATE therapeutic_areas
        SET {set_sql}
        WHERE ta_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error("Therapeutic area not found")
    
    return ok_response(
        data=rows[0],
        message="Therapeutic area updated successfully",
        status_code=200
    )


def delete_therapeutic_area(ta_id):
    """DELETE /admin/therapeutic-areas/{id} - Soft delete therapeutic area"""
    query = """
        UPDATE therapeutic_areas
        SET flag_soft_lock = TRUE
        WHERE ta_id = %s
        RETURNING ta_id;
    """
    
    rows = execute_query(query, [ta_id])
    
    if not rows:
        raise not_found_error("Therapeutic area not found")
    
    return ok_response(
        message="Therapeutic area deleted successfully",
        status_code=200
    )


if __name__ == "__main__":
    # Test CREATE
    print("\n=== CREATE ===")
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"ta_name": "Glaucoma", "franchise_id": 1})
    }
    print(lambda_handler(event, None))
    
    # Test GET ALL
    print("\n=== GET ALL ===")
    event = {"httpMethod": "GET", "pathParameters": None}
    print(lambda_handler(event, None))
