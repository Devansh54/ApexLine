# ApexLine: Docker Compose Fresh-Clone Verification (Windows 11)

**Status: VERIFIED ON WINDOWS 11 DOCKER DESKTOP (2026-12-10).** Executed against commit `efc7957760b05c2ebc973f958761c42606818363` on branch `devansh-final-verification` using disposable resources (`apexline-postgres-final-qa`, `apexline_pgdata_final_qa`, `127.0.0.1:5543`). Native Linux verification results remain separated under Class A in Section 4.

**Who / where:** Devansh, Windows, PowerShell, Docker Desktop running.
**Goal:** prove that a fresh clone plus the documented steps produces a working ApexLine on Docker Compose.
**Time:** about 45–60 minutes (the first run downloads the `postgres:16` image).

## 0. Safety rules (read first)
- Use a **disposable stack**: a new folder, a different container name (`apexline-postgres-final-qa`), a different volume (`apexline_pgdata_final_qa`), and port `5543`. Your existing `apexline-postgres` container, `apexline_pgdata` volume, and the `courtiq_postgres` / `pharmasense-db` / `deployment_pgdata` resources must not be touched.
- `docker-compose.yml` hard-codes `container_name: apexline-postgres` and the volume `apexline_pgdata`. A fresh clone on the same machine would collide with, or reuse, your real ones. The override file in step 3 prevents that (`DEF-011`).
- **Never run `docker compose down -v` unless step 4 and step 13 show `apexline_pgdata_final_qa`.** Without the override, `-v` would delete the real `apexline_pgdata` volume.
- Keep `DB_NAME=apexline`. The integration tests refuse to run on any other database name (a deliberate safety guard).
- Do not commit `.env`, `docker-compose.override.yml`, data files or screenshots of credentials.

## 1. Procedure and expected results
Fill the right-hand column as you go (see section 3).

### Step 1: record the environment, clone `devansh-final-verification`, and check out the tested commit

> **Why `--branch devansh-final-verification` and `efc7957`?** Until **PR #5** merges into `main`, cloning the default `main` branch (`abb2849`) retrieves pre-PR #5 code. Clone `devansh-final-verification` and check out **`efc7957760b05c2ebc973f958761c42606818363`** (`efc7957`), which is the exact application-code, dependency, and test commit verified in clean Docker acceptance. Subsequent commits on `devansh-final-verification` (`a14744c` and final documentation-reconciliation commits) modify QA/documentation markdown files only (`0` changes to `app/`, `src/`, `sql/`, `tests/`, `requirements.txt`, or `constraints.txt`).
>
> **After PR #5 merges into `main`:** omit `--branch devansh-final-verification` and `git checkout efc7957...`; run `git clone https://github.com/Devansh54/ApexLine.git ApexLine-fresh` directly on `main` and record `git rev-parse HEAD` before continuing at Step 2.

```powershell
docker --version; docker compose version; python --version; git --version
docker ps -a --format "table {{.Names}}\t{{.Status}}"   # note existing containers, do not touch
docker volume ls                                         # note apexline_pgdata, do not touch
cd $env:USERPROFILE\Desktop                              # any empty parent folder
git clone --branch devansh-final-verification https://github.com/Devansh54/ApexLine.git ApexLine-fresh
cd ApexLine-fresh
git checkout efc7957760b05c2ebc973f958761c42606818363
git rev-parse HEAD            # expect: efc7957760b05c2ebc973f958761c42606818363
git log --oneline -1          # expect: efc7957 Harden driver headshot loader...
git status --short            # expect: no output
Test-Path .env                # expect: False
Test-Path data\raw            # expect: False
```

### Step 2: create `.env` for the disposable stack (password stays out of the output)
```powershell
$pw = "Fresh" + [guid]::NewGuid().ToString("N").Substring(0,16)   # letters and digits only (URL-safe)
(Get-Content .env.example) -replace 'CHANGE_ME', $pw -replace '5433', '5543' | Set-Content .env -Encoding ascii
Select-String -Path .env -Pattern '^(DB_PORT|DB_NAME|DB_USER|DATABASE_URL)=' | ForEach-Object { $_.Line -replace $pw, '****' }
```
Expected:
```text
DATABASE_URL=postgresql+psycopg://apexline_user:****@127.0.0.1:5543/apexline
DB_PORT=5543
DB_NAME=apexline
DB_USER=apexline_user
```
`DB_PORT` (used by Compose) and the port inside `DATABASE_URL` (used by the app) must match.

### Step 3: add the disposable override (auto-loaded by `docker compose`)
```powershell
@"
services:
  postgres:
    container_name: apexline-postgres-final-qa
volumes:
  apexline_pgdata:
    name: apexline_pgdata_final_qa
"@ | Set-Content docker-compose.override.yml -Encoding ascii
git status --short            # expect: ?? docker-compose.override.yml  (do NOT commit it)
```

### Step 4: validate the configuration (no containers started yet)
```powershell
docker compose config --quiet; $LASTEXITCODE      # expect: no output, then 0
docker compose config | Select-String "container_name|host_ip|published|name: apexline"
```
Expected lines:
```text
container_name: apexline-postgres-final-qa
host_ip: 127.0.0.1
published: "5543"
name: apexline_pgdata_final_qa
```
Also expected: if `.env` has no `DB_PASSWORD`, `docker compose config` stops with *"required variable DB_PASSWORD is missing a value"*.

### Step 5: start PostgreSQL 16 and check health
```powershell
docker compose up -d --wait        # expect: ends with "Container apexline-postgres-final-qa  Healthy", exit 0
docker compose ps                  # expect: apexline-postgres-final-qa, postgres:16, running (healthy), 127.0.0.1:5543->5432/tcp
docker exec apexline-postgres-final-qa pg_isready -U apexline_user -d apexline    # expect: accepting connections
docker exec apexline-postgres-final-qa psql -U apexline_user -d apexline -tAc "select version()"   # expect: PostgreSQL 16.x
```

### Step 6: install Python dependencies (reproducible constraints)
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints.txt
python -m pip list | Select-String "streamlit|plotly|pandas|pillow|SQLAlchemy|psycopg|pytest"   # RECORD versions (DEF-007)
python -m pip check                                                                              # expect: No broken requirements found.
```
Reference constraint versions (`constraints.txt`, Python 3.12): Streamlit 1.68.0, Plotly 6.9.0, pandas 3.1.2, pillow 13.0.0, SQLAlchemy 2.1.10, psycopg 3.3.10, pytest 9.2.0.

### Step 7: extract the 2025 dataset (no download from OpenF1 needed)
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\apexline_raw_2025.zip" -Algorithm SHA256   # compare with the reference hash
New-Item -ItemType Directory -Force data\raw | Out-Null
Expand-Archive -LiteralPath "$env:USERPROFILE\Downloads\apexline_raw_2025.zip" -DestinationPath "data\raw" -Force
Test-Path "data\raw\year=2025\meetings.json"                                  # expect: True
(Get-ChildItem "data\raw\year=2025" -Recurse -File | Measure-Object).Count    # expect: 125
git status --short                                                            # expect: only the override file
```
The reference run extracted the same archive (SHA-256 `37a2bd1de2c10afdfbb159727b07529ecf58056fd3f27d81aaa4d87bcdf38f45`) to 125 files.

### Step 8: load the database (run twice to prove it is repeatable)
```powershell
python -m src.database.pipeline; $LASTEXITCODE     # expect: log ends "P2 pipeline completed batch_id=...", then 0
python -m src.database.pipeline; $LASTEXITCODE     # expect: same, counts unchanged
```

### Step 9: verify counts and views (read-only)
```powershell
python scripts/verify_2025_load.py; $LASTEXITCODE
```
Expected: `Server: 16.x`, then 16 lines all ending `PASS`, then `ALL CHECKS PASSED` and exit code `0`:
```text
table meetings 25 | sessions 123 | drivers 21 | teams 10 | session_driver_entries 479
table race_results 479 | pit_stops 821 | tyre_stints 1318 | race_weather_summary 24
stationary pit stops 702 | tyre stints with invalid lap bounds 9
view v_gp_race_sessions, v_pit_stops_analytics, v_race_results_analytics,
     v_race_weather_analytics, v_tyre_stints_analytics: present
```

### Step 10: run the full regression suite (twice for repeatability)
```powershell
python -m pytest --collect-only -q | Select-Object -Last 1   # expect: 77 tests collected
python -m pytest -q                                          # expect: 77 passed, 0 failed, 0 skipped
python -m pytest -q                                          # repeat to confirm repeatability (77 passed)
```
Record the exact counts. The integration tests create and drop temporary databases inside this disposable container only.

### Step 11: start the app, check health, inspect the pages
```powershell
python -m streamlit run app/main.py --server.port 8610
# Plain launch also supported from repo root after DEF-010 fix:
streamlit run app/main.py --server.port 8611
```
In a second PowerShell window:
```powershell
Invoke-WebRequest http://127.0.0.1:8610/_stcore/health -UseBasicParsing | Select-Object StatusCode, Content   # expect: 200, ok
```

In the browser at `http://localhost:8610` check:

| Page | Expect |
|---|---|
| Sidebar | "Database connected: apexline" |
| Season Dashboard | 24 races, 4 unique winners, 702 stationary stops, 821 pit-lane records, fastest 1.800 s (Oscar PIASTRI, Qatar GP) |
| Race Explorer | Australian GP: 82 pit records, 34 stationary, fastest 2.300 s; tyre tab shows a 5-stint warning and readable labels on green INTERMEDIATE bars; weather 15.7 °C, wet, 178 observations |
| Driver Profile | #30 Liam LAWSON: 2 teams and a transfer notice; #22 Yuki TSUNODA: 2 teams |
| Team Comparison | 10 teams; clearing all teams shows "Select at least one team above to inspect comparisons." |
| Pit Wall | Default 821 / 702 / 1.800 s; Race = Monaco plus Team = McLaren gives 4 / 4 / 2.200 s |

Save screenshots outside the repository (or decide separately whether to commit them).

### Step 12: restart, recovery and persistence
```powershell
docker compose restart postgres
docker compose up -d --wait; docker compose ps          # expect: healthy again within about 15 s
python scripts/verify_2025_load.py                       # expect: ALL CHECKS PASSED (data survived)
# In the app: click "Refresh Cached Data", reload; expect the same numbers.

docker compose stop postgres                             # now reload an app page
# expect: a friendly "Unable to load ... from PostgreSQL" message; no password or connection string visible;
#         sidebar shows "Database unavailable"
docker compose start postgres                            # refresh the page; expect recovery

docker compose down                                      # NO -v. Expect containers removed
docker volume ls | Select-String apexline_pgdata_final_qa   # expect: the volume still listed
docker compose up -d --wait; python scripts/verify_2025_load.py   # expect: ALL CHECKS PASSED without re-running the pipeline
```

### Step 13: clean up only the disposable stack
```powershell
docker compose config | Select-String "name: apexline_pgdata"   # MUST show apexline_pgdata_final_qa before continuing
docker compose down -v
docker volume ls                                                 # expect: apexline_pgdata_final_qa gone; apexline_pgdata still present
docker ps -a --format "table {{.Names}}\t{{.Status}}"            # expect: your other containers unchanged
```

## 2. Pass criteria
Every "expect" line above is met, the commit hash and package versions are recorded, and the existing containers and volumes are untouched. Any difference is a finding: record the exact command and output, do not edit data or tests to make it pass, and send it back.

