import json
import logging

from src.utils.constants import (
    ERR_ENTITY_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_GET
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles GET /comments/{id} - Get all comments by entity_id
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        entity_id = path_params.get("id")
        
        if not entity_id:
            raise bad_request_error(ERR_ENTITY_ID_REQUIRED)
        
        query = """
            SELECT 
                c.comment_id,
                c.entity_type,
                c.entity_id,
                c.comment_text,
                c.comment_date,
                c.updated_at,
                c.is_active,
                c.flag_soft_lock,
                c.parent_comment_id,
                
                -- Nested user object for commented_by
                json_build_object(
                    'user_id', u.user_id,
                    'name', u.name,
                    'email', u.email
                ) AS commented_by
                
            FROM comments c
            LEFT JOIN users u ON u.user_id = c.commented_by
            WHERE c.entity_id = %s 
              AND c.flag_soft_lock = FALSE
            ORDER BY c.comment_date DESC;
        """
        
        comments = execute_query(query, [entity_id]) or []
        
        return ok_response(
            data=comments,
            status_code=HTTP_200_OK,
            method=METHOD_GET
        )
        
    except Exception as err:
        return handle_error(err, logger)
