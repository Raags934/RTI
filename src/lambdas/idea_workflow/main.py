import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_IDEA_NOT_FOUND,
    ERR_INVALID_JSON,
    ERR_POS_REASONS_REQUIRED,
    ERR_POS_REQUIRED,
    ERR_RANKING_BRAND_REQUIRED,
    ERR_RANKING_FRANCHISE_REQUIRED,
    ERR_VALUE_ID_REQUIRED,
    ERR_VALUE_NOT_FOUND,
    ERR_IDEAS_ARRAY_REQUIRED,
    ERR_LOCKED_FIELD_REQUIRED,
    ERR_DUPLICATE_RANKING,
    HTTP_200_OK,
    HTTP_201_CREATED,
    METHOD_POST,
    METHOD_PUT,
    MSG_IDEA_ASSESSED,
    MSG_IDEA_DRAFT_CREATED,
    MSG_IDEA_FUNDING_UPDATED,
    MSG_IDEA_HARMONIZED,
    MSG_IDEA_DATA_CHECKER,
    MSG_IDEA_PRODUCT_PRIORITIZED,
    MSG_IDEA_PRODUCT_PRIORITIZED_UPDATED,
    MSG_IDEA_REVIEWED,
    MSG_IDEA_TA_PRIORITIZED,
    MSG_IDEA_TA_PRIORITIZED_UPDATED,
    MSG_IDEA_NEED_INFO,
    MSG_IDEA_NOT_FUNDED,
    MSG_IDEA_ABANDONED,
    MSG_IDEA_RESET,
    EVENT_IDEA_SUBMITTED,
    ACTION_STATUS_CHANGE,
    STATUS_DRAFT,
    STATUS_SUBMISSION,
    STATUS_NEED_INFO,
    STATUS_ABANDONED,
    STATUS_REVIEW,
    STATUS_ASSESSMENT,
    STATUS_HARMONIZED_DATA,
    STATUS_DATA_CHECKED,
    STATUS_PRODUCT_RANKED,
    STATUS_TA_RANKED,
    STATUS_FUNDED,
    STATUS_NOT_FUNDED,
    get_method_not_allowed_error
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
    Handles all idea workflow operations.
    Routes based on HTTP method and path.
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        path = event.get("path", "")
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id")
        
        # Route to appropriate operation
        if method == "POST" and "/draft" in path:
            return create_draft_idea(event)
        elif method == "PUT":
            if "/product-prioritization" in path:
                return update_idea_product_prioritization(event)
            elif "/ta-prioritization" in path:
                return update_idea_ta_prioritization(event)
            elif idea_id:
                if "/reviewed" in path:
                    return update_idea_reviewed(idea_id, event)
                elif "/assessed" in path:
                    return update_idea_assessed(idea_id, event)
                elif "/harmonization" in path:
                    return update_idea_harmonization(idea_id, event)
                elif "/data-checker" in path:
                    return update_idea_data_checker(idea_id, event)
                elif "/non-funding" in path:
                    return update_idea_non_funding(idea_id, event)
                elif "/funding" in path:
                    return update_idea_funding(idea_id, event)
                elif "/need-info" in path:
                    return update_idea_need_info(idea_id, event)
                elif "/abandon" in path:
                    return update_idea_abandon(idea_id, event)
                elif "/reset" in path:
                    return update_idea_reset(idea_id, event)
                else:
                    raise bad_request_error(f"Unknown workflow path: {path}")
            else:
                raise bad_request_error(f"Unknown workflow path: {path}")
        else:
            raise bad_request_error(get_method_not_allowed_error(method))
            
    except Exception as err:
        return handle_error(err, logger)


