import json
import logging

from src.utils.constants import (
    ERR_BRAND_ID_REQUIRED,
    ERR_BRAND_NOT_FOUND,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_BRAND_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles DELETE /brands/{id} - Soft delete brand
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        # Get brand_id from path parameters
        path_params = event.get("pathParameters") or {}
        brand_id = path_params.get("id")
        
        if not brand_id:
            raise bad_request_error(ERR_BRAND_ID_REQUIRED)
        
        # Build DELETE query - soft delete by setting flag_soft_lock to True
        query = """
            UPDATE brands
            SET flag_soft_lock = True
            WHERE brand_id = %s
            RETURNING brand_id;
        """
        
        rows = execute_query(query, [brand_id])
        
        if not rows:
            raise not_found_error(ERR_BRAND_NOT_FOUND)
        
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
            entity_type="brands",
            entity_id=brand_id,
            changed_fields={"flag_soft_lock": True},
            action="DELETE",
            changed_by=body.get("deleted_by") or body.get("updated_by", 2)
        )
        
        return ok_response(
            message=MSG_BRAND_DELETED,
            status_code=HTTP_200_OK,
            method=METHOD_DELETE
        )
        
    except Exception as err:
        return handle_error(err, logger)
