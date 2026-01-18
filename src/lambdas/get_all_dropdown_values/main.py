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
    Handles GET /dropdown-values - Get all dropdown values
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        query = """
        SELECT
    dv.value_id,
    dv.value_code,
    dv.value_label,
    dv.is_active,
    dv.sort_order,

    -- Nested dropdown type object
    json_build_object(
        'type_id', dt.type_id,
        'type_name', dt.type_name,
        'description', dt.description
    ) AS type

FROM dropdown_values dv
LEFT JOIN dropdown_types dt
       ON dt.type_id = dv.type_id

WHERE dv.is_active = TRUE
ORDER BY dt.type_id, dv.sort_order, dv.value_id;

        """
        
        dropdown_values = execute_query(query) or []
        
        return ok_response(
            data=dropdown_values,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
