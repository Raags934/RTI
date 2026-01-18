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
    Handles GET /brands - Get all brands
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                b.brand_id,
                b.brand_name,
                b.flag_soft_lock,
                
                -- Nested therapeutic area object
                json_build_object(
                    'ta_id', ta.ta_id,
                    'ta_name', ta.ta_name,
                    'franchise_id', ta.franchise_id,
                    'flag_soft_lock', ta.flag_soft_lock
                ) AS therapeutic_area
                
            FROM brands b
            LEFT JOIN therapeutic_areas ta ON ta.ta_id = b.ta_id
            WHERE b.flag_soft_lock = FALSE
            ORDER BY b.brand_id DESC;
        """
        
        brands = execute_query(query) or []
        
        return ok_response(
            data=brands,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
