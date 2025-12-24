from src.utils.secrets import get_secret
import psycopg2
import os

def get_connection():
    """
    Connect to RDS using credentials fetched from AWS Secrets Manager.
    """
    secret_name = os.environ.get("SECRET_VALUE")
    region_name = os.environ.get("REGION")
    creds = get_secret(secret_name,region_name)
    return psycopg2.connect(
        dbname=creds["database"],
        user=creds["username"],
        password=creds["password"],
        host=creds["host"],
        port=creds["port"]
    )


def execute_query(query, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            if cur.description:
                rows = cur.fetchall()
                colnames = [d.name for d in cur.description]
                conn.commit()
                return [dict(zip(colnames, row)) for row in rows]  # <--                return [dict(zip(colnames, row)) for row in rows]  # <-- return dicts!
            return None
    finally:
        conn.close()