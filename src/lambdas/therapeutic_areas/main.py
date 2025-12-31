import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_THERAPEUTIC_AREA_FRANCHISE_ID_REQUIRED,
    ERR_THERAPEUTIC_AREA_ID_REQUIRED,
    ERR_THERAPEUTIC_AREA_NAME_REQUIRED,
    ERR_THERAPEUTIC_AREA_NOT_FOUND,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_THERAPEUTIC_AREA_CREATED,
    MSG_THERAPEUTIC_AREA_DELETED,
    MSG_THERAPEUTIC_AREA_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for therapeutic_areas table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        ta_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_therapeutic_area(event)
        elif method == "GET":
            return get_all_therapeutic_areas()
        elif method == "PUT":
            if not ta_id:
                raise bad_request_error(ERR_THERAPEUTIC_AREA_ID_REQUIRED)
            return update_therapeutic_area(ta_id, event)
        elif method == "DELETE":
            if not ta_id:
                raise bad_request_error("Therapeutic area ID is required")
            return delete_therapeutic_area(ta_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_therapeutic_area(event):
    """POST /admin/therapeutic-areas - Create new therapeutic area"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("ta_name"):
        raise bad_request_error(ERR_THERAPEUTIC_AREA_NAME_REQUIRED)
    if not data.get("franchise_id"):
        raise bad_request_error(ERR_THERAPEUTIC_AREA_FRANCHISE_ID_REQUIRED)
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO therapeutic_areas ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    ta = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if ta:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="therapeutic_areas",
            entity_id=ta["ta_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=2
        )
    
    return ok_response(
        data=ta,
        message=MSG_THERAPEUTIC_AREA_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_all_therapeutic_areas():
    """GET /admin/therapeutic-areas - Get all therapeutic areas"""
    query = """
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
        WHERE ta.flag_soft_lock = FALSE
        ORDER BY ta.ta_id DESC;
    """
    
    tas = execute_query(query) or []
    
    return ok_response(
        data=tas,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )



def update_therapeutic_area(ta_id, event):
    """PUT /admin/therapeutic-areas/{id} - Update therapeutic area"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error("Request body is required")
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error("Invalid JSON body")
    
    if not data:
        raise bad_request_error(ERR_NO_UPDATE_FIELDS)
    
    # Build UPDATE query
    set_parts = [f"{col} = %s" for col in data.keys()]
    set_sql = ", ".join(set_parts)
    params = list(data.values()) + [ta_id]
    
    query = f"""
        UPDATE therapeutic_areas
        SET {set_sql}
        WHERE ta_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_THERAPEUTIC_AREA_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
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


def delete_therapeutic_area(ta_id, event):
    """DELETE /admin/therapeutic-areas/{id} - Soft delete therapeutic area"""
    query = """
        UPDATE therapeutic_areas
        SET flag_soft_lock = True
        WHERE ta_id = %s
        RETURNING ta_id;
    """
    
    rows = execute_query(query, [ta_id])
    
    if not rows:
        raise not_found_error(ERR_THERAPEUTIC_AREA_NOT_FOUND)
    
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
        entity_type="therapeutic_areas",
        entity_id=ta_id,
        changed_fields={"flag_soft_lock": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_THERAPEUTIC_AREA_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
