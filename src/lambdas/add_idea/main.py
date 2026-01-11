import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_IDEA_CREATED,
    EVENT_IDEA_SUBMITTED
)
from src.utils.status_constants import STATUS_SUBMITTED
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.helpers.comment_helper import create_comment


from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        body_str = event.get("body")
        if body_str is None:
            raise bad_request_error(ERR_BODY_REQUIRED)

        try:
            payload = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)

        # Extract idea_id and comments from payload (if provided)
        idea_id = payload.pop("idea_id", None)
        comment_text = payload.pop("comments", None)
        
        data = payload
        old_status_id = None
        is_update = False
        
        # Check if this is an update (idea_id provided) or create
        # Status is always set to STATUS_SUBMITTED for both POST and PUT operations
        new_status_id = STATUS_SUBMITTED
        
        if idea_id:
            # Verify idea exists and fetch old status
            check_query = "SELECT idea_id, status_id FROM ideas WHERE idea_id = %s"
            existing_rows = execute_query(check_query, [idea_id])
            
            if not existing_rows:
                raise bad_request_error(f"Idea with id {idea_id} not found")
            
            old_status_id = existing_rows[0]["status_id"]
            is_update = True
            
            # Build UPDATE statement - always set status_id to 5
            cols = list(data.keys())
            vals = list(data.values())
            set_parts = [f"{col} = %s" for col in cols]
            set_parts.append("status_id = %s")  # Add status_id to update
            set_sql = ", ".join(set_parts)
            params = vals + [new_status_id, idea_id]
            
            query = f"""
                UPDATE ideas
                SET {set_sql}, updated_at = NOW()
                WHERE idea_id = %s
                RETURNING *;
            """
            
            rows = execute_query(query, params)
            inserted = rows[0] if rows else None
            
        else:
            # Build INSERT statement - always set status_id to 5
            cols = list(data.keys())
            vals = list(data.values())
            cols.append("status_id")  # Add status_id to columns
            vals.append(new_status_id)  # Add status_id value
            placeholders = ", ".join(["%s"] * len(cols))
            col_list = ", ".join(cols)

            query = f"""
                INSERT INTO ideas ({col_list}, created_at, updated_at)
                VALUES ({placeholders}, NOW(), NOW())
                RETURNING *;
            """

            rows = execute_query(query, vals)
            inserted = rows[0] if rows else None
            old_status_id = None  # For new idea creation (no previous status)
        
        # Log audit entry with all inserted/updated fields
        if inserted:
            log_audit(
                entity_type="ideas",
                entity_id=inserted["idea_id"],
                changed_fields=data,
                action="PUT" if is_update else "POST",
                changed_by=data.get("updated_by" if is_update else "created_by", 2)
            )
            
            # Log workflow activity
            from src.helpers.workflow_activity_helper import log_workflow_activity
            log_workflow_activity(
                entity_type="ideas",
                entity_id=inserted["idea_id"],
                old_status_id=old_status_id,
                new_status_id=new_status_id,
                action_type="status_change",
                acted_by=data.get("updated_by" if is_update else "created_by", 2)
            )
            
            # Insert comment if provided
            if comment_text:
                create_comment(
                    entity_type="ideas",
                    entity_id=inserted["idea_id"],
                    comment_text=comment_text,
                    commented_by=data.get("updated_by" if is_update else "created_by", 2),
                    status_id=new_status_id
                )
            
            # Send notification email in parallel (non-blocking)
            try:
                from src.helpers.notification_helper import send_notification_email
                logger.info(f"Sending notification for idea_id={inserted['idea_id']}")
                send_notification_email(
                    entity_id=inserted["idea_id"],
                    entity_type="ideas",
                    user_id=data.get("updated_by" if is_update else "created_by", 2),
                    event=EVENT_IDEA_SUBMITTED
                )
            except Exception as notif_err:
                # Log error but don't fail the idea creation
                logger.error(f"Notification failed but idea created successfully: {str(notif_err)}")
        
        # Fetch complete idea data from vw_idea view
        idea_query = """
            SELECT *
            FROM vw_idea
            WHERE idea_id = %s;
        """
        idea_rows = execute_query(idea_query, [inserted["idea_id"]])
        idea_data = idea_rows[0] if idea_rows else None
        
        return ok_response(
            data=idea_data,
            message=MSG_IDEA_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )

    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    import json

    payload = {
        "pathway_id": 1,
        "rti_year": 2029,
        "product_type": "ATP test",
        "product_id": 1,
        "brand_id": 1,
        "ta_id": 1,
        "franchise_id": 1,
        "origin_request": "Test Request_Raags_development",
        "strategic_rationale": "Only Idea support  growth",
        "monadic_or_comparative": "Comparative",
        "target_aspirational_claim": "Best-in-class comfort for 10 hours",
        "research_proposal": "Phase-1 survey",
        "launch_claim": True,
        "created_by": 1,
        "updated_by": 1,
    }

    event = {
        "httpMethod": "POST",
        "path": "/ideas",
        "headers": {"Content-Type": "application/json"},
        "queryStringParameters": None,
        "pathParameters": None,
        "requestContext": {"requestId": "local-123", "stage": "dev"},
        "body": json.dumps(payload),  # <-- IMPORTANT: JSON string
        "isBase64Encoded": False,
    }

    print(lambda_handler(event, context=None))
