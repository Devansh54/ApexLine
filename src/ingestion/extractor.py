"""Phase P1 orchestrator: discover 2025 races, capture raw OpenF1 snapshots, reconcile."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import logging
from pathlib import Path
import sys
from typing import Any, Optional
import uuid

from src.config import Settings, configure_logging
from src.ingestion.client import OpenF1Client, OpenF1ClientError
from src.ingestion.discovery import RACE_ENDPOINTS, build_session_manifest
from src.ingestion.storage import RawSnapshotStore


logger = logging.getLogger(__name__)

NON_EMPTY_EXPECTED_ENDPOINTS = frozenset({"drivers", "session_result"})


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _fetch_or_reuse_list(
    *,
    run_id: str,
    endpoint: str,
    params: dict[str, Any],
    target_path: Path,
    session_key: Optional[int],
    client: OpenF1Client,
    store: RawSnapshotStore,
    force_refresh: bool,
) -> tuple[list[dict[str, Any]], str]:
    """Return a validated JSON list from cache or OpenF1 API and record audit metadata."""
    started_at = _utc_now()
    if not force_refresh and store.has_valid_list_snapshot(target_path):
        data = store.read_json(target_path)
        completed_at = _utc_now()
        store.append_run_record(
            run_id=run_id,
            endpoint=endpoint,
            session_key=session_key,
            source="cache",
            status="success",
            status_code=None,
            row_count=len(data),
            attempts=0,
            started_at_utc=started_at,
            completed_at_utc=completed_at,
        )
        return data, "cache"

    resp = client.get(endpoint, **params)
    store.write_json_atomic(target_path, resp.data)
    completed_at = _utc_now()
    store.append_run_record(
        run_id=run_id,
        endpoint=endpoint,
        session_key=session_key,
        source="api",
        status="success",
        status_code=resp.status_code,
        row_count=len(resp.data),
        attempts=resp.attempts,
        started_at_utc=started_at,
        completed_at_utc=completed_at,
    )
    return resp.data, "api"


def run_p1_extraction(
    settings: Settings,
    *,
    client: Optional[OpenF1Client] = None,
    store: Optional[RawSnapshotStore] = None,
    force_refresh: bool = False,
    session_keys_filter: Optional[set[int]] = None,
) -> dict[str, Any]:
    """Execute P1 catalogue discovery, race endpoint raw capture, and reconciliation."""
    run_id = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex[:8]}"
    api_client = client or OpenF1Client(
        base_url=settings.openf1_base_url,
        request_delay_seconds=settings.request_delay_seconds,
        timeout_seconds=settings.request_timeout_seconds,
        max_retries=settings.max_retries,
        backoff_base_seconds=settings.backoff_base_seconds,
    )
    snapshot_store = store or RawSnapshotStore(settings.raw_data_dir, year=settings.target_year)

    logger.info("Starting P1 extraction run_id=%s year=%d force_refresh=%s", run_id, settings.target_year, force_refresh)

    meetings, _ = _fetch_or_reuse_list(
        run_id=run_id,
        endpoint="meetings",
        params={"year": settings.target_year},
        target_path=snapshot_store.meetings_path(),
        session_key=None,
        client=api_client,
        store=snapshot_store,
        force_refresh=force_refresh,
    )
    sessions, _ = _fetch_or_reuse_list(
        run_id=run_id,
        endpoint="sessions",
        params={"year": settings.target_year},
        target_path=snapshot_store.sessions_path(),
        session_key=None,
        client=api_client,
        store=snapshot_store,
        force_refresh=force_refresh,
    )

    manifest = build_session_manifest(meetings, sessions, target_year=settings.target_year)
    snapshot_store.write_json_atomic(snapshot_store.manifest_path(), manifest)

    target_races = manifest["eligible_race_sessions"]
    if session_keys_filter is not None:
        target_races = [r for r in target_races if r["session_key"] in session_keys_filter]

    succeeded_count = 0
    cached_reused_count = 0
    api_fetched_count = 0
    failures: list[dict[str, Any]] = []
    empty_payload_warnings: list[dict[str, Any]] = []
    session_summaries: list[dict[str, Any]] = []

    for race in target_races:
        sk = int(race["session_key"])
        endpoint_counts: dict[str, Optional[int]] = {}
        endpoint_sources: dict[str, str] = {}

        for endpoint in RACE_ENDPOINTS:
            started_at = _utc_now()
            out_path = snapshot_store.session_endpoint_path(sk, endpoint)
            try:
                rows, source = _fetch_or_reuse_list(
                    run_id=run_id,
                    endpoint=endpoint,
                    params={"session_key": sk},
                    target_path=out_path,
                    session_key=sk,
                    client=api_client,
                    store=snapshot_store,
                    force_refresh=force_refresh,
                )
                succeeded_count += 1
                if source == "cache":
                    cached_reused_count += 1
                else:
                    api_fetched_count += 1
                endpoint_counts[endpoint] = len(rows)
                endpoint_sources[endpoint] = source

                if len(rows) == 0:
                    severity = "error" if endpoint in NON_EMPTY_EXPECTED_ENDPOINTS else "warning"
                    empty_payload_warnings.append(
                        {
                            "session_key": sk,
                            "country_name": race.get("country_name"),
                            "endpoint": endpoint,
                            "severity": severity,
                        }
                    )
                    logger.warning("Empty payload (%s) for session_key=%d endpoint=%s", severity, sk, endpoint)

            except OpenF1ClientError as exc:
                completed_at = _utc_now()
                snapshot_store.append_run_record(
                    run_id=run_id,
                    endpoint=endpoint,
                    session_key=sk,
                    source="api",
                    status="failed",
                    status_code=exc.status_code,
                    row_count=None,
                    attempts=exc.attempts,
                    started_at_utc=started_at,
                    completed_at_utc=completed_at,
                    error_message=str(exc),
                )
                endpoint_counts[endpoint] = None
                endpoint_sources[endpoint] = "failed"
                failures.append(
                    {
                        "session_key": sk,
                        "country_name": race.get("country_name"),
                        "endpoint": endpoint,
                        "status_code": exc.status_code,
                        "error_message": str(exc),
                    }
                )
                logger.error("Failed session_key=%d endpoint=%s: %s", sk, endpoint, exc)

        session_summaries.append(
            {
                "session_key": sk,
                "meeting_key": race["meeting_key"],
                "country_name": race.get("country_name"),
                "date_start_utc": race["date_start_utc"],
                "endpoint_counts": endpoint_counts,
                "endpoint_sources": endpoint_sources,
            }
        )

    expected_calls = len(target_races) * len(RACE_ENDPOINTS)
    overall_status = "complete" if not failures else "partial"

    report = {
        "run_id": run_id,
        "target_year": settings.target_year,
        "generated_at_utc": _utc_now(),
        "overall_status": overall_status,
        "manifest_summary": manifest["summary"],
        "expected_race_sessions": len(target_races),
        "expected_endpoint_calls": expected_calls,
        "succeeded_count": succeeded_count,
        "cached_reused_count": cached_reused_count,
        "api_fetched_count": api_fetched_count,
        "failed_count": len(failures),
        "empty_payload_warnings": empty_payload_warnings,
        "failures": failures,
        "sessions": session_summaries,
    }
    snapshot_store.write_json_atomic(snapshot_store.reconciliation_path(), report)
    logger.info(
        "P1 extraction finished run_id=%s status=%s succeeded=%d/%d cached=%d api=%d failed=%d",
        run_id,
        overall_status,
        succeeded_count,
        expected_calls,
        cached_reused_count,
        api_fetched_count,
        len(failures),
    )
    return report


def _parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ApexLine P1 OpenF1 raw-data extractor")
    parser.add_argument(
        "--force-refresh",
        action="store_true",
        help="Re-fetch endpoints from OpenF1 even if local raw snapshots already exist.",
    )
    parser.add_argument(
        "--session-key",
        type=int,
        action="append",
        dest="session_keys",
        help="Optional race session_key filter (repeatable) for targeted re-runs.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = _parse_args(argv)
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    session_filter = set(args.session_keys) if args.session_keys else None
    report = run_p1_extraction(
        settings,
        force_refresh=args.force_refresh,
        session_keys_filter=session_filter,
    )
    return 0 if report["failed_count"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
