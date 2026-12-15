from sqlalchemy import Column, Integer, String
from app.core.tenant_db import TenantBase

class Employee(TenantBase):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)

    employee_id = Column(String, unique=True, nullable=False)  # ✅ REQUIRED + UNIQUE
    name = Column(String, nullable=False)
    email = Column(String, unique=True)