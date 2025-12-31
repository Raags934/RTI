DROP VIEW IF EXISTS vw_idea;
DROP VIEW IF EXISTS vw_idea_study_comments;

/* ============================================================
   VIEW 1: vw_idea
   - Idea details
   - Assigned users (JSON array)
   - NO study details
   - NO comments
   ============================================================ */
CREATE OR REPLACE VIEW vw_idea AS
SELECT
  -- IDEA FIELDS
  i.idea_id,
  i.idea_uid,
  i.stage_id,
  i.status_id,
  i.pathway_id,
  i.rti_year,
  i.product_type,
  i.franchise_id,
  i.ta_id,
  i.brand_id,
  i.product_id,
  i.origin_request,
  i.strategic_rationale,
  i.monadic_or_comparative,
  i.target_aspirational_claim,
  i.research_proposal,
  i.launch_claim,
  i.rti_unique_id,
  i.pos,
  i.pos_reasons,
  i.ranking_brand,
  i.ranking_franchise,
  i.funding_status,
  i.funding_source,
  i.flag_unlock,
  i.created_at,
  i.updated_at,

  -- Stage
  json_build_object(
    'stage_id', ws.stage_id,
    'stage_name', ws.stage_name,
    'order_index', ws.order_index,
    'description', ws.description,
    'flag_soft_lock', ws.flag_soft_lock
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
    'function_id', rp.function_id,
    'flag_soft_lock', rp.flag_soft_lock,
    'created_at', rp.created_at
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
    'email', cu.email,
    'active', cu.active,
    'flag_soft_lock', cu.flag_soft_lock,
    'created_at', cu.created_at
  ) AS created_by,

  -- Updated By
  json_build_object(
    'user_id', uu.user_id,
    'name', uu.name,
    'email', uu.email,
    'active', uu.active,
    'flag_soft_lock', uu.flag_soft_lock,
    'created_at', uu.created_at
  ) AS updated_by

FROM ideas i
LEFT JOIN research_pathways rp ON rp.pathway_id = i.pathway_id
LEFT JOIN franchises f ON f.franchise_id = i.franchise_id
LEFT JOIN brands b ON b.brand_id = i.brand_id
LEFT JOIN products p ON p.product_id = i.product_id
LEFT JOIN therapeutic_areas ta ON ta.ta_id = i.ta_id
LEFT JOIN users cu ON cu.user_id = i.created_by
LEFT JOIN users uu ON uu.user_id = i.updated_by
LEFT JOIN workflow_stages ws ON ws.stage_id = i.stage_id
LEFT JOIN workflow_statuses wst ON wst.status_id = i.status_id;

/* ============================================================
   VIEW 2: vw_idea_study_comments
   - Idea details
   - Assigned users (JSON array)
   - Study details (JSON array)
   - Comments (JSON array)
   ============================================================ */
CREATE OR REPLACE VIEW vw_idea_study_comments AS
SELECT
  -- IDEA FIELDS
  i.idea_id,
  i.idea_uid,
  i.stage_id,
  i.status_id,
  i.pathway_id,
  i.rti_year,
  i.product_type,
  i.franchise_id,
  i.ta_id,
  i.brand_id,
  i.product_id,
  i.origin_request,
  i.strategic_rationale,
  i.monadic_or_comparative,
  i.target_aspirational_claim,
  i.research_proposal,
  i.launch_claim,
  i.rti_unique_id,
  i.pos,
  i.pos_reasons,
  i.ranking_brand,
  i.ranking_franchise,
  i.funding_status,
  i.funding_source,
  i.flag_unlock,
  i.created_at,
  i.updated_at,

  -- Stage
  json_build_object(
    'stage_id', ws.stage_id,
    'stage_name', ws.stage_name,
    'order_index', ws.order_index,
    'description', ws.description,
    'flag_soft_lock', ws.flag_soft_lock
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
    'function_id', rp.function_id,
    'flag_soft_lock', rp.flag_soft_lock,
    'created_at', rp.created_at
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
    'email', cu.email,
    'active', cu.active,
    'flag_soft_lock', cu.flag_soft_lock,
    'created_at', cu.created_at
  ) AS created_by,

  -- Updated By
  json_build_object(
    'user_id', uu.user_id,
    'name', uu.name,
    'email', uu.email,
    'active', uu.active,
    'flag_soft_lock', uu.flag_soft_lock,
    'created_at', uu.created_at
  ) AS updated_by,

  -- STUDY DETAILS (ARRAY)
  COALESCE(sd.study_details, '[]'::json) AS study_details,

  -- COMMENTS (ARRAY)
  COALESCE(c.comments, '[]'::json) AS comments

FROM ideas i
LEFT JOIN research_pathways rp ON rp.pathway_id = i.pathway_id
LEFT JOIN franchises f ON f.franchise_id = i.franchise_id
LEFT JOIN brands b ON b.brand_id = i.brand_id
LEFT JOIN products p ON p.product_id = i.product_id
LEFT JOIN therapeutic_areas ta ON ta.ta_id = i.ta_id
LEFT JOIN users cu ON cu.user_id = i.created_by
LEFT JOIN users uu ON uu.user_id = i.updated_by
LEFT JOIN workflow_stages ws ON ws.stage_id = i.stage_id
LEFT JOIN workflow_statuses wst ON wst.status_id = i.status_id

-- LATERAL JOIN FOR STUDY DETAILS
LEFT JOIN LATERAL (
  SELECT json_agg(
    json_build_object(
      'study_id', sd.study_id,
      'study_type', sd.study_type,
      'research_question', sd.research_question,
      'potential_claims', sd.potential_claims,
      'primary_endpoints', sd.primary_endpoints,
      'secondary_endpoints', sd.secondary_endpoints,
      'estimated_start_date', sd.estimated_start_date,
      'estimated_csr_date', sd.estimated_csr_date,
      'estimated_sample_size', sd.estimated_sample_size,
      'total_estimated_budget', sd.total_estimated_budget,
      'budget_currency', sd.budget_currency,
      'estimated_spend_plus_1', sd.estimated_spend_plus_1,
      'estimated_spend_plus_2', sd.estimated_spend_plus_2,
      'estimated_spend_plus_3', sd.estimated_spend_plus_3,
      'pos', sd.pos,
      'status', sd.status,
      'regions_accepting_submissions', sd.regions_accepting_submissions,
      'flag_soft_lock', sd.flag_soft_lock,
      'created_by', sd.created_by,
      'updated_by', sd.updated_by,
      'created_at', sd.created_at,
      'updated_at', sd.updated_at
    )
  ) AS study_details
  FROM study_details sd
  WHERE sd.idea_id = i.idea_id
) sd ON TRUE

-- LATERAL JOIN FOR COMMENTS
LEFT JOIN LATERAL (
  SELECT json_agg(
    json_build_object(
      'comment_id', c.comment_id,
      'comment_text', c.comment_text,
      'commented_by', c.commented_by,
      'comment_date', c.comment_date,
      'updated_at', c.updated_at,
      'is_active', c.is_active,
      'flag_soft_lock', c.flag_soft_lock,
      'parent_comment_id', c.parent_comment_id
    )
  ) AS comments
  FROM comments c
  WHERE c.entity_type = 'ideas'
    AND c.entity_id = i.idea_id
) c ON TRUE;
