"""One cached SQLAlchemy engine (with a connection pool) per database.

The original code created a new engine on every request, which leaks connections.
"""
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import db_url
from app.core.validators import validate_db_name


@lru_cache(maxsize=64)
def get_engine(db_name: str):
    validate_db_name(db_name)
    return create_engine(db_url(db_name), pool_pre_ping=True, pool_size=5, max_overflow=5)


def get_session_factory(db_name: str):
    return sessionmaker(bind=get_engine(db_name), autoflush=False)
