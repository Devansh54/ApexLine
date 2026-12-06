"""Export all ApexLine analytics query results to CSV files."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from sqlalchemy import Engine

from src.analytics.query_runner import list_queries, run_query


DEFAULT_OUTPUT_DIR = Path("data/analytics")


def export_all_queries(
    output_dir: Optional[Path] = None,
    *,
    engine: Optional[Engine] = None,
) -> list[Path]:
    """Execute all 26 numbered analytics queries and export their results as CSVs."""
    target_dir = Path(output_dir) if output_dir is not None else DEFAULT_OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for number, title in list_queries():
        df = run_query(number, engine=engine)
        filename = target_dir / f"q{number:02d}_results.csv"
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        written.append(filename)
        print(f"Q{number:02d} ({title}): saved {filename} ({len(df)} rows)")

    return written


if __name__ == "__main__":
    export_all_queries()
