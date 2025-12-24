-- ============================================
-- USERS
-- ============================================
INSERT INTO users (name, email) VALUES
('Karthik Perisetti', 'karthik@example.com'),
('Sahil Kumar', 'sahil@example.com'),
('Sachin Sharma', 'sachin@example.com'),
('Swathi Sannidhi', 'swathi@example.com');

-- ============================================
-- ROLES
-- ============================================
INSERT INTO roles (role_name, description) VALUES
('ADMIN', 'System administrator with full access'),
('CREATOR', 'Creates and edits ideas'),
('REVIEWER', 'Reviews submitted ideas and evaluates aspirational claims'),
('ASSESSOR', 'Assesses ideas and determines readiness for harmonization'),
('HARMONIZER', 'Manages merge/split decisions and adds study or pilot details'),
('DATA_CHECKER', 'Performs data validation checks'),
('BRAND_PRIORITIZER', 'Provides ranking at the brand level'),
('TA_PRIORITIZER', 'Provides ranking at the therapeutic area level'),
('FUNDER', 'Makes funding decisions');

-- ============================================
-- USER ROLES
-- ============================================
INSERT INTO user_roles (user_id, role_id, assigned_by) VALUES
(1, 1, 1),
(1, 2, 1),
(2, 2, 1),
(3, 2, 1),
(4, 2, 1);

-- ============================================
-- FUNCTIONS
-- ============================================
INSERT INTO functions (function_type, function_name, description) VALUES
('BUSINESS_FUNCTION', 'MARKETING', 'Marketing business function'),
('BUSINESS_FUNCTION', 'FRANCHISE', 'Franchise business function'),
('EVIDENCE_FUNCTION', 'CR&D', 'Clinical research and development'),
('EVIDENCE_FUNCTION', 'GMA', 'Global medical affairs'),
('EVIDENCE_FUNCTION', 'HEOR', 'Health economics and outcomes research');

-- ============================================
-- FUNCTION MEMBERSHIP
-- ============================================
INSERT INTO function_membership (function_id, user_id, assigned_by) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1),
(4, 4, 1),
(5, 1, 1);

-- ============================================
-- USER ↔ THERAPEUTIC AREAS
-- ============================================
INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1),
(4, 1, 1),
(1, 2, 1),
(2, 3, 1);

-- ============================================
-- WORKFLOW STAGES
-- ============================================
INSERT INTO workflow_stages (stage_name, order_index, description) VALUES
('DRAFT', 1, 'Draft phase for early idea development'),
('IDEATION', 2, 'Ideas created and submitted'),
('REVIEW', 3, 'Ideas reviewed for completeness and quality'),
('ASSESSMENT', 4, 'Ideas assessed for feasibility and impact'),
('HARMONIZATION', 5, 'Ideas harmonized and aligned across functions'),
('BRAND_PRIORITIZATION', 6, 'Brand-level ranking and prioritization'),
('TA_PRIORITIZATION', 7, 'Therapeutic area-level ranking'),
('FUNDING', 8, 'Funding decision stage');

-- ============================================
-- WORKFLOW STATUSES
-- ============================================
INSERT INTO workflow_statuses (status_name, pending_with, description) VALUES
('DRAFT', 'Submission', 'Idea is in draft state'),
('NEED_INFO', 'Editing', 'Additional information required'),
('ABANDONED', '', 'Idea has been abandoned'),
('CREATED', 'Review', 'Idea created and pending review'),
('REVIEWED', 'Assessment', 'Idea reviewed and ready for assessment'),
('ASSESSED', 'Harmonization', 'Idea assessed and ready for harmonization'),
('STUDY_ADDED', 'Harmonization', 'Study details added'),
('PILOT_ADDED', 'Harmonization', 'Pilot details added'),
('HARMONIZED', 'Data check', 'Idea harmonized and ready for data check'),
('DATA_CHECKED', 'Brand ranking', 'Data validated'),
('BRAND_RANKED', 'Therapeutic area ranking', 'Brand ranking completed'),
('TA_RANKED', 'Funding', 'TA ranking completed'),
('FUNDED', '', 'Idea approved for funding'),
('NOT_FUNDED', '', 'Idea not approved for funding');