## 3. Evidence sheet (final clean-commit acceptance completed 2026-12-10)
| Step | Command run | Expected met? (PASS / FAIL) | Actual output or note |
|---|---|---|---|
| 1 | `git clone --branch devansh-final-verification https://github.com/Devansh54/ApexLine.git D:\Coorix\ApexLine-final-acceptance` + checkout `efc7957` | **PASS** | Clean clone at exact tested code SHA `efc7957760b05c2ebc973f958761c42606818363` (`a14744c` and later doc commits add zero source/test diffs). |
| 2 | `.env` created on port `5543` | **PASS** | `DB_PORT=5543`, `DB_NAME=apexline`, `DB_USER=apexline_user`, password redacted. |
| 3 | `docker-compose.override.yml` created | **PASS** | `container_name: apexline-postgres-final-qa`, `name: apexline_pgdata_final_qa`. |
| 4 | `docker compose config --quiet` | **PASS** | Exit `0`; bound to `127.0.0.1:5543`, volume `apexline_pgdata_final_qa`. |
| 5 | `docker compose up -d --wait` | **PASS** | `apexline-postgres-final-qa` `Healthy` (`postgres:16.16`). |
| 6 | Clean `.venv`, `pip install -r requirements.txt -c constraints.txt`, `pip check` | **PASS** | `No broken requirements found.` `pillow_version: 13.0.0`, `frozen_count=44, unpinned_in_freeze=[]`. |
| 7 | Stage verified 2025 raw dataset into `data\raw\year=2025` | **PASS** | `apexline_raw_2025.zip` archive was absent on local disk; staged verified `125` files / `2,176,472` bytes directly from Devansh's verified local tree. |
| 8 | `python -m src.database.pipeline` (run twice) | **PASS** | Both runs exit `0`; `views.sql` auto-applied (`DEF-001`); idempotent counts. |
| 9 | `python scripts/verify_2025_load.py` | **PASS** | `16 of 16 PASS`, exit `0` (`702` stationary stops, `9` invalid stints, `5/5` views). |
| 10 | Targeted `test_dashboard_pages.py` + `pytest -q` (run twice on port `5543`) | **PASS** | Effective DB verified `127.0.0.1:5543/apexline`. `12 passed` (`4.86s`); `77 collected`; Run 1: **77 passed** (`31.66s`), Run 2: **77 passed** (`30.82s`). |
| 11 | `streamlit run app/main.py` (`8611`), `python -m streamlit run app/main.py` (`8610`), image outage fallback & live load | **PASS** | Both CLI commands returned `200 ok` on `/_stcore/health`; live headshot (`66,908` bytes) & simulated `gaierror` SVG fallback (`PASS`); full browser QA run separately (`assets/screenshots/final-qa/`). |
| 12 | Container restart, stop (`db-down`), recovery, `down` (no `-v`), `up -d --wait` persistence | **PASS** | After restart: `16/16 PASS`. Stopped PG: friendly error (`Unable to load Season Dashboard...`, zero secret leak). Started PG: recovered (`24` races). After `down` (no `-v`): `apexline_pgdata_final_qa` preserved -> `up -d --wait` -> `verify_2025_load.py` `16/16 PASS`. |
| 13 | Verify `apexline_pgdata_final_qa`, `docker compose down -v`, inspect volumes & containers | **PASS** | `apexline_pgdata_final_qa` deleted; `apexline-postgres` (`5433`), `apexline_pgdata`, `courtiq_postgres`, `courtiq_postgres_data`, `pharmasense-db`, `deployment_pgdata` all untouched; clone folder removed. |

**Executed by:** Final Clean-Commit Docker Acceptance Run (Windows 11 Docker Desktop)  **Date:** `2026-12-10`  **Devansh Gate G5 Sign-off:** *Pending Devansh review*

## 4. What has already been checked without Docker (for comparison only)
| Check | Environment | Result |
|---|---|---|
| Compose file and override validity | Docker Compose CLI v2.29.7, `config` only, no daemon | Valid; missing-password error as expected; override gives the container, volume and port values above |
| Fresh clone of `main` plus the P5 patch | Linux, separate native PostgreSQL 16 instance on port 5434, database `apexline` | Patch applies cleanly; 125 files extracted; pipeline twice OK; verifier 16/16 PASS; **67 of 67 tests passed** (10.9 s) |
| Read-only database role | Same native instance | All 5 pages ran with 0 exceptions; a `DELETE` was refused |

These are **not** Docker Compose results. Containers were never started, and the Docker health check, volume persistence and restart behaviour remain unverified until you complete section 1.
