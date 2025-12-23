import os

from dotenv import load_dotenv


def load_local_env():
    load_dotenv()  # loads from .env file

    os.environ["DB_HOST"] = os.getenv("DB_HOST")
    os.environ["DB_NAME"] = os.getenv("DB_NAME")
    os.environ["DB_USER"] = os.getenv("DB_USER")
    os.environ["DB_PASSWORD"] = os.getenv("DB_PASSWORD")
    os.environ["DB_PORT"] = os.getenv("DB_PORT", "5432")
