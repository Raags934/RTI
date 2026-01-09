
BEGIN;

-- Drop first to avoid "cannot change return type" or dependencies.
DROP FUNCTION IF EXISTS generate_idea_uid(BIGINT) CASCADE;
DROP FUNCTION IF EXISTS assign_idea_custom_id() CASCADE;
DROP FUNCTION IF EXISTS create_franchise_sequence() CASCADE;

-- 1) Create sequence automatically when a franchise is inserted
CREATE OR REPLACE FUNCTION create_franchise_sequence()
RETURNS TRIGGER AS $$
DECLARE
    seq_name TEXT;
BEGIN
    IF NEW.franchise_code IS NULL OR length(trim(NEW.franchise_code)) = 0 THEN
        RAISE EXCEPTION 'franchise_code cannot be NULL/empty when creating franchise sequence';
    END IF;

    seq_name := NEW.franchise_code || '_seq';

    -- Proper identifier quoting for sequence creation
    EXECUTE format(
        'CREATE SEQUENCE IF NOT EXISTS %I START WITH 1 INCREMENT BY 1 MINVALUE 1',
        seq_name
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_create_franchise_seq ON franchises;
CREATE TRIGGER trg_create_franchise_seq
AFTER INSERT ON franchises
FOR EACH ROW
EXECUTE FUNCTION create_franchise_sequence();


-- 2) Generate idea UID for a given franchise (handles case & schema)
CREATE OR REPLACE FUNCTION generate_idea_uid(p_franchise_id BIGINT)
RETURNS TEXT
LANGUAGE plpgsql
AS $$
DECLARE
    prefix     TEXT;
    seq_name   TEXT;
    next_num   BIGINT;
    seq_ident  TEXT;
    seq_reg    regclass;
    lock_key   BIGINT;
BEGIN
    -- Fetch franchise code
    SELECT f.franchise_code
      INTO prefix
      FROM franchises f
     WHERE f.franchise_id = p_franchise_id;

    IF prefix IS NULL THEN
        RAISE EXCEPTION 'No franchise found for id %', p_franchise_id
        USING ERRCODE = 'foreign_key_violation';
    END IF;

    seq_name := prefix || '_seq';      -- e.g., 'CO_seq'

    -- Prevent races on first creation
    lock_key := ('x' || substr(md5(seq_name), 1, 16))::bit(64)::bigint;
    PERFORM pg_advisory_lock(lock_key);

    -- Ensure the sequence exists (create if missing)
    EXECUTE format(
        'CREATE SEQUENCE IF NOT EXISTS %I START WITH 1 INCREMENT BY 1 MINVALUE 1',
        seq_name
    );

    -- Resolve the sequence to regclass safely:
    -- 1) Try as quoted identifier text via to_regclass('"CO_seq"')
    seq_ident := quote_ident(seq_name);
    SELECT to_regclass(seq_ident) INTO seq_reg;

    -- 2) If not on search_path, try public-qualified
    IF seq_reg IS NULL THEN
        SELECT to_regclass(format('%I.%I', 'public', seq_name)) INTO seq_reg;
    END IF;

    IF seq_reg IS NULL THEN
        PERFORM pg_advisory_unlock(lock_key);
        RAISE EXCEPTION 'Sequence % not found after creation attempt (check schema/search_path)', seq_name;
    END IF;

    -- Get next value using regclass variable
    SELECT nextval(seq_reg) INTO next_num;

    PERFORM pg_advisory_unlock(lock_key);

    -- Compose UID, e.g., CO001
    RETURN prefix || lpad(next_num::text, 3, '0');
EXCEPTION
    WHEN OTHERS THEN
        IF lock_key IS NOT NULL THEN
            PERFORM pg_advisory_unlock(lock_key);
        END IF;
        RAISE;
END;
$$;


-- 3) BEFORE INSERT trigger on ideas to assign idea_uid
CREATE OR REPLACE FUNCTION assign_idea_custom_id()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    -- Only generate if not provided
    IF NEW.idea_uid IS NULL OR NEW.idea_uid = '' THEN
        IF NEW.franchise_id IS NULL THEN
            RAISE EXCEPTION 'franchise_id is required to generate idea_uid';
        END IF;
        NEW.idea_uid := generate_idea_uid(NEW.franchise_id);
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_assign_idea_uid ON ideas;
CREATE TRIGGER trg_assign_idea_uid
BEFORE INSERT ON ideas
FOR EACH ROW
EXECUTE FUNCTION assign_idea_custom_id();

