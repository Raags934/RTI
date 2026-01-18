import json
import logging

from src.utils.constants import HTTP_200_OK, METHOD_GET
from src.helpers.errors import handle_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles GET /functions - Get all functions
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                function_id,
                function_type,
                function_name,
                description,
                flag_soft_lock
            FROM functions
            WHERE flag_soft_lock = FALSE
            ORDER BY function_id DESC;
        """
        
        functions = execute_query(query) or []
        
        return ok_response(
            data=functions,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
