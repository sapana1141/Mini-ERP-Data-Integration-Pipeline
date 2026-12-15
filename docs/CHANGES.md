# Changes in this cleanup

## Security
- Removed all hard-coded credentials (DB password, master password, API token) -> `.env`
- `db` query parameter validated (blocks SQL / connection-string injection)
- Constant-time secret comparison (`hmac.compare_digest`)
- CORS restricted to explicit origins
- Mass-assignment blocked (`pick_columns`); unused `users.password` renamed `password_hash`

## Reliability / correctness
- One pooled SQLAlchemy engine per DB (was a new engine per request)
- Worker: BLMOVE ack pattern, idempotent upsert, retries, dead-letter queue, raw events table
- Middleman: request timeouts, per-record state save (atomic), delete warning
- Receiver: payload validation, `/health`
- Added `PUT` / `DELETE` for warranty (full CRUD)
- Added `created_at` / `updated_at` on `warranty_claims` (existing tenant DBs need `ALTER TABLE` or recreation)

## Developer experience
- `docker-compose.yml` (Postgres with `wal_level=logical`, Redis), `.env.example`, tests, accurate README

## Not done yet
- Real authentication (`/auth`), password hashing, per-tenant authorization
- HTML-escape values rendered in the UI (stored XSS via `innerHTML`)
- Proper HTTP status codes instead of `200 + {"error": ...}`
- Typed columns (dates / numeric) instead of all-string; foreign keys between modules
- Alembic migrations instead of `create_all`
