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
    Handles GET /therapeutic-areas - Get all therapeutic areas
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                ta.ta_id,
                ta.ta_name,
                ta.flag_soft_lock,
                
                -- Nested franchise object
                json_build_object(
                    'franchise_id', f.franchise_id,
                    'franchise_name', f.franchise_name,
                    'franchise_code', f.franchise_code,
                    'flag_soft_lock', f.flag_soft_lock
                ) AS franchise
                
            FROM therapeutic_areas ta
            LEFT JOIN franchises f ON f.franchise_id = ta.franchise_id
            WHERE ta.flag_soft_lock = FALSE
            ORDER BY ta.ta_id DESC;
        """
        
        tas = execute_query(query) or []
        
        return ok_response(
            data=tas,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
