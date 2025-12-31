"""
Audit logging helper for tracking data changes.

This module provides functionality to log all CREATE and UPDATE operations
to the audit_log table for maintaining a complete history of data changes.
"""

import json
import logging
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()


def log_audit(entity_type, entity_id, changed_fields, action, changed_by=2):
    """
    Insert an audit log entry.
    
    Args:
        entity_type (str): Table name (e.g., 'ideas', 'products', 'brands')
        entity_id (int): Primary key of the entity
        changed_fields (dict): Dictionary of fields that changed
        action (str): HTTP method that triggered the change (POST, PUT, DELETE)
        changed_by (int): User ID who made the change (default: 2)
    
    Returns:
        dict: The inserted audit log record, or None if failed
        
    Example:
        # For POST operation - log all fields
        log_audit(
            entity_type="ideas",
            entity_id=123,
            changed_fields={"title": "New Idea", "status": "draft"},
            action="POST",
            changed_by=2
        )
        
        # For PUT operation - log only updated fields
        log_audit(
            entity_type="products",
            entity_id=456,
            changed_fields={"product_name": "Updated Name"},
            action="PUT",
            changed_by=2
        )
        
        # For DELETE operation - log soft delete
        log_audit(
            entity_type="products",
            entity_id=789,
            changed_fields={"flag_soft_lock": True},
            action="DELETE",
            changed_by=2
        )
    """
    try:
        # Convert changed_fields dict to JSON string for PostgreSQL
        changed_fields_json = json.dumps(changed_fields)
        
        query = """
            INSERT INTO audit_log (entity_type, entity_id, changed_fields, action, changed_by)
            VALUES (%s, %s, %s::json, %s, %s)
            RETURNING audit_id, entity_type, entity_id, changed_fields, action, changed_by, changed_at;
        """
        
        params = [entity_type, entity_id, changed_fields_json, action, changed_by]
        rows = execute_query(query, params)
        
        if rows:
            logger.info(f"Audit log created: {action} on {entity_type} ID {entity_id}")
            return rows[0]
        else:
            logger.warning(f"Audit log creation returned no rows for {entity_type} ID {entity_id}")
            return None
        
    except Exception as e:
        # Log error but don't fail the main operation
        logger.error(f"Audit logging failed for {entity_type} ID {entity_id}: {str(e)}")
        return None
