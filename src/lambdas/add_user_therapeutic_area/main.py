import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_USER_THERAPEUTIC_AREA_ASSIGNED_BY_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED,
    ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_USER_THERAPEUTIC_AREA_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /therapeutic_areas/users - Create new user therapeutic area
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Validate required fields
        if not data.get("user_id"):
            raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED)
        if not data.get("ta_id"):
            raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED)
        if not data.get("assigned_by"):
            raise bad_request_error(ERR_USER_THERAPEUTIC_AREA_ASSIGNED_BY_REQUIRED)
        
        user_id = data.get("user_id")
        ta_id = data.get("ta_id")
        assigned_by = data.get("assigned_by")
        
        # Check if user therapeutic area already exists
        check_query = """
            SELECT * FROM user_therapeutic_areas
            WHERE user_id = %s AND ta_id = %s;
        """
        existing = execute_query(check_query, [user_id, ta_id])
        if existing:
            raise bad_request_error("User therapeutic area already exists")
        
        # Build INSERT query
        query = """
            INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by)
            VALUES (%s, %s, %s)
            RETURNING *;
        """
        
        params = [user_id, ta_id, assigned_by]
        rows = execute_query(query, params)
        
        if not rows:
            raise bad_request_error("Failed to create user therapeutic area")
        
        membership = rows[0]
        
        # Log audit entry - entity_id is the id column
        log_audit(
            entity_type="user_therapeutic_areas",
            entity_id=membership['id'],
            changed_fields={
                "user_id": user_id,
                "ta_id": ta_id,
                "assigned_by": assigned_by
            },
            action=METHOD_POST,
            changed_by=assigned_by
        )
        
        return ok_response(
            data=membership,
            message=MSG_USER_THERAPEUTIC_AREA_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
