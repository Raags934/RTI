import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_USER_ROLE_ASSIGNED_BY_REQUIRED,
    ERR_USER_ROLE_ROLE_ID_REQUIRED,
    ERR_USER_ROLE_USER_ID_REQUIRED,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_USER_ROLE_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /user_roles - Create new user role
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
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
        
    except Exception as err:
        return handle_error(err, logger)
