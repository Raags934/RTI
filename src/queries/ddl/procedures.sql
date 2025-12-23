-- PROCEDURES & TRIGGERS

-- 1. CREATE SEQUENCE FOR NEW FRANCHISE
CREATE OR REPLACE FUNCTION create_franchise_sequence()
RETURNS TRIGGER AS $$
DECLARE
    seq_name TEXT;
BEGIN
    -- Build sequence name from franchise_code
    seq_name := NEW.franchise_code || '_seq';
    EXECUTE format('CREATE SEQUENCE IF NOT EXISTS %I START 1;', seq_name);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_create_franchise_seq
AFTER INSERT ON franchises
FOR EACH ROW
EXECUTE FUNCTION create_franchise_sequence();


-- 2. GENERATE IDEA UID BASED ON FRANCHISE ID
CREATE OR REPLACE FUNCTION generate_idea_uid(p_franchise_id BIGINT)
RETURNS VARCHAR AS $$
DECLARE
    prefix TEXT;
    seq_name TEXT;
    next_num BIGINT;
BEGIN
    -- Get the franchise code for the given franchise_id
    SELECT franchise_code INTO prefix
    FROM franchises
    WHERE franchise_id = p_franchise_id;

    -- Build sequence name dynamically
    seq_name := prefix || '_seq';

    -- Get next sequence value
    EXECUTE format('SELECT nextval(%I)', seq_name) INTO next_num;

    -- Return UID like VC001, CL002
    RETURN prefix || lpad(next_num::text, 3, '0');
END;
$$ LANGUAGE plpgsql;


-- 3. ASSIGN IDEA UID AUTOMATICALLY ON INSERT
ALTER TABLE ideas ADD COLUMN idea_custom_id VARCHAR(20) UNIQUE;

CREATE OR REPLACE FUNCTION assign_idea_custom_id()
RETURNS TRIGGER AS $$
BEGIN
    NEW.idea_custom_id := generate_idea_uid(NEW.franchise_id);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_assign_idea_uid
BEFORE INSERT ON ideas
FOR EACH ROW
EXECUTE FUNCTION assign_idea_custom_id();