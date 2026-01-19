import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_STUDY_NOT_FOUND,
    ERR_IDEA_ID_REQUIRED,
    ERR_INVALID_JSON,
    ERR_INVALID_STUDY_TYPE,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_STUDY_CREATED,
    ACTION_STATUS_CHANGE,
    STATUS_STUDY_COMPLETED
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
    Handles POST /study_details - Create new study detail or update draft to complete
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
        
        # Check if study_id is present to determine if this is an update or insert
        study_id = data.get("study_id")
        
        # ========================================
        # SCENARIO 1: UPDATE (study_id is present)
        # ========================================
        if study_id:
            # Remove study_id from data as it's not an updatable field
            data.pop("study_id", None)
            
            # Fetch current study detail to get old status
            fetch_query = """
                SELECT study_id, status_id
                FROM study_details
                WHERE study_id = %s AND flag_soft_lock = FALSE;
            """
            study_rows = execute_query(fetch_query, [study_id])
            
            if not study_rows:
                raise not_found_error(ERR_STUDY_NOT_FOUND)
            
            old_status_id = study_rows[0].get("status_id")
            
            # Force status_id to STATUS_STUDY_COMPLETED
            data["status_id"] = STATUS_STUDY_COMPLETED
            
            # Validate study_type enum if provided
            if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
                raise bad_request_error(ERR_INVALID_STUDY_TYPE)
            
            # Extract comment if provided
            comment_text = data.pop("comment", None)
            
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
            study_detail = rows[0] if rows else None
            
            # Set variables for common logging
            user_key = "updated_by"
            response_message = MSG_STUDY_CREATED
            response_status_code = HTTP_201_CREATED
        
        # ========================================
        # SCENARIO 2: INSERT (study_id is absent)
        # ========================================
        else:
            # Validate required fields
            if not data.get("idea_id"):
                raise bad_request_error(ERR_IDEA_ID_REQUIRED)
            
            # Validate study_type enum
            if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
                raise bad_request_error(ERR_INVALID_STUDY_TYPE)
            
            # Force status_id to STATUS_STUDY_COMPLETED
            data["status_id"] = STATUS_STUDY_COMPLETED
            
            # Extract comment if provided
            comment_text = data.pop("comment", None)
            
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
            
            # Set variables for common logging
            old_status_id = None  # No previous status for new records
            user_key = "created_by"
            response_message = MSG_STUDY_CREATED
            response_status_code = HTTP_201_CREATED
            
            # Update study_id from newly created record
            if study_detail:
                study_id = study_detail["study_id"]
        
        # ========================================
        # Common logging for both scenarios
        # ========================================
        if study_detail:
            # Log audit entry
            log_audit(
                entity_type="study_details",
                entity_id=study_id,
                changed_fields=data,
                action=METHOD_POST,
                changed_by=data.get(user_key, 2)
            )
            
            # Log workflow activity
            log_workflow_activity(
                entity_type="study_details",
                entity_id=study_id,
                old_status_id=old_status_id,
                new_status_id=STATUS_STUDY_COMPLETED,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=data.get(user_key, 2)
            )
            
            # Store comment if provided
            if comment_text:
                create_comment(
                    entity_type="study_details",
                    entity_id=study_id,
                    comment_text=comment_text,
                    commented_by=data.get(user_key, 2),
                    status_id=STATUS_STUDY_COMPLETED
                )
        
        return ok_response(
            data=study_detail,
            message=response_message,
            status_code=response_status_code,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
