import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_BRAND_NAME_REQUIRED,
    ERR_BRAND_TA_ID_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_BRAND_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /brands - Create new brand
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
        if not data.get("brand_name"):
            raise bad_request_error(ERR_BRAND_NAME_REQUIRED)
        if not data.get("ta_id"):
            raise bad_request_error(ERR_BRAND_TA_ID_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        insert_query = f"""
            INSERT INTO brands ({col_list})
            VALUES ({placeholders})
            RETURNING brand_id;
        """
        
        result = execute_query(insert_query, vals)
        brand_id = result[0]["brand_id"] if result else None
        
        # Fetch the complete brand data with therapeutic_area object
        select_query = """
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
            WHERE b.brand_id = %s;
        """
        
        rows = execute_query(select_query, [brand_id])
        brand = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if brand:
            log_audit(
                entity_type="brands",
                entity_id=brand["brand_id"],
                changed_fields=data,
                action="POST",
                changed_by=2
            )
        
        return ok_response(
            data=brand,
            message=MSG_BRAND_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