def create_draft_idea(event):
    """POST /ideas/draft - Create new draft idea"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        payload = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    data = payload
    
    # Set status_id to STATUS_DRAFT if not provided - backend manages status_id
    if "status_id" not in data:
        data["status_id"] = STATUS_DRAFT
    
    # Build INSERT statement
    cols = list(data.keys())
    vals = list(data.values())
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    
    query = f"""
        INSERT INTO ideas ({col_list}, created_at, updated_at)
        VALUES ({placeholders}, NOW(), NOW())
        RETURNING *;
    """
    
    rows = execute_query(query, vals)
    inserted = rows[0] if rows else None
    
    # Log audit entry with all inserted fields
    if inserted:
        log_audit(
            entity_type="ideas",
            entity_id=inserted["idea_id"],
            changed_fields=data,
            action="POST",
            changed_by=data.get("created_by", 2)
        )
        
        # Log workflow activity
        log_workflow_activity(
            entity_type="ideas",
            entity_id=inserted["idea_id"],
            old_status_id=None,
            new_status_id=data.get("status_id", 1),
            action_type=ACTION_STATUS_CHANGE,
            acted_by=data.get("created_by", 2)
        )
        
        # Send notification email in parallel (non-blocking)
        try:
            from src.helpers.notification_helper import send_notification_email
            logger.info(f"Sending notification for idea_id={inserted['idea_id']}")
            send_notification_email(
                entity_id=inserted["idea_id"],
                entity_type="ideas",
                user_id=data.get("created_by", 2),
                event=EVENT_IDEA_SUBMITTED
            )
        except Exception as notif_err:
            # Log error but don't fail the idea creation
            logger.error(f"Notification failed but idea created successfully: {str(notif_err)}")
    
    # Fetch complete idea data with nested objects from vw_idea
    idea_id = rows[0]["idea_id"]
    fetch_query = """
        SELECT *
        FROM vw_idea
        WHERE idea_id = %s
        LIMIT 1
    """
    idea_rows = execute_query(fetch_query, [idea_id])
    complete_idea_data = idea_rows[0] if idea_rows else None
    
    return ok_response(
        data=complete_idea_data,
        message=MSG_IDEA_DRAFT_CREATED,
        status_code=HTTP_201_CREATED,
        method=METHOD_POST
    )


def update_idea_reviewed(idea_id, event):
    """PUT /ideas/{id}/reviewed - Update idea status and add review comment"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_REVIEW (Reviewed)
    new_status_id = STATUS_REVIEW
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_REVIEWED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_assessed(idea_id, event):
    """PUT /ideas/{id}/assessed - Update idea with assessment data"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if "pos" not in data:
        raise bad_request_error(ERR_POS_REQUIRED)
    if "pos_reasons" not in data:
        raise bad_request_error(ERR_POS_REASONS_REQUIRED)
    
    # Hardcode status_id to STATUS_ASSESSMENT (Assessed)
    new_status_id = STATUS_ASSESSMENT
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {
        "status_id": new_status_id,
        "pos": data["pos"],
        "pos_reasons": data["pos_reasons"]
    }
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_ASSESSED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_harmonization(idea_id, event):
    """PUT /ideas/{id}/harmonization - Update idea status for harmonization stage"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_HARMONIZED_DATA (Harmonized Data)
    new_status_id = STATUS_HARMONIZED_DATA
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_HARMONIZED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_data_checker(idea_id, event):
    """PUT /ideas/{id}/data-checker - Update idea status for data checker stage"""
    print("check the ----@@@@@@@@-->>>>>>>>>",idea_id)
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_DATA_CHECKED (Data Checked)
    new_status_id = STATUS_DATA_CHECKED
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_DATA_CHECKER,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_product_prioritization(event):
    """PUT /ideas/product-prioritization - Update ranking_brand for multiple ideas"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if "ideas" not in data or not isinstance(data["ideas"], list):
        raise bad_request_error(ERR_IDEAS_ARRAY_REQUIRED)
    
    if "locked" not in data:
        raise bad_request_error(ERR_LOCKED_FIELD_REQUIRED)
    
    ideas_array = data["ideas"]
    locked = data["locked"]
    updated_by = data.get("updated_by", 2)
    
    # Check for duplicate rankings
    ranking_brands = [idea.get("ranking_brand") for idea in ideas_array if "ranking_brand" in idea]
    if len(ranking_brands) != len(set(ranking_brands)):
        raise bad_request_error(ERR_DUPLICATE_RANKING)
    
    # Hardcode status_id to STATUS_PRODUCT_RANKED (Product Ranked) if locked
    new_status_id = STATUS_PRODUCT_RANKED if locked else None
    
    # Process each idea
    for idea in ideas_array:
        target_idea_id = idea.get("idea_id")
        if not target_idea_id:
            continue
        
        # Fetch current status before update
        current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
        current_rows = execute_query(current_status_query, [target_idea_id])
        old_status_id = current_rows[0]["status_id"] if current_rows else None
        
        # Build update fields
        update_fields = {}
        
        # Update ranking_brand with ranking_brand from the array
        idea_ranking_brand = idea.get("ranking_brand")
        if idea_ranking_brand is not None:
            update_fields["ranking_brand"] = idea_ranking_brand
        
        # Update status only if locked is true
        if locked and new_status_id:
            update_fields["status_id"] = new_status_id
        
        # Add updated_by from top level
        update_fields["updated_by"] = updated_by
        
        if not update_fields:
            continue
        
        set_parts = [f"{col} = %s" for col in update_fields.keys()]
        set_sql = ", ".join(set_parts)
        params = list(update_fields.values()) + [target_idea_id]
        
        query = f"""
            UPDATE ideas
            SET {set_sql}, updated_at = NOW()
            WHERE idea_id = %s
            RETURNING *;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            continue
        
        # Log audit entry
        log_audit(
            entity_type="ideas",
            entity_id=target_idea_id,
            changed_fields=update_fields,
            action=METHOD_PUT,
            changed_by=updated_by
        )
        
        # Log workflow activity only if status changed
        if locked and new_status_id and old_status_id != new_status_id:
            log_workflow_activity(
                entity_type="ideas",
                entity_id=target_idea_id,
                old_status_id=old_status_id,
                new_status_id=new_status_id,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=updated_by
            )
    
    # Return different message based on locked field
    message = MSG_IDEA_PRODUCT_PRIORITIZED if locked else MSG_IDEA_PRODUCT_PRIORITIZED_UPDATED
    
    return ok_response(
        message=message,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_ta_prioritization(event):
    """PUT /ideas/ta-prioritization - Update ranking_franchise for multiple ideas"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if "ideas" not in data or not isinstance(data["ideas"], list):
        raise bad_request_error(ERR_IDEAS_ARRAY_REQUIRED)
    
    if "locked" not in data:
        raise bad_request_error(ERR_LOCKED_FIELD_REQUIRED)
    
    ideas_array = data["ideas"]
    locked = data["locked"]
    updated_by = data.get("updated_by", 2)
    
    # Check for duplicate rankings
    ranking_franchises = [idea.get("ranking_franchise") for idea in ideas_array if "ranking_franchise" in idea]
    if len(ranking_franchises) != len(set(ranking_franchises)):
        raise bad_request_error(ERR_DUPLICATE_RANKING)
    
    # Hardcode status_id to STATUS_TA_RANKED (TA Ranked) if locked
    new_status_id = STATUS_TA_RANKED if locked else None
    
    # Process each idea
    for idea in ideas_array:
        target_idea_id = idea.get("idea_id")
        if not target_idea_id:
            continue
        
        # Fetch current status before update
        current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
        current_rows = execute_query(current_status_query, [target_idea_id])
        old_status_id = current_rows[0]["status_id"] if current_rows else None
        
        # Build update fields
        update_fields = {}
        
        # Update ranking_franchise with ranking_franchise from the array
        idea_ranking_franchise = idea.get("ranking_franchise")
        if idea_ranking_franchise is not None:
            update_fields["ranking_franchise"] = idea_ranking_franchise
        
        # Update status only if locked is true
        if locked and new_status_id:
            update_fields["status_id"] = new_status_id
        
        # Add updated_by from top level
        update_fields["updated_by"] = updated_by
        
        if not update_fields:
            continue
        
        set_parts = [f"{col} = %s" for col in update_fields.keys()]
        set_sql = ", ".join(set_parts)
        params = list(update_fields.values()) + [target_idea_id]
        
        query = f"""
            UPDATE ideas
            SET {set_sql}, updated_at = NOW()
            WHERE idea_id = %s
            RETURNING *;
        """
        
        rows = execute_query(query, params)
        
        if not rows:
            continue
        
        # Log audit entry
        log_audit(
            entity_type="ideas",
            entity_id=target_idea_id,
            changed_fields=update_fields,
            action=METHOD_PUT,
            changed_by=updated_by
        )
        
        # Log workflow activity only if status changed
        if locked and new_status_id and old_status_id != new_status_id:
            log_workflow_activity(
                entity_type="ideas",
                entity_id=target_idea_id,
                old_status_id=old_status_id,
                new_status_id=new_status_id,
                action_type=ACTION_STATUS_CHANGE,
                acted_by=updated_by
            )
    
    # Return different message based on locked field
    message = MSG_IDEA_TA_PRIORITIZED if locked else MSG_IDEA_TA_PRIORITIZED_UPDATED
    
    return ok_response(
        message=message,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_funding(idea_id, event):
    """PUT /ideas/{id}/funding - Update funding_source via dropdown lookup (sets status_id to 14)"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Validate required fields
    if "value_id" not in data:
        raise bad_request_error(ERR_VALUE_ID_REQUIRED)
    
    # Hardcode status_id to STATUS_FUNDED (Funded)
    new_status_id = STATUS_FUNDED
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Lookup value_code from dropdown_values table
    lookup_query = """
        SELECT value_code
        FROM dropdown_values
        WHERE value_id = %s AND is_active = TRUE;
    """
    
    lookup_rows = execute_query(lookup_query, [data["value_id"]])
    
    if not lookup_rows:
        raise not_found_error(ERR_VALUE_NOT_FOUND)
    
    value_code = lookup_rows[0]["value_code"]
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {
        "funding_source": value_code,
        "status_id": new_status_id
    }
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_FUNDING_UPDATED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_non_funding(idea_id, event):
    """PUT /ideas/{id}/non-funding - Mark idea as not funded (sets status_id to 15)"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_NOT_FUNDED (Not Funded)
    new_status_id = STATUS_NOT_FUNDED
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {
        "status_id": new_status_id
    }
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_NOT_FUNDED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_need_info(idea_id, event):
    """PUT /ideas/{id}/need-info - Mark idea as needing more information"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_NEED_INFO (Need Info)
    new_status_id = STATUS_NEED_INFO
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_NEED_INFO,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_abandon(idea_id, event):
    """PUT /ideas/{id}/abandon - Mark idea as abandoned"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_ABANDONED (Abandoned)
    new_status_id = STATUS_ABANDONED
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_ABANDONED,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )


def update_idea_reset(idea_id, event):
    """PUT /ideas/{id}/reset - Reset idea to previous state"""
    body_str = event.get("body")
    if not body_str:
        raise bad_request_error(ERR_BODY_REQUIRED)
    
    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        raise bad_request_error(ERR_INVALID_JSON)
    
    # Hardcode status_id to STATUS_SUBMISSION (Reset)
    new_status_id = STATUS_SUBMISSION
    
    # Fetch current status before update
    current_status_query = "SELECT status_id FROM ideas WHERE idea_id = %s"
    current_rows = execute_query(current_status_query, [idea_id])
    old_status_id = current_rows[0]["status_id"] if current_rows else None
    
    # Extract comment if provided
    comment_text = data.pop("comment", None)
    
    # Update idea table
    update_fields = {"status_id": new_status_id}
    if "updated_by" in data:
        update_fields["updated_by"] = data["updated_by"]
    
    set_parts = [f"{col} = %s" for col in update_fields.keys()]
    set_sql = ", ".join(set_parts)
    params = list(update_fields.values()) + [idea_id]
    
    query = f"""
        UPDATE ideas
        SET {set_sql}, updated_at = NOW()
        WHERE idea_id = %s
        RETURNING *;
    """
    
    rows = execute_query(query, params)
    
    if not rows:
        raise not_found_error(ERR_IDEA_NOT_FOUND)
    
    # Log audit entry
    log_audit(
        entity_type="ideas",
        entity_id=idea_id,
        changed_fields=update_fields,
        action=METHOD_PUT,
        changed_by=data.get("updated_by", 2)
    )
    
    # Log workflow activity
    log_workflow_activity(
        entity_type="ideas",
        entity_id=idea_id,
        old_status_id=old_status_id,
        new_status_id=new_status_id,
        action_type=ACTION_STATUS_CHANGE,
        acted_by=data.get("updated_by", 2)
    )
    
    # Create comment if provided
    if comment_text:
        create_comment(
            entity_type="ideas",
            entity_id=idea_id,
            comment_text=comment_text,
            commented_by=data.get("updated_by", 2),
            status_id=new_status_id
        )
    
    return ok_response(
        idea_id=idea_id,
        message=MSG_IDEA_RESET,
        status_code=HTTP_200_OK,
        method=METHOD_PUT
    )
