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
    Handles GET /products - Get all products
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
            SELECT 
                p.product_id,
                p.product_name,
                p.product_type,
                p.flag_soft_lock,
                
                -- Nested brand object
                json_build_object(
                    'brand_id', b.brand_id,
                    'brand_name', b.brand_name,
                    'ta_id', b.ta_id,
                    'flag_soft_lock', b.flag_soft_lock
                ) AS brand
                
            FROM products p
            LEFT JOIN brands b ON b.brand_id = p.brand_id
            WHERE p.flag_soft_lock = FALSE
            ORDER BY p.product_id DESC;
        """
        
        products = execute_query(query) or []
        
        return ok_response(
            data=products,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
