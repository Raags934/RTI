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
-- ROLES
-- ============================================
INSERT INTO roles (role_name, description) VALUES
('ADMIN', 'System administrator with full access'),
('CREATOR', 'Creates and edits ideas'),
('REVIEWER', 'Reviews submitted ideas and evaluates aspirational claims'),
('ASSESSOR', 'Assesses ideas and determines readiness for harmonization'),
('HARMONIZER', 'Manages merge/split decisions and adds study or pilot details'),
('DATA_CHECKER', 'Performs data validation checks'),
('PRODUCT_PRIORITIZER', 'Provides ranking at the product level'),
('TA_PRIORITIZER', 'Provides ranking at the therapeutic area level'),
('FUNDER', 'Makes funding decisions')
ON CONFLICT (role_name) DO UPDATE
SET description = EXCLUDED.description;

-- ============================================
-- USER ROLES (SELECT-based lookups)
-- ============================================
INSERT INTO user_roles (user_id, role_id, assigned_by)
SELECT u.user_id, r.role_id, a.user_id
FROM (VALUES
  ('karthik@example.com','ADMIN','karthik@example.com'),
  ('karthik@example.com','CREATOR','karthik@example.com'),
  ('sahil@example.com','CREATOR','karthik@example.com'),
  ('sachin@example.com','CREATOR','karthik@example.com'),
  ('swathi@example.com','CREATOR','karthik@example.com')
) v(user_email, role_name, assigned_by_email)
JOIN users u ON u.email = v.user_email
JOIN roles r ON r.role_name = v.role_name
JOIN users a ON a.email = v.assigned_by_email
ON CONFLICT DO NOTHING;

-- ============================================
-- FUNCTIONS (plain text, no HTML entities)
-- ============================================
INSERT INTO functions (function_type, function_name, description) VALUES
('BUSINESS_FUNCTION', 'MARKETING', 'Marketing business function'),
('BUSINESS_FUNCTION', 'FRANCHISE', 'Franchise business function'),
('EVIDENCE_FUNCTION', 'CR&D', 'Clinical research and development'),
('EVIDENCE_FUNCTION', 'GMA', 'Global medical affairs'),
('EVIDENCE_FUNCTION', 'HEOR', 'Health economics and outcomes research')
ON CONFLICT (function_name) DO UPDATE
SET function_type = EXCLUDED.function_type,
    description   = EXCLUDED.description;

-- ============================================
-- FUNCTION MEMBERSHIP (SELECT-based lookups)
-- ============================================
INSERT INTO function_membership (function_id, user_id, assigned_by)
SELECT f.function_id, u.user_id, a.user_id
FROM (VALUES
  ('MARKETING','karthik@example.com','karthik@example.com'),
  ('FRANCHISE','sahil@example.com','karthik@example.com'),
  ('CR&D','sachin@example.com','karthik@example.com'),
  ('GMA','swathi@example.com','karthik@example.com'),
  ('HEOR','karthik@example.com','karthik@example.com')
) v(function_name, user_email, assigned_by_email)
JOIN functions f ON f.function_name = v.function_name
JOIN users u ON u.email = v.user_email
JOIN users a ON a.email = v.assigned_by_email
ON CONFLICT DO NOTHING;

-- ============================================
-- Add missing functions used by pathways mapping
-- ============================================
INSERT INTO functions (function_type, function_name, description)
VALUES
('BUSINESS_FUNCTION', 'R&D Tech Platform', 'R&D technology platform management'),
('BUSINESS_FUNCTION', 'Global Markets Insights', 'Global markets insights function')
ON CONFLICT (function_name) DO UPDATE
SET function_type = EXCLUDED.function_type,
    description   = EXCLUDED.description;

-- ============================================
-- RESEARCH PATHWAYS (SELECT-based lookups by function_name)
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
SELECT 'HEOR', 'Health Economics and Outcomes Research pathway', f.function_id
FROM functions f
WHERE f.function_name = 'HEOR'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- Simulated clinical → CR&D
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'Simulated clinical', 'Simulation-based clinical studies', f.function_id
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

