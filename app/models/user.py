from sqlalchemy import Column, Integer, String
from app.core.master_db import MasterBase

class User(MasterBase):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String)
    password_hash = Column(String)  # store a bcrypt/argon2 hash, never plaintext