import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_DROPDOWN_VALUE_ID_REQUIRED,
    ERR_DROPDOWN_VALUE_LABEL_REQUIRED,
    ERR_DROPDOWN_VALUE_NOT_FOUND,
    ERR_DROPDOWN_VALUE_TYPE_ID_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_DROPDOWN_VALUE_CREATED,
    MSG_DROPDOWN_VALUE_DELETED,
    MSG_DROPDOWN_VALUE_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for dropdown_values table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        value_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST":
            return create_dropdown_value(event)
        elif method == "GET":
            return get_all_dropdown_values()
        elif method == "PUT":
            if not value_id:
                raise bad_request_error(ERR_DROPDOWN_VALUE_ID_REQUIRED)
            return update_dropdown_value(value_id, event)
        elif method == "DELETE":
            if not value_id:
                raise bad_request_error("Dropdown value ID is required")
            return delete_dropdown_value(value_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_dropdown_value(event):
    """POST /admin/dropdown-values - Create new dropdown value"""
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
        from src.helpers.audit_helper import log_audit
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


def get_all_dropdown_values():
    """GET /admin/dropdown-values - Get all dropdown values"""
    query = """
        SELECT
    dv.value_id,
    dv.value_code,
    dv.value_label,
    dv.is_active,
    dv.sort_order,

    -- Nested dropdown type object
    json_build_object(
        'type_id', dt.type_id,
        'type_name', dt.type_name,
        'description', dt.description
    ) AS type

FROM dropdown_values dv
LEFT JOIN dropdown_types dt
       ON dt.type_id = dv.type_id

WHERE dv.is_active = TRUE
ORDER BY dt.type_id, dv.sort_order, dv.value_id;

    """
    
    dropdown_values = execute_query(query) or []
    
    return ok_response(
        data=dropdown_values,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )


def update_dropdown_value(value_id, event):
    """PUT /admin/dropdown-values/{id} - Update dropdown value"""
    body_str = event.get("body")
    print("check the --update-->>", body_str)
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
    from src.helpers.audit_helper import log_audit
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


def delete_dropdown_value(value_id, event):
    """DELETE /admin/dropdown-values/{id} - Soft delete dropdown value"""
    query = """
        UPDATE dropdown_values
        SET is_active = True
        WHERE value_id = %s
        RETURNING value_id;
    """
    
    rows = execute_query(query, [value_id])
    
    if not rows:
        raise not_found_error(ERR_DROPDOWN_VALUE_NOT_FOUND)
    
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
        entity_type="dropdown_values",
        entity_id=value_id,
        changed_fields={"is_active": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_DROPDOWN_VALUE_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
