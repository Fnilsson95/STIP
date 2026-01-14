"""
Script for downloading real-time GTFS-RT data (TripUpdates) from KoDa.

What it does:
- Reads KODA_API_KEY from the project root .env.
- Calls the KoDa GTFS-RT API for a given operator and feed (default: operator "sl", feed "TripUpdates").
- Supports a date range via command-line flags: --start-date and --end-date.
- Polls the API while archives are being generated (handles HTTP 202 responses).
- Downloads the archive (7z or ZIP) to stip_backend/data/raw/TripUpdates/
- Detects the archive format, extracts .pb files, and removes the archive file.
- Skips a day if .pb files for that date already exist, to avoid re-downloading.

How to run:
- Single day:

    python stip_backend/ml_service/api/data/scripts/download_rt_data.py \
        --start-date 2024-01-01

- Date range:

    python stip_backend/ml_service/api/data/scripts/download_rt_data.py \
        --start-date 2024-01-01 \
        --end-date 2024-01-07
"""

from __future__ import annotations
import argparse
import os
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

import py7zr
import requests
from decouple import config

# Constants
KODA_BASE_URL = "https://api.koda.trafiklab.se/KoDa/api/v2"
MAX_POLLS = 10
POLL_SLEEP_SECONDS = 30
SEVEN_Z_SIG = b"7z\xbc\xaf\x27\x1c"
ZIP_SIG = b"PK\x03\x04"


def get_realtime_api_key() -> str:
    key = config('KODA_API_KEY')
    if not key:
        raise RuntimeError("Missing KoDa realtime API key (KODA_API_KEY).")
    return key

def get_operator() -> str:
    return config('GTFS_OPERATOR', default='sl')


def iter_dates(start: date, end: date):
    """Generate all dates between start and end (inclusive)"""
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)


def sniff_format(path: Path) -> Optional[str]:
    """Detect archive format by reading file signature"""
    with path.open("rb") as f:
        sig = f.read(6)
    
    if sig.startswith(SEVEN_Z_SIG):
        return "7z"
    if sig.startswith(ZIP_SIG):
        return "zip"
    return None


def extract_archive(archive_path: Path, dest_root: Path) -> None:
    """Extract 7z or ZIP archive"""
    fmt = sniff_format(archive_path)
    print(f"  Detected archive format: {fmt or 'UNKNOWN'}")

    if fmt == "7z":
        try:
            with py7zr.SevenZipFile(archive_path, mode="r") as zf:
                zf.extractall(path=dest_root)
        except py7zr.Bad7zFile as e:
            print("  !! Bad 7z file, skipping:", e)
            return
    elif fmt == "zip":
        try:
            with zipfile.ZipFile(archive_path, "r") as zf:
                zf.extractall(path=dest_root)
        except zipfile.BadZipFile as e:
            print("  !! Bad ZIP file, skipping:", e)
            return
    else:
        print("  !! Unknown archive format, probably an error page.")
        return

    print(f"  Extracted into {dest_root}")
    archive_path.unlink(missing_ok=True)
    print(f"  Removed {archive_path.name}")


def download_archive_with_poll(url: str, params: dict, out_path: Path) -> Optional[Path]:
    """Poll API until archive is ready, then download"""
    for attempt in range(1, MAX_POLLS + 1):
        print(f"  Request {attempt}: {url} params={params}")
        resp = requests.get(url, params=params, stream=True)

        if resp.status_code == 202:
            print("    -> archive is still being created, waiting...")
            time.sleep(POLL_SLEEP_SECONDS)
            continue

        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "")
        if "application/json" in content_type or "text" in content_type:
            print("    -> got JSON/text instead of archive:")
            print("       ", resp.text[:200], "...")
            return None

        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"    -> saved archive to {out_path}")
        return out_path

    print("    -> gave up waiting for archive to be created")
    return None


def day_has_pb_files(output_root: Path, d: date) -> bool:
    """Check if .pb files already exist for this date"""
    pattern = f"*{d.strftime('%Y-%m-%d')}T*.pb"
    return any(output_root.rglob(pattern))


def download_realtime_for_date(
    operator: str,
    feed: str,
    api_key: str,
    d: date,
    output_root: Path,
) -> None:
    """Download and extract realtime data for a single date"""
    print(f"\n=== Realtime {operator}/{feed} {d} ===")

    if day_has_pb_files(output_root, d):
        print("  -> .pb files for this day already exist, skipping download")
        return

    date_str = d.strftime("%Y-%m-%d")
    url = f"{KODA_BASE_URL}/gtfs-rt/{operator}/{feed}"
    params = {"date": date_str, "key": api_key}
    archive_path = output_root / f"{operator}-{feed}-{date_str}.bin"

    result = download_archive_with_poll(url, params, archive_path)
    if result is None:
        return

    extract_archive(result, output_root)


def download_realtime_range(
    operator: str,
    feed: str,
    api_key: str,
    start: date,
    end: date,
    output_root: Path,
) -> None:
    """Download realtime data for a date range"""
    for d in iter_dates(start, end):
        download_realtime_for_date(operator, feed, api_key, d, output_root)
    print("\nDone fetching realtime archives.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download KoDa realtime historical GTFS-RT data."
    )
    parser.add_argument("--operator", help="Operator id (default from env).")
    parser.add_argument(
        "--feed",
        default="TripUpdates",
        help="Realtime feed name (default: TripUpdates).",
    )
    parser.add_argument(
        "--start-date",
        required=True,
        help="Start date (YYYY-MM-DD, inclusive).",
    )
    parser.add_argument(
        "--end-date",
        help="End date (YYYY-MM-DD, inclusive). If omitted, only start-date is used.",
    )
    return parser.parse_args()


def parse_date(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()


def main() -> None:
    args = parse_args()
    api_key = get_realtime_api_key()
    operator = args.operator or get_operator()

    start = parse_date(args.start_date)
    end = parse_date(args.end_date) if args.end_date else start

    script_dir = Path(__file__).resolve().parent
    data_dir = script_dir.parent
    output_root = data_dir / "raw" / "TripUpdates"

    output_root.mkdir(parents=True, exist_ok=True)

    download_realtime_range(
        operator=operator,
        feed=args.feed,
        api_key=api_key,
        start=start,
        end=end,
        output_root=output_root,
    )


if __name__ == "__main__":
    main()