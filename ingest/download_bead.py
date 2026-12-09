"""Download the BEAD Final Proposal files from BroadbandExpanded into data/raw."""

import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "bead_aggregator"

RELEASE = "20260827"
BASE_URL = "https://broadbandportal.netlify.app/files/data/bead"
TABLES = ["SUBGRANTEE", "PROJECT", "LOCATION", "NO_BEAD", "CAI"]

SOURCE_PAGE = "https://broadbandexpanded.com/funding/BEADFinalProposalData.html"
MANIFEST_NAME = "_manifest.json"

CHUNK_SIZE = 1024 * 1024 #1MB
TIMEOUT = (10, 120) # seconds: (connection, read)

# Function that creates current day's folder
def make_run_folder() -> Path:
    run_date = date.today().isoformat()
    run_folder = RAW_DIR / run_date
    run_folder.mkdir(parents=True, exist_ok=True)
    return run_folder


def file_url(table: str) -> str:
    return f"{BASE_URL}/{table}_{RELEASE}.parquet"


def download_file(url: str, destination: Path) -> int:
    """Download url to destination via a .part file, so a failed download never looks complete."""
    part_file = destination.with_name(destination.name + ".part")
    bytes_written = 0
    try:
        with requests.get(url, stream=True, timeout=TIMEOUT) as response:
            response.raise_for_status()
            with open(part_file, "wb") as f:
                for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                    f.write(chunk)
                    bytes_written += len(chunk)
    except BaseException:
        part_file.unlink(missing_ok=True)
        raise
    part_file.replace(destination)
    return bytes_written


def sha256_file(path: Path) -> str:
    """Return the SHA-256 fingerprint of a file as 64 hex characters."""
    with open (path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_manifest(run_folder: Path) -> Path:
    """Write _manifest.json describing every raw file in run_folder and return its path."""
    files = []
    for table in TABLES:
        path = run_folder / f"{table}_{RELEASE}.parquet"
        stat = path.stat()
        files.append({
            "table": table,
            "file_name": path.name,
            "source_url": file_url(table),
            "bytes": stat.st_size,
            "sha256": sha256_file(path),
            "ingested_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
        })

    manifest = {
        "source": "BroadbandExpanded BEAD Final Proposal Data",
        "source_page": SOURCE_PAGE,
        "release": RELEASE,
        "run_folder": run_folder.name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": files,
    }

    manifest_path = run_folder / MANIFEST_NAME
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest_path


if __name__ == "__main__":
    run_folder = make_run_folder()
    for table in TABLES:  # test with one file first; switch to TABLES once it works
        url = file_url(table)
        destination = run_folder / f"{table}_{RELEASE}.parquet"
        if destination.exists():
            print(f"Skipping {destination.name} (already downloaded in this run folder)")
            continue
        print(f"Downloading {url}")
        size = download_file(url, destination)
        print(f"  saved {size / 1_000_000:.1f} MB -> {destination.name}")
    manifest_path = write_manifest(run_folder)
    print(f"Manifest written -> {manifest_path.name}")

