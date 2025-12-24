-- =====================================================
-- USERS
-- =====================================================
INSERT INTO users (name, email) VALUES
('Karthik Perisetti', 'karthik@example.com'),
('Sahil Kumar', 'sahil@example.com'),
('Sachin Sharma', 'sachin@example.com'),
('Swathi Sannidhi', 'swathi@example.com');

-- =====================================================
-- ROLES
-- =====================================================
INSERT INTO roles (role_name, description) VALUES
('ADMIN', 'System administrator with full access'),
('CREATOR', 'Creates and edits ideas'),
('REVIEWER', 'Reviews submitted ideas'),
('ASSESSOR', 'Assesses ideas'),
('HARMONIZER', 'Harmonizes ideas'),
('DATA_CHECKER', 'Validates data'),
('BRAND_PRIORITIZER', 'Brand ranking'),
('TA_PRIORITIZER', 'TA ranking'),
('FUNDER', 'Funding decision');

-- =====================================================
-- USER ROLES
-- =====================================================
INSERT INTO user_roles (user_id, role_id, assigned_by) VALUES
(1, 1, 1),
(1, 2, 1),
(2, 2, 1),
(3, 2, 1),
(4, 2, 1);

-- =====================================================
-- FUNCTIONS
-- =====================================================
INSERT INTO functions (function_type, function_name, description) VALUES
('BUSINESS_FUNCTION', 'MARKETING', 'Marketing'),
('BUSINESS_FUNCTION', 'FRANCHISE', 'Franchise'),
('EVIDENCE_FUNCTION', 'CR&D', 'Clinical R&D'),
('EVIDENCE_FUNCTION', 'GMA', 'Global Medical Affairs'),
('EVIDENCE_FUNCTION', 'HEOR', 'Health Economics');

-- =====================================================
-- FUNCTION MEMBERSHIP
-- =====================================================
INSERT INTO function_membership (function_id, user_id, assigned_by) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1),
(4, 4, 1),
(5, 1, 1);

-- =====================================================
-- FRANCHISES
-- =====================================================
INSERT INTO franchises (franchise_name, franchise_code) VALUES
('Cardiology', 'CD'),
('Oncology', 'ON'),
('Neurology', 'NE');

-- =====================================================
-- THERAPEUTIC AREAS
-- =====================================================
INSERT INTO therapeutic_areas (ta_name, franchise_id) VALUES
('Heart Failure', 1),
('Breast Cancer', 2),
('Epilepsy', 3);

-- =====================================================
-- BRANDS
-- =====================================================
INSERT INTO brands (brand_name, ta_id) VALUES
('Brand A', 1),
('Brand B', 2),
('Brand C', 3);

-- =====================================================
-- PRODUCTS
-- =====================================================
INSERT INTO products (product_name, product_type, brand_id) VALUES
('Product A', 'Drug', 1),
('Product B', 'Device', 2),
('Product C', 'Drug', 3);

-- =====================================================
-- USER ↔ THERAPEUTIC AREAS
-- =====================================================
INSERT INTO user_therapeutic_areas (user_id, ta_id, assigned_by) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1),
(4, 1, 1),
(1, 2, 1),
(2, 3, 1);

-- =====================================================
-- WORKFLOW STAGES
-- =====================================================
INSERT INTO workflow_stages (stage_name, order_index, description) VALUES
('DRAFT', 1, 'Draft'),
('IDEATION', 2, 'Ideation'),
('REVIEW', 3, 'Review'),
('ASSESSMENT', 4, 'Assessment'),
('HARMONIZATION', 5, 'Harmonization'),
('BRAND_PRIORITIZATION', 6, 'Brand ranking'),
('TA_PRIORITIZATION', 7, 'TA ranking'),
('FUNDING', 8, 'Funding');

-- =====================================================
-- WORKFLOW STATUSES
-- =====================================================
INSERT INTO workflow_statuses (status_name, pending_with, description) VALUES
('DRAFT', 'Submission', 'Draft'),
('NEED_INFO', 'Editing', 'Need info'),
('ABANDONED', '', 'Abandoned'),
('CREATED', 'Review', 'Created'),
('REVIEWED', 'Assessment', 'Reviewed'),
('ASSESSED', 'Harmonization', 'Assessed'),
('STUDY_ADDED', 'Harmonization', 'Study added'),
('PILOT_ADDED', 'Harmonization', 'Pilot added'),
('HARMONIZED', 'Data check', 'Harmonized'),
('DATA_CHECKED', 'Brand ranking', 'Data checked'),
('BRAND_RANKED', 'TA ranking', 'Brand ranked'),
('TA_RANKED', 'Funding', 'TA ranked'),
('FUNDED', '', 'Funded'),
('NOT_FUNDED', '', 'Not funded');

