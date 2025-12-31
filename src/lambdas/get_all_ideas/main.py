import json
import logging

from src.utils.constants import ERR_EMAIL_REQUIRED, HTTP_200_OK, METHOD_GET
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response

from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        path_params = event.get("pathParameters") or {}
        email = path_params.get("email")

        if not email:
            qs = event.get("queryStringParameters") or {}
            email = qs.get("email")

        if not email:
            raise bad_request_error(ERR_EMAIL_REQUIRED)
        query = """
            SELECT
  i.idea_id,
  i.idea_uid,
  i.rti_year,
  i.product_type,
  i.origin_request,
  i.strategic_rationale,
  i.monadic_or_comparative,
  i.target_aspirational_claim,
  i.research_proposal,
  i.launch_claim,
  i.pos,
  i.pos_reasons,
  i.created_at,
  i.updated_at,

  -- Stage
  json_build_object(
    'stage_id', ws.stage_id,
    'stage_name', ws.stage_name,
    'order_index', ws.order_index,
    'description', ws.description
  ) AS stage,

  -- Status
  json_build_object(
    'status_id', wst.status_id,
    'status_name', wst.status_name,
    'pending_with', wst.pending_with,
    'description', wst.description
  ) AS status,

  -- Research Pathway
  json_build_object(
    'pathway_id', rp.pathway_id,
    'pathway_name', rp.pathway_name,
    'description', rp.description,
    'flag_soft_lock', rp.flag_soft_lock
  ) AS research_pathway,

  -- Franchise
  json_build_object(
    'franchise_id', f.franchise_id,
    'franchise_name', f.franchise_name,
    'franchise_code', f.franchise_code,
    'flag_soft_lock', f.flag_soft_lock
  ) AS franchise,

  -- Brand
  json_build_object(
    'brand_id', b.brand_id,
    'brand_name', b.brand_name,
    'flag_soft_lock', b.flag_soft_lock,
    'ta_id', b.ta_id
  ) AS brand,

  -- Product
  json_build_object(
    'product_id', p.product_id,
    'product_name', p.product_name,
    'product_type', p.product_type,
    'flag_soft_lock', p.flag_soft_lock
  ) AS product,

  -- Therapeutic Area
  json_build_object(
    'ta_id', ta.ta_id,
    'ta_name', ta.ta_name,
    'flag_soft_lock', ta.flag_soft_lock,
    'franchise_id', ta.franchise_id
  ) AS therapeutic_area,

  -- Created By
  json_build_object(
    'user_id', cu.user_id,
    'name', cu.name,
    'email', cu.email
  ) AS created_by,

  -- Updated By
  json_build_object(
    'user_id', uu.user_id,
    'name', uu.name,
    'email', uu.email
  ) AS updated_by

FROM ideas i

-- USER → TA MAPPING
JOIN user_therapeutic_areas uta
  ON uta.ta_id = i.ta_id
JOIN users u
  ON u.user_id = uta.user_id

-- RELATION JOINS
LEFT JOIN research_pathways  rp  ON rp.pathway_id   = i.pathway_id
LEFT JOIN franchises         f   ON f.franchise_id  = i.franchise_id
LEFT JOIN brands             b   ON b.brand_id      = i.brand_id
LEFT JOIN products           p   ON p.product_id    = i.product_id
LEFT JOIN therapeutic_areas  ta  ON ta.ta_id        = i.ta_id
LEFT JOIN users              cu  ON cu.user_id      = i.created_by
LEFT JOIN users              uu  ON uu.user_id      = i.updated_by
LEFT JOIN workflow_stages    ws  ON ws.stage_id     = i.stage_id
LEFT JOIN workflow_statuses  wst ON wst.status_id   = i.status_id

WHERE
  u.email = %s
  AND i.flag_soft_lock = False

ORDER BY i.idea_id DESC;

            """
        rows = execute_query(query, [email])
        ideas = rows
        return ok_response(data=ideas, status_code=HTTP_200_OK, method=METHOD_GET)
    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    # Simulate API Gateway proxy GET /ideas?status=approved&franchise=Vision&therapeutic_area=Glaucoma
    event = {
        "resource": "/ideas/{email}",
        "path": "/ideas",
        "httpMethod": "GET",
        "pathParameters": {"email": "sachin@example.com"},
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": None,
        "isBase64Encoded": False,
    }
    response = lambda_handler(event, context=None)
    print(response)
