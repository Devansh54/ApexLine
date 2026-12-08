"""Phase P2 CLI pipeline: transform raw snapshots, validate, apply schema, load PostgreSQL, and apply views."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import sys
from typing import Any
import uuid

from sqlalchemy import inspect

from src.analytics.query_runner import apply_views
from src.config import Settings, configure_logging
from src.database.connection import apply_schema, check_connection, create_db_engine
from src.database.loader import load_transformed_dataset
from src.ingestion.storage import RawSnapshotStore
from src.transformation.pipeline import transform_raw_season
from src.validation.checks import validate_transformed_dataset


logger = logging.getLogger(__name__)

EXPECTED_SQL_VIEWS = frozenset(
    {
        "v_gp_race_sessions",
        "v_race_results_analytics",
        "v_pit_stops_analytics",
        "v_tyre_stints_analytics",
        "v_race_weather_analytics",
    }
)


def run_p2_pipeline(settings: Settings) -> dict[str, Any]:
    """Execute transformation, validation, schema DDL, idempotent load, and analytical view creation."""
    batch_id = f"p2_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex[:8]}"
    store = RawSnapshotStore(settings.raw_data_dir, year=settings.target_year)

    reconciliation_path = store.reconciliation_path()
    reconciliation = store.read_json(reconciliation_path) if reconciliation_path.exists() else None

    logger.info("Transforming raw %d snapshots (batch_id=%s)...", settings.target_year, batch_id)
    transform_result = transform_raw_season(store, target_year=settings.target_year)

    logger.info("Validating transformed DataFrames...")
    validation_summary = validate_transformed_dataset(
        transform_result,
        reconciliation_report=reconciliation,
    )

    engine = create_db_engine(settings)
    try:
        db_info = check_connection(engine)
        logger.info("Connected to PostgreSQL database=%s as user=%s", db_info["database"], db_info["user"])

        apply_schema(engine)
        table_counts = load_transformed_dataset(engine, transform_result, batch_id=batch_id)

        logger.info("Applying analytical SQL views from sql/views.sql...")
        apply_views(engine=engine)
        existing_views = set(inspect(engine).get_view_names())
        missing_views = sorted(EXPECTED_SQL_VIEWS - existing_views)
        if missing_views:
            raise RuntimeError(f"Expected SQL views missing after pipeline execution: {missing_views}")
    finally:
        engine.dispose()

    report = {
        "batch_id": batch_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "database": db_info["database"],
        "curated_row_counts": transform_result.row_counts(),
        "database_table_counts": table_counts,
        "views_verified": sorted(EXPECTED_SQL_VIEWS),
        "rejected_count": len(transform_result.rejected_records),
        "anomaly_count": len(transform_result.anomalies),
        "anomalies": transform_result.anomalies,
        "rejected_records": transform_result.rejected_records,
        "validation": validation_summary,
    }

    settings.processed_data_dir.mkdir(parents=True, exist_ok=True)
    report_path = settings.processed_data_dir / "p2_load_report.json"
    report_path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    logger.info("P2 pipeline completed batch_id=%s; report written to %s", batch_id, report_path)
    return report


def main() -> int:
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    try:
        run_p2_pipeline(settings)
    except Exception as exc:
        logger.error("Database initialization/load pipeline failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
