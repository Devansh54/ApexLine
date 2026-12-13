# ApexLine: Deployment, Operations and Verification Guide (P5)

**Deployment status:** **VERIFIED LIVE ON `main`.** Public Render web service (`https://apexline-zjlr.onrender.com`, branch switched to `main` per project owner following PR #5 merge `bda5c8c`) returns `HTTP 200` `ok` on `/_stcore/health`, connects to hosted **Neon PostgreSQL 18.7** (`Apexline`, `production` branch, AWS US East), displays the updated `"served from PostgreSQL"` methodology footer, and renders all 5 pages cleanly. Local Docker Compose (PostgreSQL 16) and Linux native PostgreSQL 16 setups are also verified. *(Note: an earlier check probed the misspelled `apexline-zj1r.onrender.com` URL and hit Render `404 no-server`; the live URL uses letters `zjlr`.)*
**Last updated:** 2026-12-13

## 1. Verification status (read this first)
| Class | Meaning |
|---|---|
| **A. Native** | Verified by Harsh's QA run on Linux with **native PostgreSQL 16** (no Docker) |
| **B. Reported** | Reported earlier from Devansh's Windows Docker setup; not reproduced by the QA run |
| **C. Docker (Devansh)** | Verified by Devansh's fresh-clone Docker Compose run on Windows 11 (`docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`) |
| **D. Pending: humans** | Human UAT (`docs/qa/UAT_REVIEWER_PACK.md`) |
| **E. Blocked** | Needs infrastructure that does not exist yet |

| Area | Class | Detail |
|---|---|---|
| Schema, load, views, 77–78 tests, app pages, Chrome & performance | A / C | `docs/qa/E2E_AND_UAT_REPORT.md` sections 8–12; `docs/qa/FINAL_ACCEPTANCE_REPORT.md`; `assets/screenshots/redesign-qa/` (`d013027`) |
| Fresh clone loaded into disposable Docker PostgreSQL 16 | C | Pipeline twice, 16/16 verifier checks, `77/77` tests twice on `efc7957` and `78/78` tests on redesign `d013027`, restart/outage/persistence verified |
| Reproducible dependency set (`constraints.txt` + direct `Pillow`) | C | Clean venv `pip install -r requirements.txt -c constraints.txt`, `pip check` (`0` broken), Python 3.12 `pip-audit` (`0` CVEs), `78/78` tests (`DEF-007`) |
| Fresh clone of `main` plus the P5 changes loaded into Linux native PostgreSQL 16 | A | Pipeline twice, 16/16 verifier checks, 67 of 67 tests (before `DEF-005` regression addition) |
| Read-only database role runs all pages; `.streamlit/secrets.toml.example` & secrets check | A | Section 6 (tested natively with git-ignored `.streamlit/secrets.toml`) |
| `docker-compose.yml` + disposable override (`apexline-postgres-final-qa`, `127.0.0.1:5543`) | C | Validated with `docker compose config --quiet`, `--wait` health check, restart, outage recovery, volume persistence |
| Windows real-time headshot host reachability (`media.formula1.com`) | C | `20/20` non-null driver headshots returned HTTP 200 (`#43` Colapinto has no URL) |

## 2. Environment variables
Copy `.env.example` to `.env` (git-ignored, never commit it). The application reads `.env` and then the process environment (`src/config.py`).

| Variable | Used by | Required | Default | Notes |
|---|---|---|---|---|
| `DATABASE_URL` | App, pipeline, tests | One of `DATABASE_URL` or `DB_USER` + `DB_PASSWORD` | none | `postgresql+psycopg://user:password@host:port/dbname`. Takes precedence over the `DB_*` fields. URL-encode special characters in the password |
| `DB_HOST` | App fallback | No | `127.0.0.1` | Used only when `DATABASE_URL` is empty |
| `DB_PORT` | **Compose host port**, app fallback | No | `5433` | Must equal the port in `DATABASE_URL` or the app will not connect to the container |
| `DB_NAME` | Compose, app fallback | No | `apexline` | Integration tests require `apexline` |
| `DB_USER` | Compose, app fallback | No | `apexline_user` | |
| `DB_PASSWORD` | Compose (required), app fallback | Yes for Compose | none | Compose refuses to start without it |
| `OPENF1_BASE_URL`, `OPENF1_TARGET_YEAR`, `REQUEST_DELAY_SECONDS`, `REQUEST_TIMEOUT_SECONDS`, `OPENF1_MAX_RETRIES`, `OPENF1_BACKOFF_BASE_SECONDS` | Extractor only | No | See `.env.example` | Not needed when the supplied raw snapshots are used |
| `RAW_DATA_DIR`, `PROCESSED_DATA_DIR` | Extractor, pipeline | No | `data/raw`, `data/processed` | Both are git-ignored |
| `LOG_LEVEL` | All | No | `INFO` | |

Common mistake: the password is stored twice (`DB_PASSWORD` and inside `DATABASE_URL`) and the port twice (`DB_PORT` and inside `DATABASE_URL`). Keep each pair identical.

## 3. Startup, shutdown and recovery

### 3.1 With Docker Compose (verified on Windows 11 fresh clone, Class C)
```powershell
Copy-Item .env.example .env        # then set DB_PASSWORD and the matching DATABASE_URL
docker compose up -d --wait        # PostgreSQL 16; returns when the container is healthy
python -m pip install -r requirements.txt -c constraints.txt
python -m src.database.pipeline    # schema + load + SQL views; repeatable
python scripts/verify_2025_load.py # read-only count and view check
python -m streamlit run app/main.py
```
Linux/macOS: use `cp .env.example .env` and `source .venv/bin/activate` where relevant.

### 3.2 With native PostgreSQL 16 (verified, class A)
Create a database named `apexline` and a user, set `DATABASE_URL` in `.env`, then run the same `pip install`, pipeline, verifier and Streamlit commands. The exact commands used in QA are in `E2E_AND_UAT_REPORT.md` section 9.2.

### 3.3 Loading data
The raw 2025 snapshots are not in Git. Either extract the supplied archive into `data/raw/` (so that `data/raw/year=2025/` exists, 125 files) or run `python -m src.ingestion.extractor` to download them (needs OpenF1 access, about 2.1 s per request).

### 3.4 Stop, restart, recover
| Action | Command |
|---|---|
| Stop the app | `Ctrl+C` in the Streamlit window |
| Restart the app | Run the Streamlit command again |
| Stop the database, keep data | `docker compose down` (no `-v`) |
| Restart the database | `docker compose restart postgres` |
| Reload data | `python -m src.database.pipeline` (idempotent) |
| Stale charts | Click **Refresh Cached Data** in the sidebar |
| Roll back the application | Check out the last verified commit and restart Streamlit |
| Back up before reloading | `docker exec <container> pg_dump -U apexline_user -Fc apexline > apexline.dump` |

**Danger:** `docker compose down -v` deletes the named data volume.

### 3.5 Entry commands
Both `streamlit run app/main.py` and `python -m streamlit run app/main.py` work from the repository root (`DEF-010` resolved via idempotent project-root `sys.path` insertion in `app/main.py`).

## 4. Health checks
| Check | How | Expected | Class |
|---|---|---|---|
| Streamlit is serving | `GET http://<host>:<port>/_stcore/health` | `200`, body `ok` (does **not** test the database) | A / C |
| App can reach the database | Sidebar badge | "Database connected: apexline"; otherwise "Database unavailable" | A / C |
| Container health | Compose healthcheck `pg_isready -U $POSTGRES_USER -d $POSTGRES_DB` every 5 s, 10 retries, 10 s start period | `docker compose ps` shows `healthy` | C (verified on disposable Docker stack) |
| Data is complete | `python scripts/verify_2025_load.py` (read-only) | 16 checks PASS, exit 0 | A / C |
| Full regression | `python -m pytest` | **78 passed** (`0` failed, `0` skipped) on `d013027` (`77 passed` twice on earlier P5 `efc7957` baseline) | C (verified on disposable PG16 `5543`) |

## 5. Local security
- PostgreSQL is bound to `127.0.0.1` only (`127.0.0.1:${DB_PORT}:5432`); do not expose it publicly.
- `.env`, `data/raw/`, `data/processed/` and `.streamlit/secrets.toml` are git-ignored. Never commit credentials.
- The application shows a generic error message when the database is unreachable, without credentials (checked in the browser).

## 6. Hosted deployment configuration (Render + Neon PostgreSQL 18.7)

### 6.1 Target production architecture (clearly distinguished from local Docker PG16)
- **Web Host:** Render web service `ApexLine` (`https://apexline-zjlr.onrender.com`), Free instance (note: cold starts spin down after inactivity and take ~30–60 s on initial request).
- **Managed Database:** Hosted **Neon PostgreSQL 18.7** (project `ApexLine`, branch `production`, database `Apexline`, AWS US East — distinct from local Docker QA **PostgreSQL 16**). Do **not** run destructive integration/ETL tests against Neon; use a pooled connection string with `?sslmode=require` for the web runtime under the read-only `apexline_app` role (`SELECT = True`, `INSERT/UPDATE/DELETE = False`).

### 6.2 Render web service settings
| Setting | Value |
|---|---|
| Service name & URL | `ApexLine` (`https://apexline-zjlr.onrender.com`) |
| Repository and branch | `Devansh54/ApexLine`, `main` *(switched from `devansh-final-verification` after PR #5 merge `bda5c8c`)* |
| Root directory & main file | Repo root; `app/main.py` |
| Python | 3.12 (`PYTHON_VERSION=3.12.10` if configured) |
| Build command | `python -m pip install -r requirements.txt -c constraints.txt` |
| Start command | `python -m streamlit run app/main.py --server.address 0.0.0.0 --server.port $PORT` |
| Health check path | `/_stcore/health` |
| Required env keys | `PYTHON_VERSION`, `DATABASE_URL` (values stored in Render Dashboard only; never committed) |

### 6.3 Database: one-time load and read-only runtime role
Load once from a trusted machine, with a write-capable `DATABASE_URL` pointing to the managed database, then switch the app to a read-only role.
```sql
CREATE ROLE apexline_app LOGIN PASSWORD '<strong-password>' NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT CONNECT ON DATABASE "Apexline" TO apexline_app;
GRANT USAGE ON SCHEMA public TO apexline_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO apexline_app;   -- includes the 5 views
```
*(In local/generic PostgreSQL QA environments, the read-only role tested was `apexline_ro` on database `apexline`; hosted Neon production uses `apexline_app` on `Apexline`.)*
Use `?sslmode=require` in the hosted `DATABASE_URL`.

### 6.4 What was checked natively (class A), and what was not
| Check | Result |
|---|---|
| Read-only role runs all 5 pages | 0 exceptions, 0 errors (AppTest); `DELETE FROM pit_stops` refused |
| `DATABASE_URL` supplied only through `.streamlit/secrets.toml`, no `.env` | App connected and rendered the dashboard (`python -m streamlit run` & `streamlit run` post `DEF-010` fix) |
| Both `streamlit run app/main.py` and `python -m streamlit run app/main.py` from repo root | Verified HTTP `200 ok` on `/_stcore/health` and clean `sys.path` import (`DEF-010` resolved) |
| Not verified | Streamlit Community Cloud behaviour (memory, cold start), managed-database TLS, public URL, resource limits |

### 6.5 Current Render + Neon verification status (2026-12-13)
`app/main.py` inserts the resolved repository root onto `sys.path` before importing `app.*` (`DEF-010`), and `.streamlit/config.toml` sets dark theme defaults cleanly.

| Check | Status (2026-12-13) |
|---|---|
| Neon PostgreSQL 18.7 initial dataset load (`Apexline`, `production`) | Previously loaded & reported by Devansh (`16/16` verifier PASS); live Render web pages read all 24 GP races cleanly |
| Direct Neon SQL privilege audit of `apexline_app` (`2026-12-13`) | **PASSED (Owner-confirmed).** On `2026-12-13`, the project owner completed a direct Neon SQL privilege audit of production role `apexline_app` on project `ApexLine`, branch `production`, database `Apexline` (`PostgreSQL 18.7`): `rolcanlogin` permitted; `rolsuper`, `rolcreatedb`, `rolcreaterole`, `rolbypassrls`, `neon_superuser`, and `pg_write_all_data` disabled/false; table/view `SELECT` permitted and `INSERT`/`UPDATE`/`DELETE`/`TRUNCATE` denied (`has_table_privilege()`); `CONNECT` on `Apexline` and `USAGE` on `public` permitted with database `CREATE` and schema `CREATE` denied. *Evidence caveat:* the Neon SQL Editor session executing the inspection was authenticated as `neondb_owner`; the privilege functions explicitly evaluated `apexline_app`, and a separate authenticated SQL login as `apexline_app` was not established by this audit. |
| Render deployment (`https://apexline-zjlr.onrender.com`) | **VERIFIED POST-MERGE ON `main` (`HTTP 200` `ok`)** on `/_stcore/health` and all 5 pages in headless Chrome, with updated `"served from PostgreSQL"` footer confirming merged `9d0040e` → `bda5c8c` changes (`assets/screenshots/post-merge-uat/`; authenticated Render dashboard UI/CLI unavailable to inspect exact SHA directly; historical pre-merge `d013027` captures in `final-release-qa/` & `simulated-uat/`) *(earlier check had probed misspelled `zj1r` URL)* |

## 7. Rollback
Redeploy the previous verified commit and restart the app. If data must be restored, reload from the last `pg_dump` or rerun `python -m src.database.pipeline` (repeatable).

## 8. Previously reported Windows Docker results (class B)
Reported on 2026-12-08 from Devansh's Windows setup. Not reproduced by the QA run; the fresh-clone repeat is class C.

| Check | Command / Target | Reported result |
| :--- | :--- | :--- |
| Compose config | `docker compose config --quiet` | Valid (`exit 0`) |
| Container health | `docker compose ps` (`apexline-postgres`, `postgres:16`) | `Up (healthy)` |
| Port binding | `127.0.0.1:5433->5432/tcp` | Localhost only |
| Persistent storage | `docker volume inspect apexline_pgdata` | Named volume mounted at `/var/lib/postgresql/data` |
| Sibling isolation | `docker ps -a` | `courtiq_postgres` and `pharmasense-db` untouched |
| Fresh DB pipeline | `python -m src.database.pipeline` | Creates tables, loads 2025 data repeatably, applies and verifies the 5 views |
| App health probe | `http://127.0.0.1:8505/_stcore/health` | `200 ok` |
