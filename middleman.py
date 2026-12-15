"""Middleman: polls the ERP, detects changed records with an MD5 fingerprint,
and pushes only new/changed records to the receiver API.

Known limits (documented on purpose):
  * polling = latency up to POLL_INTERVAL_SECONDS and a full table read every cycle
  * hard deletes are invisible (a deleted row simply stops appearing)
  * changes between two polls are collapsed into the last state
"""
import hashlib
import json
import logging
import os
import time

import requests

from integration_config import require

os.environ.setdefault("no_proxy", "localhost,127.0.0.1")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("middleman")

ERP_URL = os.getenv("ERP_URL", "http://127.0.0.1:8001/warranty?db=erp_system")
RECEIVER_API_URL = os.getenv("RECEIVER_API_URL", "http://127.0.0.1:8002/webhook/erp-data")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL_SECONDS", "30"))
STATE_FILE = os.getenv("STATE_FILE", "sync_state.json")
KEY_FIELD = "compressor_sr_no"


def get_hash(record: dict) -> str:
    """Stable fingerprint of a record (key order does not matter)."""
    encoded = json.dumps(record, sort_keys=True, default=str).encode()
    return hashlib.md5(encoded).hexdigest()  # change detection only, not security


def load_state() -> dict:
    try:
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_state(state: dict) -> None:
    """Write atomically so a crash cannot leave a half-written state file."""
    tmp = f"{STATE_FILE}.tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, STATE_FILE)


def run_sync(session: requests.Session, api_key: str) -> None:
    state = load_state()
    resp = session.get(ERP_URL, timeout=10)
    if resp.status_code != 200:
        log.error("ERP returned %s", resp.status_code)
        return

    records = resp.json()
    seen = set()
    pushed = 0

    for record in records:
        key = record.get(KEY_FIELD)
        if not key:
            log.warning("Skipping record without %s", KEY_FIELD)
            continue
        seen.add(key)
        digest = get_hash(record)
        if state.get(key) == digest:
            continue

        r = session.post(
            RECEIVER_API_URL, json=record,
            headers={"X-ERP-Signature": api_key}, timeout=10,
        )
        if r.status_code == 200:
            state[key] = digest
            save_state(state)  # persist after every success: a crash never re-sends everything
            pushed += 1
        else:
            log.error("Push failed for %s: %s %s", key, r.status_code, r.text[:200])

    missing = set(state) - seen
    if missing:
        # We can only *notice* deletes, not propagate them.
        log.warning("%d record(s) disappeared from ERP (hard delete?) - not propagated: %s",
                    len(missing), sorted(missing)[:5])

    log.info("Sync complete: %d pushed, %d unchanged", pushed, len(seen) - pushed)


if __name__ == "__main__":
    api_key = require("ERP_API_KEY")
    with requests.Session() as session:
        while True:
            try:
                run_sync(session, api_key)
            except Exception:
                log.exception("Sync cycle failed; will retry")
            time.sleep(POLL_INTERVAL)
