def pick_columns(model, data: dict) -> dict:
    """Keep only real, client-settable columns (blocks mass-assignment of id etc.)."""
    allowed = {
        c.name
        for c in model.__table__.columns
        if c.name not in {"id", "created_at", "updated_at"}
    }
    return {k: v for k, v in data.items() if k in allowed}
