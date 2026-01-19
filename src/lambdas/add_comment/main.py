import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_COMMENT_TEXT_REQUIRED,
    ERR_COMMENTED_BY_REQUIRED,
    ERR_ENTITY_ID_REQUIRED,
    ERR_ENTITY_TYPE_REQUIRED,
    ERR_STAGE_ID_REQUIRED,
    ERR_INVALID_ENTITY_TYPE,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_COMMENT_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /comments - Create new comment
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
        if not data.get("entity_type"):
            raise bad_request_error(ERR_ENTITY_TYPE_REQUIRED)
        if not data.get("entity_id"):
            raise bad_request_error(ERR_ENTITY_ID_REQUIRED)
        if not data.get("stage_id"):
            raise bad_request_error(ERR_STAGE_ID_REQUIRED)
        if not data.get("comment_text"):
            raise bad_request_error(ERR_COMMENT_TEXT_REQUIRED)
        if not data.get("commented_by"):
            raise bad_request_error(ERR_COMMENTED_BY_REQUIRED)
        
        # Validate entity_type
        if data.get("entity_type") not in ["ideas", "study_details"]:
            raise bad_request_error(ERR_INVALID_ENTITY_TYPE)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            INSERT INTO comments ({col_list})
            VALUES ({placeholders})
            RETURNING *;
        """
        
        rows = execute_query(query, vals)
        comment = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if comment:
            from src.helpers.audit_helper import log_audit
            log_audit(
                entity_type="comments",
                entity_id=comment["comment_id"],
                changed_fields=data,
                action="POST",
                changed_by=data.get("commented_by", 2)
            )
        
        return ok_response(
            data=comment,
            message=MSG_COMMENT_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
