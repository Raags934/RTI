import json
import logging

from src.utils.constants import ERR_EMAIL_REQUIRED, HTTP_200_OK, METHOD_GET
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        path_params = event.get("pathParameters") or {}
        email = path_params.get("email")

        if not email:
            qs = event.get("queryStringParameters") or {}
            email = qs.get("email")

        if not email:
            raise bad_request_error(ERR_EMAIL_REQUIRED)
        query = """
        SELECT *
        FROM vw_idea
        WHERE ta_id IN (
            SELECT ta_id
            FROM user_therapeutic_areas
            WHERE user_id = (
                SELECT user_id
                FROM users
                WHERE email=%s
            )
        );
          """
        rows = execute_query(query, [email])
        ideas = rows
        return ok_response(data=ideas, status_code=HTTP_200_OK, method=METHOD_GET)
    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy GET /ideas?status=approved&franchise=Vision&therapeutic_area=Glaucoma
    event = {
        "resource": "/ideas/{email}",
        "path": "/ideas",
        "httpMethod": "GET",
        "pathParameters": {"email": "sachin@example.com"},
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": None,
        "isBase64Encoded": False,
    }
    response = lambda_handler(event, context=None)
    print(response)
