"""Export all ApexLine analytics query results to CSV files."""

from pathlib import Path

from src.analytics.query_runner import list_queries, run_query


OUTPUT_DIR = Path("data/analytics")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def export_all_queries():
    """Execute all analytics queries and export their results."""
    for number, title in list_queries():
        print(f"Running Q{number:02d}: {title}")

        try:
            df = run_query(number)
            filename = OUTPUT_DIR / f"q{number:02d}_results.csv"
            df.to_csv(filename, index=False, encoding="utf-8-sig")

            print(f"  Saved: {filename} ({len(df)} rows)")

        except Exception as error:
            print(f"  FAILED: {error}")
            raise


if __name__ == "__main__":
    export_all_queries()
