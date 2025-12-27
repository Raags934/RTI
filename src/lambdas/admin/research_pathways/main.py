import json
import logging

from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for research pathways table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        pathway_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_research_pathway(event)
        elif method == "GET":
            return get_all_research_pathways()
        elif method == "PUT":
            if not pathway_id:
                raise bad_request_error("Research pathway ID is required")
            return update_research_pathway(pathway_id, event)
        elif method == "DELETE":
            if not pathway_id:
                raise bad_request_error("Research pathway ID is required")
            return delete_research_pathway(pathway_id, event)
        else:
            raise bad_request_error(f"Method {method} not allowed")
            
    except Exception as err:
        return handle_error(err, logger)


def create_research_pathway(event):
    """POST /admin/research-pathways - Create new research pathway"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    # Validate required fields
    if not data.get("pathway_name"):
        raise bad_request_error("pathway_name is required")
    
    # Build INSERT query with nested function object
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        WITH inserted AS (
            INSERT INTO research_pathways ({col_list})
            VALUES ({placeholders})
            RETURNING *
        )
        SELECT
            i.pathway_id,
            i.pathway_name,
            i.description,
            i.flag_soft_lock,
            i.created_at,
            
            -- Nested function object
            json_build_object(
                'function_id', f.function_id,
                'function_name', f.function_name,
                'function_type', f.function_type,
                'description', f.description,
                'flag_soft_lock', f.flag_soft_lock
            ) AS function
            
        FROM inserted i
        LEFT JOIN functions f ON f.function_id = i.function_id;
    """
    
    rows = execute_query(query, vals)
    pathway = rows[0] if rows else None
    
    return ok_response(
        data=pathway,
        message="Research pathway created successfully",
        status_code=201,
        method="POST"
    )


def get_all_research_pathways():
    """GET /admin/research-pathways - Get all research pathways"""
    query = """
        SELECT 
            rp.pathway_id,
            rp.pathway_name,
            rp.description,
            rp.flag_soft_lock,
            rp.created_at,
            
            -- Nested function object
            json_build_object(
                'function_id', f.function_id,
                'function_name', f.function_name,
                'function_type', f.function_type,
                'description', f.description,
                'flag_soft_lock', f.flag_soft_lock
            ) AS function
            
        FROM research_pathways rp
        LEFT JOIN functions f ON f.function_id = rp.function_id
        WHERE rp.flag_soft_lock = TRUE
        ORDER BY rp.pathway_id DESC;
    """
    
    pathways = execute_query(query) or []
    
    return ok_response(
        data=pathways,
        status_code=200,
        method="GET"
    )


def update_research_pathway(pathway_id, event):
    """PUT /admin/research-pathways/{id} - Update research pathway"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    if not data:
        raise bad_request_error("No fields provided for update")
    
    # Build UPDATE query with nested function object
    set_parts = [f"{col} = %s" for col in data.keys()]
    set_sql = ", ".join(set_parts)
    params = list(data.values()) + [pathway_id]
    
    query = f"""
        WITH updated AS (
            UPDATE research_pathways
            SET {set_sql}
            WHERE pathway_id = %s
            RETURNING *
        )
        SELECT
            u.pathway_id,
            u.pathway_name,
            u.description,
            u.flag_soft_lock,
            u.created_at,
            
            -- Nested function object
            json_build_object(
                'function_id', f.function_id,
                'function_name', f.function_name,
                'function_type', f.function_type,
                'description', f.description,
                'flag_soft_lock', f.flag_soft_lock
            ) AS function
            
        FROM updated u
        LEFT JOIN functions f ON f.function_id = u.function_id;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error("Research pathway not found")
    
    return ok_response(
        data=rows[0],
        message="Research pathway updated successfully",
        status_code=200,
        method="PUT"
    )


def delete_research_pathway(pathway_id, event):
    """DELETE /admin/research-pathways/{id} - Soft delete research pathway"""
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
        UPDATE research_pathways
        SET flag_soft_lock = %s
        WHERE pathway_id = %s
        RETURNING pathway_id;
    """
    
    rows = execute_query(query, [flag_value, pathway_id])
    
    if not rows:
        raise not_found_error("Research pathway not found")
    
    return ok_response(
        message="Research pathway deleted successfully",
        status_code=200,
        method="DELETE"
    )
