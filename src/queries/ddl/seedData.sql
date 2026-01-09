BEGIN;

-- ============================================
-- USERS
-- ============================================
INSERT INTO users (name, email) VALUES
    ('Karthik Perisetti', 'karthik@example.com'),
    ('Sahil Kumar', 'sahil@example.com'),
    ('Sachin Sharma', 'sachin@example.com'),
    ('Swathi Sannidhi', 'swathi@example.com')
ON CONFLICT (email) DO UPDATE
SET name = EXCLUDED.name;

-- ============================================
-- ROLES (Title Case)
-- ============================================
INSERT INTO roles (role_name, description) VALUES
    ('Admin', 'System administrator with full access'),
    ('Creator', 'Creates and edits ideas'),
    ('Reviewer', 'Reviews submitted ideas and evaluates aspirational claims'),
    ('Assessor', 'Assesses ideas and determines readiness for harmonization'),
    ('Harmonizer', 'Manages merge/split decisions and adds study or pilot details'),
    ('Data Checker', 'Performs data validation checks'),
    ('Product Prioritizer', 'Provides ranking at the product level'),
    ('Ta Prioritizer', 'Provides ranking at the therapeutic area level'),
    ('Funder', 'Makes funding decisions')
ON CONFLICT (role_name) DO UPDATE
SET description = EXCLUDED.description;

-- ============================================
-- USER ROLES (SELECT-based lookups using role_id)
-- ============================================
INSERT INTO user_roles (user_id, role_id, assigned_by)
SELECT u.user_id, r.role_id, a.user_id
FROM (VALUES
    ('karthik@example.com', 'Admin', 'karthik@example.com'),
    ('karthik@example.com', 'Creator', 'karthik@example.com'),
    ('sahil@example.com',   'Creator', 'karthik@example.com'),
    ('sachin@example.com',  'Creator', 'karthik@example.com'),
    ('swathi@example.com',  'Creator', 'karthik@example.com')
) v(user_email, role_name, assigned_by_email)
JOIN users u ON u.email = v.user_email
JOIN roles r ON r.role_name = v.role_name
JOIN users a ON a.email = v.assigned_by_email
ON CONFLICT DO NOTHING;

-- ============================================
-- FUNCTIONS (Title Case)
-- ============================================
INSERT INTO functions (function_type, function_name, description) VALUES
    ('Business Function', 'Marketing', 'Marketing business function'),
    ('Business Function', 'Franchise', 'Franchise business function'),
    ('Evidence Function', 'CR&D', 'Clinical research and development'),
    ('Evidence Function', 'GMA', 'Global medical affairs'),
    ('Evidence Function', 'HEOR', 'Health economics and outcomes research')
ON CONFLICT (function_name) DO UPDATE
SET function_type = EXCLUDED.function_type,
    description   = EXCLUDED.description;

-- ============================================
-- FUNCTION MEMBERSHIP (SELECT-based lookups)
-- ============================================
INSERT INTO function_membership (function_id, user_id, assigned_by)
SELECT f.function_id, u.user_id, a.user_id
FROM (VALUES
    ('Marketing', 'karthik@example.com', 'karthik@example.com'),
    ('Franchise', 'sahil@example.com',   'karthik@example.com'),
    ('CR&D',      'sachin@example.com',  'karthik@example.com'),
    ('GMA',       'swathi@example.com',  'karthik@example.com'),
    ('HEOR',      'karthik@example.com', 'karthik@example.com')
) v(function_name, user_email, assigned_by_email)
JOIN functions f ON f.function_name = v.function_name
JOIN users u ON u.email = v.user_email
JOIN users a ON a.email = v.assigned_by_email
ON CONFLICT DO NOTHING;

-- ============================================
-- ADDITIONAL FUNCTIONS USED BY PATHWAYS
-- ============================================
INSERT INTO functions (function_type, function_name, description)
VALUES
    ('Business Function', 'R&D Tech Platform', 'R&D technology platform management'),
    ('Business Function', 'Global Markets Insights', 'Global markets insights function')
