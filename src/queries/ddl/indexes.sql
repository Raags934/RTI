-- FK indexes (read-heavy entities)
CREATE INDEX idx_user_roles_user_id     ON user_roles(user_id);
CREATE INDEX idx_user_roles_role_id     ON user_roles(role_id);

CREATE INDEX idx_function_membership_function ON function_membership(function_id);
CREATE INDEX idx_function_membership_user     ON function_membership(user_id);

CREATE INDEX idx_therapeutic_areas_franchise ON therapeutic_areas(franchise_id);
CREATE INDEX idx_brands_ta                   ON brands(ta_id);
CREATE INDEX idx_products_brand              ON products(brand_id);

CREATE INDEX idx_ideas_stage                 ON ideas(stage_id);
CREATE INDEX idx_ideas_status                ON ideas(status_id);
CREATE INDEX idx_ideas_pathway               ON ideas(pathway_id);
CREATE INDEX idx_ideas_franchise             ON ideas(franchise_id);
CREATE INDEX idx_ideas_ta                    ON ideas(ta_id);
CREATE INDEX idx_ideas_brand                 ON ideas(brand_id);
CREATE INDEX idx_ideas_product               ON ideas(product_id);
CREATE INDEX idx_ideas_created_by            ON ideas(created_by);

CREATE INDEX idx_workflow_activity_entity    ON workflow_activity(entity_type, entity_id);
CREATE INDEX idx_comments_entity             ON comments(entity_type, entity_id);
CREATE INDEX idx_notifications_idea          ON notifications(idea_id);
CREATE INDEX idx_user_sessions_user          ON user_sessions(user_id);

-- Dropdowns often filtered by type
CREATE INDEX idx_dropdown_values_type        ON dropdown_values(type_id);
CREATE INDEX idx_dropdown_values_code        ON dropdown_values(value_code);
