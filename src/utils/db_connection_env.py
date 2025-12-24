from src.utils.secrets import get_secret
import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_connection():
    """
    Connect to RDS using environment variables.
    Environment variables must be set in .env or system environment.
    """
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        port=os.environ["DB_PORT"]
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
                return [dict(zip(colnames, row)) for row in rows]  
            return None
    finally:
        conn.close()