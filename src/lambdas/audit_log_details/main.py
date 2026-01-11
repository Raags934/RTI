import json
import logging

from src.utils.constants import (
    ERR_IDEA_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_GET,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles GET operation for audit logs by idea_id.
    Routes based on HTTP method and path parameter.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == METHOD_GET:
            if not idea_id:
                raise bad_request_error(ERR_IDEA_ID_REQUIRED)
            return get_audit_logs_by_idea_id(idea_id)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def get_audit_logs_by_idea_id(idea_id):
    """GET /audit_logs/{id} - Get audit history with old and new values for each field"""
    query = """
        SELECT 
            al.audit_id,
            al.entity_type,
            al.entity_id,
            al.action,
            al.changed_fields,
            al.changed_at,
            
            -- Nested user object for changed_by
            json_build_object(
                'user_id', u.user_id,
                'name', u.name,
                'email', u.email
            ) AS changed_by
            
        FROM audit_log al
        LEFT JOIN users u ON u.user_id = al.changed_by
        WHERE al.entity_type = 'ideas' 
          AND al.entity_id = %s
        ORDER BY al.changed_at ASC;
    """
    
    audit_logs = execute_query(query, [idea_id]) or []
    
    
    return ok_response(
        data=audit_logs,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )