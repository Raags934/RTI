import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_IDEA_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_POS_REASONS_REQUIRED,
    ERR_POS_REQUIRED,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_IDEA_ASSESSED,
    ACTION_STATUS_CHANGE,
    STATUS_ASSESSMENT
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
    Handles PUT /ideas/{id}/assessed - Update idea with assessment data
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id")
        
        if not idea_id:
            raise bad_request_error("Idea ID is required")
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Validate required fields
        if "pos" not in data:
            raise bad_request_error(ERR_POS_REQUIRED)
        if "pos_reasons" not in data:
            raise bad_request_error(ERR_POS_REASONS_REQUIRED)
        
        # Hardcode status_id to STATUS_ASSESSMENT (Assessed)
        new_status_id = STATUS_ASSESSMENT
        
        # Fetch current status before update
        current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
        current_rows = execute_query(current_status_query, [idea_id])
        old_status_id = current_rows[0]["status_id"] if current_rows else None
        
        # Extract comment if provided
        comment_text = data.pop("comment", None)
        
        # Update idea table
        update_fields = {
            "status_id": new_status_id,
            "pos": data["pos"],
            "pos_reasons": data["pos_reasons"]
        }
        if "updated_by" in data:
            update_fields["updated_by"] = data["updated_by"]
        
        set_parts = [f"{col} = %s" for col in update_fields.keys()]
        set_sql = ", ".join(set_parts)
        params = list(update_fields.values()) + [idea_id]
        
        query = f"""
            UPDATE ideas
            SET {set_sql}, updated_at = NOW()
            WHERE idea_id = %s
            RETURNING *;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_IDEA_NOT_FOUND)
        
        # Log audit entry
        log_audit(
            entity_type="ideas",
            entity_id=idea_id,
            changed_fields=update_fields,
            action=METHOD_PUT,
            changed_by=data.get("updated_by", 2)
        )
        
        # Log workflow activity
        log_workflow_activity(
            entity_type="ideas",
            entity_id=idea_id,
            old_status_id=old_status_id,
            new_status_id=new_status_id,
            action_type=ACTION_STATUS_CHANGE,
            acted_by=data.get("updated_by", 2)
        )
        
        # Create comment if provided
        if comment_text:
            create_comment(
                entity_type="ideas",
                entity_id=idea_id,
                comment_text=comment_text,
                commented_by=data.get("updated_by", 2),
                status_id=new_status_id
            )
        
        return ok_response(
            idea_id=idea_id,
            message=MSG_IDEA_ASSESSED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
