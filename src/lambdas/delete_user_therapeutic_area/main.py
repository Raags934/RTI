import json
import logging

from src.utils.constants import (
    ERR_USER_THERAPEUTIC_AREA_DEASSIGNED_BY_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_NOT_FOUND,
    ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_USER_THERAPEUTIC_AREA_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles DELETE /therapeutic_areas/users/{user_id}/{ta_id}?deassigned_by=X - Delete user therapeutic area
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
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
        
    except Exception as err:
        return handle_error(err, logger)
