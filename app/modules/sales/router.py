from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db_dependency import get_db
from app.core.utils import pick_columns
from .model import Sale
from fastapi import Query

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.get("/schema")
def get_schema():
    return {
        "fields": [
            "sale_id",
            "customer_name",
            "amount"
        ]
    }


@router.get("")
def get_all( db: str = Query(...),session: Session = Depends(get_db)):
    return session.query(Sale).all()


@router.post("")
def create_sale(data: dict, db: str = Query(...), session: Session = Depends(get_db)):

    #  VALIDATION
    if not data.get("sale_id"):
        return {"error": "Sale ID is required"}

    if not data.get("customer_name"):
        return {"error": "Customer Name is required"}

    try:
        new = Sale(**pick_columns(Sale, data))
        session.add(new)
        session.commit()

        return {"message": "Sale created"}

    except Exception:
        session.rollback()
        return {"error": "Sale ID already exists"}