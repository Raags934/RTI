import json
import logging

from src.utils.constants import (
    ERR_IDEA_ID_REQUIRED,
    ERR_IDEA_NOT_FOUND,
    HTTP_200_OK,
    METHOD_DELETE,
    MSG_IDEA_DELETED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    try:
        logger.info("Incoming event: %s", json.dumps(event))

        # Get idea_id from path or query
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id") or path_params.get("idea_id")

        if not idea_id:
            qs = event.get("queryStringParameters") or {}
            idea_id = qs.get("id") or qs.get("idea_id")

        if not idea_id:
            raise bad_request_error(ERR_IDEA_ID_REQUIRED)

        # Build DELETE query - automatically set flag_soft_lock to True
        query = """
            UPDATE ideas SET flag_soft_lock = True
            WHERE idea_id = %s
            RETURNING idea_id

        """
        params = [idea_id]

        logger.info("Executing query: %s | params: %s", query, params)
        rows = execute_query(query, params)

        if not rows:
            raise not_found_error(ERR_IDEA_NOT_FOUND)
        
        # Parse body to get deleted_by if provided
        body = {}
        body_str = event.get("body")
        if body_str:
            try:
                body = json.loads(body_str)
            except json.JSONDecodeError:
                pass  # Ignore invalid JSON, use defaults
        
        # Log audit entry with only changed field (flag_soft_lock)
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="ideas",
            entity_id=idea_id,
            changed_fields={"flag_soft_lock": True},
            action="DELETE",
            changed_by=body.get("deleted_by") or body.get("updated_by", 2)
        )

        return ok_response(message=MSG_IDEA_DELETED, status_code=HTTP_200_OK, method=METHOD_DELETE)

    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy DELETE /ideas/{id}
    event = {
        "resource": "/ideas/{id}",
        "path": "/ideas/",
        "httpMethod": "DELETE",
        "pathParameters": {"id": 3},
        "headers": {"Content-Type": "application/json"},
        "queryStringParameters": None,
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": json.dumps({"deleted_by": 1}),
        "isBase64Encoded": False,
    }

    response = lambda_handler(event, context=None)
    print(response)
