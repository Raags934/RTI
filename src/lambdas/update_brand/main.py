import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_BRAND_ID_REQUIRED,
    ERR_BRAND_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_BRAND_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /brands/{id} - Update brand
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        # Get brand_id from path parameters
        path_params = event.get("pathParameters") or {}
        brand_id = path_params.get("id")
        
        if not brand_id:
            raise bad_request_error(ERR_BRAND_ID_REQUIRED)
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        if not data:
            raise bad_request_error(ERR_NO_UPDATE_FIELDS)
        
        # Build UPDATE query
        set_parts = [f"{col} = %s" for col in data.keys()]
        set_sql = ", ".join(set_parts)
        params = list(data.values()) + [brand_id]
        
        update_query = f"""
            UPDATE brands
            SET {set_sql}
            WHERE brand_id = %s
            RETURNING brand_id;
        """
        
        result = execute_query(update_query, params)
        
        if not result:
            raise not_found_error(ERR_BRAND_NOT_FOUND)
        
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
        
        if not rows:
            raise not_found_error(ERR_BRAND_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="brands",
            entity_id=brand_id,
            changed_fields=data,
            action="PUT",
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_BRAND_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
