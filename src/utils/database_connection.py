# import os
# import psycopg2
# from dotenv import load_dotenv

# from src.helpers.errors import database_error

# # Load environment variables from .env
# load_dotenv()


# def get_connection():
#     try:
#         return psycopg2.connect(
#             host=os.environ["DB_HOST"],
#             dbname=os.environ["DB_NAME"],
#             user=os.environ["DB_USER"],
#             password=os.environ["DB_PASSWORD"],
#             port=os.environ["DB_PORT"],
#         )
#     except Exception as exc:
#         raise database_error("Database connection failed", details=str(exc)) from exc


# def execute_query(query, params=None):
#     conn = get_connection()
#     try:
#         with conn:
#             with conn.cursor() as cur:
#                 cur.execute(query, params)

#                 if cur.description:
#                     rows = cur.fetchall()
#                     colnames = [desc.name for desc in cur.description]
#                     return [dict(zip(colnames, row)) for row in rows]
#                 return None
#     except Exception as exc:
#         conn.rollback()
#         raise database_error("Database query failed", details=str(exc)) from exc
#     finally:
#         conn.close()











# new 
# from src.utils.secrets import get_secret
import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_connection_env():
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


def get_connection():
    """
    Connect to RDS using credentials fetched from AWS Secrets Manager.
    """
    secret_name = os.environ.get("SECRET_NAME_RDS")
    print("check the secretname",secret_name)

    region_name = os.environ.get("AWS_REGION_RDS")
    print("check the region_name",region_name)

    creds = get_secret(secret_name,region_name)
    return psycopg2.connect(
        dbname=creds["database"],
        user=creds["username"],
        password=creds["password"],
        host=creds["host"],
        port=creds["port"]
    )


# def execute_query(query, params=None):
#     conn = get_connection()
#     try:
#         with conn.cursor() as cur:
#             cur.execute(query, params)
#             if cur.description:
#                 rows = cur.fetchall()
#                 colnames = [d.name for d in cur.description]
#                 conn.commit()
#                 return [dict(zip(colnames, row)) for row in rows]  # <--                return [dict(zip(colnames, row)) for row in rows]  # <-- return dicts!
#             return None
#     finally:
#         conn.close()


def execute_query_env(query, params=None):
    conn = get_connection_env()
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


     