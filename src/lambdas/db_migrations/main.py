import os
import re
from src.utils.database_connection import get_connection_env

def lambda_handler(event, context):
    conn = get_connection_env()
    cur = conn.cursor()

    try:
        # 1. Run schema file (split by semicolons safely)
        schema_commands = get_sql_commands("schemas")
        for command in schema_commands:
            cur.execute(command)
        conn.commit()

        # 2. Run procedures/triggers file (execute whole block)
        run_sql_file(conn, "procedures")

        message = "Schema and procedures executed successfully"
    except Exception as e:
        conn.rollback()
        message = f"Error executing SQL commands: {e}"
    finally:
        cur.close()
        conn.close()
    return {
        "status": "success" if "successfully" in message else "error",
        "message": message,
    }


def get_sql_commands(filename: str) -> list[str]:
    """
    Read a .sql file, strip comments, and split into individual commands.
    Supports '-- inline comments' and '/* block comments */'.
    Intended for schema files only.
    """
    sql_path = os.path.join(
        os.path.dirname(__file__),
        "../../queries/ddl",
        f"{filename}.sql",
    )

    with open(sql_path, "r", encoding="utf-8") as file:
        sql_content = file.read()

    # Remove single-line comments
    lines = []
    for line in sql_content.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            continue
        lines.append(line)

    sql_no_single_comments = "\n".join(lines)

    # Remove block comments
    sql_clean = re.sub(
        r"/\*.*?\*/",
        "",
        sql_no_single_comments,
        flags=re.DOTALL,
    )

    # Split into commands by semicolon
    commands = [
        cmd.strip()
        for cmd in sql_clean.split(";")
        if cmd.strip()
    ]

    return commands


def run_sql_file(conn, filename: str):
    """
    Execute an entire SQL file as one block.
    Intended for procedures/triggers files where splitting on semicolons
    would break PL/pgSQL function bodies.
    """
    sql_path = os.path.join(
        os.path.dirname(__file__),
        "../../queries/ddl",
        f"{filename}.sql",
    )

    with open(sql_path, "r", encoding="utf-8") as file:
        sql_content = file.read()

    cur = conn.cursor()
    cur.execute(sql_content)
    conn.commit()
    cur.close()

if __name__ == "__main__":
    result=lambda_handler({}, {})
    print(result)
