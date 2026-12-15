from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db_dependency import get_db
from app.core.utils import pick_columns
from .model import Employee
from fastapi import Query

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.get("/schema")
def get_schema():
    return {
        "fields": [
            "employee_id",
            "name",
            "email"
        ]
    }


@router.get("")
def get_all(db: str = Query(...), session: Session = Depends(get_db)):
    return session.query(Employee).all()


@router.post("")
def create_employee(data: dict, db: str = Query(...), session: Session = Depends(get_db)):

    # VALIDATION
    if not data.get("employee_id"):
        return {"error": "Employee ID is required"}

    if not data.get("name"):
        return {"error": "Name is required"}

    try:
        new = Employee(**pick_columns(Employee, data))
        session.add(new)
        session.commit()

        return {"message": "Employee created"}

    except Exception:
        session.rollback()
        return {"error": "Employee ID or Email already exists"}