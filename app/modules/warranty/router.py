from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db_dependency import get_db
from app.core.utils import pick_columns
from app.modules.warranty.model import WarrantyClaim

router = APIRouter(prefix="/warranty", tags=["Warranty"])

SCHEMA_FIELDS = [
    "date", "dealer_name", "exp_domastic", "customer_name", "model",
    "compressor_sr_no", "frr_no", "frr_dt", "fsr_no", "fsr_dt",
    "nature_of_complaint", "disp_date", "comm_date", "runhrs", "rpm",
    "application_market_segment", "period_dd_to_dc_in_months",
    "fsr_site_observations", "cyl_number_details_if_any", "open_close",
    "spares_part_replaced", "row_hash_id",
]


def _row_to_dict(row):
    out = {}
    for c in row.__table__.columns:
        value = getattr(row, c.name)
        out[c.name] = value.isoformat() if hasattr(value, "isoformat") else value
    return out


@router.get("/schema")
def get_schema():
    return {"fields": SCHEMA_FIELDS}


@router.post("")
def create_warranty(data: dict, db: str = Query(...), session: Session = Depends(get_db)):
    if not data.get("compressor_sr_no"):
        return {"error": "Compressor SR No is required"}
    if not data.get("customer_name"):
        return {"error": "Customer Name is required"}

    try:
        session.add(WarrantyClaim(**pick_columns(WarrantyClaim, data)))
        session.commit()
        return {"message": "Warranty record added"}
    except Exception:
        session.rollback()
        return {"error": "Duplicate or invalid data"}


@router.get("")
def get_warranty(db: str = Query(...), session: Session = Depends(get_db)):
    return [_row_to_dict(r) for r in session.query(WarrantyClaim).order_by(WarrantyClaim.id).all()]


# NEW: update and delete, so the ERP can generate real UPDATE/DELETE changes.
# Full CRUD: the sync pipeline sees real updates, and deletes are detectable.
@router.put("/{compressor_sr_no}")
def update_warranty(compressor_sr_no: str, data: dict,
                    db: str = Query(...), session: Session = Depends(get_db)):
    row = session.query(WarrantyClaim).filter_by(compressor_sr_no=compressor_sr_no).first()
    if not row:
        return {"error": "Record not found"}
    changes = pick_columns(WarrantyClaim, data)
    changes.pop("compressor_sr_no", None)  # business key is immutable
    try:
        for k, v in changes.items():
            setattr(row, k, v)
        session.commit()
        return {"message": "Warranty record updated"}
    except Exception:
        session.rollback()
        return {"error": "Invalid data"}


@router.delete("/{compressor_sr_no}")
def delete_warranty(compressor_sr_no: str, db: str = Query(...), session: Session = Depends(get_db)):
    row = session.query(WarrantyClaim).filter_by(compressor_sr_no=compressor_sr_no).first()
    if not row:
        return {"error": "Record not found"}
    session.delete(row)
    session.commit()
    return {"message": "Warranty record deleted"}
