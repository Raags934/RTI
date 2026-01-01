import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_USER_ROLE_ASSIGNED_BY_REQUIRED,
    ERR_USER_ROLE_DEASSIGNED_BY_REQUIRED,
    ERR_USER_ROLE_NOT_FOUND,
    ERR_USER_ROLE_ROLE_ID_REQUIRED,
    ERR_USER_ROLE_USER_ID_REQUIRED,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_POST,
    MSG_USER_ROLE_CREATED,
    MSG_USER_ROLE_DELETED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST and DELETE operations for user_roles table.
    Routes based on HTTP method.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        
        print("Method @@@@@@@@@@@@@@@@@@@@@@@@@@2: ", method)

        # Route to appropriate operation
        if method == "POST":
            return create_user_role(event)
        elif method == "DELETE":
            return delete_user_role(event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_user_role(event):
    """POST /admin/user_roles - Create new user role"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    print("Body----->>>>>>>>>>>>>>>>>: ", body_str)
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("user_id"):
        raise bad_request_error(ERR_USER_ROLE_USER_ID_REQUIRED)
    if not data.get("role_id"):
        raise bad_request_error(ERR_USER_ROLE_ROLE_ID_REQUIRED)
    if not data.get("assigned_by"):
        raise bad_request_error(ERR_USER_ROLE_ASSIGNED_BY_REQUIRED)
    
    user_id = data.get("user_id")
    role_id = data.get("role_id")
    assigned_by = data.get("assigned_by")
    
    # Check if user role already exists
    check_query = """
        SELECT * FROM user_roles
        WHERE user_id = %s AND role_id = %s;
    """
    existing = execute_query(check_query, [user_id, role_id])
    if existing:
        raise bad_request_error("User role already exists")
    # Build INSERT query
    query = """
        INSERT INTO user_roles (user_id, role_id, assigned_by)
        VALUES (%s, %s, %s)
        RETURNING *;
    """
    
    params = [user_id, role_id, assigned_by]
    rows = execute_query(query, params)
    
    if not rows:
        raise bad_request_error("Failed to create user role")
    
    user_role = rows[0]
    
    # Log audit entry - entity_id is the id column
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="user_roles",
        entity_id=user_role['id'],
        changed_fields={
            "user_id": user_id,
            "role_id": role_id,
            "assigned_by": assigned_by
        },
        action=METHOD_POST,
        changed_by=assigned_by
    )
    
    return ok_response(
        data=user_role,
        message=MSG_USER_ROLE_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def delete_user_role(event):
    """DELETE /admin/user_roles/{user_id}/{role_id}?deassigned_by=X - Delete user role"""
    # Extract path parameters
    path_params = event.get("pathParameters") or {}
    user_id = path_params.get("user_id")
    role_id = path_params.get("role_id")
    
    # Extract query parameters
    query_params = event.get("queryStringParameters") or {}
    deassigned_by = query_params.get("deassigned_by")
    
    # Validate required fields
    if not user_id:
        raise bad_request_error(ERR_USER_ROLE_USER_ID_REQUIRED)
    if not role_id:
        raise bad_request_error(ERR_USER_ROLE_ROLE_ID_REQUIRED)
    if not deassigned_by:
        raise bad_request_error(ERR_USER_ROLE_DEASSIGNED_BY_REQUIRED)
    
    # Convert to integers
    try:
        user_id = int(user_id)
        role_id = int(role_id)
        deassigned_by = int(deassigned_by)
    except ValueError:
        raise bad_request_error("user_id, role_id, and deassigned_by must be valid integers")
    
    # Build DELETE query - delete if user_id and role_id match
    query = """
        DELETE FROM user_roles
        WHERE user_id = %s AND role_id = %s
        RETURNING id, user_id, role_id;
    """
    
    params = [user_id, role_id]
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_USER_ROLE_NOT_FOUND)
    
    deleted_record = rows[0]
    # Log audit entry - entity_id is the id column
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="user_roles",
        entity_id=deleted_record['id'],
        changed_fields={
            "user_id": user_id,
            "role_id": role_id,
            "deassigned_by": deassigned_by
        },
        action=METHOD_DELETE,
        changed_by=deassigned_by
    )
    
    return ok_response(
        message=MSG_USER_ROLE_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )

