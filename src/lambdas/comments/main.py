import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_COMMENT_ID_REQUIRED,
    ERR_COMMENT_TEXT_REQUIRED,
    ERR_COMMENT_NOT_FOUND,
    ERR_COMMENTED_BY_REQUIRED,
    ERR_ENTITY_ID_REQUIRED,
    ERR_ENTITY_TYPE_REQUIRED,
    ERR_INVALID_ENTITY_TYPE,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_COMMENT_CREATED,
    MSG_COMMENT_DELETED,
    MSG_COMMENT_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for comments table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        comment_id = path_params.get("id")
        entity_id = path_params.get("id")  # Changed from "entity_id"
        
        # Route to appropriate operation
        if method == METHOD_POST:
            return create_comment(event)
        elif method == METHOD_GET:
            if entity_id:
                return get_comments_by_entity(entity_id, event)
            else:
                raise bad_request_error(ERR_ENTITY_ID_REQUIRED)
        elif method == METHOD_PUT:
            if not comment_id:
                raise bad_request_error(ERR_COMMENT_ID_REQUIRED)
            return update_comment(comment_id, event)
        elif method == METHOD_DELETE:
            if not comment_id:
                raise bad_request_error(ERR_COMMENT_ID_REQUIRED)
            return delete_comment(comment_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_comment(event):
    """POST /comments - Create new comment"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("entity_type"):
        raise bad_request_error(ERR_ENTITY_TYPE_REQUIRED)
    if not data.get("entity_id"):
        raise bad_request_error(ERR_ENTITY_ID_REQUIRED)
    if not data.get("comment_text"):
        raise bad_request_error(ERR_COMMENT_TEXT_REQUIRED)
    if not data.get("commented_by"):
        raise bad_request_error(ERR_COMMENTED_BY_REQUIRED)
    
    # Validate entity_type
    if data.get("entity_type") not in ["ideas", "study_details"]:
        raise bad_request_error(ERR_INVALID_ENTITY_TYPE)
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO comments ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    comment = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if comment:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="comments",
            entity_id=comment["comment_id"],
            changed_fields=data,
            action="POST",
            changed_by=data.get("commented_by", 2)
        )
    
    return ok_response(
        data=comment,
        message=MSG_COMMENT_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_comments_by_entity(entity_id, event):
    """GET /comments/{entity_id} - Get all comments by entity_id"""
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


def update_comment(comment_id, event):
    """PUT /comments/{id} - Update comment"""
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
    params = list(data.values()) + [comment_id]
    
    query = f"""
        UPDATE comments
        SET {set_sql}
        WHERE comment_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_COMMENT_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="comments",
        entity_id=comment_id,
        changed_fields=data,
        action="PUT",
        changed_by=data.get("updated_by", 2)
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_COMMENT_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_comment(comment_id, event):
    """DELETE /comments/{id} - Soft delete comment"""
    query = """
        UPDATE comments
        SET flag_soft_lock = True
        WHERE comment_id = %s
        RETURNING comment_id;
    """
    
    rows = execute_query(query, [comment_id])
    
    if not rows:
        raise not_found_error(ERR_COMMENT_NOT_FOUND)
    
    # Parse body to capture who performed the delete
    body = {}
    body_str = event.get("body")
    if body_str:
        try:
            body = json.loads(body_str)
        except json.JSONDecodeError:
            pass  # Ignore invalid JSON; fall back to default user

    # Log audit entry with only the changed field
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="comments",
        entity_id=comment_id,
        changed_fields={"flag_soft_lock": True},
        action="DELETE",
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_COMMENT_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
