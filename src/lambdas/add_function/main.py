import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FUNCTION_DESCRIPTION_REQUIRED,
    ERR_FUNCTION_NAME_REQUIRED,
    ERR_FUNCTION_TYPE_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_FUNCTION_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /functions - Create new function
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
        if not data.get("function_type"):
            raise bad_request_error(ERR_FUNCTION_TYPE_REQUIRED)
        if not data.get("function_name"):
            raise bad_request_error(ERR_FUNCTION_NAME_REQUIRED)
        if not data.get("description"):
            raise bad_request_error(ERR_FUNCTION_DESCRIPTION_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            INSERT INTO functions ({col_list})
            VALUES ({placeholders})
            RETURNING *;
        """
        
        rows = execute_query(query, vals)
        function = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if function:
            log_audit(
                entity_type="functions",
                entity_id=function["function_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=2
            )
        
        return ok_response(
            data=function,
            message=MSG_FUNCTION_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
