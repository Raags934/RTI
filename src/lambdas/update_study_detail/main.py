import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_STUDY_ID_REQUIRED,
    ERR_STUDY_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_INVALID_STUDY_TYPE,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_STUDY_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /study_details/{id} - Update study detail
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        study_id = path_params.get("id")
        
        if not study_id:
            raise bad_request_error(ERR_STUDY_ID_REQUIRED)
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        if not data:
            raise bad_request_error(ERR_NO_UPDATE_FIELDS)
        
        # Validate study_type enum if provided
        if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
            raise bad_request_error(ERR_INVALID_STUDY_TYPE)
        
        # Build UPDATE query
        set_parts = [f"{col} = %s" for col in data.keys()]
        set_sql = ", ".join(set_parts)
        params = list(data.values()) + [study_id]
        
        query = f"""
            UPDATE study_details
            SET {set_sql}
            WHERE study_id = %s
            RETURNING *;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_STUDY_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="study_details",
            entity_id=study_id,
            changed_fields=data,
            action=METHOD_PUT,
            changed_by=data.get("updated_by", 2)
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_STUDY_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