-- ============================================
-- Master data
-- ============================================
CREATE OR REPLACE FUNCTION fn_master_data_by_email(p_email VARCHAR)
RETURNS JSONB AS $$
BEGIN
RETURN jsonb_build_object(

    -- ============================================
    -- 1. DROPDOWNS (ONLY dropdowns, no roles/functions/TAs)
    -- ============================================
    'dropdowns',
    (
    SELECT jsonb_object_agg(dt.type_name, dv.values)
    FROM dropdown_types dt
    JOIN (
        SELECT type_id,
               jsonb_agg(
                   jsonb_build_object(
                       'value_id', value_id,
                       'value_code', value_code,
                       'value_label', value_label
                   )
                   ORDER BY sort_order
               ) AS values
        FROM dropdown_values
        WHERE is_active = TRUE
        GROUP BY type_id
    ) dv ON dv.type_id = dt.type_id
),

    -- ============================================
    -- 2. USER OBJECT (FULL OBJECTS, NO DUPLICATES)
    -- ============================================
    'user',
    (
        SELECT jsonb_build_object(
            'user_id', u.user_id,
            'name', u.name,
            'email', u.email,

            -- FULL ROLE OBJECTS
            'roles',
            (
                SELECT jsonb_agg(
                    jsonb_build_object(
                        'role_id', r.role_id,
                        'role_name', r.role_name,
                        'description', r.description
                    )
                )
                FROM user_roles ur
                JOIN roles r ON r.role_id = ur.role_id
                WHERE ur.user_id = u.user_id
            ),

            -- FULL FUNCTION OBJECTS
            'functions',
            (
                SELECT jsonb_agg(
                    jsonb_build_object(
                        'function_id', f.function_id,
                        'function_type', f.function_type,
                        'function_name', f.function_name,
                        'description', f.description
                    )
                )
                FROM function_membership fm
                JOIN functions f ON f.function_id = fm.function_id
                WHERE fm.user_id = u.user_id
            ),

            -- FULL THERAPEUTIC AREA OBJECTS
            'therapeutic_areas',
            (
                SELECT jsonb_agg(
                    jsonb_build_object(
                        'ta_id', ta.ta_id,
                        'ta_name', ta.ta_name,
                        'franchise_id', ta.franchise_id
                    )
                )
                FROM user_therapeutic_areas uta
                JOIN therapeutic_areas ta ON ta.ta_id = uta.ta_id
                WHERE uta.user_id = u.user_id
            ),

            'research_pathways',
(
    SELECT jsonb_agg(
        jsonb_build_object(
            'pathway_id', rp.pathway_id,
            'pathway_name', rp.pathway_name,
            'description', rp.description,
            'function_id', rp.function_id,
            'flag_soft_lock', rp.flag_soft_lock
        )
    )
    FROM research_pathways rp
)

        )
        FROM users u
        WHERE u.email = p_email
    ),

    -- ============================================
    -- 3. FRANCHISE TREE (FILTERED BY USER TAs)
    -- ============================================
    'franchises',
    (
        SELECT jsonb_agg(
            jsonb_build_object(
                'franchise_id', f.franchise_id,
                'franchise_name', f.franchise_name,
                'franchise_code', f.franchise_code,

                'therapeutic_areas',
                (
                    SELECT jsonb_agg(
                        jsonb_build_object(
                            'ta_id', ta.ta_id,
                            'ta_name', ta.ta_name,

                            'brands',
                            (
                                SELECT jsonb_agg(
                                    jsonb_build_object(
                                        'brand_id', b.brand_id,
                                        'brand_name', b.brand_name,

                                        'products',
                                        (
                                            SELECT jsonb_agg(
                                                jsonb_build_object(
                                                    'product_id', p.product_id,
                                                    'product_name', p.product_name,
                                                    'product_type', p.product_type
                                                )
                                            )
                                            FROM products p
                                            WHERE p.brand_id = b.brand_id
                                        )
                                    )
                                )
                                FROM brands b
                                WHERE b.ta_id = ta.ta_id
                            )
                        )
                    )
                    FROM therapeutic_areas ta
                    WHERE ta.franchise_id = f.franchise_id
                      AND ta.ta_id IN (
                          SELECT uta.ta_id
                          FROM user_therapeutic_areas uta
                          JOIN users u2 ON u2.user_id = uta.user_id
                          WHERE u2.email = p_email
                      )
                )
            )
        )
        FROM franchises f
        WHERE f.franchise_id IN (
            SELECT ta.franchise_id
            FROM user_therapeutic_areas uta
            JOIN therapeutic_areas ta ON ta.ta_id = uta.ta_id
            JOIN users u3 ON u3.user_id = uta.user_id
            WHERE u3.email = p_email
        )
    )

);
END;
$$ LANGUAGE plpgsql;
