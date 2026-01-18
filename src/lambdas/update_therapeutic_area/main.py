import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_THERAPEUTIC_AREA_ID_REQUIRED,
    ERR_THERAPEUTIC_AREA_NOT_FOUND,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_THERAPEUTIC_AREA_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /therapeutic-areas/{id} - Update therapeutic area
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        ta_id = path_params.get("id")
        
        if not ta_id:
            raise bad_request_error(ERR_THERAPEUTIC_AREA_ID_REQUIRED)
        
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
        params = list(data.values()) + [ta_id]
        
        update_query = f"""
            UPDATE therapeutic_areas
            SET {set_sql}
            WHERE ta_id = %s
            RETURNING ta_id;
        """
        
        result = execute_query(update_query, params)
        
        if not result:
            raise not_found_error(ERR_THERAPEUTIC_AREA_NOT_FOUND)
        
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
        
        if not rows:
            raise not_found_error(ERR_THERAPEUTIC_AREA_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="therapeutic_areas",
            entity_id=ta_id,
            changed_fields=data,
            action=METHOD_PUT,
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_THERAPEUTIC_AREA_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
