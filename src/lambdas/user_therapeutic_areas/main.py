import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_USER_THERAPEUTIC_AREA_ASSIGNED_BY_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_DEASSIGNED_BY_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_NOT_FOUND,
    ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_POST,
    MSG_USER_THERAPEUTIC_AREA_CREATED,
    MSG_USER_THERAPEUTIC_AREA_DELETED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST and DELETE operations for user_therapeutic_areas table.
    Routes based on HTTP method.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        
        # Route to appropriate operation
        if method == "POST":
            return create_user_therapeutic_area(event)
        elif method == "DELETE":
            return delete_user_therapeutic_area(event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_user_therapeutic_area(event):
    """POST /admin/therapeutic_areas/users - Create new user therapeutic area"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("user_id"):
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED)
    if not data.get("ta_id"):
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED)
    if not data.get("assigned_by"):
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_ASSIGNED_BY_REQUIRED)
    
    user_id = data.get("user_id")
    ta_id = data.get("ta_id")
    assigned_by = data.get("assigned_by")
    
    # Check if user therapeutic area already exists
    check_query = """
        SELECT * FROM user_therapeutic_areas
        WHERE user_id = %s AND ta_id = %s;
    """
    existing = execute_query(check_query, [user_id, ta_id])
    if existing:
        raise bad_request_error("User therapeutic area already exists")
    # Build INSERT query
    query = """
        INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by)
        VALUES (%s, %s, %s)
        RETURNING *;
    """
    
    params = [user_id, ta_id, assigned_by]
    rows = execute_query(query, params)
    
    if not rows:
        raise bad_request_error("Failed to create user therapeutic area")
    
    membership = rows[0]
    
    # Log audit entry - entity_id is the id column
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="user_therapeutic_areas",
        entity_id=membership['id'],
        changed_fields={
            "user_id": user_id,
            "ta_id": ta_id,
            "assigned_by": assigned_by
        },
        action=METHOD_POST,
        changed_by=assigned_by
    )
    
    return ok_response(
        data=membership,
        message=MSG_USER_THERAPEUTIC_AREA_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def delete_user_therapeutic_area(event):
    """DELETE /admin/therapeutic_areas/users/{user_id}/{ta_id}?deassigned_by=X - Delete user therapeutic area"""
    # Extract path parameters
    path_params = event.get("pathParameters") or {}
    user_id = path_params.get("user_id")
    ta_id = path_params.get("ta_id")
    
    # Extract query parameters
    query_params = event.get("queryStringParameters") or {}
    deassigned_by = query_params.get("deassigned_by")
    
    # Validate required fields
    if not user_id:
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED)
    if not ta_id:
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED)
    if not deassigned_by:
        raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_DEASSIGNED_BY_REQUIRED)
    
    # Convert to integers
    try:
        user_id = int(user_id)
        ta_id = int(ta_id)
        deassigned_by = int(deassigned_by)
    except ValueError:
        raise bad_request_error("user_id, ta_id, and deassigned_by must be valid integers")
    
    # Build DELETE query - delete if user_id and ta_id match
    query = """
        DELETE FROM user_therapeutic_areas
        WHERE user_id = %s AND ta_id = %s
        RETURNING id, user_id, ta_id;
    """
    
    params = [user_id, ta_id]
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_USER_THERAPEUTIC_AREA_NOT_FOUND)
    
    deleted_record = rows[0]
    
    # Log audit entry - entity_id is the id column
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="user_therapeutic_areas",
        entity_id=deleted_record['id'],
        changed_fields={
            "user_id": user_id,
            "ta_id": ta_id,
            "deassigned_by": deassigned_by
        },
        action=METHOD_DELETE,
        changed_by=deassigned_by
    )
    
    return ok_response(
        message=MSG_USER_THERAPEUTIC_AREA_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
