from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request

class DBMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
    
        db_name = request.query_params.get("db")

        if not db_name:
            request.state.db_name = None
        else:
            request.state.db_name = db_name

        response = await call_next(request)
        return response