-- Market Research/Survey → Global Markets Insights
INSERT INTO research_pathways (pathway_name, description, function_id)
SELECT 'Market Research/Survey', 'Market research and survey-based insights', f.function_id
FROM functions f
WHERE f.function_name = 'Global Markets Insights'
ON CONFLICT (pathway_name) DO UPDATE
SET description = EXCLUDED.description,
    function_id = EXCLUDED.function_id;

-- ============================================
-- USER ↔ THERAPEUTIC AREAS (SELECT-based lookups)
-- ============================================
INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by)
SELECT u.user_id, ta.ta_id, a.user_id
FROM (VALUES
  ('karthik@example.com', 1, 'karthik@example.com'),
  ('sahil@example.com',   2, 'karthik@example.com'),
  ('sachin@example.com',  3, 'karthik@example.com'),
  ('swathi@example.com',  1, 'karthik@example.com'),
  ('karthik@example.com', 2, 'karthik@example.com'),
  ('sahil@example.com',   3, 'karthik@example.com')
) v(user_email, ta_id_value, assigned_by_email)
JOIN users u ON u.email = v.user_email
JOIN users a ON a.email = v.assigned_by_email
JOIN therapeutic_areas ta ON ta.ta_id = v.ta_id_value
ON CONFLICT DO NOTHING;

-- ============================================
-- WORKFLOW STAGES (use PRODUCT_PRIORITIZATION)
-- ============================================
INSERT INTO workflow_stages (stage_name, order_index, description) VALUES
('DRAFT', 0, 'Draft phase for early idea development'),
('IDEATION', 1, 'Ideas created and submitted'),
('REVIEW', 2, 'Ideas reviewed for completeness and quality'),
('ASSESSMENT', 3, 'Ideas assessed for feasibility and impact'),
('HARMONIZATION', 4, 'Ideas harmonized and aligned across functions'),
('DATA_CHECK', 5, 'Perform Datacheck and move to prioritization'),
('PRODUCT_PRIORITIZATION', 6, 'Product-level ranking and prioritization'),
('TA_PRIORITIZATION', 7, 'Therapeutic area-level ranking'),
('FUNDING', 8, 'Funding decision stage'),
('FINISH',9, 'Marked ideas as funded or non funded')
ON CONFLICT (stage_name) DO UPDATE
SET order_index = EXCLUDED.order_index,
    description = EXCLUDED.description;

-- ============================================
-- WORKFLOW STATUSES (use PRODUCT_RANKED + product ranking wording)
-- ============================================
INSERT INTO workflow_statuses (status_name, pending_with, description, stage_order_index) VALUES
('DRAFT', 'Submission', 'Idea is in draft state',1),
('RESET', 'Submission', 'Ideas reset tot ideation phase',1),
('NEED_INFO', 'Editing', 'Additional information required',1),
('ABANDONED', '', 'Idea has been abandoned',1),
('CREATED', 'Review', 'Idea created and pending review',2),
('REVIEWED', 'Assessment', 'Idea reviewed and ready for assessment',3),
('ASSESSED', 'Harmonization', 'Idea assessed and ready for harmonization',4),
('STUDY_ADDED', 'Harmonization', 'Study details added',4),
('PILOT_ADDED', 'Harmonization', 'Pilot details added',4),
('HARMONIZED', 'Data check', 'Idea harmonized and ready for data check',5),
('DATA_CHECKED', 'Product ranking', 'Data validated',6),
('PRODUCT_RANKED', 'Therapeutic area ranking', 'Product ranking completed',7),
('TA_RANKED', 'Funding', 'TA ranking completed',8),
('FUNDED', '', 'Idea approved for funding',9),
('NOT_FUNDED', '', 'Idea not approved for funding',9)
ON CONFLICT (status_name) DO UPDATE
SET pending_with = EXCLUDED.pending_with,
    description  = EXCLUDED.description;

