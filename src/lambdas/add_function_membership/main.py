import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_ASSIGNED_BY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_FUNCTION_MEMBERSHIP_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /functions/members - Create new function membership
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
        if not data.get("function_id"):
            raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED)
        if not data.get("user_id"):
            raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED)
        if not data.get("assigned_by"):
            raise bad_request_error(ERR_FUNCTION_MEMBERSHIP_ASSIGNED_BY_REQUIRED)
        
        function_id = data.get("function_id")
        user_id = data.get("user_id")
        assigned_by = data.get("assigned_by")
        
        # Check if function membership already exists
        check_query = """
            SELECT * FROM function_membership
            WHERE function_id = %s AND user_id = %s;
        """
        existing = execute_query(check_query, [function_id, user_id])
        if existing:
            raise bad_request_error("Function membership already exists")
        
        # Build INSERT query
        query = """
            INSERT INTO function_membership (function_id, user_id, assigned_by)
            VALUES (%s, %s, %s)
            RETURNING *;
        """
        
        params = [function_id, user_id, assigned_by]
        rows = execute_query(query, params)
        
        if not rows:
            raise bad_request_error("Failed to create function membership")
        
        membership = rows[0]
        
        # Log audit entry - entity_id is the id column
        log_audit(
            entity_type="function_membership",
            entity_id=membership['id'],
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
        
    except Exception as err:
        return handle_error(err, logger)
