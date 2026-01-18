import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FRANCHISE_ID_REQUIRED,
    ERR_FRANCHISE_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_FRANCHISE_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /franchises/{id} - Update franchise
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        # Get franchise_id from path parameters
        path_params = event.get("pathParameters") or {}
        franchise_id = path_params.get("id")
        
        if not franchise_id:
            raise bad_request_error(ERR_FRANCHISE_ID_REQUIRED)
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        if not data:
            raise bad_request_error(ERR_NO_UPDATE_FIELDS)
        
        # Build UPDATE query
        set_parts = [f"{col} = %s" for col in data.keys()]
        set_sql = ", ".join(set_parts)
        params = list(data.values()) + [franchise_id]
        
        query = f"""
            UPDATE franchises
            SET {set_sql}
            WHERE franchise_id = %s
            RETURNING *;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_FRANCHISE_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="franchises",
            entity_id=franchise_id,
            changed_fields=data,
            action="PUT",
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_FRANCHISE_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
