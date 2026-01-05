import os
import re
from src.utils.db_connection_env import get_connection
import pandas as pd
from psycopg2.extras import execute_values

def lambda_handler(event=None, context=None):
    print("Starting SQL execution process...")

    conn = get_connection()
    cur = conn.cursor()

    clean_db = True
    schema_files = ["schema","indexes","views"]
    alter_files = []
    procedure_files = ["procedures"]
    seed_files = ["seedData"]
    load_products_list = True

    # clean_db = False
    # schema_files = ["views"]
    # alter_files = []
    # procedure_files = []
    # seed_files = []
    # load_products_list = False

    try:

        if clean_db:
            print(f"Removing tables, indexes, procedures, triggers and all")
            run_sql_block(conn, "clean_db")
        # 1. Run schema files
        for file in schema_files:
            print(f"Running schema file: {file}.sql")
            run_schema_file(conn, file)

        # 2. Run alter schema files
        for file in alter_files:
            print(f"Running alter schema file: {file}.sql")
            run_schema_file(conn, file)

        # 3. Run procedures/triggers
        for file in procedure_files:
            print(f"Running procedures file: {file}.sql")
            run_sql_block(conn, file)
       
        if load_products_list:
            print("Running product list import")
            load_product_hierarchy("product_list")

        # 4. Run seed data
        for file in seed_files:
            print(f"Running seed data file: {file}.sql")
            run_schema_file(conn, file)

        message = "Schema, alters, procedures, and seed data executed successfully"
        print(message)

    except Exception as e:
        conn.rollback()
        message = f"Error executing SQL commands: {e}"
        print(message)

    finally:
        cur.close()
        conn.close()
        print("Database connection closed.")

    return {
        "status": "success" if "successfully" in message else "error",
        "message": message
    }


def run_schema_file(conn, filename: str):
    print(f"Processing schema-like file: {filename}.sql")

    sql_path = os.path.join(
        os.path.dirname(__file__),
        "../../queries/ddl",
        f"{filename}.sql"
    )

    with open(sql_path, "r", encoding="utf-8") as file:
        sql_content = file.read()

    commands = clean_and_split_sql(sql_content)

    cur = conn.cursor()
    for cmd in commands:
        print(f"Executing command: {cmd[:60]}...")
        cur.execute(cmd)
    conn.commit()
    cur.close()

    print(f"Completed: {filename}.sql")


def run_sql_block(conn, filename: str):
    print(f"Processing block SQL file: {filename}.sql")

    sql_path = os.path.join(
        os.path.dirname(__file__),
        "../../queries/ddl",
        f"{filename}.sql"
    )

    with open(sql_path, "r", encoding="utf-8") as file:
        sql_content = file.read()

    cur = conn.cursor()
    cur.execute(sql_content)
    conn.commit()
    cur.close()

    print(f"Completed block execution: {filename}.sql")


def clean_and_split_sql(sql_content: str) -> list[str]:
    print("Cleaning SQL content...")

    # Remove single-line comments
    lines = [
        line for line in sql_content.splitlines()
        if not line.strip().startswith("--")
    ]
    sql_no_single = "\n".join(lines)

    # Remove block comments
    sql_clean = re.sub(r"/\*.*?\*/", "", sql_no_single, flags=re.DOTALL)

    # Split by semicolon
    commands = [cmd.strip() for cmd in sql_clean.split(";") if cmd.strip()]

    print(f"Found {len(commands)} SQL commands.")
    return commands


def load_product_hierarchy(filename):
    xlsx_path = os.path.join(
        os.path.dirname(__file__),
        "../../queries/data",
        f"{filename}.xlsx"
    )

    print(f"Loading Excel file from: {xlsx_path}")
    df = pd.read_excel(
        xlsx_path,
        keep_default_na=False,
        na_values=[]
    )

    if df.shape[1] < 4:
        raise ValueError("Excel must contain at least 4 columns (Franchise, TA, Brand, Product)")

    df = df.iloc[:, :4]
    df.columns = ["franchise", "ta", "brand", "product"]

    conn = get_connection()
    cur = conn.cursor()

    abbr = lambda s: (s.split()[0][:2] if len(s.split())==1 else ''.join(w[0] for w in s.split()[:2])).upper()

    try:
        franchises = df["franchise"].unique()

        execute_values(
            cur,
            """
            INSERT INTO franchises (franchise_name, franchise_code)
            VALUES %s
            ON CONFLICT (franchise_name) DO NOTHING
            """,
            [(f, abbr(f)) for f in franchises]
        )
        conn.commit()

        cur.execute("SELECT franchise_id, franchise_name FROM franchises")
        franchise_map = {name: fid for fid, name in cur.fetchall()}

        ta_rows = []
        for _, row in df.iterrows():
            ta_rows.append((row["ta"], franchise_map[row["franchise"]]))

        execute_values(
            cur,
            """
            INSERT INTO therapeutic_areas (ta_name, franchise_id)
            VALUES %s
            ON CONFLICT (ta_name) DO NOTHING
            """,
            list(set(ta_rows))
        )
        conn.commit()

        cur.execute("SELECT ta_id, ta_name FROM therapeutic_areas")
        ta_map = {name: tid for tid, name in cur.fetchall()}

        brand_rows = []
        for _, row in df.iterrows():
            brand_rows.append((row["brand"], ta_map[row["ta"]]))

        execute_values(
            cur,
            """
            INSERT INTO brands (brand_name, ta_id)
            VALUES %s
            ON CONFLICT (brand_name) DO NOTHING
            """,
            list(set(brand_rows))
        )
        conn.commit()

        cur.execute("SELECT brand_id, brand_name FROM brands")
        brand_map = {name: bid for bid, name in cur.fetchall()}

        product_rows = []
        for _, row in df.iterrows():
            product_rows.append((row["product"], None, brand_map[row["brand"]]))

        execute_values(
            cur,
            """
            INSERT INTO products (product_name, product_type, brand_id)
            VALUES %s
            ON CONFLICT (product_name) DO NOTHING
            """,
            list(set(product_rows))
        )
        conn.commit()

        print("Data inserted successfully.")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    print("Running SQL executor locally...")
    result = lambda_handler()
    print("Result:", result)