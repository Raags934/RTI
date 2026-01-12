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
        ORDER BY al.changed_at ASC, al.audit_id ASC;
    """
    
    audit_logs = execute_query(query, [idea_id]) or []
    
    # Process audit logs to add human-readable change descriptions
    processed_logs = process_audit_trail(audit_logs, idea_id)
    
    return ok_response(
        data=processed_logs,
        status_code=HTTP_200_OK,
        method=METHOD_GET
    )


def process_audit_trail(audit_logs, idea_id):
    """
    Process audit logs to create human-readable change descriptions.
    
    Args:
        audit_logs (list): List of audit log records
        idea_id (int): The idea ID
        
    Returns:
        list: Processed audit logs with change_description field
    """
    if not audit_logs:
        return []
    
    # Store the first audit log as the starting state
    stored_state = {}
    processed_logs = []
    
    for index, log in enumerate(audit_logs):
        changed_fields = log.get("changed_fields", {})
        change_description = ""
        
        # First log: Idea created
        if index == 0:
            change_description = f"Idea created with id: {idea_id}"
            previous_state = {}
            # Initialize stored state with all fields from first log
            stored_state = changed_fields.copy()
        else:
            # Get previous state BEFORE updating stored_state
            previous_state = get_relevant_previous_state(stored_state, changed_fields, False)
            
            # Generate change description by comparing with stored state
            change_description = generate_change_description(
                changed_fields, 
                stored_state
            )
            
            # Update stored state with new values
            stored_state.update(changed_fields)
        
        # Add change_description to the log
        processed_log = {
            **log,
            "change_description": change_description,
            "previous_state": previous_state
        }
        processed_logs.append(processed_log)
    
    return processed_logs


def generate_change_description(changed_fields, stored_state):
    """
    Generate human-readable description of what changed.
    
    Args:
        changed_fields (dict): Fields that changed in current log
        stored_state (dict): Previous state of all fields
        
    Returns:
        str: Human-readable change description
    """
    if not changed_fields:
        return "No changes recorded"
    
    changes = []
    
    # Map of field names to more readable labels
    field_labels = {
        "research_pathway": "Research Pathway",
        "pathway_id": "Research Pathway",
        "product_id": "Product ID",
        "brand_id": "Brand ID",
        "status_id": "Status ID",
        "title": "Title",
        "description": "Description",
        "created_by": "Created By",
        "updated_by": "Updated By"
    }
    
    for field_name, new_value in changed_fields.items():
        # Skip metadata fields that shouldn't be shown in change description
        if field_name in ["updated_by", "created_by", "updated_at", "created_at"]:
            continue
            
        old_value = stored_state.get(field_name, "null")
        label = field_labels.get(field_name, field_name.replace("_", " ").title())
        
        # Format the change message
        if old_value == "null" or old_value is None:
            changes.append(f"{label} set to '{new_value}'")
        else:
            changes.append(f"{label} updated from '{old_value}' to '{new_value}'")
    
    # Join all changes with appropriate separator
    if len(changes) == 0:
        return "Metadata updated"
    elif len(changes) == 1:
        return changes[0]
    elif len(changes) == 2:
        return f"{changes[0]} and {changes[1]}"
    else:
        # For more than 2 changes, use commas and "and" for the last one
        return ", ".join(changes[:-1]) + f", and {changes[-1]}"


def get_relevant_previous_state(stored_state, changed_fields, is_first_log):
    """
    Get only the relevant previous state for fields that changed.
    
    Args:
        stored_state (dict): Complete previous state
        changed_fields (dict): Fields that changed
        is_first_log (bool): Whether this is the first log entry
        
    Returns:
        dict: Previous values for only the fields that changed
    """
    if is_first_log:
        return {}
    
    previous_state = {}
    for field_name in changed_fields.keys():
        previous_state[field_name] = stored_state.get(field_name, None)
    
    return previous_state