ON CONFLICT (function_name) DO UPDATE
SET function_type = EXCLUDED.function_type,
    description   = EXCLUDED.description;

-- ============================================
-- USER THERAPEUTIC AREAS
-- ============================================
INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by)
SELECT u.user_id, ta.ta_id, a.user_id
FROM (VALUES
    ('karthik@example.com', 1, 'karthik@example.com'),
    ('sahil@example.com',   2, 'karthik@example.com'),
    ('sachin@example.com',  3, 'karthik@example.com'),
    ('swathi@example.com',  1, 'karthik@example.com'),
    ('karthik@example.com', 2, 'karthik@example.com'),
    ('sahil@example.com',   3, 'karthik@example.com'),
    ('karthik@example.com', 3, 'karthik@example.com')
) v(user_email, ta_id_value, assigned_by_email)
JOIN users u ON u.email = v.user_email
JOIN users a ON a.email = v.assigned_by_email
JOIN therapeutic_areas ta ON ta.ta_id = v.ta_id_value
ON CONFLICT DO NOTHING;


-- ============================================
-- RESEARCH PATHWAYS (Title Case)
-- ============================================

-- IIT → GMA
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'IIT', 'Investigator Initiated Trials', f.function_id
FROM functions f
WHERE f.function_name = 'GMA'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- AIT → CR&D
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'AIT', 'Advanced Innovative Trials', f.function_id
FROM functions f
WHERE f.function_name = 'CR&D'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- HEOR → HEOR
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'HEOR', 'Health Economics and Outcomes Research Pathway', f.function_id
FROM functions f
WHERE f.function_name = 'HEOR'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- Simulated Clinical → CR&D
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'Simulated Clinical', 'Simulated clinical research activities', f.function_id
FROM functions f
WHERE f.function_name = 'CR&D'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- Bench → R&D Tech Platform
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'Bench', 'Bench-level experimental research', f.function_id
FROM functions f
WHERE f.function_name = 'R&D Tech Platform'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- Market Research / Survey → Global Markets Insights
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'Market Research / Survey', 'Market research and survey-based insights', f.function_id
FROM functions f
WHERE f.function_name = 'Global Markets Insights'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- ============================================
-- WORKFLOW STAGES (Title Case)
-- ============================================
INSERT INTO workflow_stages (stage_name, order_index, description) VALUES
    ('Draft', 0, 'Draft phase for early idea development'),
    ('Ideation', 1, 'Ideas created and submitted'),
    ('Review', 2, 'Ideas reviewed for completeness and quality'),
    ('Assessment', 3, 'Ideas assessed for feasibility and impact'),
    ('Harmonization', 4, 'Ideas harmonized and aligned across functions'),
    ('Data Check', 5, 'Perform data check and move to prioritization'),
    ('Product Prioritization', 6, 'Product-level ranking and prioritization'),
    ('Ta Prioritization', 7, 'Therapeutic area-level ranking'),
    ('Funding', 8, 'Funding decision stage'),
    ('Finish', 9, 'Marked ideas as funded or not funded')
ON CONFLICT (stage_name) DO UPDATE
SET order_index = EXCLUDED.order_index,
    description = EXCLUDED.description;

