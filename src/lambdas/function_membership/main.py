import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_ASSIGNED_BY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_DEASSIGNED_BY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_NOT_FOUND,
    ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_POST,
    MSG_FUNCTION_MEMBERSHIP_CREATED,
    MSG_FUNCTION_MEMBERSHIP_DELETED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST and DELETE operations for function_membership table.
    Routes based on HTTP method.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        
        # Route to appropriate operation
        if method == "POST":
            return create_function_membership(event)
        elif method == "DELETE":
            return delete_function_membership(event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_function_membership(event):
    """POST /admin/functions/members - Create new function membership"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("function_id"):
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED)
    if not data.get("user_id"):
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED)
    if not data.get("assigned_by"):
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_ASSIGNED_BY_REQUIRED)
    
    function_id = data.get("function_id")
    user_id = data.get("user_id")
    assigned_by = data.get("assigned_by")
    
    # Build INSERT query
    query = """
        INSERT INTO function_membership (function_id, user_id, assigned_by)
        VALUES (%s, %s, %s)
        ON CONFLICT (function_id, user_id) DO NOTHING
        RETURNING *;
    """
    
    params = [function_id, user_id, assigned_by]
    rows = execute_query(query, params)
    
    if not rows:
        # Check if it already exists
        check_query = """
            SELECT * FROM function_membership
            WHERE function_id = %s AND user_id = %s;
        """
        existing = execute_query(check_query, [function_id, user_id])
        if existing:
            raise bad_request_error("Function membership already exists")
        else:
            raise bad_request_error("Failed to create function membership")
    
    membership = rows[0]
    
    # Log audit entry - entity_id is function_id as per requirement
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="function_membership",
        entity_id=function_id,
        changed_fields={
            "function_id": function_id,
            "user_id": user_id,
            "assigned_by": assigned_by
        },
        action=METHOD_POST,
        changed_by=assigned_by
    )
    
    return ok_response(
        data=membership,
        message=MSG_FUNCTION_MEMBERSHIP_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def delete_function_membership(event):
    """DELETE /admin/functions/members/{function_id}/{user_id}?deassigned_by=X - Delete function membership"""
    # Extract path parameters
    path_params = event.get("pathParameters") or {}
    function_id = path_params.get("function_id")
    user_id = path_params.get("user_id")
    
    # Extract query parameters
    query_params = event.get("queryStringParameters") or {}
    deassigned_by = query_params.get("deassigned_by")
    
    # Validate required fields
    if not function_id:
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED)
    if not user_id:
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED)
    if not deassigned_by:
        raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_DEASSIGNED_BY_REQUIRED)
    
    # Convert to integers
    try:
        function_id = int(function_id)
        user_id = int(user_id)
        deassigned_by = int(deassigned_by)
    except ValueError:
        raise bad_request_error("function_id, user_id, and deassigned_by must be valid integers")
    
    # Build DELETE query - delete if function_id and user_id match
    query = """
        DELETE FROM function_membership
        WHERE function_id = %s AND user_id = %s
        RETURNING function_id, user_id;
    """
    
    params = [function_id, user_id]
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_FUNCTION_MEMBERSHIP_NOT_FOUND)
    
    # Log audit entry - entity_id is function_id as per requirement
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="function_membership",
        entity_id=function_id,
        changed_fields={
            "function_id": function_id,
            "user_id": user_id,
            "deassigned_by": deassigned_by
        },
        action=METHOD_DELETE,
        changed_by=deassigned_by
    )
    
    return ok_response(
        message=MSG_FUNCTION_MEMBERSHIP_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
