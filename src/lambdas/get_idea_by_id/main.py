import json
import logging

from src.utils.constants import ERR_IDEA_ID_REQUIRED, ERR_IDEA_NOT_FOUND, HTTP_200_OK, METHOD_GET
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

        # 🔹 Fetch single idea by id
        query = """ 
        SELECT *
          FROM vw_idea
          WHERE idea_id = %s 
          ORDER BY idea_id DESC
          LIMIT 1
          """
        rows = execute_query(query, [idea_id]) or []

        if not rows:
            raise not_found_error(ERR_IDEA_NOT_FOUND)

        r = rows[0]  # dict row

        idea = r

        return ok_response(data=idea, status_code=HTTP_200_OK, method=METHOD_GET)
    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy GET /ideas?status=approved&franchise=Vision&therapeutic_area=Glaucoma
    event = {
        "resource": "/ideas/{id}",
        "path": "/ideas/",
        "httpMethod": "GET",
        "pathParameters": {"id": 5},
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": None,
        "isBase64Encoded": False,
    }
    response = lambda_handler(event, context=None)
    print(response)