-- ============================================
-- WORKFLOW STATUSES (Title Case)
-- ============================================
INSERT INTO workflow_statuses (status_name, pending_with, description, stage_order_index) VALUES
    ('Draft', 'Submission', 'Idea is in draft state', 1),
    ('Reset', 'Submission', 'Idea reset to ideation phase', 1),
    ('Need Info', 'Editing', 'Additional information required', 1),
    ('Abandoned', '', 'Idea has been abandoned', 1),
    ('Submitted', 'Review', 'Idea created and pending review', 2),
    ('Reviewed', 'Assessment', 'Idea reviewed and ready for assessment', 3),
    ('Assessed', 'Harmonization', 'Idea assessed and ready for harmonization', 4),
    ('Study Added', 'Harmonization', 'Study details added', 4),
    ('Pilot Added', 'Harmonization', 'Pilot details added', 4),
    ('Harmonized Data', 'Data Check', 'Idea harmonized and ready for data check', 5),
    ('Data Checked', 'Product Ranking', 'Data validated', 6),
    ('Product Ranked', 'Therapeutic Area Ranking', 'Product ranking completed', 7),
    ('Ta Ranked', 'Funding', 'TA ranking completed', 8),
    ('Funded', '', 'Idea approved for funding', 9),
    ('Not Funded', '', 'Idea not approved for funding', 9),
    ('Study Draft', '', 'Study/pilot is in Draft state', 4),
    ('Study Completed', '', 'Study/pilot completed', 4),
    ('Study Need Info', '', 'Need additional information from study/pilot', 4)

ON CONFLICT (status_name) DO UPDATE
SET pending_with = EXCLUDED.pending_with,
    description  = EXCLUDED.description;

-- ============================================
-- DROPDOWN TYPES (master)
-- ============================================
INSERT INTO dropdown_types (type_name, description)
VALUES
    ('Product Type', 'Classification of product initiatives'),
    ('Origin', 'Request origin or stakeholder group'),
    ('Monadic or Comparative', 'Study design based on single vs comparative arms'),
    ('Type of Study', 'Study category/type'),
    ('Type of claims', 'Regulatory claim type'),
    ('Type of Claim', 'Marketing claim type'),
    ('Monad', 'Indicates whether Monadic design is applied'),
    ('Risk Assessment', 'Risk level categorization'),
    ('Regions Accepting Submissions', 'Regions open to receive submissions'),
    ('Funding Source', 'Budget source for funding')
ON CONFLICT (type_name) DO UPDATE
SET description = EXCLUDED.description;

-- ============================================
-- DROPDOWN VALUES (SELECT-based type_id, plain strings)
-- ============================================

/* Product Type */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('ATP_RND','ATP - R&D',1),
  ('TIER_2_3_RND','Tier 2 / 3 R&D',2),
  ('STRATEGIC_EXISTING','Strategic Existing Product',3),
  ('OTHER_EXISTING','Other Existing Product',4)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Product Type'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Origin */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('COUNTRY_SPECIFIC','Country specific (add a comments)',1),
  ('FRANCHISE','Franchise',2),
  ('HEOR','HEOR',3),
  ('IMG','IMG',4),
  ('MEDICAL_DIRECTORS','Medical Directors',5),
  ('US_MARKETING','US Marketing',6)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Origin'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Monadic or Comparative */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('MONADIC','Monadic',1),
  ('COMPARATIVE','Comparative',2)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Monadic or Comparative'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Type of Study */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('BENCH','Bench',1),
  ('CLINICAL','Clinical',2),
  ('SIMULATED_CLINICAL','Simulated Clinical',3),
  ('HEOR','HEOR',4),
  ('IIT','IIT',5),
  ('MARKET_RESEARCH_SURVEY','Market Research / Survey',6),
  ('REGISTRATION','Registration',7)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Type of Study'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Type of claims (Regulatory) */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('NEW','New',1),
  ('SUPPLEMENTAL','Supplemental',2)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Type of claims'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Type of Claim (Marketing) */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('PROMOTIONAL','Promotional',1),
  ('SHARE_OF_VOICE','Share of Voice',2)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Type of Claim'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Monad Yes/No */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('YES','Yes',1),
  ('NO','No',2)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Monad'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Risk Assessment */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('LOW','Low',1),
  ('MEDIUM','Medium',2),
  ('HIGH','High',3)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Risk Assessment'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Regions Accepting Submissions */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('APAC','APAC',1),
  ('CHINA','China',2),
  ('EUROPE','Europe',3),
  ('LATAM','LATAM',4),
  ('JAPAN','Japan',5),
  ('NORTH_AMERICA','North America',6)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Regions Accepting Submissions'
