from sqlalchemy import create_engine, text

from app.core.config import POSTGRES_URL
from app.core.validators import validate_db_name


def create_database(db_name: str):
    validate_db_name(db_name)  # identifier cannot be bound as a parameter, so validate strictly
    engine = create_engine(POSTGRES_URL)
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
        conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    engine.dispose()
