from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.db_dependency import get_db
from app.core.utils import pick_columns
from .model import Contact
from fastapi import Query

router = APIRouter(prefix="/contacts", tags=["Contacts"])


#  SCHEMA (for dynamic UI)
@router.get("/schema")
def get_schema():
    return {
        "fields": [c.name for c in Contact.__table__.columns if c.name != "id"]
    }

#  GET ALL CONTACTS
@router.get("")
def get_contacts(db: str = Query(...), session: Session = Depends(get_db)):
    records = session.query(Contact).all()
    return [
        {column.name: getattr(row, column.name) for column in row.__table__.columns}
        for row in records
    ]

#  CREATE CONTACT
@router.post("")
def create_contact(data: dict,db: str = Query(...), session: Session = Depends(get_db)):

    if not data.get("email"):
        return {"error": "Email is required"}
    if not data.get("name"):
        return {"error": "Name is required"}

    try:
        new = Contact(**pick_columns(Contact, data))
        session.add(new)
        session.commit()

        return {"message": "Contact created"}

    except Exception:
        session.rollback()
        return {"error": "Email already exists"}



