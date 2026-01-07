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
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit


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

        data = payload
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
        "status_id": 1,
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
