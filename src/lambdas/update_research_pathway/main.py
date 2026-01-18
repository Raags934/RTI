import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_RESEARCH_PATHWAY_ID_REQUIRED,
    ERR_RESEARCH_PATHWAY_NOT_FOUND,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_RESEARCH_PATHWAY_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /research-pathways/{id} - Update research pathway
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        pathway_id = path_params.get("id")
        
        if not pathway_id:
            raise bad_request_error(ERR_RESEARCH_PATHWAY_ID_REQUIRED)
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        if not data:
            raise bad_request_error(ERR_NO_UPDATE_FIELDS)
        
        # Build UPDATE query with nested function object
        set_parts = [f"{col} = %s" for col in data.keys()]
        set_sql = ", ".join(set_parts)
        params = list(data.values()) + [pathway_id]
        
        query = f"""
            WITH updated AS (
                UPDATE research_pathways
                SET {set_sql}
                WHERE pathway_id = %s
                RETURNING *
            )
            SELECT
                u.pathway_id,
                u.pathway_name,
                u.description,
                u.flag_soft_lock,
                u.created_at,
                
                -- Nested function object
                json_build_object(
                    'function_id', f.function_id,
                    'function_name', f.function_name,
                    'function_type', f.function_type,
                    'description', f.description,
                    'flag_soft_lock', f.flag_soft_lock
                ) AS function
                
            FROM updated u
            LEFT JOIN functions f ON f.function_id = u.function_id;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            raise not_found_error(ERR_RESEARCH_PATHWAY_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="research_pathways",
            entity_id=pathway_id,
            changed_fields=data,
            action=METHOD_PUT,
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_RESEARCH_PATHWAY_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
