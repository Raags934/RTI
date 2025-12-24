/* =======================
   USERS
======================= */
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    user_id BIGSERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

/* =======================
   ROLES
======================= */
DROP TABLE IF EXISTS roles CASCADE;

CREATE TABLE roles (
    role_id BIGSERIAL PRIMARY KEY,
    role_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT
);

/* =======================
   USER_ROLES (M:N)
======================= */
DROP TABLE IF EXISTS user_roles CASCADE;

CREATE TABLE user_roles (
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT pk_user_roles PRIMARY KEY (user_id, role_id),
    CONSTRAINT fk_user_roles_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_user_roles_role FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

/* =======================
   FUNCTIONS
======================= */
DROP TABLE IF EXISTS functions CASCADE;

CREATE TABLE functions (
    function_id BIGSERIAL PRIMARY KEY,
    function_type VARCHAR(255) NOT NULL,
    function_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE
);

/* =======================
   FUNCTION MEMBERSHIP
======================= */
DROP TABLE IF EXISTS function_membership CASCADE;

CREATE TABLE function_membership (
    function_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT pk_function_membership PRIMARY KEY (function_id, user_id),
    CONSTRAINT fk_function_membership_function FOREIGN KEY (function_id) REFERENCES functions(function_id),
    CONSTRAINT fk_function_membership_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

/* =======================
   FRANCHISES
======================= */
DROP TABLE IF EXISTS franchises CASCADE;

CREATE TABLE franchises (
    franchise_id BIGSERIAL PRIMARY KEY,
    franchise_name VARCHAR(255) UNIQUE NOT NULL,
    franchise_code VARCHAR(2) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE
);

/* =======================
   THERAPEUTIC AREAS
======================= */
DROP TABLE IF EXISTS therapeutic_areas CASCADE;

CREATE TABLE therapeutic_areas (
    ta_id BIGSERIAL PRIMARY KEY,
    ta_name VARCHAR(255) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    franchise_id BIGINT NOT NULL REFERENCES franchises(franchise_id)
);

/* =======================
   BRANDS
======================= */
DROP TABLE IF EXISTS brands CASCADE;

CREATE TABLE brands (
    brand_id BIGSERIAL PRIMARY KEY,
    brand_name VARCHAR(255) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    ta_id BIGINT NOT NULL REFERENCES therapeutic_areas(ta_id)
);

/* =======================
   PRODUCTS
======================= */
DROP TABLE IF EXISTS products CASCADE;

CREATE TABLE products (
    product_id BIGSERIAL PRIMARY KEY,
    product_name VARCHAR(255) UNIQUE NOT NULL,
    product_type VARCHAR(100),
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    brand_id BIGINT NOT NULL REFERENCES brands(brand_id)
);

/* =======================
   USER ↔ THERAPEUTIC AREAS
======================= */
DROP TABLE IF EXISTS user_therapeutic_areas CASCADE;

CREATE TABLE user_therapeutic_areas (
    user_id BIGINT NOT NULL,
    ta_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT pk_user_ta PRIMARY KEY (user_id, ta_id),
    CONSTRAINT fk_user_ta_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_user_ta_ta FOREIGN KEY (ta_id) REFERENCES therapeutic_areas(ta_id)
);

/* =======================
   WORKFLOW STAGES
======================= */
DROP TABLE IF EXISTS workflow_stages CASCADE;

CREATE TABLE workflow_stages (
    stage_id BIGSERIAL PRIMARY KEY,
    stage_name VARCHAR(255) UNIQUE NOT NULL,
    order_index INT NOT NULL CHECK (order_index >= 0),
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    description TEXT
);

/* =======================
   WORKFLOW STATUSES
======================= */
DROP TABLE IF EXISTS workflow_statuses CASCADE;

CREATE TABLE workflow_statuses (
    status_id BIGSERIAL PRIMARY KEY,
    status_name VARCHAR(255) UNIQUE NOT NULL,
    pending_with VARCHAR(255),
    description TEXT
);

/* =======================
   IDEAS
======================= */
DROP TABLE IF EXISTS ideas CASCADE;

CREATE TABLE ideas (
    idea_id BIGSERIAL PRIMARY KEY,
    idea_uid VARCHAR(20) UNIQUE,
    stage_id BIGINT REFERENCES workflow_stages(stage_id),
    status_id BIGINT REFERENCES workflow_statuses(status_id),
    research_pathway VARCHAR(255),
    rti_year INT,
    product_type VARCHAR(100),
    franchise_id BIGINT NOT NULL REFERENCES franchises(franchise_id),
    ta_id BIGINT NOT NULL REFERENCES therapeutic_areas(ta_id),
    brand_id BIGINT NOT NULL REFERENCES brands(brand_id),
    product_id BIGINT REFERENCES products(product_id),
    origin_request VARCHAR(255),
    strategic_rationale TEXT,
    monadic_or_comparative VARCHAR(100),
    target_aspirational_claim TEXT,
    research_proposal TEXT,
    launch_claim BOOLEAN,
    rti_unique_id VARCHAR(255),
    pos DECIMAL CHECK (pos BETWEEN 0 AND 100),
    pos_reasons TEXT,
    ranking_brand INT,
    ranking_franchise INT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    funding_status VARCHAR(100),
    funding_source VARCHAR(100),
    flag_unlock BOOLEAN NOT NULL DEFAULT TRUE,
    created_by BIGINT NOT NULL REFERENCES users(user_id),
    updated_by BIGINT REFERENCES users(user_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

/* =======================
   WORKFLOW ACTIVITY
======================= */
DROP TABLE IF EXISTS workflow_activity CASCADE;

CREATE TABLE workflow_activity (
    activity_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('idea', 'study_detail')),
    entity_id BIGINT NOT NULL,
    stage_id BIGINT NOT NULL REFERENCES workflow_stages(stage_id),
    old_status BIGINT REFERENCES workflow_statuses(status_id),
    new_status BIGINT NOT NULL REFERENCES workflow_statuses(status_id),
    action_type VARCHAR(50) NOT NULL CHECK (action_type IN ('status_change', 'approval', 'rejection')),
    acted_by BIGINT NOT NULL REFERENCES users(user_id),
    acted_at TIMESTAMP NOT NULL DEFAULT NOW()
);

/* =======================
   STUDY DETAILS
======================= */
DROP TABLE IF EXISTS study_details CASCADE;

CREATE TABLE study_details (
    study_id BIGSERIAL PRIMARY KEY,
    idea_id BIGINT NOT NULL REFERENCES ideas(idea_id),
    study_type VARCHAR(100),
    research_question TEXT,
    potential_claims TEXT,
    primary_endpoints TEXT,
    secondary_endpoints TEXT,
    estimated_start_date DATE,
    estimated_csr_date DATE,
    estimated_sample_size INT,
    total_estimated_budget DECIMAL,
    budget_currency VARCHAR(10),
    estimated_spend_plus_1 DECIMAL,
    estimated_spend_plus_2 DECIMAL,
    estimated_spend_plus_3 DECIMAL,
    pos DECIMAL CHECK (pos BETWEEN 0 AND 100),
    status VARCHAR(50) NOT NULL CHECK (status IN ('Open', 'On Hold', 'Completed')),
    regions_accepting_submissions TEXT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    created_by BIGINT NOT NULL REFERENCES users(user_id),
    updated_by BIGINT REFERENCES users(user_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

/* =======================
   COMMENTS
======================= */
DROP TABLE IF EXISTS comments CASCADE;

CREATE TABLE comments (
    comment_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('ideas', 'study_details')),
    entity_id BIGINT NOT NULL,
    comment_text TEXT NOT NULL,
    commented_by BIGINT NOT NULL REFERENCES users(user_id),
    comment_date TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    parent_comment_id BIGINT
);

/* =======================
   AUDIT LOG
======================= */
DROP TABLE IF EXISTS audit_log CASCADE;

CREATE TABLE audit_log (
    audit_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('ideas', 'study_details', 'comments', 'users')),
    entity_id BIGINT NOT NULL,
    changed_fields JSON NOT NULL,
    changed_by BIGINT NOT NULL REFERENCES users(user_id),
    changed_at TIMESTAMP NOT NULL DEFAULT NOW()
);

/* =======================
   NOTIFICATIONS
======================= */
DROP TABLE IF EXISTS notifications CASCADE;

CREATE TABLE notifications (
    notification_id BIGSERIAL PRIMARY KEY,
    idea_id BIGINT NOT NULL REFERENCES ideas(idea_id),
    event VARCHAR(255),
    recipient_email VARCHAR(255),
    status VARCHAR(50) CHECK (status IN ('Sent', 'Failed')),
    sent_at TIMESTAMP
);

/* =======================
   USER SESSIONS
======================= */
DROP TABLE IF EXISTS user_sessions CASCADE;

CREATE TABLE user_sessions (
    session_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    login_time TIMESTAMP NOT NULL,
    logout_time TIMESTAMP,
    ip_address VARCHAR(50),
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE
);
