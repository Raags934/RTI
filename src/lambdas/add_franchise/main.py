import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FRANCHISE_CODE_REQUIRED,
    ERR_FRANCHISE_NAME_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_FRANCHISE_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /franchises - Create new franchise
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
        if not data.get("franchise_name"):
            raise bad_request_error(ERR_FRANCHISE_NAME_REQUIRED)
        if not data.get("franchise_code"):
            raise bad_request_error(ERR_FRANCHISE_CODE_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            INSERT INTO franchises ({col_list})
            VALUES ({placeholders})
            RETURNING *;
        """
        
        rows = execute_query(query, vals)
        franchise = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if franchise:
            log_audit(
                entity_type="franchises",
                entity_id=franchise["franchise_id"],
                changed_fields=data,
                action="POST",
                changed_by=2
            )
        
        return ok_response(
            data=franchise,
            message=MSG_FRANCHISE_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
