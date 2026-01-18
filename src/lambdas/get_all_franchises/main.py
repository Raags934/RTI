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
    Handles GET /franchises - Get all franchises
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                franchise_id,
                franchise_name,
                franchise_code,
                flag_soft_lock
            FROM franchises
            WHERE flag_soft_lock = FALSE
            ORDER BY franchise_id DESC;
        """
        
        franchises = execute_query(query) or []
        
        return ok_response(
            data=franchises,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
