# Mini ERP Data Integration Pipeline

A small Odoo-style ERP (FastAPI + PostgreSQL, one database per tenant, pluggable modules)
and a decoupled integration pipeline that syncs **warranty claims** from the ERP into a
separate PostgreSQL database using polling, MD5 change detection and a Redis queue.


## Architecture

```mermaid
flowchart LR
    UI[Web UI] --> ERP[ERP API :8001<br/>FastAPI]
    ERP --> PG1[(PostgreSQL<br/>tenant DB)]
    MM[middleman.py<br/>poll every 30s + MD5 hash] -- GET /warranty --> ERP
    MM -- POST + X-ERP-Signature --> RX[Receiver API :8002]
    RX -- LPUSH --> RQ[(Redis queue)]
    RQ -- BLMOVE --> W[worker.py]
    W --> EV[(shared_integration_db<br/>warranty_events: append-only raw)]
    W --> CUR[(shared_integration_db<br/>warranty_current: upsert, latest state)]
```

| Component | Role |
|---|---|
| `app/` | ERP: multi-tenant DB-per-company, dynamic module loader (contacts, employees, sales, warranty) |
| `middleman.py` | Polls ERP, fingerprints each record (MD5), pushes only new/changed ones |
| `build_api/created_api.py` | Receiver: authenticates (`X-ERP-Signature`), validates, enqueues to Redis |
| `worker.py` | Consumes the queue reliably and writes to PostgreSQL (idempotent upsert) |

## Setup

**Prerequisites:** Python 3.10+ (tested on 3.12), Docker Desktop **running**, Git.

```bash
git clone https://github.com/sapana1141/Mini-ERP-Data-Integration-Pipeline.git
cd Mini-ERP-Data-Integration-Pipeline

python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
```

Edit `.env` and **save it**: set `POSTGRES_PASSWORD`, `ERP_MASTER_PASSWORD` and `ERP_API_KEY`.
Generate the API key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Start PostgreSQL (`wal_level=logical`) and Redis. On first start, `docker/init.sql` creates
the `erp_master` and `shared_integration_db` databases:

```bash
docker compose up -d
docker ps                          # erp-postgres (healthy) and erp-redis
```

Run each in its own terminal (venv active):

```bash
uvicorn app.main:app --reload --port 8001               # 1. ERP
uvicorn build_api.created_api:app --reload --port 8002  # 2. Receiver
python worker.py                                        # 3. Worker
python middleman.py                                     # 4. Middleman
```

Create the tenant database at `http://localhost:8001/web/database/create`
(use the `ERP_MASTER_PASSWORD` from your `.env`; use the same name as `ERP_URL`'s `db=`, default `erp_system`).
Do not create it with a plain `CREATE DATABASE`: the form also creates the module tables and registers the tenant.
Until it exists, the middleman logs `ERP returned 500`.

**Check it works:** add a warranty record in the UI (or via `http://localhost:8001/docs`). Within
`POLL_INTERVAL_SECONDS` (30 s) the middleman logs `1 pushed`, the worker logs `Saved <serial>`, and the
record appears in `shared_integration_db.warranty_current`.

PostgreSQL is published on **localhost:5433** (not 5432), user `postgres`, so it does not clash with a
local PostgreSQL install; use that port in pgAdmin/psql.

Run the tests: `pytest -q`

## API endpoints

| Service | Method and path | Purpose |
|---|---|---|
| ERP :8001 | `POST /setup/create-db` | Create a tenant database (needs master password) |
| ERP :8001 | `GET /{module}/schema` | Field list used by the UI forms |
| ERP :8001 | `GET /{module}?db=<tenant>` | List records (`contacts`, `employees`, `sales`, `warranty`) |
| ERP :8001 | `POST /{module}?db=<tenant>` | Create a record |
| ERP :8001 | `PUT /warranty/{compressor_sr_no}?db=<tenant>` | Update a warranty claim |
| ERP :8001 | `DELETE /warranty/{compressor_sr_no}?db=<tenant>` | Delete a warranty claim |
| Receiver :8002 | `POST /webhook/erp-data` | Accept one record (header `X-ERP-Signature: <ERP_API_KEY>`) and queue it |
| Receiver :8002 | `GET /health` | Redis ping and queue depth |

Interactive docs: `http://localhost:8001/docs` and `http://localhost:8002/docs`.

## Reliability design

- **No lost messages:** the worker moves each message to a `processing` list (`BLMOVE`) and removes it only after the DB commit. Un-acked messages are re-queued on restart.
- **Idempotent writes:** `INSERT ... ON CONFLICT (source_key) DO UPDATE`, so duplicates and retries are harmless.
- **Poison messages:** after 3 attempts a message goes to `erp_queue:dead`.
- **Replay/audit:** `warranty_events` keeps every received payload; `warranty_current` holds the latest state.
