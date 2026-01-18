import json
import logging

from src.utils.constants import (
    ERR_USER_ROLE_DEASSIGNED_BY_REQUIRED,
    ERR_USER_ROLE_NOT_FOUND,
    ERR_USER_ROLE_ROLE_ID_REQUIRED,
    ERR_USER_ROLE_USER_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_USER_ROLE_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles DELETE /user_roles/{user_id}/{role_id}?deassigned_by=X - Delete user role
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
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
        
    except Exception as err:
        return handle_error(err, logger)
