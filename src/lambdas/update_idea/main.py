import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_IDEA_ID_REQUIRED,
    ERR_IDEA_NOT_FOUND,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_IDEA_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id") or path_params.get("idea_id")

        if not idea_id:
            qs = event.get("queryStringParameters") or {}
            idea_id = qs.get("id") or qs.get("idea_id")

        if not idea_id:
            raise bad_request_error(ERR_IDEA_ID_REQUIRED)

        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)

        body = json.loads(body_str)
        set_parts = [f"{col} = %s" for col in body.keys()]
        set_sql = ", ".join(set_parts) + ", updated_at = NOW()"
        params = list(body.values()) + [idea_id]

        query = f"""
            UPDATE ideas
            SET {set_sql}
            WHERE idea_id = %s
            RETURNING *;
        """

        rows = execute_query(query, params) or []
        if not rows:
            raise not_found_error(ERR_IDEA_NOT_FOUND)
        
        # Log audit entry with only updated fields
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="ideas",
            entity_id=idea_id,
            changed_fields=body,
            action=METHOD_PUT,
            changed_by=body.get("updated_by", 2)
        )

        return ok_response(
            idea_id=rows[0]["idea_id"],
            message=MSG_IDEA_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )

    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy GET /ideas?status=approved&franchise=Vision&therapeutic_area=Glaucoma
    event = {
        "resource": "/ideas/{id}",
        "path": "/ideas/",
        "httpMethod": "PUT",
        "pathParameters": {"id": 4},
        "headers": {"Content-Type": "application/json"},
        "queryStringParameters": None,
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": json.dumps(
            {"target_aspirational_claim": "Comfort for 20 hours", "updated_by": 1}
        ),
        "isBase64Encoded": False,
    }

    response = lambda_handler(event, context=None)
    print(response)