-- ============================================
-- 30 IDEAS (franchise_id, ta_id, brand_id, product_id rotate 1–3)
-- ============================================
INSERT INTO ideas (
    stage_id, status_id, research_pathway, rti_year,
    product_type, franchise_id, ta_id, brand_id, product_id,
    origin_request, strategic_rationale, monadic_or_comparative,
    target_aspirational_claim, research_proposal, launch_claim,
    rti_unique_id, pos, pos_reasons, ranking_brand, ranking_franchise,
    funding_status, funding_source, created_by
)
VALUES
(1,1,'Pathway A',2025,'Drug',1,1,1,1,'Request 1','Rationale 1','Monadic','Claim 1','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(2,2,'Pathway B',2025,'Device',2,2,2,2,'Request 2','Rationale 2','Comparative','', 'Proposal 2',FALSE,'',NULL,'',NULL,NULL,'','',2),
(3,3,'Pathway C',2025,'Drug',3,3,3,3,'Request 3','Rationale 3','Monadic','Claim 3','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(4,4,'Pathway D',2025,'Device',1,1,1,1,'Request 4','Rationale 4','Comparative','', 'Proposal 4',FALSE,'',NULL,'',NULL,NULL,'','',4),
(5,5,'Pathway E',2025,'Drug',2,2,2,2,'Request 5','Rationale 5','Monadic','Claim 5','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(6,6,'Pathway F',2025,'Device',3,3,3,3,'Request 6','Rationale 6','Comparative','', 'Proposal 6',FALSE,'',NULL,'',NULL,NULL,'','',2),
(7,7,'Pathway G',2025,'Drug',1,1,1,1,'Request 7','Rationale 7','Monadic','Claim 7','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(8,8,'Pathway H',2025,'Device',2,2,2,2,'Request 8','Rationale 8','Comparative','', 'Proposal 8',FALSE,'',NULL,'',NULL,NULL,'','',4),
(1,9,'Pathway I',2025,'Drug',3,3,3,3,'Request 9','Rationale 9','Monadic','Claim 9','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(2,10,'Pathway J',2025,'Device',1,1,1,1,'Request 10','Rationale 10','Comparative','', 'Proposal 10',FALSE,'',NULL,'',NULL,NULL,'','',2),
(3,11,'Pathway K',2025,'Drug',2,2,2,2,'Request 11','Rationale 11','Monadic','Claim 11','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(4,12,'Pathway L',2025,'Device',3,3,3,3,'Request 12','Rationale 12','Comparative','', 'Proposal 12',FALSE,'',NULL,'',NULL,NULL,'','',4),
(5,13,'Pathway M',2025,'Drug',1,1,1,1,'Request 13','Rationale 13','Monadic','Claim 13','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(6,14,'Pathway N',2025,'Device',2,2,2,2,'Request 14','Rationale 14','Comparative','', 'Proposal 14',FALSE,'',NULL,'',NULL,NULL,'','',2),
(7,1,'Pathway O',2025,'Drug',3,3,3,3,'Request 15','Rationale 15','Monadic','Claim 15','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(8,2,'Pathway P',2025,'Device',1,1,1,1,'Request 16','Rationale 16','Comparative','', 'Proposal 16',FALSE,'',NULL,'',NULL,NULL,'','',4),
(1,3,'Pathway Q',2025,'Drug',2,2,2,2,'Request 17','Rationale 17','Monadic','Claim 17','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(2,4,'Pathway R',2025,'Device',3,3,3,3,'Request 18','Rationale 18','Comparative','', 'Proposal 18',FALSE,'',NULL,'',NULL,NULL,'','',2),
(3,5,'Pathway S',2025,'Drug',1,1,1,1,'Request 19','Rationale 19','Monadic','Claim 19','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(4,6,'Pathway T',2025,'Device',2,2,2,2,'Request 20','Rationale 20','Comparative','', 'Proposal 20',FALSE,'',NULL,'',NULL,NULL,'','',4),
(5,7,'Pathway U',2025,'Drug',3,3,3,3,'Request 21','Rationale 21','Monadic','Claim 21','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(6,8,'Pathway V',2025,'Device',1,1,1,1,'Request 22','Rationale 22','Comparative','', 'Proposal 22',FALSE,'',NULL,'',NULL,NULL,'','',2),
(7,9,'Pathway W',2025,'Drug',2,2,2,2,'Request 23','Rationale 23','Monadic','Claim 23','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(8,10,'Pathway X',2025,'Device',3,3,3,3,'Request 24','Rationale 24','Comparative','', 'Proposal 24',FALSE,'',NULL,'',NULL,NULL,'','',4),
(1,11,'Pathway Y',2025,'Drug',1,1,1,1,'Request 25','Rationale 25','Monadic','Claim 25','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(2,12,'Pathway Z',2025,'Device',2,2,2,2,'Request 26','Rationale 26','Comparative','', 'Proposal 26',FALSE,'',NULL,'',NULL,NULL,'','',2),
(3,13,'Pathway AA',2025,'Drug',3,3,3,3,'Request 27','Rationale 27','Monadic','Claim 27','',TRUE,'',NULL,'',NULL,NULL,'','',3),
(4,14,'Pathway AB',2025,'Device',1,1,1,1,'Request 28','Rationale 28','Comparative','', 'Proposal 28',FALSE,'',NULL,'',NULL,NULL,'','',4),
(5,1,'Pathway AC',2025,'Drug',2,2,2,2,'Request 29','Rationale 29','Monadic','Claim 29','',TRUE,'',NULL,'',NULL,NULL,'','',1),
(6,2,'Pathway AD',2025,'Device',3,3,3,3,'Request 30','Rationale 30','Comparative','', 'Proposal 30',FALSE,'',NULL,'',NULL,NULL,'','',2);