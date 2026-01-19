import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_STUDY_NOT_FOUND,
    ERR_INVALID_JSON,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_STUDY_NEED_INFO,
    ACTION_STATUS_CHANGE,
    STATUS_ASSESSMENT,
    STATUS_STUDY_NEED_INFO
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.helpers.workflow_activity_helper import log_workflow_activity
from src.helpers.comment_helper import create_comment
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /study_details/{id}/need-info - Mark study detail as needing more information
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        study_id = path_params.get("id")
        
        if not study_id:
            raise bad_request_error("Study ID is required")
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Extract comment if provided
        comment_text = data.get("comment")
        updated_by = data.get("updated_by", 2)
        
        # Fetch study_detail to get idea_id and current status
        fetch_study_query = """
            SELECT study_id, idea_id, status_id
            FROM study_details
            WHERE study_id = %s AND flag_soft_lock = FALSE;
        """
        study_rows = execute_query(fetch_study_query, [study_id])
        
        if not study_rows:
            raise not_found_error(ERR_STUDY_NOT_FOUND)
        
        study_detail = study_rows[0]
        idea_id = study_detail["idea_id"]
        study_old_status_id = study_detail.get("status_id")
        
        # ========================================
        # Step 1: Update idea table (status_id = 7)
        # ========================================
        
        # Fetch current idea status
        idea_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
        idea_rows = execute_query(idea_status_query, [idea_id])
        idea_old_status_id = idea_rows[0]["status_id"] if idea_rows else None
        
        # Update idea status to STATUS_ASSESSMENT (Need Info)
        update_idea_query = """
            UPDATE ideas
            SET status_id = %s, updated_by = %s, updated_at = NOW()
            WHERE idea_id = %s
            RETURNING *;
        """
        idea_result = execute_query(update_idea_query, [STATUS_ASSESSMENT, updated_by, idea_id])
        
        if idea_result:
            # Log idea audit entry
            log_audit(
                entity_type="ideas",
                entity_id=idea_id,
                changed_fields={"status_id": 7, "updated_by": updated_by},
                action=METHOD_PUT,
                changed_by=updated_by
            )
            
            # Log idea workflow activity
            log_workflow_activity(
                entity_type="ideas",
                entity_id=idea_id,
                old_status_id=idea_old_status_id,
                new_status_id=STATUS_ASSESSMENT,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=updated_by
            )
            
            # Create idea comment if provided
            if comment_text:
                create_comment(
                    entity_type="ideas",
                    entity_id=idea_id,
                    comment_text=comment_text,
                    commented_by=updated_by,
                    status_id=STATUS_ASSESSMENT
                )
        
        # ========================================
        # Step 2: Update study_detail table (status_id = 18)
        # ========================================
        
        update_study_query = """
            UPDATE study_details
            SET status_id = %s, updated_by = %s, updated_at = NOW()
            WHERE study_id = %s
            RETURNING *;
        """
        study_result = execute_query(update_study_query, [STATUS_STUDY_NEED_INFO, updated_by, study_id])
        
        if study_result:
            # Log study_detail audit entry
            log_audit(
                entity_type="study_details",
                entity_id=study_id,
                changed_fields={"status_id": 18, "updated_by": updated_by},
                action=METHOD_PUT,
                changed_by=updated_by
            )
            
            # Log study_detail workflow activity
            log_workflow_activity(
                entity_type="study_details",
                entity_id=study_id,
                old_status_id=study_old_status_id,
                new_status_id=STATUS_STUDY_NEED_INFO,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=updated_by
            )
            
            # Create study_detail comment if provided
            if comment_text:
                create_comment(
                    entity_type="study_details",
                    entity_id=study_id,
                    comment_text=comment_text,
                    commented_by=updated_by,
                    status_id=STATUS_STUDY_NEED_INFO
                )
        
        return ok_response(
            idea_id=idea_id,
            message=MSG_STUDY_NEED_INFO,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
