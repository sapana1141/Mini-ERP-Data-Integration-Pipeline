from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import MASTER_DB_URL

# Master DB Base
MasterBase = declarative_base()
engine = create_engine(MASTER_DB_URL)
SessionLocal = sessionmaker(bind=engine)

# Base = declarative_base()