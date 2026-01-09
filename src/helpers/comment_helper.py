import logging

from src.utils.constants import METHOD_POST
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def create_comment(entity_type, entity_id, comment_text, commented_by, status_id):
    """Helper function to create a comment
    
    Args:
        entity_type: Type of entity (e.g., 'ideas', 'study_details')
        entity_id: ID of the entity
        comment_text: Text content of the comment
        commented_by: User ID who created the comment
        status_id: Status ID to determine the stage
        
    Returns:
        dict: Created comment record with comment_id
        
    Raises:
        ValueError: If status_id is invalid
    """
    # First, get the stage_id from the status_id
    stage_query = """
        SELECT ws.stage_id
        FROM workflow_statuses wst
        JOIN workflow_stages ws ON wst.stage_order_index = ws.order_index
        WHERE wst.status_id = %s;
    """
    
    stage_rows = execute_query(stage_query, [status_id])
    
    if not stage_rows:
        logger.error(f"No stage found for status_id={status_id}")
        raise ValueError(f"Invalid status_id: {status_id}")
    
    stage_id = stage_rows[0]["stage_id"]
    
    query = """
        INSERT INTO comments (entity_type, entity_id, comment_text, commented_by, comment_date, stage_id)
        VALUES (%s, %s, %s, %s, NOW(), %s)
        RETURNING comment_id;
    """
    
    params = [entity_type, entity_id, comment_text, commented_by, stage_id]
    rows = execute_query(query, params)
    
    if rows:
        logger.info(f"Comment created: comment_id={rows[0]['comment_id']}")
        
        # Log audit for comment creation
        log_audit(
            entity_type="comments",
            entity_id=rows[0]["comment_id"],
            changed_fields={
                "entity_type": entity_type,
                "entity_id": entity_id,
                "comment_text": comment_text,
                "commented_by": commented_by
            },
            action=METHOD_POST,
            changed_by=commented_by
        )
    
    return rows[0] if rows else None
