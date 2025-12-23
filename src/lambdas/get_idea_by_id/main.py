# src/lambdas/get_all_ideas/main.py
import json
import logging
# from src.utils.db_connection import execute_query
from src.utils.database_connection import execute_query_env
from src.helpers.http import ok_response
from src.helpers.errors import handle_error,bad_request_error,not_found_error

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    try:
        path_params = event.get("pathParameters") or {}
        idea_id = path_params.get("id") or path_params.get("idea_id")

        if not idea_id:
            qs = event.get("queryStringParameters") or {}
            idea_id = qs.get("id") or qs.get("idea_id")
       
       
        if not idea_id:
            raise bad_request_error("idea_id is required")

        # 🔹 Fetch single idea by id
        query = """ SELECT
  i.idea_id,
  i.idea_uid,
  i.research_pathway,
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

  -- raw ids
  i.stage_id,
  i.status_id,

  -- stage object only if stage_id exists
  CASE
    WHEN i.stage_id IS NULL THEN NULL
    ELSE json_build_object(
      'stage_id',       ws.stage_id,
      'stage_name',     ws.stage_name,
      'order_index',    ws.order_index,
      'description',    ws.description
    )
  END AS stage,

  -- status object only if status_id exists
  CASE
    WHEN i.status_id IS NULL THEN NULL
    ELSE json_build_object(
      'status_id',    wst.status_id,
      'status_name',  wst.status_name,
      'pending_with', wst.pending_with,
      'description',  wst.description
    )
  END AS status,

  json_build_object(
    'franchise_id',   f.franchise_id,
    'franchise_name', f.franchise_name,
    'franchise_code', f.franchise_code,
    'description',    f.description
  ) AS franchise,

  json_build_object(
    'brand_id',   b.brand_id,
    'brand_name', b.brand_name,
    'description', b.description,
    'ta_id',       b.ta_id
  ) AS brand,

  json_build_object(
    'product_id',   p.product_id,
    'product_name', p.product_name,
    'product_type', p.product_type,
    'description',  p.description
  ) AS product,

  json_build_object(
    'ta_id',        ta.ta_id,
    'ta_name',      ta.ta_name,
    'description',  ta.description,
    'franchise_id', ta.franchise_id
  ) AS therapeutic_area,

  json_build_object(
    'user_id', cu.user_id,
    'name',    cu.name,
    'email',   cu.email
  ) AS created_by,

  json_build_object(
    'user_id', uu.user_id,
    'name',    uu.name,
    'email',   uu.email
  ) AS updated_by

FROM ideas i
LEFT JOIN franchises        f   ON f.franchise_id = i.franchise_id
LEFT JOIN brands            b   ON b.brand_id      = i.brand_id
LEFT JOIN products          p   ON p.product_id    = i.product_id
LEFT JOIN therapeutic_areas ta  ON ta.ta_id        = i.ta_id
LEFT JOIN users             cu  ON cu.user_id      = i.created_by
LEFT JOIN users             uu  ON uu.user_id      = i.updated_by
LEFT JOIN workflow_stages   ws  ON ws.stage_id     = i.stage_id
LEFT JOIN workflow_statuses wst ON wst.status_id   = i.status_id
WHERE i.idea_id = %s
  AND i.flag_unlock = FALSE
LIMIT 1;"""
        rows = execute_query_env(query, [idea_id]) or []


        if not rows:
            raise not_found_error("Idea not found")

        r = rows[0]  # dict row

        idea = r

        return ok_response(data=idea,status_code=200)
    except Exception as err:
        return handle_error(err,logger)

if __name__ == "__main__":
    # Simulate API Gateway proxy GET /ideas?status=approved&franchise=Vision&therapeutic_area=Glaucoma
    event = {
        "resource": "/ideas/{id}",
        "path": "/ideas/",
        "httpMethod": "GET",
        "pathParameters": {"id": 60},
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123","requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": None,
        "isBase64Encoded": False
    }
    }
response = lambda_handler(event, context=None)
print(response)