from sqlalchemy import Column, Integer, String
from app.core.tenant_db import TenantBase

class Sale(TenantBase):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)

    sale_id = Column(String, unique=True, nullable=False)  #  REQUIRED + UNIQUE
    customer_name = Column(String, nullable=False)
    amount = Column(String)