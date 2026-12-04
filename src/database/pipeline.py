"""Phase P2 CLI pipeline: transform raw snapshots, validate, apply schema, load PostgreSQL."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import sys
from typing import Any, Optional
import uuid

from src.config import Settings, configure_logging
from src.database.connection import apply_schema, check_connection, create_db_engine
from src.database.loader import load_transformed_dataset
from src.ingestion.storage import RawSnapshotStore
from src.transformation.pipeline import transform_raw_season
from src.validation.checks import validate_transformed_dataset


logger = logging.getLogger(__name__)


def run_p2_pipeline(settings: Settings) -> dict[str, Any]:
    """Execute transformation, validation, schema DDL, and idempotent PostgreSQL load."""
    batch_id = f"p2_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex[:8]}"
    store = RawSnapshotStore(settings.raw_data_dir, year=settings.target_year)

    reconciliation_path = store.reconciliation_path()
    reconciliation = store.read_json(reconciliation_path) if reconciliation_path.exists() else None

    logger.info("Transforming raw 2025 snapshots (batch_id=%s)...", batch_id)
    transform_result = transform_raw_season(store, target_year=settings.target_year)

    logger.info("Validating transformed DataFrames...")
    validation_summary = validate_transformed_dataset(
        transform_result,
        reconciliation_report=reconciliation,
    )

    engine = create_db_engine(settings)
    db_info = check_connection(engine)
    logger.info("Connected to PostgreSQL database=%s as user=%s", db_info["database"], db_info["user"])

    apply_schema(engine)
    table_counts = load_transformed_dataset(engine, transform_result, batch_id=batch_id)

    report = {
        "batch_id": batch_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "database": db_info["database"],
        "curated_row_counts": transform_result.row_counts(),
        "database_table_counts": table_counts,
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
    run_p2_pipeline(settings)
    return 0


if __name__ == "__main__":
    sys.exit(main())
