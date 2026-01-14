import json
import logging

from src.utils.constants import ERR_EMAIL_REQUIRED, HTTP_200_OK, METHOD_GET
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    GET /user_details?email=<email>
    Fetches user details including roles, therapeutic areas, and function memberships.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        qs = event.get("queryStringParameters") or {}
        email = qs.get("email")

        if not email:
            raise bad_request_error(ERR_EMAIL_REQUIRED)
        
        # Call fn_master_data_by_email to get comprehensive user details
        query = """
        SELECT fn_master_data_by_email(%s) AS master_data;
        """
        
        rows = execute_query(query, [email])
        
        if not rows or not rows[0].get('master_data'):
            # Return empty user details if not found
            return ok_response(
                data=None,
                message=f"No user found with email: {email}",
                status_code=HTTP_200_OK,
                method=METHOD_GET
            )
        
        master_data = rows[0]['master_data']
        
        return ok_response(
            data=master_data,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy GET /user_details?email=test@example.com
    event = {
        "resource": "/user_details",
        "path": "/user_details",
        "httpMethod": "GET",
        "queryStringParameters": {"email": "sahil@example.com"},
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": None,
        "isBase64Encoded": False,
    }
    response = lambda_handler(event, context=None)
    print(response)
