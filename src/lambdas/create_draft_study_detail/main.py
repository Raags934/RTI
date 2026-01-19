import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_IDEA_ID_REQUIRED,
    ERR_INVALID_JSON,
    ERR_INVALID_STUDY_TYPE,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_STUDY_DRAFT_CREATED,
    ACTION_STATUS_CHANGE,
    STATUS_STUDY_DRAFT
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.helpers.workflow_activity_helper import log_workflow_activity
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /study_details/draft - Create new draft study detail with status_id = 16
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
        if not data.get("idea_id"):
            raise bad_request_error(ERR_IDEA_ID_REQUIRED)
        
        # Validate study_type enum
        if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
            raise bad_request_error(ERR_INVALID_STUDY_TYPE)
        
        # Force status_id to STATUS_STUDY_DRAFT
        data["status_id"] = STATUS_STUDY_DRAFT
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            INSERT INTO study_details ({col_list})
            VALUES ({placeholders})
            RETURNING *;
        """
        
        rows = execute_query(query, vals)
        study_detail = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if study_detail:
            log_audit(
                entity_type="study_details",
                entity_id=study_detail["study_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=data.get("created_by", 2)
            )
            
            # Log workflow activity (old_status=None for new draft)
            log_workflow_activity(
                entity_type="study_details",
                entity_id=study_detail["study_id"],
                old_status_id=None,
                new_status_id=STATUS_STUDY_DRAFT,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=data.get("created_by", 2)
            )
        
        return ok_response(
            data=study_detail,
            message=MSG_STUDY_DRAFT_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
