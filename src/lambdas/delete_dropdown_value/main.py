import json
import logging

from src.utils.constants import (
    ERR_DROPDOWN_VALUE_ID_REQUIRED,
    ERR_DROPDOWN_VALUE_NOT_FOUND,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_DROPDOWN_VALUE_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles DELETE /dropdown-values/{id} - Soft delete dropdown value
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        value_id = path_params.get("id")
        
        if not value_id:
            raise bad_request_error(ERR_DROPDOWN_VALUE_ID_REQUIRED)
        
        query = """
            UPDATE dropdown_values
            SET is_active = True
            WHERE value_id = %s
            RETURNING value_id;
        """
        
        rows = execute_query(query, [value_id])
        
        if not rows:
            raise not_found_error(ERR_DROPDOWN_VALUE_NOT_FOUND)
        
        # Parse body to capture who performed the delete
        body = {}
        body_str = event.get("body")
        if body_str:
            try:
                body = json.loads(body_str)
            except json.JSONDecodeError:
                pass  # Ignore invalid JSON; fall back to default user

        # Log audit entry with only the changed field
        log_audit(
            entity_type="dropdown_values",
            entity_id=value_id,
            changed_fields={"is_active": True},
            action=METHOD_DELETE,
            changed_by=body.get("deleted_by") or body.get("updated_by", 2)
        )

        return ok_response(
            message=MSG_DROPDOWN_VALUE_DELETED,
            status_code=HTTP_200_OK,
            method=METHOD_DELETE
        )
        
    except Exception as err:
        return handle_error(err, logger)
