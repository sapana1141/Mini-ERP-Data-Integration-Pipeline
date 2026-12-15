from fastapi import HTTPException, Request

from app.core.engines import get_session_factory
from app.core.validators import validate_db_name


def get_db(request: Request):
    db_name = request.query_params.get("db")
    if not db_name:
        raise HTTPException(status_code=400, detail="Database not selected")
    try:
        validate_db_name(db_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    db = get_session_factory(db_name)()
    try:
        yield db
    finally:
        db.close()
