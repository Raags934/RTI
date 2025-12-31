import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_FRANCHISE_CODE_REQUIRED,
    ERR_FRANCHISE_ID_REQUIRED,
    ERR_FRANCHISE_NAME_REQUIRED,
    ERR_FRANCHISE_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_FRANCHISE_CREATED,
    MSG_FRANCHISE_DELETED,
    MSG_FRANCHISE_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for franchises table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        franchise_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_franchise(event)
        elif method == "GET":
            return get_all_franchises()
        elif method == "PUT":
            if not franchise_id:
                raise bad_request_error(ERR_FRANCHISE_ID_REQUIRED)
            return update_franchise(franchise_id, event)
        elif method == "DELETE":
            if not franchise_id:
                raise bad_request_error(ERR_FRANCHISE_ID_REQUIRED)
            return delete_franchise(franchise_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_franchise(event):
    """POST /admin/franchises - Create new franchise"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("franchise_name"):
        raise bad_request_error(ERR_FRANCHISE_NAME_REQUIRED)
    if not data.get("franchise_code"):
        raise bad_request_error(ERR_FRANCHISE_CODE_REQUIRED)
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO franchises ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    franchise = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if franchise:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="franchises",
            entity_id=franchise["franchise_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=2
        )
    
    return ok_response(
        data=franchise,
        message=MSG_FRANCHISE_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_all_franchises():
    """GET /admin/franchises - Get all franchises"""
    query = """
        SELECT 
            franchise_id,
            franchise_name,
            franchise_code,
            flag_soft_lock
        FROM franchises
        WHERE flag_soft_lock = FALSE
        ORDER BY franchise_id DESC;
    """
    
    franchises = execute_query(query) or []
    
    return ok_response(
        data=franchises,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )



def update_franchise(franchise_id, event):
    """PUT /admin/franchises/{id} - Update franchise"""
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
    params = list(data.values()) + [franchise_id]
    
    query = f"""
        UPDATE franchises
        SET {set_sql}
        WHERE franchise_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_FRANCHISE_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="franchises",
        entity_id=franchise_id,
        changed_fields=data,
        action=METHOD_PUT,
        changed_by=2
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_FRANCHISE_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_franchise(franchise_id, event):
    """DELETE /admin/franchises/{id} - Soft delete franchise"""
    query = """
        UPDATE franchises
        SET flag_soft_lock = True
        WHERE franchise_id = %s
        RETURNING franchise_id;
    """
    
    rows = execute_query(query, [franchise_id])
    
    if not rows:
        raise not_found_error(ERR_FRANCHISE_NOT_FOUND)
    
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
        entity_type="franchises",
        entity_id=franchise_id,
        changed_fields={"flag_soft_lock": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_FRANCHISE_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
