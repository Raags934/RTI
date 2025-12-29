CREATE OR REPLACE VIEW vw_idea_details_json AS
SELECT
  json_build_object(
    'id',                       i.idea_id,
    'uid',                      i.idea_uid,

    'rtiYear',                  i.rti_year,
    'productType',              i.product_type,
    'originRequest',            i.origin_request,
    'strategicRationale',       i.strategic_rationale,
    'monadicOrComparative',     i.monadic_or_comparative,
    'targetAspirationalClaim',  i.target_aspirational_claim,
    'researchProposal',         i.research_proposal,
    'launchClaim',              i.launch_claim,
    'rtiUniqueId',              i.rti_unique_id,
    'pos',                      i.pos,
    'posReasons',               i.pos_reasons,
    'rankingBrand',             i.ranking_brand,
    'rankingFranchise',         i.ranking_franchise,
    'fundingStatus',            i.funding_status,
    'fundingSource',            i.funding_source,
    'flagSoftLock',             i.flag_soft_lock,
    'flagUnlock',               i.flag_unlock,

    'stage', json_build_object(
      'id',   s.stage_id,
      'name', s.stage_name
    ),

    'status', json_build_object(
      'id',   ws.status_id,
      'name', ws.status_name
    ),

    'pathway', json_build_object(
      'id',   rp.pathway_id,
      'name', rp.pathway_name
    ),

    'function', json_build_object(
      'id',   f.function_id,
      'name', f.function_name,
      'type', f.function_type
    ),

    'hierarchy', json_build_object(
      'franchise', json_build_object(
        'id',   fr.franchise_id,
        'code', fr.franchise_code,
        'name', fr.franchise_name
      ),
      'ta', json_build_object(
        'id',   ta.ta_id,
        'name', ta.ta_name
      ),
      'brand', json_build_object(
        'id',   b.brand_id,
        'name', b.brand_name
      ),
      'product', json_build_object(
        'id',   p.product_id,
        'name', p.product_name
      )
    ),

    'audit', json_build_object(
      'createdAt', i.created_at,
      'updatedAt', i.updated_at
    ),

    'createdBy', json_build_object(
      'id',    cu.user_id,
      'name',  cu.name,
      'email', cu.email
    ),

    'updatedBy', json_build_object(
      'id',    uu.user_id,
      'name',  uu.name,
      'email', uu.email
    )
  ) AS idea_details
FROM ideas i
LEFT JOIN workflow_stages     s  ON s.stage_id    = i.stage_id
LEFT JOIN workflow_statuses   ws ON ws.status_id  = i.status_id
LEFT JOIN research_pathways   rp ON rp.pathway_id = i.pathway_id
LEFT JOIN functions           f  ON f.function_id = rp.function_id
JOIN      franchises          fr ON fr.franchise_id = i.franchise_id
JOIN      therapeutic_areas   ta ON ta.ta_id        = i.ta_id
JOIN      brands              b  ON b.brand_id      = i.brand_id
LEFT JOIN products            p  ON p.product_id    = i.product_id
JOIN      users               cu ON cu.user_id      = i.created_by
LEFT JOIN users               uu ON uu.user_id      = i.updated_by;
