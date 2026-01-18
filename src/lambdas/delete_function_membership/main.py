import json
import logging

from src.utils.constants import (
    ERR_FUNCTION_MEMBERSHIP_DEASSIGNED_BY_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED,
    ERR_FUNCTION_MEMBERSHIP_NOT_FOUND,
    ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_FUNCTION_MEMBERSHIP_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles DELETE /functions/members/{function_id}/{user_id}?deassigned_by=X - Delete function membership
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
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
            RETURNING id, function_id, user_id;
        """
        
        params = [function_id, user_id]
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_FUNCTION_MEMBERSHIP_NOT_FOUND)
        
        deleted_record = rows[0]
        
        # Log audit entry - entity_id is the id column
        log_audit(
            entity_type="function_membership",
            entity_id=deleted_record['id'],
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
        
    except Exception as err:
        return handle_error(err, logger)