-- =====================================================
-- IDEAS (30 RECORDS)
-- =====================================================
INSERT INTO ideas (
    stage_id, status_id, research_pathway, rti_year, product_type,
    franchise_id, ta_id, brand_id, product_id,
    origin_request, strategic_rationale, monadic_or_comparative,
    target_aspirational_claim, research_proposal, launch_claim,
    rti_unique_id, pos, pos_reasons,
    ranking_brand, ranking_franchise,
    funding_status, funding_source, created_by
) VALUES
(1,1,'Pathway A',2025,'Drug',1,1,1,1,'Req 1','Rat 1','Monadic','Claim 1',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(2,2,'Pathway B',2025,'Device',2,2,2,2,'Req 2','Rat 2','Comparative',NULL,'Prop 2',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(3,3,'Pathway C',2025,'Drug',3,3,3,3,'Req 3','Rat 3','Monadic','Claim 3',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(4,4,'Pathway D',2025,'Device',1,1,1,1,'Req 4','Rat 4','Comparative',NULL,'Prop 4',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(5,5,'Pathway E',2025,'Drug',2,2,2,2,'Req 5','Rat 5','Monadic','Claim 5',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(6,6,'Pathway F',2025,'Device',3,3,3,3,'Req 6','Rat 6','Comparative',NULL,'Prop 6',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(7,7,'Pathway G',2025,'Drug',1,1,1,1,'Req 7','Rat 7','Monadic','Claim 7',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(8,8,'Pathway H',2025,'Device',2,2,2,2,'Req 8','Rat 8','Comparative',NULL,'Prop 8',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(1,9,'Pathway I',2025,'Drug',3,3,3,3,'Req 9','Rat 9','Monadic','Claim 9',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(2,10,'Pathway J',2025,'Device',1,1,1,1,'Req 10','Rat 10','Comparative',NULL,'Prop 10',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(3,11,'Pathway K',2025,'Drug',2,2,2,2,'Req 11','Rat 11','Monadic','Claim 11',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(4,12,'Pathway L',2025,'Device',3,3,3,3,'Req 12','Rat 12','Comparative',NULL,'Prop 12',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(5,13,'Pathway M',2025,'Drug',1,1,1,1,'Req 13','Rat 13','Monadic','Claim 13',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(6,14,'Pathway N',2025,'Device',2,2,2,2,'Req 14','Rat 14','Comparative',NULL,'Prop 14',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(7,1,'Pathway O',2025,'Drug',3,3,3,3,'Req 15','Rat 15','Monadic','Claim 15',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(8,2,'Pathway P',2025,'Device',1,1,1,1,'Req 16','Rat 16','Comparative',NULL,'Prop 16',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(1,3,'Pathway Q',2025,'Drug',2,2,2,2,'Req 17','Rat 17','Monadic','Claim 17',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(2,4,'Pathway R',2025,'Device',3,3,3,3,'Req 18','Rat 18','Comparative',NULL,'Prop 18',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(3,5,'Pathway S',2025,'Drug',1,1,1,1,'Req 19','Rat 19','Monadic','Claim 19',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(4,6,'Pathway T',2025,'Device',2,2,2,2,'Req 20','Rat 20','Comparative',NULL,'Prop 20',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(5,7,'Pathway U',2025,'Drug',3,3,3,3,'Req 21','Rat 21','Monadic','Claim 21',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(6,8,'Pathway V',2025,'Device',1,1,1,1,'Req 22','Rat 22','Comparative',NULL,'Prop 22',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(7,9,'Pathway W',2025,'Drug',2,2,2,2,'Req 23','Rat 23','Monadic','Claim 23',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(8,10,'Pathway X',2025,'Device',3,3,3,3,'Req 24','Rat 24','Comparative',NULL,'Prop 24',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(1,11,'Pathway Y',2025,'Drug',1,1,1,1,'Req 25','Rat 25','Monadic','Claim 25',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(2,12,'Pathway Z',2025,'Device',2,2,2,2,'Req 26','Rat 26','Comparative',NULL,'Prop 26',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2),
(3,13,'Pathway AA',2025,'Drug',3,3,3,3,'Req 27','Rat 27','Monadic','Claim 27',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,3),
(4,14,'Pathway AB',2025,'Device',1,1,1,1,'Req 28','Rat 28','Comparative',NULL,'Prop 28',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,4),
(5,1,'Pathway AC',2025,'Drug',2,2,2,2,'Req 29','Rat 29','Monadic','Claim 29',NULL,TRUE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,1),
(6,2,'Pathway AD',2025,'Device',3,3,3,3,'Req 30','Rat 30','Comparative',NULL,'Prop 30',FALSE,NULL,NULL,NULL,NULL,NULL,NULL,NULL,2);
