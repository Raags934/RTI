import logging
from typing import Optional

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def log_workflow_activity(
    entity_type: str,
    entity_id: int,
    old_status_id: Optional[int],
    new_status_id: int,
    action_type: str,
    acted_by: int
) -> None:
    """
    Log workflow activity to track status changes.
    
    Args:
        entity_type: Either 'ideas' or 'study_details'
        entity_id: The ID of the entity (idea_id or study_id)
        old_status_id: Previous status ID (can be None for initial creation)
        new_status_id: New status ID from payload
        action_type: One of 'status_change', 'approval', 'rejection'
        acted_by: User ID performing the action
    """
    try:
        # Get stage_id from workflow_statuses using new_status_id
        stage_query = """
            SELECT ws.stage_id
            FROM workflow_stages ws
            JOIN workflow_statuses wst ON ws.order_index = wst.stage_order_index
            WHERE wst.status_id = %s
        """
        
        stage_rows = execute_query(stage_query, [new_status_id])
        
        if not stage_rows:
            logger.warning(
                f"Could not find stage_id for status_id={new_status_id}. "
                f"Skipping workflow activity logging for {entity_type}:{entity_id}"
            )
            return
        
        stage_id = stage_rows[0]["stage_id"]
        
        # Insert workflow activity record
        insert_query = """
            INSERT INTO workflow_activity (
                entity_type, entity_id, stage_id, old_status, new_status, 
                action_type, acted_by, acted_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            RETURNING activity_id;
        """
        
        params = [
            entity_type,
            entity_id,
            stage_id,
            old_status_id,
            new_status_id,
            action_type,
            acted_by
        ]
        
        data = execute_query(insert_query, params)        
        logger.info(
            f"Workflow activity logged: {entity_type}:{entity_id} "
            f"status change from {old_status_id} to {new_status_id} "
            f"by user {acted_by}"
        )
        
    except Exception as err:
        # Log error but don't fail the main operation
        logger.error(
            f"Failed to log workflow activity for {entity_type}:{entity_id}: {str(err)}"
        )
