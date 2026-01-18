import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_RESEARCH_PATHWAY_NAME_REQUIRED,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_RESEARCH_PATHWAY_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /research-pathways - Create new research pathway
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
        if not data.get("pathway_name"):
            raise bad_request_error(ERR_RESEARCH_PATHWAY_NAME_REQUIRED)
        
        # Build INSERT query with nested function object
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        query = f"""
            WITH inserted AS (
                INSERT INTO research_pathways ({col_list})
                VALUES ({placeholders})
                RETURNING *
            )
            SELECT
                i.pathway_id,
                i.pathway_name,
                i.description,
                i.flag_soft_lock,
                i.created_at,
                
                -- Nested function object
                json_build_object(
                    'function_id', f.function_id,
                    'function_name', f.function_name,
                    'function_type', f.function_type,
                    'description', f.description,
                    'flag_soft_lock', f.flag_soft_lock
                ) AS function
                
            FROM inserted i
            LEFT JOIN functions f ON f.function_id = i.function_id;
        """
        
        rows = execute_query(query, vals)
        pathway = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if pathway:
            log_audit(
                entity_type="research_pathways",
                entity_id=pathway["pathway_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=2
            )
        
        return ok_response(
            data=pathway,
            message=MSG_RESEARCH_PATHWAY_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
