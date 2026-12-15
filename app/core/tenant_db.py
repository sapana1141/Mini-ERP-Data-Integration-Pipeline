from sqlalchemy.orm import declarative_base

from app.core.engines import get_session_factory

# Tenant DB base (separate from the master DB base)
TenantBase = declarative_base()


def get_tenant_session(db_name: str):
    return get_session_factory(db_name)()
