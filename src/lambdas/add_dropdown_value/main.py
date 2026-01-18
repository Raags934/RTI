import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_DROPDOWN_VALUE_LABEL_REQUIRED,
    ERR_DROPDOWN_VALUE_TYPE_ID_REQUIRED,
    ERR_INVALID_JSON,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_DROPDOWN_VALUE_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /dropdown-values - Create new dropdown value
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
        if not data.get("type_id"):
            raise bad_request_error(ERR_DROPDOWN_VALUE_TYPE_ID_REQUIRED)
        if not data.get("value_label"):
            raise bad_request_error(ERR_DROPDOWN_VALUE_LABEL_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            WITH inserted AS (
                INSERT INTO dropdown_values ({col_list})
                VALUES ({placeholders})
                RETURNING *
            )
            SELECT
                i.value_id,
                i.value_code,
                i.value_label,
                i.is_active,
                i.sort_order,
                
                -- Nested dropdown type object
                json_build_object(
                    'type_id', dt.type_id,
                    'type_name', dt.type_name,
                    'description', dt.description
                ) AS type
                
            FROM inserted i
            LEFT JOIN dropdown_types dt ON dt.type_id = i.type_id;
        """
        
        rows = execute_query(query, vals)
        dropdown_value = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if dropdown_value:
            log_audit(
                entity_type="dropdown_values",
                entity_id=dropdown_value["value_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=2
            )
        
        return ok_response(
            data=dropdown_value,
            message=MSG_DROPDOWN_VALUE_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
