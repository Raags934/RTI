import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_DROPDOWN_VALUE_ID_REQUIRED,
    ERR_DROPDOWN_VALUE_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_DROPDOWN_VALUE_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /dropdown-values/{id} - Update dropdown value
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        value_id = path_params.get("id")
        
        if not value_id:
            raise bad_request_error(ERR_DROPDOWN_VALUE_ID_REQUIRED)
        
        body_str = event.get("body")
        logger.debug(f"Update request body: {body_str}")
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
        params = list(data.values()) + [value_id]
        
        query = f"""
            WITH updated AS (
                UPDATE dropdown_values
                SET {set_sql}
                WHERE value_id = %s
                RETURNING *
            )
            SELECT
                u.value_id,
                u.value_code,
                u.value_label,
                u.is_active,
                u.sort_order,
                
                -- Nested dropdown type object
                json_build_object(
                    'type_id', dt.type_id,
                    'type_name', dt.type_name,
                    'description', dt.description
                ) AS type
                
            FROM updated u
            LEFT JOIN dropdown_types dt ON dt.type_id = u.type_id;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_DROPDOWN_VALUE_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="dropdown_values",
            entity_id=value_id,
            changed_fields=data,
            action=METHOD_PUT,
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_DROPDOWN_VALUE_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
