from sqlalchemy import Column, Integer, String
from app.core.tenant_db import TenantBase

class Contact(TenantBase):
    __tablename__ = "contacts"


    # ✅ REQUIRED PRIMARY KEY
    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)

