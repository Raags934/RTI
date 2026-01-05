import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_STUDY_ID_REQUIRED,
    ERR_STUDY_NOT_FOUND,
    ERR_IDEA_ID_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_INVALID_STUDY_TYPE,
    ERR_INVALID_STATUS,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_STUDY_CREATED,
    MSG_STUDY_DELETED,
    MSG_STUDY_UPDATED,
    get_method_not_allowed_error
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles all CRUD operations for study_details table.
    Routes based on HTTP method and presence of ID in path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path_params = event.get("pathParameters") or {}
        study_id = path_params.get("id")
        idea_id = path_params.get("id")  # Changed from "idea_id"
        
        # Route to appropriate operation
        if method == METHOD_POST:
            return create_study_detail(event)
        elif method == METHOD_GET:
            if idea_id:
                return get_study_details_by_idea(idea_id, event)
            else:
                raise bad_request_error(ERR_IDEA_ID_REQUIRED)
        elif method == METHOD_PUT:
            if not study_id:
                raise bad_request_error(ERR_STUDY_ID_REQUIRED)
            return update_study_detail(study_id, event)
        elif method == METHOD_DELETE:
            if not study_id:
                raise bad_request_error(ERR_STUDY_ID_REQUIRED)
            return delete_study_detail(study_id, event)
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_study_detail(event):
    """POST /study-details - Create new study detail"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if not data.get("idea_id"):
        raise bad_request_error(ERR_IDEA_ID_REQUIRED)
    
    # Validate study_type enum
    if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
        raise bad_request_error(ERR_INVALID_STUDY_TYPE)
    
    # Validate status enum
    if data.get("status") and data.get("status") not in ["Open", "On Hold", "Completed", "Draft"]:
        raise bad_request_error(ERR_INVALID_STATUS)
    
    # Set default status to Draft if not provided
    if not data.get("status"):
        data["status"] = "Draft"
    
    # Build INSERT query
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO study_details ({col_list})
        VALUES ({placeholders})
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    study_detail = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if study_detail:
        from src.helpers.audit_helper import log_audit
        log_audit(
            entity_type="study_details",
            entity_id=study_detail["study_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=data.get("created_by", 2)
        )
    
    return ok_response(
        data=study_detail,
        message=MSG_STUDY_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def get_study_details_by_idea(idea_id, event):
    """GET /study-details/{idea_id} - Get all study details by idea_id"""
    query = """
        SELECT 
            sd.study_id,
            sd.idea_id,
            sd.study_type,
            sd.research_question,
            sd.potential_claims,
            sd.primary_endpoints,
            sd.secondary_endpoints,
            sd.estimated_start_date,
            sd.estimated_csr_date,
            sd.estimated_sample_size,
            sd.total_estimated_budget,
            sd.budget_currency,
            sd.estimated_spend_plus_1,
            sd.estimated_spend_plus_2,
            sd.estimated_spend_plus_3,
            sd.pos,
            sd.status,
            sd.regions_accepting_submissions,
            sd.flag_soft_lock,
            sd.created_at,
            sd.updated_at,
            
            -- Nested user object for created_by
            json_build_object(
                'user_id', u1.user_id,
                'name', u1.name,
                'email', u1.email
            ) AS created_by,
            
            -- Nested user object for updated_by
            json_build_object(
                'user_id', u2.user_id,
                'name', u2.name,
                'email', u2.email
            ) AS updated_by
            
        FROM study_details sd
        LEFT JOIN users u1 ON u1.user_id = sd.created_by
        LEFT JOIN users u2 ON u2.user_id = sd.updated_by
        WHERE sd.idea_id = %s 
          AND sd.flag_soft_lock = FALSE
        ORDER BY sd.created_at DESC;
    """
    
    study_details = execute_query(query, [idea_id]) or []
    
    return ok_response(
        data=study_details,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )


def update_study_detail(study_id, event):
    """PUT /study-details/{id} - Update study detail"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    if not data:
        raise bad_request_error(ERR_NO_UPDATE_FIELDS)
    
    # Validate study_type enum if provided
    if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
        raise bad_request_error(ERR_INVALID_STUDY_TYPE)
    
    # Validate status enum if provided
    if data.get("status") and data.get("status") not in ["Open", "On Hold", "Completed", "Draft"]:
        raise bad_request_error(ERR_INVALID_STATUS)
    
    # Build UPDATE query
    set_parts = [f"{col} = %s" for col in data.keys()]
    set_sql = ", ".join(set_parts)
    params = list(data.values()) + [study_id]
    
    query = f"""
        UPDATE study_details
        SET {set_sql}
        WHERE study_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_STUDY_NOT_FOUND)
    
    # Log audit entry with only updated fields
    from src.helpers.audit_helper import log_audit
    log_audit(
        entity_type="study_details",
        entity_id=study_id,
        changed_fields=data,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    return ok_response(
        data=rows[0],
        message=MSG_STUDY_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def delete_study_detail(study_id, event):
    """DELETE /study-details/{id} - Soft delete study detail"""
    query = """
        UPDATE study_details
        SET flag_soft_lock = True
        WHERE study_id = %s
        RETURNING study_id;
    """
    
    rows = execute_query(query, [study_id])
    
    if not rows:
        raise not_found_error(ERR_STUDY_NOT_FOUND)
    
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
        entity_type="study_details",
        entity_id=study_id,
        changed_fields={"flag_soft_lock": True},
        action=METHOD_DELETE,
        changed_by=body.get("deleted_by") or body.get("updated_by", 2)
    )

    return ok_response(
        message=MSG_STUDY_DELETED,
        status_code=HTTP_200_OK,
        method=METHOD_DELETE
    )
