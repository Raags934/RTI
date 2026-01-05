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

