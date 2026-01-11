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
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_DELETE,
    METHOD_GET,
    METHOD_POST,
    METHOD_PUT,
    MSG_STUDY_CREATED,
    MSG_STUDY_DELETED,
    MSG_STUDY_UPDATED,
    MSG_STUDY_DRAFT_CREATED,
    MSG_STUDY_NEED_INFO,
    ACTION_STATUS_CHANGE,
    get_method_not_allowed_error
)
from src.utils.status_constants import (
    STATUS_ASSESSMENT,
    STATUS_STUDY_DRAFT,
    STATUS_STUDY_COMPLETED,
    STATUS_STUDY_NEED_INFO
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.helpers.workflow_activity_helper import log_workflow_activity
from src.helpers.comment_helper import create_comment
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
        path = event.get("path", "")
        path_params = event.get("pathParameters") or {}
        study_id = path_params.get("id")
        idea_id = path_params.get("id")  # Changed from "idea_id"
        
        # Route to appropriate operation
        if method == METHOD_POST:
            if "/draft" in path:
                return create_draft_study_detail(event)
            return create_study_detail(event)
        elif method == METHOD_GET:
            if idea_id:
                return get_study_details_by_idea(idea_id, event)
            else:
                raise bad_request_error(ERR_IDEA_ID_REQUIRED)
        elif method == METHOD_PUT:
            if not study_id:
                raise bad_request_error(ERR_STUDY_ID_REQUIRED)
            if "/need-info" in path:
                return update_study_detail_need_info(study_id, event)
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
    """POST /study-details - Create new study detail or update draft to complete"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Check if study_id is present to determine if this is an update or insert
    study_id = data.get("study_id")
    
    # ========================================
    # SCENARIO 1: UPDATE (study_id is present)
    # ========================================
    if study_id:
        # Remove study_id from data as it's not an updatable field
        data.pop("study_id", None)
        
        # Fetch current study detail to get old status
        fetch_query = """
            SELECT study_id, status_id
            FROM study_details
            WHERE study_id = %s AND flag_soft_lock = FALSE;
        """
        study_rows = execute_query(fetch_query, [study_id])
        
        if not study_rows:
            raise not_found_error(ERR_STUDY_NOT_FOUND)
        
        old_status_id = study_rows[0].get("status_id")
        
        # Force status_id to STATUS_STUDY_COMPLETED
        data["status_id"] = STATUS_STUDY_COMPLETED
        
        # Validate study_type enum if provided
        if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
            raise bad_request_error(ERR_INVALID_STUDY_TYPE)
        
        # Extract comment if provided
        comment_text = data.pop("comment", None)
        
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
        study_detail = rows[0] if rows else None
        
        # Set variables for common logging
        user_key = "updated_by"
        response_message = MSG_STUDY_CREATED
        response_status_code = HTTP_201_CREATED
    
    # ========================================
    # SCENARIO 2: INSERT (study_id is absent)
    # ========================================
    else:
        # Validate required fields
        if not data.get("idea_id"):
            raise bad_request_error(ERR_IDEA_ID_REQUIRED)
        
        # Validate study_type enum
        if data.get("study_type") and data.get("study_type") not in ["Pilot", "Study"]:
            raise bad_request_error(ERR_INVALID_STUDY_TYPE)
        
        # Force status_id to STATUS_STUDY_COMPLETED
        data["status_id"] = STATUS_STUDY_COMPLETED
        
        # Extract comment if provided
        comment_text = data.pop("comment", None)
        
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
        
        # Set variables for common logging
        old_status_id = None  # No previous status for new records
        user_key = "created_by"
        response_message = MSG_STUDY_CREATED
        response_status_code = HTTP_201_CREATED
        
        # Update study_id from newly created record
        if study_detail:
            study_id = study_detail["study_id"]
    
    # ========================================
    # Common logging for both scenarios
    # ========================================
    if study_detail:
        # Log audit entry
        log_audit(
            entity_type="study_details",
            entity_id=study_id,
            changed_fields=data,
            action=METHOD_POST,
            changed_by=data.get(user_key, 2)
        )
        
        # Log workflow activity
        log_workflow_activity(
            entity_type="study_details",
            entity_id=study_id,
            old_status_id=old_status_id,
            new_status_id=STATUS_STUDY_COMPLETED,
            action_type=ACTION_STATUS_CHANGE,
            acted_by=data.get(user_key, 2)
        )
        
        # Store comment if provided
        if comment_text:
            create_comment(
                entity_type="study_details",
                entity_id=study_id,
                comment_text=comment_text,
                commented_by=data.get(user_key, 2),
                status_id=STATUS_STUDY_COMPLETED
            )
    
    return ok_response(
        data=study_detail,
        message=response_message,
        status_code=response_status_code,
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
            sd.status_id,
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


# this is for draft study_detail
def create_draft_study_detail(event):
    """POST /study_details/draft - Create new draft study detail with status_id = 16"""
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
    
    # Force status_id to STATUS_STUDY_DRAFT
    data["status_id"] = STATUS_STUDY_DRAFT
    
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
        log_audit(
            entity_type="study_details",
            entity_id=study_detail["study_id"],
            changed_fields=data,
            action=METHOD_POST,
            changed_by=data.get("created_by", 2)
        )
        
        # Log workflow activity (old_status=None for new draft)
        log_workflow_activity(
            entity_type="study_details",
            entity_id=study_detail["study_id"],
            old_status_id=None,
            new_status_id=STATUS_STUDY_DRAFT,
            action_type=ACTION_STATUS_CHANGE,
            acted_by=data.get("created_by", 2)
        )
    
    return ok_response(
        data=study_detail,
        message=MSG_STUDY_DRAFT_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )

# this is for need info
def update_study_detail_need_info(study_id, event):
    """PUT /study_details/{id}/need-info - Mark study detail as needing more information"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Extract comment if provided
    comment_text = data.get("comment")
    updated_by = data.get("updated_by", 2)
    
    # Fetch study_detail to get idea_id and current status
    fetch_study_query = """
        SELECT study_id, idea_id, status_id
        FROM study_details
        WHERE study_id = %s AND flag_soft_lock = FALSE;
    """
    study_rows = execute_query(fetch_study_query, [study_id])
    
    if not study_rows:
        raise not_found_error(ERR_STUDY_NOT_FOUND)
    
    study_detail = study_rows[0]
    idea_id = study_detail["idea_id"]
    study_old_status_id = study_detail.get("status_id")
    
    # ========================================
    # Step 1: Update idea table (status_id = 7)
    # ========================================
    
    # Fetch current idea status
    idea_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    idea_rows = execute_query(idea_status_query, [idea_id])
    idea_old_status_id = idea_rows[0]["status_id"] if idea_rows else None
    
    # Update idea status to STATUS_ASSESSMENT (Need Info)
    update_idea_query = """
        UPDATE ideas
        SET status_id = %s, updated_by = %s, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    idea_result = execute_query(update_idea_query, [STATUS_ASSESSMENT, updated_by, idea_id])
    
    if idea_result:
        # Log idea audit entry
        log_audit(
            entity_type="ideas",
            entity_id=idea_id,
            changed_fields={"status_id": 7, "updated_by": updated_by},
            action=METHOD_PUT,
            changed_by=updated_by
        )
        
        # Log idea workflow activity
        log_workflow_activity(
            entity_type="ideas",
            entity_id=idea_id,
            old_status_id=idea_old_status_id,
            new_status_id=STATUS_ASSESSMENT,
            action_type=ACTION_STATUS_CHANGE,
            acted_by=updated_by
        )
        
        # Create idea comment if provided
        if comment_text:
            create_comment(
                entity_type="ideas",
                entity_id=idea_id,
                comment_text=comment_text,
                commented_by=updated_by,
                status_id=STATUS_ASSESSMENT
            )
    
    # ========================================
    # Step 2: Update study_detail table (status_id = 18)
    # ========================================
    
    update_study_query = """
        UPDATE study_details
        SET status_id = %s, updated_by = %s, updated_at = NOW()
        WHERE study_id = %s
        RETURNING *;
    """
    study_result = execute_query(update_study_query, [STATUS_STUDY_NEED_INFO, updated_by, study_id])
    
    if study_result:
        # Log study_detail audit entry
        log_audit(
            entity_type="study_details",
            entity_id=study_id,
            changed_fields={"status_id": 18, "updated_by": updated_by},
            action=METHOD_PUT,
            changed_by=updated_by
        )
        
        # Log study_detail workflow activity
        log_workflow_activity(
            entity_type="study_details",
            entity_id=study_id,
            old_status_id=study_old_status_id,
            new_status_id=STATUS_STUDY_NEED_INFO,
            action_type=ACTION_STATUS_CHANGE,
            acted_by=updated_by
        )
        
        # Create study_detail comment if provided
        if comment_text:
            create_comment(
                entity_type="study_details",
                entity_id=study_id,
                comment_text=comment_text,
                commented_by=updated_by,
                status_id=STATUS_STUDY_NEED_INFO
            )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_STUDY_NEED_INFO,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )
