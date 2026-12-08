# ApexLine — Docker & Deployment Validation Guide (P5)

**Environment:** Local Docker PostgreSQL 16 + Python 3.12 Streamlit Runtime  
**Last Verified:** 2026-12-08

---

## 1. Local Docker & Database Validation (PASS)

| Check | Command / Target | Observed Result |
| :--- | :--- | :--- |
| Compose Config | `docker compose config --quiet` | Valid (`exit 0`) |
| Container Health | `docker compose ps` (`apexline-postgres`, `postgres:16`) | `Up (healthy)` |
| Port Binding | `127.0.0.1:5433->5432/tcp` | Bound strictly to localhost (not publicly exposed) |
| Persistent Storage | `docker volume inspect apexline_pgdata` | Local named volume `apexline_pgdata` mounted at `/var/lib/postgresql/data` |
| Sibling Isolation | `docker ps -a` | `courtiq_postgres` and `pharmasense-db` untouched (`Exited`) |
| Fresh DB Pipeline | `python -m src.database.pipeline` (`DEF-001` verified) | Creates all 10 tables, loads 2025 data idempotently, applies & verifies all 5 `sql/views.sql` views |
| App Health Probe | `http://127.0.0.1:8505/_stcore/health` | `200 ok` (`ROOT=200`) |

---

## 2. Reproducible Setup & Recovery Runbook

1. **Configure `.env` (never commit `.env`):**
   ```powershell
   Copy-Item .env.example .env
   # Set a strong DB_PASSWORD and matching URL-encoded password in DATABASE_URL
   ```
2. **Start PostgreSQL 16:**
   ```powershell
   docker compose up -d --wait
   ```
3. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Extract raw 2025 data (if `data/raw/year=2025/` is not yet present):**
   ```powershell
   python -m src.ingestion.extractor
   ```
5. **Initialize schema, load 2025 dataset, and apply SQL views:**
   ```powershell
   python -m src.database.pipeline
   ```
6. **Launch Streamlit application:**
   ```powershell
   python -m streamlit run app/main.py
   ```

### Recovery & Rollback
- **Database Restart / Recovery:** `docker compose restart postgres` preserves all loaded tables and views on `apexline_pgdata`. Re-running `python -m src.database.pipeline` is idempotent (`ON CONFLICT DO UPDATE` + `DROP VIEW ... CASCADE; CREATE VIEW ...`).
- **Stale UI Cache:** Click **Refresh Cached Data** in the Streamlit sidebar (`st.cache_data.clear()`).
- **Application Rollback:** Check out the last tagged/verified commit on `main` and restart Streamlit.

---

## 3. Hosted / Public Deployment Status

- **Status:** **NOT VERIFIED / BLOCKED**
- **Reason:** External managed PostgreSQL (e.g., Neon / Supabase / RDS) and Streamlit hosting credentials/infrastructure are not provisioned in this workspace. Local `apexline-postgres` (`127.0.0.1:5433`) is intentionally localhost-bound and must **not** be exposed directly to the public internet.
- **Target Deployment Prerequisites (When Provisioned):**
  1. Managed PostgreSQL 16 instance with TLS (`sslmode=require`) and a least-privilege read-only role for Streamlit runtime.
  2. Streamlit Community Cloud or container host configured with `DATABASE_URL` in platform secrets (never `.env` in Git).
  3. One-time execution of `python -m src.database.pipeline` against the managed database before enabling public app traffic.
