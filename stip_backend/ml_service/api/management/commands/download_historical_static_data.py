"""
This script downloads static for the date passed as argument.
For example: python download_historical_static_data.py 2025-01-01
Output is placed in /data/raw/static/...
"""


from pathlib import Path
import zipfile
import requests
import sys
from datetime import datetime
from decouple import config 

def get_operator() -> str:
    return config("GTFS_OPERATOR", default="sl") 

def get_static_api_key() -> str:
    key = config("KODA_API_KEY") 
    if not key:
        raise RuntimeError("Missing static GTFS API key (KODA_API_KEY).")
    return key

def get_static_url_template() -> str:
    return config("GTFS_KODA_STATIC_URL", default="https://api.koda.trafiklab.se/KoDa/api/v2/gtfs-static/{operator}?date={date}&key={key}") 

# Send request to KoDA API
def download_static_zip(operator: str, api_url: str, dest_zip: Path) -> Path | None:
    print(f"Requesting historical static data: {api_url}")
    resp = requests.get(api_url, stream=True)
    resp.raise_for_status()

    # Check that the response is ZIP
    content_type = resp.headers.get("Content-Type", "")
    if "application/json" in content_type or "text" in content_type:
        print("  -> got JSON/text instead of ZIP:")
        print("     ", resp.text[:200], "...")
        return None

    dest_zip.parent.mkdir(parents=True, exist_ok=True)
    with dest_zip.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    print(f"  -> saved ZIP to {dest_zip}")
    return dest_zip

# Extract zip file to access contents
def extract_zip(zip_path: Path, dest_root: Path) -> None:
    print(f"Extracting {zip_path} into {dest_root}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_root)

    print("Extraction complete.")
    zip_path.unlink(missing_ok=True)
    print(f"Removed ZIP {zip_path.name}")

# Validate that a correct data format was passed 
def validate_date(date_str: str) -> bool:
    """ Validate YYYY-MM-DD format """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def main() -> None:
    # Parse date argument
    if len(sys.argv) != 2:
        print("Usage: python script.py YYYY-MM-DD")
        return

    date = sys.argv[1]

    # Validate date format
    if not validate_date(date):
        print("Invalid date format. Expected YYYY-MM-DD")
        return

    print(f"Processing date: {date}")

    # Get config from environment
    operator = get_operator()
    api_key = get_static_api_key()
    url_template = get_static_url_template()

    # Build API URL from template
    api_url = url_template.format(
        operator=operator,
        date=date,
        key=api_key
    )

    print(f"Operator: {operator}")
    print(f"API URL: {api_url}")

    # Set paths
    script_dir = Path(__file__).resolve().parent
    data_dir = script_dir.parent
    dest_root = data_dir / "raw" / "static" / f"{operator}_gtfs" / date

    dest_root.mkdir(parents=True, exist_ok=True)
    zip_path = dest_root / f"{operator}_{date}_gtfs.zip"

    # Download
    if zip_path.exists():
        print(f"{zip_path} already exists, skipping download.")
    else:
        result = download_static_zip(operator, api_url, dest_zip=zip_path)
        if result is None:
            print("Failed to download ZIP. Exiting.")
            return

    # Extract
    extract_zip(zip_path, dest_root)
    print("Done fetching static historical data.")


if __name__ == "__main__":
    main()