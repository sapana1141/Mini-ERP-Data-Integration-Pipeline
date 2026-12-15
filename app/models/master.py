
# app/core/models/master.py

from sqlalchemy import Column, Integer, String
from app.core.master_db import MasterBase


class DatabaseRegistry(MasterBase):
    __tablename__ = "databases"

    id = Column(Integer, primary_key=True)
    db_name = Column(String, unique=True)
    admin_email = Column(String)