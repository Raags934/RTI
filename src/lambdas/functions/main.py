import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FUNCTION_DESCRIPTION_REQUIRED,
    ERR_FUNCTION_ID_REQUIRED,
    ERR_FUNCTION_NAME_REQUIRED,
    ERR_FUNCTION_NOT_FOUND,
    ERR_FUNCTION_TYPE_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_FUNCTION_CREATED,
    MSG_FUNCTION_DELETED,
    MSG_FUNCTION_UPDATED,
    get_method_not_allowed_error
)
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
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        function_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_function(event)
        elif method == "GET":
            return get_all_functions()
        elif method == "PUT":
            if not function_id:
                raise bad_request_error(ERR_FUNCTION_ID_REQUIRED)
            return update_function(function_id, event)
        elif method == "DELETE":
            if not function_id:
                raise bad_request_error("Function ID is required")
            return delete_function(function_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_function(event):
    """POST /admin/functions - Create new function"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("function_type"):
        raise bad_request_error(ERR_FUNCTION_TYPE_REQUIRED)
    if not data.get("function_name"):
        raise bad_request_error(ERR_FUNCTION_NAME_REQUIRED)
    if not data.get("description"):
        raise bad_request_error(ERR_FUNCTION_DESCRIPTION_REQUIRED)
    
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
    
    # Log audit entry with all inserted fields
    if function:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="functions",
            entity_id=function["function_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=2
        )
    
    return ok_response(
        data=function,
        message=MSG_FUNCTION_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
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
        status_code=HTTP_200_OK,
        method=METHOD_GET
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
        raise bad_request_error(ERR_NO_UPDATE_FIELDS)
    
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
        raise not_found_error(ERR_FUNCTION_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="functions",
        entity_id=function_id,
        changed_fields=data,
        action=METHOD_PUT,
        changed_by=2
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_FUNCTION_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_function(function_id, event):
    """DELETE /admin/functions/{id} - Soft delete function"""
    query = """
        UPDATE functions
        SET flag_soft_lock = True
        WHERE function_id = %s
        RETURNING function_id;
    """
    
    rows = execute_query(query, [function_id])
    
    if not rows:
        raise not_found_error(ERR_FUNCTION_NOT_FOUND)
    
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
        entity_type="functions",
        entity_id=function_id,
        changed_fields={"flag_soft_lock": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_FUNCTION_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
