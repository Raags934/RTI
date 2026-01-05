
-- 1) Drop triggers (user-defined)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT t.tgname AS trigger_name, c.relname AS table_name
        FROM pg_trigger t
        JOIN pg_class c ON c.oid = t.tgrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE NOT t.tgisinternal AND n.nspname = 'public'
    LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS %I ON %I.%I', r.trigger_name, 'public', r.table_name);
    END LOOP;
END$$;

-- 2) Drop functions and procedures (your app-defined routines)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT p.proname AS name, pg_get_function_identity_arguments(p.oid) AS args
        FROM pg_proc p
        JOIN pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'public' AND p.prokind IN ('f','p') -- functions & procedures
    LOOP
        EXECUTE format('DROP FUNCTION IF EXISTS %I.%I(%s) CASCADE', 'public', r.name, r.args);
    END LOOP;
END$$;

-- 3) Drop sequences (your app sequences)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT sequence_name FROM information_schema.sequences WHERE sequence_schema = 'public'
    LOOP
        EXECUTE format('DROP SEQUENCE IF EXISTS %I.%I CASCADE', 'public', r.sequence_name);
    END LOOP;
END$$;

-- 4) Drop tables (CASCADE removes constraints and indexes)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT tablename FROM pg_tables WHERE schemaname = 'public'
    LOOP
        EXECUTE format('DROP TABLE IF EXISTS %I.%I CASCADE', 'public', r.tablename);
    END LOOP;
END$$;



-- 1) Drop triggers (user-defined)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT t.tgname AS trigger_name, c.relname AS table_name
        FROM pg_trigger t
        JOIN pg_class c ON c.oid = t.tgrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE NOT t.tgisinternal AND n.nspname = 'public'
    LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS %I ON %I.%I', r.trigger_name, 'public', r.table_name);
    END LOOP;
END$$;

-- 2) Drop functions and procedures (your app-defined routines)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT p.proname AS name, pg_get_function_identity_arguments(p.oid) AS args
        FROM pg_proc p
        JOIN pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'public' AND p.prokind IN ('f','p') -- functions & procedures
    LOOP
        EXECUTE format('DROP FUNCTION IF EXISTS %I.%I(%s) CASCADE', 'public', r.name, r.args);
    END LOOP;
END$$;

-- 3) Drop sequences (your app sequences)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT sequence_name FROM information_schema.sequences WHERE sequence_schema = 'public'
    LOOP
        EXECUTE format('DROP SEQUENCE IF EXISTS %I.%I CASCADE', 'public', r.sequence_name);
    END LOOP;
END$$;

-- 4) Drop tables (CASCADE removes constraints and indexes)
DO $$
DECLARE r RECORD;
BEGIN
    FOR r IN
        SELECT tablename FROM pg_tables WHERE schemaname = 'public'
    LOOP
        EXECUTE format('DROP TABLE IF EXISTS %I.%I CASCADE', 'public', r.tablename);
    END LOOP;
END$$;