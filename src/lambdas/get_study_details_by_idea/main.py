import json
import logging

from src.utils.constants import (
    ERR_IDEA_ID_REQUIRED,
    HTTP_200_OK,
    METHOD_GET
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles GET /study_details/{id} - Get all study details by idea_id
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id")
        
        if not idea_id:
            raise bad_request_error(ERR_IDEA_ID_REQUIRED)
        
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
        
    except Exception as err:
        return handle_error(err, logger)