ON CONFLICT (type_id, value_code) DO NOTHING;

/* Funding Source */
INSERT INTO dropdown_values (type_id, value_code, value_label, is_active, sort_order)
SELECT t.type_id, v.value_code, v.value_label, TRUE, v.sort_order
FROM (VALUES
  ('DATA_GEN_BUDGET','Data Generation Budget',1),
  ('RND_BUDGET','R&D Budget',2)
) v(value_code, value_label, sort_order)
JOIN dropdown_types t ON t.type_name = 'Funding Source'
ON CONFLICT (type_id, value_code) DO NOTHING;

-- ============================================
-- NOTIFICATION TEMPLATES
-- ============================================
INSERT INTO notification_templates
(template_name, event, subject_template, body_template)
VALUES
    (
        'Idea Submitted',
        'IDEA_SUBMITTED',
        'Your idea "{{ idea_id }}" has been submitted',
        'Hello {{ user_name }},

Thank you for submitting your idea "{{ idea_id }}".

Our team will review it and notify you about the next steps.

Regards,
Karthik'
    ),
    (
        'Idea Approved',
        'IDEA_APPROVED',
        'Your idea "{{ idea_id }}" has been approved',
        'Hello {{ user_name }},

Great news! Your idea "{{ idea_id }}" has been approved.

Next steps:
- Our team will begin evaluation
- You will receive updates as progress is made

Regards,
Karthik'
    ),
    (
        'Idea Rejected',
        'IDEA_REJECTED',
        'Your idea "{{ idea_id }}" was not approved',
        'Hello {{ user_name }},

Thank you for submitting your idea "{{ idea_id }}".

After careful review, we are unable to move forward with it at this time.

Reason:
{{ rejection_reason }}

We encourage you to continue sharing your ideas.

Regards,
Karthik'
    ),
    (
        'Comment Added',
        'COMMENT_ADDED',
        'A new comment was added to your idea "{{ idea_id }}"',
        'Hello {{ user_name }},

A new comment has been added to your idea "{{ idea_id }}".

Comment:
"{{ comment_text }}"

Added by: {{ commenter_name }}

Regards,
Karthik'
    ),
    (
        'Idea Status Update',
        'IDEA_STATUS_UPDATE',
        'Status update for your idea "{{ idea_id }}"',
        'Hello {{ user_name }},

The status of your idea "{{ idea_id }}" has been updated.

New Status: {{ new_status }}

Remarks:
{{ remarks }}

Regards,
Karthik'
    );


-- ============================================
-- IDEAS 1–10 (with rewritten text fields)
-- ============================================

