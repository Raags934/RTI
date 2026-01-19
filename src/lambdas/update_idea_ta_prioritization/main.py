import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_IDEAS_ARRAY_REQUIRED,
    ERR_LOCKED_FIELD_REQUIRED,
    ERR_DUPLICATE_RANKING,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_IDEA_TA_PRIORITIZED,
    MSG_IDEA_TA_PRIORITIZED_UPDATED,
    ACTION_STATUS_CHANGE,
    STATUS_TA_RANKED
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
    Handles PUT /ideas/ta-prioritization - Update ranking_franchise for multiple ideas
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
        if "ideas" not in data or not isinstance(data["ideas"], list):
            raise bad_request_error(ERR_IDEAS_ARRAY_REQUIRED)
        
        if "locked" not in data:
            raise bad_request_error(ERR_LOCKED_FIELD_REQUIRED)
        
        ideas_array = data["ideas"]
        locked = data["locked"]
        updated_by = data.get("updated_by", 2)
        
        # Check for duplicate rankings
        ranking_franchises = [idea.get("ranking_franchise") for idea in ideas_array if "ranking_franchise" in idea]
        if len(ranking_franchises) != len(set(ranking_franchises)):
            raise bad_request_error(ERR_DUPLICATE_RANKING)
        
        # Hardcode status_id to STATUS_TA_RANKED (TA Ranked) if locked
        new_status_id = STATUS_TA_RANKED if locked else None
        
        # Process each idea
        for idea in ideas_array:
            target_idea_id = idea.get("idea_id")
            if not target_idea_id:
                continue
            
            # Fetch current status before update
            current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
            current_rows = execute_query(current_status_query, [target_idea_id])
            old_status_id = current_rows[0]["status_id"] if current_rows else None
            
            # Build update fields
            update_fields = {}
            
            # Update ranking_franchise with ranking_franchise from the array
            idea_ranking_franchise = idea.get("ranking_franchise")
            if idea_ranking_franchise is not None:
                update_fields["ranking_franchise"] = idea_ranking_franchise
            
            # Update status only if locked is true
            if locked and new_status_id:
                update_fields["status_id"] = new_status_id
            
            # Add updated_by from top level
            update_fields["updated_by"] = updated_by
            
            if not update_fields:
                continue
            
            set_parts = [f"{col} = %s" for col in update_fields.keys()]
            set_sql = ", ".join(set_parts)
            params = list(update_fields.values()) + [target_idea_id]
            
            query = f"""
                UPDATE ideas
                SET {set_sql}, updated_at = NOW()
                WHERE idea_id = %s
                RETURNING *;
            """
            
            rows = execute_query(query, params)
            
            if not rows:
                continue
            
            # Log audit entry
            log_audit(
                entity_type="ideas",
                entity_id=target_idea_id,
                changed_fields=update_fields,
                action=METHOD_PUT,
                changed_by=updated_by
            )
            
            # Log workflow activity only if status changed
            if locked and new_status_id and old_status_id != new_status_id:
                log_workflow_activity(
                    entity_type="ideas",
                    entity_id=target_idea_id,
                    old_status_id=old_status_id,
                    new_status_id=new_status_id,
                    action_type=ACTION_STATUS_CHANGE,
                    acted_by=updated_by
                )
        
        # Return different message based on locked field
        message = MSG_IDEA_TA_PRIORITIZED if locked else MSG_IDEA_TA_PRIORITIZED_UPDATED
        
        return ok_response(
            message=message,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
