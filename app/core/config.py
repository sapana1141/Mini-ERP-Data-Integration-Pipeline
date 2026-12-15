"""Central configuration. All secrets come from environment variables (.env)."""
import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable {name}. "
            "Copy .env.example to .env and set it."
        )
    return value


POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = _require("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

MASTER_DB = os.getenv("MASTER_DB", "erp_master")
MASTER_PASSWORD = _require("ERP_MASTER_PASSWORD")


def db_url(db_name: str) -> str:
    """Build a SQLAlchemy URL for a database (password is URL-encoded)."""
    return (
        f"postgresql+psycopg2://{quote_plus(POSTGRES_USER)}:{quote_plus(POSTGRES_PASSWORD)}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{db_name}"
    )


MASTER_DB_URL = db_url(MASTER_DB)
# Maintenance connection (no tenant DB) used to CREATE DATABASE.
POSTGRES_URL = db_url("postgres")