INSERT INTO ideas (
    status_id, pathway_id, rti_year,
    product_type, franchise_id, ta_id, brand_id, product_id,
    origin_request,
    strategic_rationale,
    monadic_or_comparative,
    target_aspirational_claim,
    research_proposal,
    launch_claim,
    rti_unique_id,
    pos,
    pos_reasons,
    ranking_brand,
    ranking_franchise,
    funding_source,
    created_by
)
VALUES
-- 1
(
  1, 1, 2025, 'ATP_RND', 1, 1, 1, 1, 'FRANCHISE',
  'This idea strengthens our strategic direction by addressing unmet needs in the category.
It aims to enhance product relevance through evidence-driven insights.',
  'MONADIC',
  'The initiative aspires to demonstrate clear superiority in user experience.
It aims to elevate product value through measurable performance gains.',
  'The proposed research will evaluate product performance in real-world settings.
It will generate evidence to guide future development and positioning.',
  TRUE, NULL, 0, 'Initial reasons', NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 2
(
  3, 2, 2025, 'TIER_2_3_RND', 2, 2, 2, 2, 'US_MARKETING',
  'This idea focuses on expanding our footprint in competitive segments.
It supports long-term growth by identifying new differentiation levers.',
  'COMPARATIVE',
  'The claim aims to highlight meaningful improvements over current alternatives.
It seeks to reinforce trust through validated comparative outcomes.',
  'This research will benchmark performance across key competitors.
It will provide clarity on where the product excels or needs refinement.',
  FALSE, NULL, 1.5, '', NULL, NULL, 'RND_BUDGET', 2
),

-- 3
(
  5, 3, 2025, 'STRATEGIC_EXISTING', 3, 3, 3, 3, 'HEOR',
  'This idea supports strategic continuity by strengthening existing product value.
It aims to uncover insights that reinforce long-term market sustainability.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful improvements in real-world outcomes.
It aims to position the product as a reliable and effective choice.',
  'The research will explore usage patterns and outcome correlations.
It will help identify opportunities for optimization and messaging.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 4
(
  6, 4, 2025, 'OTHER_EXISTING', 1, 1, 1, 2, 'IMG',
  'This idea aims to refine our understanding of consumer expectations.
It supports better alignment between product features and market needs.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in perceived product benefits.
It aims to strengthen brand preference through evidence-based messaging.',
  'The research will compare product performance across key attributes.
It will highlight areas where enhancements can drive stronger adoption.',
  FALSE, NULL, 0, 'Reason 4', 1, NULL, 'RND_BUDGET', 4
),

-- 5
(
  7, 5, 2025, 'ATP_RND', 2, 2, 2, 3, 'MEDICAL_DIRECTORS',
  'This idea supports innovation by exploring new scientific opportunities.
It aims to uncover insights that can shape future product evolution.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful clinical or experiential benefits.
It aims to build confidence among key decision-makers.',
  'The research will assess product performance in targeted populations.
It will generate data to support future development pathways.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 6
(
  1, 6, 2025, 'TIER_2_3_RND', 3, 3, 3, 1, 'COUNTRY_SPECIFIC',
  'This idea addresses region-specific needs to strengthen local relevance.
It aims to support tailored strategies that improve market penetration.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in outcomes versus local benchmarks.
It aims to reinforce product value in competitive regional landscapes.',
  'The research will evaluate performance under region-specific conditions.
It will help refine positioning for targeted markets.',
  FALSE, NULL, 2.0, 'POS details', NULL, 2, 'RND_BUDGET', 2
),

-- 7
(
  3, 1, 2025, 'STRATEGIC_EXISTING', 1, 2, 3, 2, 'FRANCHISE',
  'This idea enhances strategic alignment across multiple product lines.
It aims to strengthen our long-term competitive advantage.',
  'MONADIC',
  'The claim aspires to highlight improvements in user satisfaction.
It aims to reinforce trust through consistent performance.',
  'The research will explore product usage in diverse scenarios.
It will help identify opportunities for broader application.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 8
(
  5, 2, 2025, 'OTHER_EXISTING', 2, 3, 1, 3, 'US_MARKETING',
  'This idea focuses on refining messaging for competitive differentiation.
It aims to strengthen brand perception through validated insights.',
  'COMPARATIVE',
  'The claim seeks to demonstrate measurable advantages over alternatives.
It aims to support stronger marketing narratives.',
  'The research will compare product attributes across key dimensions.
It will provide clarity on strengths that resonate with consumers.',
  FALSE, NULL, 0.5, '', NULL, NULL, 'RND_BUDGET', 4
),

-- 9
(
  6, 3, 2025, 'ATP_RND', 3, 1, 2, 1, 'HEOR',
  'This idea supports evidence generation for long-term value demonstration.
It aims to quantify benefits that matter to healthcare stakeholders.',
  'MONADIC',
  'The claim aspires to highlight improvements in real-world outcomes.
It aims to strengthen payer and provider confidence.',
  'The research will analyze cost-effectiveness and outcome correlations.
It will help position the product as a high-value solution.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 10
(
  7, 4, 2025, 'TIER_2_3_RND', 1, 2, 1, 2, 'IMG',
  'This idea aims to explore new opportunities for product enhancement.
It supports innovation by identifying emerging consumer needs.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in performance metrics.
It aims to support stronger claims in future communications.',
  'The research will benchmark product performance against key competitors.
It will help identify areas for targeted improvement.',
  FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2
);

-- ============================================
-- IDEAS 11–20 (with rewritten text fields)
-- ============================================

INSERT INTO ideas (
    status_id, pathway_id, rti_year,
    product_type, franchise_id, ta_id, brand_id, product_id,
    origin_request,
    strategic_rationale,
    monadic_or_comparative,
    target_aspirational_claim,
    research_proposal,
    launch_claim,
    rti_unique_id,
    pos,
    pos_reasons,
    ranking_brand,
    ranking_franchise,
    funding_source,
    created_by
)
VALUES
-- 11
(
  1, 5, 2025, 'STRATEGIC_EXISTING', 2, 1, 3, 1, 'FRANCHISE',
  'This idea strengthens our ability to maintain leadership in established markets.
It focuses on reinforcing product value through targeted evidence generation.',
  'MONADIC',
  'The claim aims to highlight improvements in user-reported outcomes.
It seeks to reinforce trust through consistent performance validation.',
  'The research will assess product experience across diverse user groups.
It will help refine messaging for broader market resonance.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 12
(
  3, 1, 2025, 'OTHER_EXISTING', 3, 2, 1, 2, 'IMG',
  'This idea explores opportunities to enhance product differentiation.
It supports strategic refinement by identifying emerging consumer expectations.',
  'COMPARATIVE',
  'The claim seeks to validate measurable improvements in key performance metrics.
It aims to strengthen competitive positioning through evidence-based insights.',
  'The research will benchmark performance against category leaders.
It will highlight areas where enhancements can drive stronger adoption.',
  FALSE, NULL, 1.0, '', NULL, NULL, 'RND_BUDGET', 2
),

-- 13
(
  5, 2, 2025, 'ATP_RND', 1, 3, 2, 3, 'US_MARKETING',
  'This idea supports innovation by exploring new scientific pathways.
It aims to uncover insights that can shape future product development.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful improvements in clinical outcomes.
It aims to build confidence among key decision-makers.',
  'The research will evaluate product performance in targeted populations.
It will generate data to support long-term development strategies.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 14
(
  6, 3, 2025, 'TIER_2_3_RND', 2, 1, 3, 1, 'HEOR',
  'This idea focuses on quantifying real-world value for healthcare stakeholders.
It supports long-term sustainability by demonstrating economic impact.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in cost-effectiveness.
It aims to strengthen payer confidence through robust evidence.',
  'The research will analyze outcome correlations and economic implications.
It will help position the product as a high-value solution.',
  FALSE, NULL, 2.5, 'POS details', NULL, 1, 'RND_BUDGET', 4
),

-- 15
(
  7, 4, 2025, 'STRATEGIC_EXISTING', 3, 2, 2, 2, 'FRANCHISE',
  'This idea enhances alignment across multiple product lines.
It aims to strengthen long-term competitive advantage through unified insights.',
  'MONADIC',
  'The claim aspires to highlight improvements in user satisfaction.
It aims to reinforce trust through consistent performance validation.',
  'The research will explore product usage across diverse scenarios.
It will help identify opportunities for broader application.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 16
(
  1, 5, 2025, 'OTHER_EXISTING', 1, 3, 1, 3, 'COUNTRY_SPECIFIC',
  'This idea addresses region-specific needs to strengthen local relevance.
It supports tailored strategies that improve market penetration.',
  'COMPARATIVE',
  'The claim seeks to validate improvements versus local benchmarks.
It aims to reinforce product value in competitive regional landscapes.',
  'The research will evaluate performance under region-specific conditions.
It will help refine positioning for targeted markets.',
  FALSE, NULL, 0.8, '', NULL, NULL, 'RND_BUDGET', 2
),

-- 17
(
  3, 1, 2025, 'ATP_RND', 2, 1, 2, 1, 'MEDICAL_DIRECTORS',
  'This idea supports innovation by exploring new scientific opportunities.
It aims to uncover insights that can shape future product evolution.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful clinical or experiential benefits.
It aims to build confidence among key decision-makers.',
  'The research will assess product performance in targeted populations.
It will generate data to support future development pathways.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 18
(
  5, 2, 2025, 'TIER_2_3_RND', 3, 2, 3, 2, 'FRANCHISE',
  'This idea enhances strategic alignment across multiple product lines.
It aims to strengthen our long-term competitive advantage.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in performance metrics.
It aims to support stronger claims in future communications.',
  'The research will benchmark performance against key competitors.
It will help identify areas for targeted improvement.',
  FALSE, NULL, 1.2, '', NULL, NULL, 'RND_BUDGET', 4
),

-- 19
(
  6, 3, 2025, 'STRATEGIC_EXISTING', 1, 3, 1, 1, 'HEOR',
  'This idea supports evidence generation for long-term value demonstration.
It aims to quantify benefits that matter to healthcare stakeholders.',
  'MONADIC',
  'The claim aspires to highlight improvements in real-world outcomes.
It aims to strengthen payer and provider confidence.',
  'The research will analyze cost-effectiveness and outcome correlations.
It will help position the product as a high-value solution.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 20
(
  7, 4, 2025, 'OTHER_EXISTING', 2, 1, 3, 3, 'IMG',
  'This idea aims to explore new opportunities for product enhancement.
It supports innovation by identifying emerging consumer needs.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in performance metrics.
It aims to support stronger claims in future communications.',
  'The research will benchmark product performance against key competitors.
It will help identify areas for targeted improvement.',
  FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2
);

-- ============================================
-- IDEAS 21–30 (with rewritten text fields)
-- ============================================

INSERT INTO ideas (
    status_id, pathway_id, rti_year,
    product_type, franchise_id, ta_id, brand_id, product_id,
    origin_request,
    strategic_rationale,
    monadic_or_comparative,
    target_aspirational_claim,
    research_proposal,
    launch_claim,
    rti_unique_id,
    pos,
    pos_reasons,
    ranking_brand,
    ranking_franchise,
    funding_source,
    created_by
)
VALUES
-- 21
(
  1, 5, 2025, 'ATP_RND', 1, 2, 3, 1, 'FRANCHISE',
  'This idea strengthens our innovation pipeline by exploring new scientific insights.
It aims to uncover opportunities that can shape future product strategy.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful improvements in user outcomes.
It aims to build confidence through validated performance gains.',
  'The research will assess product behavior in targeted populations.
It will generate evidence to guide long-term development decisions.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 22
(
  3, 1, 2025, 'OTHER_EXISTING', 2, 3, 1, 2, 'IMG',
  'This idea focuses on refining product messaging for competitive differentiation.
It aims to strengthen brand perception through evidence-backed insights.',
  'COMPARATIVE',
  'The claim seeks to validate measurable improvements in performance.
It aims to support stronger communication strategies.',
  'The research will benchmark product attributes against key competitors.
It will highlight strengths that resonate with consumers.',
  FALSE, NULL, 1.3, '', NULL, NULL, 'RND_BUDGET', 2
),

-- 23
(
  5, 2, 2025, 'STRATEGIC_EXISTING', 3, 1, 2, 3, 'US_MARKETING',
  'This idea supports strategic continuity by reinforcing existing product value.
It aims to uncover insights that strengthen long-term sustainability.',
  'MONADIC',
  'The claim aspires to highlight improvements in real-world outcomes.
It aims to reinforce trust among key stakeholders.',
  'The research will explore usage patterns and outcome correlations.
It will help identify opportunities for optimization.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 24
(
  6, 3, 2025, 'TIER_2_3_RND', 1, 2, 3, 1, 'HEOR',
  'This idea focuses on quantifying economic value for healthcare decision-makers.
It aims to strengthen long-term positioning through cost-effectiveness insights.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in economic outcomes.
It aims to build payer confidence through robust evidence.',
  'The research will analyze cost-benefit relationships and outcome trends.
It will help position the product as a high-value solution.',
  FALSE, NULL, 2.2, 'POS details', NULL, 1, 'RND_BUDGET', 4
),

-- 25
(
  7, 4, 2025, 'ATP_RND', 2, 3, 2, 2, 'FRANCHISE',
  'This idea enhances alignment across multiple product categories.
It aims to strengthen long-term competitive advantage through unified insights.',
  'MONADIC',
  'The claim aspires to highlight improvements in user satisfaction.
It aims to reinforce trust through consistent performance validation.',
  'The research will explore product usage across diverse scenarios.
It will help identify opportunities for broader application.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 26
(
  1, 5, 2025, 'OTHER_EXISTING', 3, 1, 1, 3, 'COUNTRY_SPECIFIC',
  'This idea addresses region-specific needs to strengthen local relevance.
It supports tailored strategies that improve market penetration.',
  'COMPARATIVE',
  'The claim seeks to validate improvements versus local benchmarks.
It aims to reinforce product value in competitive regional landscapes.',
  'The research will evaluate performance under region-specific conditions.
It will help refine positioning for targeted markets.',
  FALSE, NULL, 0.9, '', NULL, NULL, 'RND_BUDGET', 2
),

-- 27
(
  3, 1, 2025, 'STRATEGIC_EXISTING', 1, 2, 2, 1, 'MEDICAL_DIRECTORS',
  'This idea supports innovation by exploring new scientific opportunities.
It aims to uncover insights that can shape future product evolution.',
  'MONADIC',
  'The claim aspires to demonstrate meaningful clinical or experiential benefits.
It aims to build confidence among key decision-makers.',
  'The research will assess product performance in targeted populations.
It will generate data to support future development pathways.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3
),

-- 28
(
  5, 2, 2025, 'TIER_2_3_RND', 2, 3, 3, 2, 'FRANCHISE',
  'This idea enhances strategic alignment across multiple product lines.
It aims to strengthen our long-term competitive advantage.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in performance metrics.
It aims to support stronger claims in future communications.',
  'The research will benchmark performance against key competitors.
It will help identify areas for targeted improvement.',
  FALSE, NULL, 1.1, '', NULL, NULL, 'RND_BUDGET', 4
),

-- 29
(
  6, 3, 2025, 'ATP_RND', 3, 1, 1, 1, 'HEOR',
  'This idea supports evidence generation for long-term value demonstration.
It aims to quantify benefits that matter to healthcare stakeholders.',
  'MONADIC',
  'The claim aspires to highlight improvements in real-world outcomes.
It aims to strengthen payer and provider confidence.',
  'The research will analyze cost-effectiveness and outcome correlations.
It will help position the product as a high-value solution.',
  TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1
),

-- 30
(
  7, 4, 2025, 'OTHER_EXISTING', 1, 2, 3, 3, 'IMG',
  'This idea aims to explore new opportunities for product enhancement.
It supports innovation by identifying emerging consumer needs.',
  'COMPARATIVE',
  'The claim seeks to validate improvements in performance metrics.
It aims to support stronger claims in future communications.',
  'The research will benchmark product performance against key competitors.
It will help identify areas for targeted improvement.',
  FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2
);

COMMIT;
