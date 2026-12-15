import importlib
import pkgutil

import app.modules as modules_pkg
from app.core.engines import get_engine
from app.core.tenant_db import TenantBase


def init_tenant_db(db_name: str):
    engine = get_engine(db_name)

    for _, module_name, _ in pkgutil.iter_modules(modules_pkg.__path__):
        try:
            importlib.import_module(f"app.modules.{module_name}.model")
        except Exception as e:
            print(f"Error loading model {module_name}: {e}")

    TenantBase.metadata.create_all(bind=engine)
