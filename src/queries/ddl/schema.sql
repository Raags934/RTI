-- USERS
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    user_id BIGSERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ROLES
DROP TABLE IF EXISTS roles CASCADE;

CREATE TABLE roles (
    role_id BIGSERIAL PRIMARY KEY,
    role_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT
);

-- USER_ROLES (Many-to-Many)
DROP TABLE IF EXISTS user_roles CASCADE;

CREATE TABLE user_roles (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT fk_user_roles_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_user_roles_role FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

-- FUNCTIONS
DROP TABLE IF EXISTS functions CASCADE;

CREATE TABLE functions (
    function_id BIGSERIAL PRIMARY KEY,
    function_type VARCHAR(255) NOT NULL,
    function_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE
);

-- FUNCTION MEMBERSHIP
DROP TABLE IF EXISTS function_membership CASCADE;

CREATE TABLE function_membership (
    id BIGSERIAL PRIMARY KEY,
    function_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT fk_function FOREIGN KEY (function_id) REFERENCES functions(function_id),
    CONSTRAINT fk_function_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- RESEARCH PATHWAYS
DROP TABLE IF EXISTS research_pathways CASCADE;

CREATE TABLE research_pathways (
    pathway_id BIGSERIAL PRIMARY KEY,
    pathway_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    function_id BIGINT NOT NULL REFERENCES functions(function_id),
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- FRANCHISES
DROP TABLE IF EXISTS franchises CASCADE;

CREATE TABLE franchises (
    franchise_id BIGSERIAL PRIMARY KEY,
    franchise_name VARCHAR(255) UNIQUE NOT NULL,
    franchise_code VARCHAR(2) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE
);

-- THERAPEUTIC AREAS
DROP TABLE IF EXISTS therapeutic_areas CASCADE;

CREATE TABLE therapeutic_areas (
    ta_id BIGSERIAL PRIMARY KEY,
    ta_name VARCHAR(255) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    franchise_id BIGINT NOT NULL REFERENCES franchises(franchise_id)
);

-- BRANDS
DROP TABLE IF EXISTS brands CASCADE;

CREATE TABLE brands (
    brand_id BIGSERIAL PRIMARY KEY,
    brand_name VARCHAR(255) UNIQUE NOT NULL,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    ta_id BIGINT NOT NULL REFERENCES therapeutic_areas(ta_id)
);

-- PRODUCTS
DROP TABLE IF EXISTS products CASCADE;

CREATE TABLE products (
    product_id BIGSERIAL PRIMARY KEY,
    product_name VARCHAR(255) UNIQUE NOT NULL,
    product_type VARCHAR(100),
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    brand_id BIGINT NOT NULL REFERENCES brands(brand_id)
);

-- USER ↔ THERAPEUTIC AREAS
DROP TABLE IF EXISTS user_therapeutic_areas CASCADE;

CREATE TABLE user_therapeutic_areas (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    ta_id BIGINT NOT NULL,
    assigned_at TIMESTAMP NOT NULL DEFAULT NOW(),
    assigned_by BIGINT,
    CONSTRAINT fk_user_ta_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_user_ta_ta FOREIGN KEY (ta_id) REFERENCES therapeutic_areas(ta_id)
);

-- WORKFLOW STAGES
DROP TABLE IF EXISTS workflow_stages CASCADE;

CREATE TABLE workflow_stages (
    stage_id BIGSERIAL PRIMARY KEY,
    stage_name VARCHAR(255) UNIQUE NOT NULL,
    order_index INT NOT NULL UNIQUE CHECK (order_index >= 0),
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    description TEXT
);

-- WORKFLOW STATUSES
DROP TABLE IF EXISTS workflow_statuses CASCADE;

CREATE TABLE workflow_statuses (
    status_id BIGSERIAL PRIMARY KEY,
    status_name VARCHAR(255) UNIQUE NOT NULL,
    pending_with VARCHAR(255),
    description TEXT,

    -- FK referencing order_index instead of stage_id
    stage_order_index INT NOT NULL,

    CONSTRAINT fk_stage_order
        FOREIGN KEY (stage_order_index)
        REFERENCES workflow_stages(order_index)
        ON DELETE CASCADE
);

-- IDEAS
DROP TABLE IF EXISTS ideas CASCADE;

CREATE TABLE ideas (
    idea_id BIGSERIAL PRIMARY KEY,
    idea_uid VARCHAR(20) UNIQUE,
    status_id BIGINT REFERENCES workflow_statuses(status_id),
    pathway_id BIGINT REFERENCES research_pathways(pathway_id),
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
    rti_unique_id VARCHAR(255) NULL,
    pos DECIMAL CHECK (pos >= 0 AND pos <= 100),
    pos_reasons TEXT,
    ranking_brand INT,
    ranking_franchise INT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    funding_source VARCHAR(100),
    flag_unlock BOOLEAN NOT NULL DEFAULT TRUE,
    created_by BIGINT NOT NULL REFERENCES users(user_id),
    updated_by BIGINT REFERENCES users(user_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- WORKFLOW ACTIVITY
DROP TABLE IF EXISTS workflow_activity CASCADE;

CREATE TABLE workflow_activity (
    activity_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('ideas','study_details')),
    entity_id BIGINT NOT NULL,
    stage_id BIGINT NOT NULL REFERENCES workflow_stages(stage_id),
    old_status BIGINT REFERENCES workflow_statuses(status_id),
    new_status BIGINT NOT NULL REFERENCES workflow_statuses(status_id),
    action_type VARCHAR(50) NOT NULL CHECK (action_type IN ('status_change','approval','rejection')),
    acted_by BIGINT NOT NULL REFERENCES users(user_id),
    acted_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- STUDY DETAILS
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
    pos DECIMAL CHECK (pos >= 0 AND pos <= 100),
    status VARCHAR(50) NOT NULL CHECK (status IN ('Open','On Hold','Completed','Draft')),
    regions_accepting_submissions TEXT,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    created_by BIGINT NOT NULL REFERENCES users(user_id),
    updated_by BIGINT REFERENCES users(user_id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- COMMENTS
DROP TABLE IF EXISTS comments CASCADE;

CREATE TABLE comments (
    comment_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL CHECK (entity_type IN ('ideas','study_details')),
    entity_id BIGINT NOT NULL,
    comment_text TEXT NOT NULL,
    commented_by BIGINT NOT NULL REFERENCES users(user_id),
    comment_date TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    flag_soft_lock BOOLEAN NOT NULL DEFAULT FALSE,
    parent_comment_id BIGINT,

    -- New column for workflow stage relation
    stage_id BIGINT NOT NULL,
    CONSTRAINT fk_comment_stage
        FOREIGN KEY (stage_id)
        REFERENCES workflow_stages(stage_id)
        ON DELETE SET NULL
);

-- AUDIT LOG
DROP TABLE IF EXISTS audit_log CASCADE;

CREATE TABLE audit_log (
    audit_id BIGSERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_id BIGINT NOT NULL,
    action VARCHAR(50) NOT NULL,
    changed_fields JSON NOT NULL,
    changed_by BIGINT NOT NULL REFERENCES users(user_id),
    changed_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- NOTIFICATIONS TEMPLATE
CREATE TABLE notification_templates (
    template_id BIGSERIAL PRIMARY KEY,
    template_name VARCHAR(255) UNIQUE NOT NULL,
    event VARCHAR(255) NOT NULL,
    subject_template VARCHAR(255) NOT NULL,
    body_template TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- NOTIFICATIONS
DROP TABLE IF EXISTS notifications CASCADE;

CREATE TABLE notifications (
    notification_id BIGSERIAL PRIMARY KEY,
    idea_id BIGINT NOT NULL REFERENCES ideas(idea_id),
    template_id BIGINT REFERENCES notification_templates(template_id),
    event VARCHAR(255),
    recipient_email VARCHAR(255),
    subject VARCHAR(255),
    body TEXT,
    status VARCHAR(50) CHECK (status IN ('Sent','Failed')),
    sent_at TIMESTAMP
);

-- USER SESSIONS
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

-- DROPDOWN TYPES (Master)
DROP TABLE IF EXISTS dropdown_types CASCADE;

CREATE TABLE dropdown_types (
    type_id BIGSERIAL PRIMARY KEY,
    type_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT
);

-- DROPDOWN VALUES (Reusable for all dropdowns)
DROP TABLE IF EXISTS dropdown_values CASCADE;

CREATE TABLE dropdown_values (
    value_id BIGSERIAL PRIMARY KEY,
    type_id BIGINT NOT NULL REFERENCES dropdown_types(type_id),
    value_code VARCHAR(255) NOT NULL,
    value_label VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    sort_order INT DEFAULT 0,
    UNIQUE(type_id, value_code)
);
