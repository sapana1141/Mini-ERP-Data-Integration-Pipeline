"""Kept for backward compatibility; delegates to the shared engine cache."""
from app.core.tenant_db import get_tenant_session


def get_db_session(db_name: str):
    return get_tenant_session(db_name)
