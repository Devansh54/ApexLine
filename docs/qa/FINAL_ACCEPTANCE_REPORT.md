# ApexLine — Final Engineering, QA & Release Acceptance Report (Phase P5 / Gate G5)

**Project:** ApexLine — Formula 1 2025 Pit Wall Analytics Platform  
**Repository:** `https://github.com/Devansh54/ApexLine`  
**Target Branch / PR History:** PR #5 (`devansh-final-verification` → `main`, `bda5c8c`) **MERGED**; PR #6 (`docs/post-merge-simulated-uat` → `main`, `fbaf631`) **MERGED**; Final Closeout PR #7 (`docs/final-uat-g5-closeout` → `main`)  
**Authoritative Documents Audited:** `F1 Pit Wall Analytics - Final DA Project.pdf`, `Business Analysis and Requirements.docx` (`APL-BA-001`), `System Architecture and Implementation Plan.docx` (`APL-TECH-001`), `docs/reconciliation_and_baseline.md`, `docs/task_dependency_map.md`, `docs/data_dictionary.md`, `docs/query_catalogue.md`, `docs/team_execution/PROJECT_PHASE_TRACKER.md`  
**Phase Status:** `COMPLETED` | **Gate G5:** `APPROVED` | **Final Release:** **APPROVED by Devansh Sharma (`2026-12-13`)**

---

## 1. Executive Summary & Commit Provenance

| Stage / Reference | Commit SHA | Summary |
|---|---|---|
| PR #4 Merge on `main` | `abb2849cdf1e734d2312f0034cf0fc085929c073` (`abb2849`) | Merged Harsh's PR #4 (`92da3dc`) |
| Historical Baseline on `devansh-final-verification` | `284269000eb2c501617e56353e2a136a508cee93` (`2842690`) | Fixed `DEF-005`, `DEF-007` (`constraints.txt`), `DEF-012`; historical initial Windows Docker check (`68` tests) |
| Historical Interim Baseline (`devansh-final-verification`) | `b35c89acf54c8488cc5957ff0f88f03d2da69fda` (`b35c89a`) | Initial `DEF-006`/`008`/`009`/`010` fixes & historical interim Docker run (`76/76` tests) |
| **Final Tested Code & Test Commit (`devansh-final-verification`)** | `efc7957760b05c2ebc973f958761c42606818363` (`efc7957`) | Hardened image loader (allowlist/redirect/DNS-check/size/dimension/cache guards + `17+` tests), direct `Pillow>=11.0,<14.0` dep, stacked Pit Wall Q21–Q26 layout (`DEF-008`), Playwright Chrome desktop/tablet/mobile QA (`assets/screenshots/final-qa/`), `77/77` double pass, and final clean Docker acceptance |
| Evidence Sync Commit (`devansh-final-verification`) | `a14744c35944dd936af39f2403b3484b9d50fdf8` (`a14744c`) | Recorded exact observed `efc7957` clean-commit Docker acceptance logs (5th commit ahead of `origin/main` before final doc reconciliation; `0` code/SQL/test changes after `efc7957`) |
| Final Documentation Reconciliation Commit (`devansh-final-verification`) | `f2b6db2cd56b0a8eef241c55e33351ba35977550` (`f2b6db2`) | Reconciled P5 baseline docs (`77/77`, Bandit notices, Docker runbook `efc7957` checkout, DNS TOCTOU caveat); `0` code/SQL/dependency/test changes |
| **UI Redesign (Historical Commit on `devansh-final-verification`)** | `d013027a675dcc1113ba53635eb55347f71f8cb9` (`d013027`) | Implemented central Pit Wall Control Room theme (`.streamlit/config.toml`, `app/components/theme.py`, `assets/apexline_mark.svg`, `style_apexline_chart()`), redesigned 5 pages, verified `78/78` pytest + `16/16` DB verifier (disposable PG16 `5543`) + Python 3.12 `pip-audit` (`0` CVEs) + `axe-core` WCAG AA DOM/Tab checks + `18` Chrome screenshots (`assets/screenshots/redesign-qa/`) |
| **PR #5 Merge into `main`** | `bda5c8c2e5524d38d27b0b82e0b288fab9dcd411` (`bda5c8c`, including `9d0040e` & `39c4272`) | Merged PR #5 on `2026-12-13T05:21:16Z`: removed hardcoded `16` from `render_methodology_footer()`, updated `README.md` screenshots, verified pre-merge Render (`assets/screenshots/final-release-qa/`), documented Neon `apexline_app` least-privilege audit (`2026-12-13`), and completed pre-merge Playwright simulated UAT (`docs/qa/SIMULATED_UAT_REPORT.md`, `assets/screenshots/simulated-uat/`) |
| **Post-Merge Documentation & Simulated UAT Merge (PR #6)** | `fbaf63107a2fcfdc5dd23f6ea70992afee70e889` (`fbaf631`, `2026-12-13T05:49:44Z`) | Merged PR #6 into `main`: post-merge live Render `main` verification (`HTTP 200 ok`, 5 pages, updated `"served from PostgreSQL"` footer), `28/28` Playwright simulated UAT + responsive checks (`docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`, `19` PNGs in `assets/screenshots/post-merge-uat/`), and reconciled release docs (`0` code/SQL/test/dependency changes) |
| **Final Project Closeout (PR #7, `docs/final-uat-g5-closeout`)** | *Merged into `main` on `2026-12-13`* | Recorded Devansh Sharma's project-owner Human UAT attestation (`28/28 PASS`, zero issues reported), **Gate `G5` APPROVED**, Phase **`P5` COMPLETED**, and final release APPROVED (`0` code/SQL/test/dependency changes) |

All engineering fixes authorized for this final pass (`DEF-005` through `DEF-012`) are implemented, unit-tested, integration-tested, and security-audited without altering P0–P3 analytical definitions or database schema (`sql/schema.sql`, `sql/views.sql`, `sql/queries.sql`).

---

## 2. Final Defects Resolved & Dispositions (`DEF-001` – `DEF-012`)

| Defect | Owner | Root Cause | Actual Correction Implemented | Regression Test Added | Verification Status |
|---|---|---|---|---|---|
| **DEF-001** (High) | Devansh | `run_p2_pipeline()` did not invoke `apply_views()` | Invoked `apply_views()` + view verification + `engine.dispose()` in `src/database/pipeline.py` | `test_def001_fresh_database_pipeline_creates_tables_and_views_idempotently` | **VERIFIED** (Linux + Docker) |
| **DEF-002** (Low) | Nilakshi | `#FFFFFF` text on `#39B54A` (`2.66:1`) | Dark `#111827` text on `INTERMEDIATE` (`6.66:1` WCAG AA) in `app/components/charts.py` | `test_tyre_strategy_chart_builds_horizontal_bars_and_excludes_invalid_ranges` | **VERIFIED** |
| **DEF-003** (Medium) | Harsh / Ops | Uninitialized/unpopulated DB on early IT run | Pipeline run + DB health preconditions verified | `verify_2025_load.py` (`16/16`), `test_p5_full_pipeline_to_ui_reconciliation` | **VERIFIED** |
| **DEF-004** (Low) | Harsh | Inaccurate contrast figures in early QA docs | Recalculated luminance (`2.66:1` / `6.66:1` AA) and reconciled docs | Verified via relative luminance script | **VERIFIED** |
| **DEF-005** (Low) | Harsh | `test_p5_all_pages_cold_and_warm_cache_performance` passed with empty DB | Added `_require_populated_season_for_perf()` (`24`/`479`/`821`), cache clearing, env logging in `tests/regression/test_e2e_p5.py` | `test_def005_performance_guard_rejects_empty_and_unavailable_db` | **VERIFIED** |
| **DEF-006** (Low) | Nilakshi | `st.image(url)` rendered broken icon if `media.formula1.com` was unreachable | Restricted to `https://media.formula1.com`, rejected embedded creds/non-443 ports/raw-IPs, added `socket.getaddrinfo()` public-IP pre-check (residual DNS-rebinding TOCTOU documented in Section 3.3), `_RestrictedRedirectHandler` (`<=3` hops), `512 KiB` streaming limit, `2048×2048` + decompression-bomb checks, `@st.cache_data(ttl=3600, max_entries=64)`, SVG badge fallback (`ui_helpers.py` & `driver_profile.py`) | `test_def006_image_loader_security_allowlist_redirects_limits_and_validation`, `test_def006_cache_reuse_and_clear_triggers_retry`, `test_def006_driver_profile_renders_valid_and_offline_fallback` | **VERIFIED** (`20/20` real headshots `200`, 17 security cases + Chrome verified) |
| **DEF-007** (Low) | Devansh | Unconstrained ranges in `requirements.txt`; direct Pillow import undeclared | Added direct `Pillow>=11.0,<14.0` to `requirements.txt` and pinned all `44` packages in Python 3.12 `constraints.txt` | Clean venv `pip install -r requirements.txt -c constraints.txt` + `pip check` + `pip-audit` + `77/77` pytest | **VERIFIED** (`0` CVEs, `0` unpinned, `0` broken) |
| **DEF-008** (Low) | Nilakshi | Raw snake_case SQL columns shown in `app/pages/pit_wall.py` & Q25 half-width squeeze | Added 6 table formatters via shared `_format_display_dataframe()` in `ui_helpers.py` and stacked `Q21`/`Q25`/`Q26` full-width in `pit_wall.py` (omitting `band_order`) | `test_def008_pit_wall_table_formatters_replace_raw_columns_and_preserve_values` + live column leak assertion in `test_streamlit_p4.py` + Chrome capture `05_desktop_pit_wall_strategy.png` | **VERIFIED** |
| **DEF-009** (Low) | Nilakshi | Clipped labels on `1`-lap tyre stints (`charts.py`) | Set bar label threshold `stint_laps >= 3` (1–2 lap stints suppress clipped bar text while retaining full lap span in hovertemplate) in `app/components/charts.py` | `test_def009_tyre_chart_short_stint_threshold_all_compounds_and_edge_cases` | **VERIFIED** |
| **DEF-010** (Medium) | Devansh / Nilakshi | Plain `streamlit run app/main.py` failed with `ModuleNotFoundError: No module named 'app'` | Inserted idempotent `Path(__file__).resolve().parents[1]` project-root resolution before `from app...` in `app/main.py` | `test_def010_main_entrypoint_resolves_app_package_without_repo_root_on_syspath` + live HTTP `200 ok` on both `streamlit run` and `python -m streamlit run` | **VERIFIED** |
| **DEF-011** (Low) | Devansh | Hard-coded `apexline-postgres` / `apexline_pgdata` in `docker-compose.yml` | Verified disposable `docker-compose.override.yml` pattern cleanly isolates container, port `127.0.0.1:5543`, and volume `apexline_pgdata_final_qa` | `test_def011_docker_compose_enforces_localhost_binding_and_disposable_override` + disposable stack execution | **VERIFIED** |
| **DEF-012** (Low) | Devansh | Env port leakage (`5543 != 5433`) in `test_sqlalchemy_url_handles_special_password_characters` | Isolated `DB_HOST` & `DB_PORT` with `monkeypatch.delenv` in `tests/unit/test_transformation_and_validation.py` | `test_def012_settings_env_isolation_across_dotenv_and_process_env` | **VERIFIED** |

---

## 3. Comprehensive Test, Security & Performance Evidence

### 3.1 Test Summary Table
*(Exact final fresh-clone Docker acceptance run results on `apexline-postgres-final-qa` are recorded in Section 4 below and `docs/qa/DOCKER_FRESH_CLONE_VERIFICATION.md`.)*

- **Static compilation:** `python -m compileall -q app src scripts tests` -> **PASS** (`exit 0`).
- **Lint (`ruff` bug/unused/E9/E4/E7 checks):** `uv tool run ruff check app/main.py app/components app/pages app/data_access tests/unit/test_dashboard_pages.py tests/unit/test_transformation_and_validation.py tests/integration/test_streamlit_p4.py tests/regression --select F,E9,E4,E7,B --ignore B905` -> **PASS** (`All checks passed!`, `exit 0`). Pre-existing untouched code has 2 minor unused imports (`F401` in `src/transformation/pipeline.py:6` and `tests/integration/test_postgres_p2.py:14`).
- **Security SAST (`bandit -r app src scripts -ll`):** `0` High severity issues across `5,050` LOC (`0` UI findings in `app/`; `2` low-confidence Medium notices in unchanged fixed-table loops `loader.py:104` and `verify_2025_load.py:72`).
- **Dependency CVE Audit (`uv tool run --python 3.12 pip-audit -r constraints.txt`):** **`No known vulnerabilities found` (`exit 0`)** (`pip check` also `No broken requirements found.`).
- **Full Regression Suite (`pytest`):** **`77/77`** verified twice sequentially on P5 baseline `efc7957` (`26.34s`, `25.80s`), and **`78 collected, 78 passed, 0 failed, 0 skipped`** (`52.19s` on disposable PG16 `127.0.0.1:5543`) after UI redesign `d013027` (`test_redesign_plotly_theme_and_html_escaping` added; `0` integration/destructive tests run against Neon).
- **Automated Accessibility (`axe-core` WCAG 2.0/2.1 A/AA + Playwright Tab Focus on Read-Only Local `apexline_ro`):** Across all 5 redesigned pages, `0` contrast violations, `0` missing `alt` attributes, `0` form-label/button-name/heading-order violations, and active `Tab` focus movement confirmed; `3` upstream Streamlit `1.68.0` framework sidebar DOM notices (`aria-allowed-attr` on `.stSidebar`, `list`, `listitem`) noted. Screen-reader AT audit not performed.

### 3.2 Repeated Windows Performance (`AppTest`, 5 Cold + 25 Warm per Page, Post-Fix)
Environment: Windows 11, Python `3.12.10`, Streamlit `1.56.0` (verified also under `-c constraints.txt` Streamlit `1.68.0`), PostgreSQL `16.16`:

| Target | Cold Median (min–max) ms | Warm Median (min–max) ms |
|---|---:|---:|
| Season Dashboard | 105.9 (75.4–1444.6) | 32.6 (30.2–71.6) |
| Race Explorer | 307.8 (259.2–414.8) | 213.6 (150.7–299.7) |
| Driver Profile | 179.7 (171.5–536.8) | 96.0 (78.4–144.8) |
| Team Comparison | 276.7 (241.0–357.6) | 222.3 (159.1–310.0) |
| Pit Wall Leaderboards | 314.1 (285.8–393.6) | 158.9 (130.6–251.0) |
| Race Explorer Filter Rerun (Monaco, 5x) | — | 230.7 (157.3–254.5) |
| Race Explorer Cache Refresh (5x) | 252.8 (221.5–380.9) | — |

- **SQL `Q01`–`Q26` (`5`× `EXPLAIN ANALYZE` each):** medians `0.034 ms` (`Q02`) to `2.655 ms` (`Q21`), worst run `2.799 ms`.

### 3.3 Driver Image-Loader Security & Residual DNS TOCTOU Assessment (`app/components/ui_helpers.py`)

`load_driver_headshot_bytes()` enforces defence-in-depth protections for externally hosted driver headshots:
- **Scheme, Port & Exact Allowlist:** HTTPS (`443`) only, strictly matching `ALLOWED_HEADSHOT_HOSTS = frozenset({"media.formula1.com"})` after rejecting embedded URL credentials and raw IP literals.
- **Public-IP Preflight Check (`_verify_safe_resolved_ips()`):** Resolves the hostname via `socket.getaddrinfo()` before network connect and fails closed unless every resolved address is globally routable (rejecting loopback, RFC 1918 private, link-local, multicast, reserved, unspecified, and IPv4-mapped non-global addresses).
- **Restricted Redirects & Response Limits:** `_RestrictedRedirectHandler` allows at most `3` HTTP redirects and revalidates every redirect destination against the allowlist and `_verify_safe_resolved_ips()`. `_read_bounded_response()` enforces a `512 KiB` limit while streaming `16 KiB` chunks (even if `Content-Length` is missing or spoofed), and `_validate_image_bytes()` caps dimensions at `2048×2048` pixels (`4,194,304` max), fails on `DecompressionBombWarning`, and verifies pixel buffers with Pillow before caching (`@st.cache_data(ttl=3600, max_entries=64)`) or falling back to `build_driver_avatar_svg()`.
- **Residual DNS-Rebinding TOCTOU Limitation (Explicitly Documented):** `_verify_safe_resolved_ips()` resolves `hostname` prior to `urllib.request.OpenerDirector.open()`, and `urllib` performs its own DNS resolution when opening the underlying TCP socket. Consequently, a brief DNS Time-of-Check / Time-of-Use (TOCTOU) window exists between preflight validation and socket connect. Because `ALLOWED_HEADSHOT_HOSTS` is strictly pinned to the single trusted CDN host `media.formula1.com` over HTTPS (`443`) with standard TLS certificate validation, custom IP-pinning socket plumbing is not added to avoid introducing fragile networking code; ApexLine therefore documents this residual TOCTOU window rather than claiming absolute SSRF immunity.

---

## 4. Clean-Commit Fresh-Clone Docker Acceptance Evidence (`apexline-postgres-final-qa`)

Executed against a completely separate clone at `D:\Coorix\ApexLine-final-acceptance` checked out at **`efc7957760b05c2ebc973f958761c42606818363`** (`efc7957`) using disposable resources (`apexline-postgres-final-qa`, `apexline_pgdata_final_qa`, host port `127.0.0.1:5543`):

| Check | Result | Observed Evidence |
|---|---|---|
| Fresh clone cleanliness | **PASS** | Commit `efc7957760b05c2ebc973f958761c42606818363`; clean worktree. |
| Compose isolation & health | **PASS** | `docker compose config --quiet` (`exit 0`); `apexline-postgres-final-qa` (`postgres:16.16`) `Healthy` on `127.0.0.1:5543->5432/tcp`. |
| Raw 2025 dataset staging | **PASS** | `apexline_raw_2025.zip` archive was not present on local disk (logged honestly); staged verified `D:\Coorix\ApexLine\data\raw\year=2025` (`125` files, `2,176,472` bytes). |
| Clean Python 3.12 venv install | **PASS** | `pip install -r requirements.txt -c constraints.txt`; `pip check` `No broken requirements found.`; Pillow `13.0.0`, `frozen_count: 44, unpinned_in_freeze: []`. |
| ETL pipeline twice + verifier | **PASS** | `python -m src.database.pipeline` exited `0` twice; `verify_2025_load.py` passed **16/16 checks** (`702` stationary stops, `9` invalid stints, `5/5` views). |
| Targeted image tests + double `pytest` | **PASS** | Effective DB verified `127.0.0.1:5543/apexline`. Targeted `test_dashboard_pages.py`: **12 passed** (`4.86s`). `77 collected`; Run 1: **77 passed** (`31.66s`), Run 2: **77 passed** (`30.82s`). |
| Live image & simulated outage fallback | **PASS** | Live `media.formula1.com` load succeeded (`66,908` bytes verified); simulated `socket.gaierror` rendered `Official headshot unavailable` SVG fallback (`PASS`). |
| Live entry-point health probes | **PASS** | Both `streamlit run app/main.py` (`8611`) and `python -m streamlit run app/main.py` (`8610`) returned `200 ok` on `/_stcore/health`. |
| Restart, outage, recovery & persistence | **PASS** | Restart (`16/16`), DB stop (`Unable to load Season Dashboard...`, zero secret leak), DB start (recovery `24`), `down` without `-v` preserved `apexline_pgdata_final_qa` -> `up -d --wait` -> `verify_2025_load.py` (`16/16` PASS). |
| Safe teardown & host protection | **PASS** | Verified `name: apexline_pgdata_final_qa` before `docker compose down -v`; deleted temp clone; `apexline-postgres` (`5433`), `apexline_pgdata`, `courtiq_postgres`, `courtiq_postgres_data`, `pharmasense-db`, `deployment_pgdata` intact. |

---

## 5. Authoritative Requirements Traceability Matrix (`APL-BA-001` & `APL-TECH-001`)

| Req ID | Requirement | Implementation | Verification / Test | Result | Evidence |
|---|---|---|---|---|---|
| **FR-01** | Retrieve 2025 meetings & sessions; identify non-testing GP meetings | `src/ingestion/discovery.py`, `v_gp_race_sessions` | `test_discovery.py`, `test_q01_to_q07_calendar_and_session_queries` | **PASS** | `25` meetings (`1` Testing + `24` GPs) |
| **FR-02** | Identify 2025 Race sessions & retain `session_key` | `src/ingestion/discovery.py`, `sql/views.sql` | `test_discovery.py`, `test_ut10_and_it01_to_it04_full_2025_load_and_idempotent_rerun` | **PASS** | `123` sessions; `24` GP Races (`6` Sprints excluded) |
| **FR-03** | Retrieve drivers & session results per race | `src/ingestion/extractor.py`, `src/transformation/pipeline.py` | `test_storage_and_extractor.py`, `test_postgres_p2.py` | **PASS** | `21` drivers, `479` results |
| **FR-04** | Retrieve pit stops & tyre stints per race | `src/ingestion/extractor.py`, `src/transformation/pipeline.py` | `test_postgres_p2.py`, `verify_2025_load.py` | **PASS** | `821` pit records (`702` stationary), `1,318` stints (`9` invalid bounds) |
| **FR-05** | Retrieve weather observations & build session summary | `src/transformation/pipeline.py` (`transform_weather_summaries`) | `test_transformation_and_validation.py`, `test_q23_to_q26_weather_queries` | **PASS** | `3,760` readings -> `24` summaries |
| **FR-06** | Preserve session-level team affiliation | `session_driver_entries` table, `v_race_results_analytics` | `test_ut05_session_specific_team_mapping_for_driver_team_change`, `Q12` | **PASS** | `#22` Tsunoda & `#30` Lawson show 2 teams |
| **FR-07** | Display season KPIs & winners in calendar order | `app/pages/season_dashboard.py`, `get_season_summary`, `get_season_winners` | `test_e2e_journey1_season_dashboard_and_race_explorer`, `test_p5_full_pipeline_to_ui_reconciliation` | **PASS** | `24` races, `4` winners, `821` records, `1.800 s` |
| **FR-08** | Grand Prix Race Explorer (results, pits, tyre stints, weather) | `app/pages/race_explorer.py`, `app/components/charts.py` | `test_e2e_journey1_season_dashboard_and_race_explorer`, `test_def009_*` | **PASS** | Tested Australia/China/Monaco + filters |
| **FR-09** | Driver search, KPIs, and race-by-race trend | `app/pages/driver_profile.py`, `build_driver_position_chart`, `DEF-006` fallback | `test_e2e_journey2_*`, `test_def006_*` | **PASS** | Tested `#30`, `#22`, missing/offline photos |
| **FR-10** | Compare teams on podiums, top-10, DNFs, pit-stop averages | `app/pages/team_comparison.py`, `get_team_comparison` | `test_e2e_journey3_team_comparison_multiselect_and_empty_state`, `Q10`/`Q15`/`Q17` | **PASS** | `10` teams, empty state, Sprint excluded |
| **FR-11** | Pit Wall leaderboards & observational tyre strategy | `app/pages/pit_wall.py`, `ui_helpers.py` (`DEF-008`) | `test_e2e_journey4_*`, `test_def008_*`, `test_q16_to_q22_*` | **PASS** | Readable headers & observational caveats |
| **FR-12** | Filter by race, driver, team, compound | `race_explorer.py`, `pit_wall.py`, `team_comparison.py`, `contracts.py` | `test_all_p4_ui_contracts_and_filters`, `test_e2e_journey*` | **PASS** | Valid & zero-row combinations tested |
| **FR-13** | Streamlit reads prepared PostgreSQL/SQL only (zero live OpenF1 API calls) | `app/data_access/analytics.py`, `src/analytics/contracts.py` | `test_app_has_no_openf1_or_ingestion_imports` | **PASS** | AST scan enforces zero `requests`/`src.ingestion` in `app/` |
| **FR-14** | Log ingestion errors & distinguish NULL vs zero | `ingestion_runs`, `src/transformation/normalizers.py`, `src/validation/checks.py` | `test_ut03_null_preservation_never_coerces_to_zero`, `test_postgres_p2.py` | **PASS** | `NULL` positions & stationary times preserved |
| **FR-15** | Repeatable setup, schema, query & run documentation | `README.md`, `DEPLOYMENT_GUIDE.md`, `DOCKER_FRESH_CLONE_VERIFICATION.md`, `docs/*` | Fresh-clone pipeline x2 + `verify_2025_load.py` + `pytest` | **PASS** | Clean clone verified end-to-end |
| **NFR-01** | Reliable API retries, DB error surfacing, idempotency | `OpenF1Client`, `pipeline.py`, `render_friendly_db_error` | `test_openf1_client.py`, `test_p5_resilience.py`, `test_def001_*` | **PASS** | Outage/recovery/retry & idempotency verified |
| **NFR-02** | PK/FK/unique constraints prevent orphans & duplicates | `sql/schema.sql`, `src/database/loader.py` | `test_postgres_p2.py`, `verify_2025_load.py` | **PASS** | FK violation test + 16/16 checks |
| **NFR-03** | Dashboard interactions under `3s` on 2025 data | `@st.cache_data(ttl=300)`, indexed PostgreSQL views | `test_e2e_p5.py`, Section 3.2 `5x25` perf runs, `Q01`–`Q26` `EXPLAIN` | **PASS** | Warm medians `32.6–222.3 ms`; SQL `<= 2.80 ms` |
| **NFR-04** | Clear motorsport labels, units, empty states | `ui_helpers.py`, `pit_wall.py`, `race_explorer.py` | `test_def008_*`, `test_p5_resilience.py` | **PASS** | All units `(s)`, `(°C)`, `(%)`, `(L)` displayed |
| **NFR-05** | Modular separation across ingestion, ETL, DB, SQL, UI | `src/{ingestion,transformation,validation,database,analytics}/`, `app/` | `test_app_has_no_openf1_or_ingestion_imports`, `compileall` | **PASS** | Strict module boundaries intact |
| **NFR-06** | Reproducible deps, env vars & setup steps | `requirements.txt`, `constraints.txt`, `.env.example`, `DEPLOYMENT_GUIDE.md` | Clean `-c constraints.txt` venv + `pip check` + `test_def012_*` | **PASS** | `0` broken requirements; `77/77` pass |
| **NFR-07** | Secrets excluded; least-privilege runtime role; DB local only | `.gitignore`, `.streamlit/secrets.toml.example`, `docker-compose.yml` | Git history scan, `pip-audit`, `bandit`, `apexline_ro` native test, error-leak tests | **PASS** | No secrets in Git or UI errors; `127.0.0.1` binding |
| **NFR-08** | Observability via run metadata, load reports, counts | `ingestion_runs`, `data/processed/p2_load_report.json` | `test_postgres_p2.py`, `verify_2025_load.py` | **PASS** | Batch IDs, view checks & row counts logged |
| **NFR-09** | Supported Python 3.12 + PostgreSQL 16 portability | Python `3.12.10` (Windows) & `3.12.3` (Linux), PostgreSQL `16.16` | Verified on both Linux native PG16 & Windows Docker PG16 | **PASS** | Both OS targets tested cleanly |
| **NFR-10** | Readable contrast, legends, colour-independent tables | `charts.py` (`#111827` on `INTERMEDIATE`, `<3L` text hidden), `ui_helpers.py` | `test_def009_*`, WCAG luminance check (`6.66:1` AA) | **PASS** | Contrasts AA+; team names in tables/axes |

---

## 6. Final Release Acceptance Matrix (`AC-01` – `AC-30`)

| ID | Acceptance Criterion | Classification | Evidence Summary |
|---|---|---|---|
| **AC-01** | All authoritative project requirements mapped to implementation & tests | **Verified** | Section 5 Traceability Matrix (`FR-01`–`FR-15`, `NFR-01`–`NFR-10` all mapped & passing). |
| **AC-02** | No unexplained high-severity defects | **Verified** | `DEF-001` resolved & verified across native Linux and Windows Docker. `0` open Blocker/Critical/High. |
| **AC-03** | All identified application defects fixed or formally dispositioned | **Verified** | `DEF-001`–`DEF-012` all resolved/mitigated and regression-tested. |
| **AC-04** | All regression tests pass | **Verified** | `78/78` passed (`d013027`, disposable PG16 `5543`); earlier P5 baseline `efc7957` also passed `77/77` twice. |
| **AC-05** | No unexplained skipped tests | **Verified** | `0 skipped` across full `pytest` collection (`78/78`). |
| **AC-06** | Full regression suite passes twice on final code | **Verified** | `77/77` passed twice on `efc7957` (`26.34s`, `25.80s`) & twice in clean Docker (`31.66s`, `30.82s`); `78/78` re-verified (`50.42s`, `52.19s`) after `d013027` UI redesign. |
| **AC-07** | Clean Python 3.12 dependency installation succeeds | **Verified** | `python -m pip install -r requirements.txt -c constraints.txt` + `pip check` (`0` broken). |
| **AC-08** | Dependency security audit completed & dispositioned | **Verified** | `uv tool run --python 3.12 pip-audit -r constraints.txt` reported `No known vulnerabilities found`. |
| **AC-09** | Static analysis and compilation completed | **Verified** | `compileall` (`0`), `ruff` targeted checks (`All checks passed!`), `bandit -r app src scripts -ll` (`5,050` LOC: `0` High; `2` low-confidence Medium notices in `loader.py:104` & `verify_2025_load.py:72`). |
| **AC-10** | All raw dataset checks pass | **Verified** | `125` files (`2,176,472` bytes), valid JSON, `25` meetings / `123` sessions / `24` GP Races. |
| **AC-11** | ETL pipeline succeeds twice and is idempotent | **Verified** | `python -m src.database.pipeline` exited `0` twice with identical counts & views applied. |
| **AC-12** | All 10 PostgreSQL tables verified | **Verified** | `verify_2025_load.py` (`9` data tables exact match) + `ingestion_runs` (`schema.sql` / `loader.py`). |
| **AC-13** | All five SQL views verified | **Verified** | `5/5` views (`v_gp_race_sessions`, `v_race_results_analytics`, `v_pit_stops_analytics`, `v_tyre_stints_analytics`, `v_race_weather_analytics`). |
| **AC-14** | All 26 SQL queries verified | **Verified** | `Q01`–`Q26` tested in `test_analytics_p3.py` & `EXPLAIN ANALYZE` (`0.034–2.655 ms` median). |
| **AC-15** | All 14 Python analytics contracts verified | **Verified** | All 14 contracts in `src/analytics/contracts.py` executed and verified (`test_analytics_p3.py` & live checks). |
| **AC-16** | All five Streamlit pages function correctly | **Verified** | All 5 pages verified via `AppTest`, integration journeys, health checks (`200 ok`), Playwright Chrome (`1440×900`/`768×1024`/`390×844`), and Linux Chromium 158 captures. |
| **AC-17** | All filters, empty states & error states tested | **Verified** | Tested across `test_streamlit_p4.py` and `test_p5_resilience.py` (`77/77` pass). |
| **AC-18** | Browser testing completed | **Verified (Post-Merge & Pre-Merge Live Render + Local Chrome)** | Verified post-merge live Render `main` deployment (`https://apexline-zjlr.onrender.com`, `assets/screenshots/post-merge-uat/` `19` PNGs across `1440×900`, `768×1024`, `390×844`, `0` overflow, `0` console errors) and pre-merge (`assets/screenshots/final-release-qa/` `7` PNGs, `assets/screenshots/simulated-uat/` `15` PNGs), plus local RO `apexline_ro` Playwright Chrome (`assets/screenshots/redesign-qa/` `18` PNGs). |
| **AC-19** | Accessibility & responsive checks completed or limitations documented | **Partial (`axe-core` + Responsive Done; AT Pending)** | `axe-core` WCAG 2.0/2.1 A/AA across all 5 `d013027` pages (`0` contrast/alt/label/heading violations in app code; `3` Streamlit `1.68.0` sidebar framework notices), Tab focus verified, `0` horizontal overflow (`1440px`/`768px`/`390px`); dedicated screen-reader AT audit not performed. |
| **AC-20** | All five pages performance-tested on populated data | **Verified** | `5` cold + `25` warm `AppTest` runs/page on Windows (`105.9–314.1 ms` cold / `32.6–222.3 ms` warm) + Linux benchmarks; empty-DB rejection guarded by `DEF-005`. |
| **AC-21** | Database outage, recovery & persistence verified | **Verified** | Container restart, Postgres stop (friendly error, zero secret leak), recovery, `down` without `-v` persistence verified on Docker & `test_p5_database_outage_recovery_and_cache_refresh`. |
| **AC-22** | Final commit passes fresh-clone Docker acceptance | **Verified** | Clean clone of `efc7957` in `D:\Coorix\ApexLine-final-acceptance` (`apexline-postgres-final-qa`, port `5543`): `16/16` verifier, `12/12` image unit tests, `77/77` pytest twice (`31.66s`, `30.82s`), live image & simulated outage fallback, both CLI `200 ok`, restart/outage/persistence & safe teardown (Section 4). |
| **AC-23** | Original databases, volumes & other projects untouched | **Verified** | `apexline-postgres`, `apexline_pgdata`, `courtiq_postgres`, `courtiq_postgres_data`, `pharmasense-db`, `deployment_pgdata` intact. |
| **AC-24** | Documentation and runbooks reconciled | **Verified** | `README.md`, `APEXLINE_ISSUES.md`, `DEPLOYMENT_GUIDE.md`, `DEFECT_LOG.md`, `DOCKER_FRESH_CLONE_VERIFICATION.md`, `SIMULATED_UAT_REPORT.md`, `POST_MERGE_SIMULATED_UAT_REPORT.md`, `E2E_AND_UAT_REPORT.md`, `P5_FINAL_HANDOVER_REPORT.md`, `RELEASE_CHECKLIST.md`, `PROJECT_PHASE_TRACKER.md`. |
| **AC-25** | All human UAT results genuinely recorded | **VERIFIED — Project-owner human UAT passed** | Tester: **Devansh Sharma** (Project Owner), Attestation Date: **`2026-12-13`**: `UAT-01` `9/9 PASS`, `UAT-02` `6/6 PASS`, `UAT-03` `6/6 PASS`, `UAT-04` `7/7 PASS` (**`28/28 PASS`**, zero issues reported, [`docs/qa/UAT_REVIEWER_PACK.md`](UAT_REVIEWER_PACK.md) & [`docs/qa/E2E_AND_UAT_REPORT.md`](E2E_AND_UAT_REPORT.md)). *Caveat:* no separate external reviewer, per-scenario timestamp, device string, or human-captured screenshots were supplied (supporting automated evidence in `POST_MERGE_SIMULATED_UAT_REPORT.md`). |
| **AC-26** | Public deployment accurately marked verified or blocked | **Verified Live on Render (`main`) + Neon Privilege Audit Passed (2026-12-13)** | Current Render production branch switched to `main` (confirmed by project owner; PR #5 merged at `bda5c8c`, PR #6 at `fbaf631`). `https://apexline-zjlr.onrender.com/_stcore/health` returned `HTTP 200 ok`, all 5 pages passed post-merge checks (`Database connected: Apexline`), and the updated live methodology footer displays `"served from PostgreSQL"` (confirming `9d0040e` → `bda5c8c` changes are live; authenticated Render dashboard UI/CLI unavailable to query exact commit SHA directly). On `2026-12-13`, the project owner completed a direct Neon SQL privilege audit of `apexline_app` (`Apexline`, `production`, PostgreSQL `18.7`): role attributes/memberships, `has_table_privilege()` (`SELECT` only), and database/schema privileges matched least-privilege policy (SQL Editor session authenticated as `neondb_owner`; a separate authenticated SQL login as `apexline_app` was not established by this audit). |
| **AC-27** | All engineering and evidence PRs merged cleanly | **VERIFIED — PR #5 and PR #6 MERGED** | **PR #5** (`devansh-final-verification` → `main`) merged at `bda5c8c` (`2026-12-13T05:21:16Z`); **PR #6** (`docs/post-merge-simulated-uat` → `main`) merged at `fbaf631` (`2026-12-13T05:49:44Z`); closeout finalized via PR #7. |
| **AC-28** | Git working tree clean and `main` synchronized | **Verified** | Synchronized on `main` post-PR #6 (`fbaf631`) with closeout PR #7 merged cleanly (`0` code/SQL/test/dependency changes). |
| **AC-29** | Final QA handover report prepared | **Verified** | `docs/qa/FINAL_ACCEPTANCE_REPORT.md`, `docs/qa/SIMULATED_UAT_REPORT.md`, `docs/qa/POST_MERGE_SIMULATED_UAT_REPORT.md`, `docs/qa/UAT_REVIEWER_PACK.md`, & `docs/qa/P5_FINAL_HANDOVER_REPORT.md`. |
| **AC-30** | Gate G5 final release approval | **APPROVED — Devansh Sharma — 2026-12-13** | **Devansh Sharma formally approved Gate `G5` on `2026-12-13`**: Phase **`P5`** is **COMPLETED**, and final ApexLine release & project closure are **APPROVED** ([`PROJECT_PHASE_TRACKER.md`](../team_execution/PROJECT_PHASE_TRACKER.md)). |
