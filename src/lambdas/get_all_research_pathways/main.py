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
    Handles GET /research-pathways - Get all research pathways
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                rp.pathway_id,
                rp.pathway_name,
                rp.description,
                rp.flag_soft_lock,
                rp.created_at,
                
                -- Nested function object
                json_build_object(
                    'function_id', f.function_id,
                    'function_name', f.function_name,
                    'function_type', f.function_type,
                    'description', f.description,
                    'flag_soft_lock', f.flag_soft_lock
                ) AS function
                
            FROM research_pathways rp
            LEFT JOIN functions f ON f.function_id = rp.function_id
            WHERE rp.flag_soft_lock = False
            ORDER BY rp.pathway_id DESC;
        """
        
        pathways = execute_query(query) or []
        
        return ok_response(
            data=pathways,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
