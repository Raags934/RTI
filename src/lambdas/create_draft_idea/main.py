import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_IDEA_DRAFT_CREATED,
    EVENT_IDEA_SUBMITTED,
    ACTION_STATUS_CHANGE,
    STATUS_DRAFT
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
    Handles POST /ideas/draft - Create new draft idea
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            payload = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        data = payload
        
        # Set status_id to STATUS_DRAFT if not provided - backend manages status_id
        if "status_id" not in data:
            data["status_id"] = STATUS_DRAFT
        
        # Build INSERT statement
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            INSERT INTO ideas ({col_list}, created_at, updated_at)
            VALUES ({placeholders}, NOW(), NOW())
            RETURNING *;
        """
        
        rows = execute_query(query, vals)
        inserted = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if inserted:
            log_audit(
                entity_type="ideas",
                entity_id=inserted["idea_id"],
                changed_fields=data,
                action="POST",
                changed_by=data.get("created_by", 2)
            )
            
            # Log workflow activity
            log_workflow_activity(
                entity_type="ideas",
                entity_id=inserted["idea_id"],
                old_status_id=None,
                new_status_id=data.get("status_id", 1),
                action_type=ACTION_STATUS_CHANGE,
                acted_by=data.get("created_by", 2)
            )
            
            # Send notification email in parallel (non-blocking)
            try:
                from src.helpers.notification_helper import send_notification_email
                logger.info(f"Sending notification for idea_id={inserted['idea_id']}")
                send_notification_email(
                    entity_id=inserted["idea_id"],
                    entity_type="ideas",
                    user_id=data.get("created_by", 2),
                    event=EVENT_IDEA_SUBMITTED
                )
            except Exception as notif_err:
                # Log error but don't fail the idea creation
                logger.error(f"Notification failed but idea created successfully: {str(notif_err)}")
        
        # Fetch complete idea data with nested objects from vw_idea
        idea_id = rows[0]["idea_id"]
        fetch_query = """
            SELECT *
            FROM vw_idea
            WHERE idea_id = %s
            LIMIT 1
        """
        idea_rows = execute_query(fetch_query, [idea_id])
        complete_idea_data = idea_rows[0] if idea_rows else None
        
        return ok_response(
            data=complete_idea_data,
            message=MSG_IDEA_DRAFT_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
