"""Load the latest complete raw BEAD run into the the DuckDB warehouse."""

import json
from pathlib import Path

from download_bead import MANIFEST_NAME, RAW_DIR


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


if __name__ == "__main__":
    run_folder = latest_complete_run()
    manifest = read_manifest(run_folder)
    print(f"Latest complete run: {run_folder.name} (release {manifest['release']})")
    for entry in manifest["files"]:
        print(f" {entry['table']:<11} {entry['bytes']:>12,} bytes {entry['file_name']}")