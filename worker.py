"""Worker: reliably moves messages from Redis into PostgreSQL.

Reliability features (vs. a plain BRPOP):
  * BLMOVE into a *processing* list: a message is not lost if the worker crashes mid-way
  * on start-up, un-acked messages are re-queued
  * idempotent write: upsert by business key, so retries / duplicates are harmless
  * retries with back-off, then a dead-letter queue for poison messages
Writes two tables:
  warranty_events   append-only raw payloads (audit / replay)
  warranty_current  one row per compressor_sr_no, latest state (upsert)
"""
import json
import logging
import os
import time

import psycopg2
import redis
from psycopg2.extras import Json

from integration_config import (DEAD_LETTER_QUEUE, PROCESSING_QUEUE, QUEUE_NAME,
                                REDIS_HOST, REDIS_PORT, require)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("worker")

MAX_ATTEMPTS = 3

DB_PARAMS = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "dbname": os.getenv("INTEGRATION_DB", "shared_integration_db"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": require("POSTGRES_PASSWORD"),
}

DDL = """
CREATE TABLE IF NOT EXISTS warranty_events (
    event_id    BIGSERIAL PRIMARY KEY,
    source_key  TEXT NOT NULL,
    payload     JSONB NOT NULL,
    received_at TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_warranty_events_key ON warranty_events (source_key);

CREATE TABLE IF NOT EXISTS warranty_current (
    source_key    TEXT PRIMARY KEY,
    payload       JSONB NOT NULL,
    first_seen_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMP NOT NULL DEFAULT NOW()
);
"""

UPSERT = """
INSERT INTO warranty_current (source_key, payload)
VALUES (%s, %s)
ON CONFLICT (source_key) DO UPDATE
   SET payload = EXCLUDED.payload, updated_at = NOW();
"""


def connect():
    return psycopg2.connect(**DB_PARAMS)


def init_db():
    with connect() as conn, conn.cursor() as cur:
        cur.execute(DDL)
    log.info("Tables ready")


def persist(conn, data: dict) -> None:
    key = data["compressor_sr_no"]
    with conn, conn.cursor() as cur:  # one transaction: both writes or neither
        cur.execute("INSERT INTO warranty_events (source_key, payload) VALUES (%s, %s)",
                    (key, Json(data)))
        cur.execute(UPSERT, (key, Json(data)))


def requeue_unacked(r: redis.Redis) -> None:
    moved = 0
    while r.lmove(PROCESSING_QUEUE, QUEUE_NAME, src="RIGHT", dest="RIGHT"):
        moved += 1
    if moved:
        log.warning("Re-queued %d un-acked message(s) from a previous run", moved)


def handle(r: redis.Redis, raw: str) -> None:
    try:
        data = json.loads(raw)
        if not data.get("compressor_sr_no"):
            raise ValueError("missing compressor_sr_no")
    except Exception as exc:
        log.error("Bad message -> dead letter: %s", exc)
        r.lpush(DEAD_LETTER_QUEUE, raw)
        r.lrem(PROCESSING_QUEUE, 1, raw)
        return

    for attempt in range(1, MAX_ATTEMPTS + 1):
        conn = None
        try:
            conn = connect()
            persist(conn, data)
            r.lrem(PROCESSING_QUEUE, 1, raw)  # ack only after a successful commit
            log.info("Saved %s", data["compressor_sr_no"])
            return
        except Exception as exc:
            log.warning("Attempt %d/%d failed for %s: %s",
                        attempt, MAX_ATTEMPTS, data.get("compressor_sr_no"), exc)
            time.sleep(2 ** attempt)
        finally:
            if conn:
                conn.close()

    log.error("Giving up on %s -> dead letter", data.get("compressor_sr_no"))
    r.lpush(DEAD_LETTER_QUEUE, raw)
    r.lrem(PROCESSING_QUEUE, 1, raw)


def main() -> None:
    # socket_timeout must exceed the BLMOVE block time below (redis-py 8 defaults it to 5s)
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True, socket_timeout=15)
    init_db()
    requeue_unacked(r)
    log.info("Worker waiting for messages on '%s'", QUEUE_NAME)
    while True:
        # Producer uses LPUSH (head); we take from the tail => FIFO.
        raw = r.blmove(QUEUE_NAME, PROCESSING_QUEUE, 5, src="RIGHT", dest="LEFT")
        if raw is None:
            continue
        handle(r, raw)


if __name__ == "__main__":
    main()