-- ============================================
-- 30 IDEAS — FIXED: use pathway_id (lookup by name)
-- ============================================
INSERT INTO ideas (
  status_id, pathway_id, rti_year,
  product_type,        -- dropdown code
  franchise_id, ta_id, brand_id, product_id,
  origin_request,      -- dropdown code
  strategic_rationale,
  monadic_or_comparative,  -- dropdown code
  target_aspirational_claim,
  research_proposal,
  launch_claim,
  rti_unique_id,       -- must be NULL/empty
  pos,
  pos_reasons,
  ranking_brand,
  ranking_franchise,
  funding_source,      -- dropdown code
  created_by           -- user_id
)
VALUES
-- 1
( 1, 1, 2025, 'ATP_RND', 1, 1, 1, 1, 'FRANCHISE', 'Rationale 1', 'MONADIC',
 'Claim 1', NULL, TRUE, NULL, 0, 'Initial reasons', NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 2
(2, 2, 2025, 'TIER_2_3_RND', 2, 2, 2, 2, 'US_MARKETING', 'Rationale 2', 'COMPARATIVE',
 NULL, 'Proposal 2', FALSE, NULL, 1.5, '', NULL, NULL, 'RND_BUDGET', 2),

-- 3
(3, 3, 2025, 'STRATEGIC_EXISTING', 3, 3, 3, 3, 'HEOR', 'Rationale 3', 'MONADIC',
 'Claim 3', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3),

-- 4
(4, 4, 2025, 'OTHER_EXISTING', 1, 1, 1, 2, 'IMG', 'Rationale 4', 'COMPARATIVE',
 NULL, 'Proposal 4', FALSE, NULL, 0, 'Reason 4', 1, NULL, 'RND_BUDGET', 4),

-- 5
(5, 5, 2025, 'ATP_RND', 2, 2, 2, 3, 'MEDICAL_DIRECTORS', 'Rationale 5', 'MONADIC',
 'Claim 5', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 6
(6, 6, 2025, 'TIER_2_3_RND', 3, 3, 3, 1, 'COUNTRY_SPECIFIC', 'Rationale 6', 'COMPARATIVE',
 NULL, 'Proposal 6', FALSE, NULL, 2.0, 'POS details', NULL, 2, 'RND_BUDGET', 2),

-- 7
(7, 1, 2025, 'STRATEGIC_EXISTING', 1, 2, 3, 2, 'FRANCHISE', 'Rationale 7', 'MONADIC',
 'Claim 7', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3),

-- 8
(8, 2, 2025, 'OTHER_EXISTING', 2, 3, 1, 3, 'US_MARKETING', 'Rationale 8', 'COMPARATIVE',
 NULL, 'Proposal 8', FALSE, NULL, 0.5, '', NULL, NULL, 'RND_BUDGET', 4),

-- 9
(9, 3, 2025, 'ATP_RND', 3, 1, 2, 1, 'HEOR', 'Rationale 9', 'MONADIC',
 'Claim 9', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 10
(10, 4, 2025, 'TIER_2_3_RND', 1, 2, 1, 2, 'IMG', 'Rationale 10', 'COMPARATIVE',
 NULL, 'Proposal 10', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2),

-- 11
(11, 5, 2025, 'STRATEGIC_EXISTING', 2, 1, 3, 3, 'MEDICAL_DIRECTORS', 'Rationale 11', 'MONADIC',
 'Claim 11', NULL, TRUE, NULL, 0, '', NULL, 1, 'DATA_GEN_BUDGET', 3),

-- 12
(12, 6, 2025, 'OTHER_EXISTING', 3, 2, 2, 1, 'COUNTRY_SPECIFIC', 'Rationale 12', 'COMPARATIVE',
 NULL, 'Proposal 12', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 4),

-- 13
(13, 1, 2025, 'ATP_RND', 1, 3, 1, 2, 'FRANCHISE', 'Rationale 13', 'MONADIC',
 'Claim 13', NULL, TRUE, NULL, 3.25, 'Reason 13', NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 14
(14, 2, 2025, 'TIER_2_3_RND', 2, 1, 2, 3, 'US_MARKETING', 'Rationale 14', 'COMPARATIVE',
 NULL, 'Proposal 14', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2),

-- 15
(1, 3, 2025, 'STRATEGIC_EXISTING', 3, 2, 3, 1, 'HEOR', 'Rationale 15', 'MONADIC',
 'Claim 15', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3),

-- 16
(2, 4, 2025, 'OTHER_EXISTING', 1, 1, 1, 3, 'IMG', 'Rationale 16', 'COMPARATIVE',
 NULL, 'Proposal 16', FALSE, NULL, 1.0, '', NULL, NULL, 'RND_BUDGET', 4),

-- 17
(3, 5, 2025, 'ATP_RND', 2, 2, 2, 1, 'MEDICAL_DIRECTORS', 'Rationale 17', 'MONADIC',
 'Claim 17', NULL, TRUE, NULL, NULL, NULL, NULL, 2, 'DATA_GEN_BUDGET', 1),

-- 18
(4, 6, 2025, 'TIER_2_3_RND', 3, 3, 3, 2, 'COUNTRY_SPECIFIC', 'Rationale 18', 'COMPARATIVE',
 NULL, 'Proposal 18', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2),

-- 19
(5, 1, 2025, 'STRATEGIC_EXISTING', 1, 2, 1, 3, 'FRANCHISE', 'Rationale 19', 'MONADIC',
 'Claim 19', NULL, TRUE, NULL, 0, '', 1, NULL, 'DATA_GEN_BUDGET', 3),

-- 20
(6, 2, 2025, 'OTHER_EXISTING', 2, 3, 2, 1, 'US_MARKETING', 'Rationale 20', 'COMPARATIVE',
 NULL, 'Proposal 20', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 4),

-- 21
(7, 3, 2025, 'ATP_RND', 3, 1, 3, 2, 'HEOR', 'Rationale 21', 'MONADIC',
 'Claim 21', NULL, TRUE, NULL, NULL, 'Reasons 21', NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 22
(8, 4, 2025, 'TIER_2_3_RND', 1, 2, 1, 1, 'IMG', 'Rationale 22', 'COMPARATIVE',
 NULL, 'Proposal 22', FALSE, NULL, 2.75, '', 1, 2, 'RND_BUDGET', 2),

-- 23
(9, 5, 2025, 'STRATEGIC_EXISTING', 2, 3, 2, 2, 'MEDICAL_DIRECTORS', 'Rationale 23', 'MONADIC',
 'Claim 23', NULL, TRUE, NULL, NULL, NULL, NULL, NULL, 'DATA_GEN_BUDGET', 3),

-- 24
(10, 6, 2025, 'OTHER_EXISTING', 3, 1, 3, 3, 'COUNTRY_SPECIFIC', 'Rationale 24', 'COMPARATIVE',
 NULL, 'Proposal 24', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 4),

-- 25
(11, 1, 2025, 'ATP_RND', 1, 1, 2, 1, 'FRANCHISE', 'Rationale 25', 'MONADIC',
 'Claim 25', NULL, TRUE, NULL, 0, '', NULL, NULL, 'DATA_GEN_BUDGET', 1),

-- 26
(12, 2, 2025, 'TIER_2_3_RND', 2, 2, 3, 2, 'US_MARKETING', 'Rationale 26', 'COMPARATIVE',
 NULL, 'Proposal 26', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 2),

-- 27
(13, 3, 2025, 'STRATEGIC_EXISTING', 3, 3, 1, 3, 'HEOR', 'Rationale 27', 'MONADIC',
 'Claim 27', NULL, TRUE, NULL, 4.0, 'POS 27', 1, NULL, 'DATA_GEN_BUDGET', 3),

-- 28
(14, 4, 2025, 'OTHER_EXISTING', 1, 1, 2, 1, 'IMG', 'Rationale 28', 'COMPARATIVE',
 NULL, 'Proposal 28', FALSE, NULL, NULL, NULL, NULL, NULL, 'RND_BUDGET', 4),

-- 29
(1, 5, 2025, 'ATP_RND', 2, 2, 3, 2, 'MEDICAL_DIRECTORS', 'Rationale 29', 'MONADIC',
 'Claim 29', NULL, TRUE, NULL, NULL, NULL, 2, NULL, 'DATA_GEN_BUDGET', 1),

-- 30
(2, 6, 2025, 'TIER_2_3_RND', 3, 3, 1, 3, 'COUNTRY_SPECIFIC', 'Rationale 30', 'COMPARATIVE',
 NULL, 'Proposal 30', FALSE, NULL, 1.2, '', NULL, NULL, 'RND_BUDGET', 2);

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

/* Notification templates */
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
    
