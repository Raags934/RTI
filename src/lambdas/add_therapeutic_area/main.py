import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_THERAPEUTIC_AREA_FRANCHISE_ID_REQUIRED,
    ERR_THERAPEUTIC_AREA_NAME_REQUIRED,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_THERAPEUTIC_AREA_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /therapeutic-areas - Create new therapeutic area
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Validate required fields
        if not data.get("ta_name"):
            raise bad_request_error(ERR_THERAPEUTIC_AREA_NAME_REQUIRED)
        if not data.get("franchise_id"):
            raise bad_request_error(ERR_THERAPEUTIC_AREA_FRANCHISE_ID_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        insert_query = f"""
            INSERT INTO therapeutic_areas ({col_list})
            VALUES ({placeholders})
            RETURNING ta_id;
        """
        
        result = execute_query(insert_query, vals)
        ta_id = result[0]["ta_id"] if result else None
        
        # Fetch the complete therapeutic area data with franchise object
        select_query = """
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
            WHERE ta.ta_id = %s;
        """
        
        rows = execute_query(select_query, [ta_id])
        ta = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if ta:
            log_audit(
                entity_type="therapeutic_areas",
                entity_id=ta["ta_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=2
            )
        
        return ok_response(
            data=ta,
            message=MSG_THERAPEUTIC_AREA_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
