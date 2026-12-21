"""Load the latest complete raw BEAD run into the the DuckDB warehouse."""

import json
from pathlib import Path

import duckdb

from download_bead import MANIFEST_NAME, PROJECT_ROOT, RAW_DIR

DB_PATH = PROJECT_ROOT / "warehouse" / "bom.duckdb"
RAW_SCHEMA = "raw"


def latest_complete_run() -> Path:
    """Return the newest run folder that contains a manifest (a run that finished)."""
    complete_runs = []
    for folder in RAW_DIR.iterdir():
        if folder.is_dir() and (folder / MANIFEST_NAME).exists():
            complete_runs.append(folder)

    if not complete_runs:
        raise FileNotFoundError(f"No complete run in {RAW_DIR}. Run download_bead.py first.")

    complete_runs.sort()
    return complete_runs[-1]


def read_manifest(run_folder: Path) -> dict:
    """Read a run's _manifest.json into a Python dictionary."""
    text = (run_folder / MANIFEST_NAME).read_text(encoding="utf-8")
    return json.loads(text)


def sql_text(value: str) -> str:
    """Quote a Python string as a SQL text literal, doubling any single quotes inside it."""
    return "'" + value.replace("'", "''") + "'"




def load_run(con: duckdb.DuckDBPyConnection, run_folder: Path, manifest: dict) -> None:
    """Rebuild every raw table from the run's Parquet files, all or nothing."""
    con.execute(f"CREATE SCHEMA IF NOT EXISTS {RAW_SCHEMA}")
    con.begin()
    try:
        for entry in manifest["files"]:
            table = entry["table"].lower()
            parquet_file = sql_text((run_folder / entry["file_name"]).as_posix())
            source_url = sql_text(entry["source_url"])
            ingested_at = sql_text(entry["ingested_at"])
            run_name = sql_text(run_folder.name)
            con.execute(f"""
                CREATE OR REPLACE TABLE {RAW_SCHEMA}.{table} AS
                SELECT
                    *,
                    {source_url} AS _source_url,
                    CAST({ingested_at} AS TIMESTAMPTZ) AS _ingested_at,
                    {run_name} AS _run_folder
                FROM read_parquet({parquet_file})
            """)
        con.commit()
    except BaseException:
        con.rollback()
        raise


def print_row_counts(con: duckdb.DuckDBPyConnection, manifest: dict) -> None:
    """Print how many hours each raw table holds after the load."""
    for entry in manifest["files"]:
        table = entry["table"].lower()
        count = con.execute(f"SELECT COUNT(*) FROM {RAW_SCHEMA}.{table}").fetchone()[0]
        print(f"    {RAW_SCHEMA}.{table:<11} {count:>10,} rows")


if __name__ == "__main__":
    run_folder = latest_complete_run()
    manifest = read_manifest(run_folder)
    print(f"Loading run {run_folder.name} (release {manifest['release']}) into {DB_PATH.name}")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        load_run(con, run_folder, manifest)
        print_row_counts(con, manifest)