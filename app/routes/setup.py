import hmac

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, text

from app.core.config import MASTER_PASSWORD, POSTGRES_URL
from app.core.master_db import SessionLocal
from app.core.validators import validate_db_name
from app.models.master import DatabaseRegistry
from app.services.db_service import create_database
from app.services.tenant_service import init_tenant_db

router = APIRouter(prefix="/setup")


class CreateDBRequest(BaseModel):
    master_password: str
    db_name: str
    email: str
    password: str


@router.post("/create-db")
def create_db(data: CreateDBRequest):
    # constant-time comparison; password comes from the environment, not the code
    if not hmac.compare_digest(data.master_password, MASTER_PASSWORD):
        raise HTTPException(status_code=403, detail="Access Denied")

    try:
        validate_db_name(data.db_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    admin_engine = create_engine(POSTGRES_URL)
    try:
        with admin_engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": data.db_name},
            ).fetchone()
    finally:
        admin_engine.dispose()
    if exists:
        raise HTTPException(status_code=400, detail="Database already exists")

    try:
        create_database(data.db_name)
        init_tenant_db(data.db_name)

        session = SessionLocal()
        try:
            session.add(DatabaseRegistry(db_name=data.db_name, admin_email=data.email))
            session.commit()
        finally:
            session.close()
        return {"message": "Database created successfully"}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Could not create database")
