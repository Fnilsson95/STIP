"""
This script downloads the latest GTFS static dataset and extracts it
into a temporary folder that can be used by build_bus_db command.

Usage:
    python download_static_data.py

Output:
    /tmp/gtfs/ (or system temp directory)
"""

from pathlib import Path
import zipfile
import requests
from decouple import config
import tempfile
import os


def get_operator() -> str:
    """Operator/region abbreviation used in the GTFS URL."""
    return config("GTFS_OPERATOR", default="sl")


def get_static_api_key() -> str:
    """Read the GTFS static API key from the environment."""
    key = config("GTFS_API_STATIC_KEY", default="")
    if not key:
        raise RuntimeError(
            "Missing GTFS static API key (GTFS_API_STATIC_KEY). "
            "Set it in your environment or .env file."
        )
    return key


def get_static_url_template() -> str:
    """Read the GTFS static URL template from the environment."""
    url = config("GTFS_STATIC_URL", default="")
    if not url:
        raise RuntimeError(
            "Missing GTFS static URL template (GTFS_STATIC_URL). "
            "Set it in your environment or .env file."
        )
    return url


def get_gtfs_directory() -> Path:
    """
    Get the directory where GTFS data should be extracted.
    Uses /tmp/gtfs in production, or a temp directory.
    """
    # Use environment variable if set, otherwise use temp directory
    gtfs_path = os.getenv("GTFS_EXTRACT_PATH", "/tmp/gtfs")
    return Path(gtfs_path)


def download_static_zip(api_url: str, dest_zip: Path) -> Path | None:
    """Download the GTFS ZIP file to dest_zip."""
    print(f"Requesting GTFS static data: {api_url}")
    resp = requests.get(api_url, stream=True, timeout=30)
    resp.raise_for_status()

    # Check if we got JSON/text instead of a ZIP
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


def extract_zip(zip_path: Path, dest_root: Path) -> None:
    """Extract zip_path into dest_root and then delete the ZIP."""
    print(f"Extracting {zip_path} into {dest_root}")
    dest_root.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_root)

    print("Extraction complete.")
    zip_path.unlink(missing_ok=True)
    print(f"Removed ZIP {zip_path.name}")


def main() -> Path:
    """
    Download and extract GTFS data.
    Returns the path to the extracted GTFS directory.
    """
    # Use temp directory or /tmp/gtfs
    dest_root = get_gtfs_directory()
    dest_root.mkdir(parents=True, exist_ok=True)

    # Store ZIP temporarily
    zip_path = dest_root / "gtfs_data.zip"

    # Build API URL from .env config
    operator = get_operator()
    api_key = get_static_api_key()
    url_template = get_static_url_template()

    api_url = url_template.format(operator=operator, key=api_key)

    print(f"Operator: {operator}")
    print(f"Download destination folder: {dest_root}")

    # Remove old data if exists
    if zip_path.exists():
        print(f"{zip_path} already exists, removing before download.")
        zip_path.unlink()

    result = download_static_zip(api_url, dest_zip=zip_path)
    if result is None:
        print("Failed to download ZIP. Exiting.")
        raise RuntimeError("Failed to download GTFS data")

    # Extract
    extract_zip(zip_path, dest_root)
    print("Done fetching GTFS static data.")
    print(f"Data available at: {dest_root}")
    
    return dest_root


if __name__ == "__main__":
    main()