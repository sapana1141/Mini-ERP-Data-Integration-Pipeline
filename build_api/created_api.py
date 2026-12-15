"""Receiver API: authenticates the sender and puts the record on a Redis queue."""
import hmac
import json

import redis
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security.api_key import APIKeyHeader

from integration_config import QUEUE_NAME, REDIS_HOST, REDIS_PORT, require

app = FastAPI(title="ERP Receiver API")

API_KEY = require("ERP_API_KEY")
api_key_header = APIKeyHeader(name="X-ERP-Signature", auto_error=False)
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


async def get_api_key(key: str = Depends(api_key_header)):
    # constant-time comparison avoids timing attacks
    if key and hmac.compare_digest(key, API_KEY):
        return key
    raise HTTPException(status_code=403, detail="Access Denied")


@app.get("/health")
def health():
    r.ping()
    return {"status": "ok", "queue_depth": r.llen(QUEUE_NAME)}


@app.post("/webhook/erp-data")
async def receive_data(request: Request, _: str = Depends(get_api_key)):
    payload = await request.json()
    if not isinstance(payload, dict) or not payload.get("compressor_sr_no"):
        raise HTTPException(status_code=422, detail="compressor_sr_no is required")
    r.lpush(QUEUE_NAME, json.dumps(payload))
    return {"status": "received", "message": "Authenticated and queued"}
