import argparse
from datetime import datetime, timedelta
import os
import requests

## This script is for preparing static and real time data from Trafiklabs KoDa API to be downloaded in the future.
## Since data files are created on-demand, we run this script beforehand to save time waiting.

def get_operator() -> str:
    return os.getenv("GTFS_OPERATOR", "sl")

def get_api_key() -> str:
    key = os.getenv("KODA_API_KEY")
    if not key:
        raise RuntimeError("Missing KODA_API_KEY")
    return key

def get_static_url_template() -> str:
    return os.getenv("GTFS_KODA_STATIC_URL", "https://api.koda.trafiklab.se/KoDa/api/v2/gtfs-static/{operator}?date={date}&key={key}")

def get_realtime_url_template() -> str:
    return os.getenv("GTFS_KODA_REALTIME_URL", "https://api.koda.trafiklab.se/KoDa/api/v2/gtfs-rt/{operator}/{feed}?date={date}&key={key}")

# Parse command line arguments
parser = argparse.ArgumentParser(description="Prepare KoDa data for a date range.")
parser.add_argument("--start", required=True, help="Start date (YYYY-MM-DD)")
parser.add_argument("--end", required=True, help="End date (YYYY-MM-DD)")
parser.add_argument("--operator", help="Operator (default from env)")
parser.add_argument("--feed", default="TripUpdates", help="Feed name (default: TripUpdates)")
args = parser.parse_args()

start = datetime.strptime(args.start, "%Y-%m-%d")
end = datetime.strptime(args.end, "%Y-%m-%d")

# Get config
operator = args.operator or get_operator()
feed = args.feed
api_key = get_api_key()
static_url_template = get_static_url_template()
rt_url_template = get_realtime_url_template()

results = {} 

current = start
while current <= end:
    dateStr = current.strftime("%Y-%m-%d")

    # Build URLs from templates
    static_url = static_url_template.format(
        operator=operator,
        date=dateStr,
        key=api_key
    )
    
    rt_url = rt_url_template.format(
        operator=operator,
        feed=feed,
        date=dateStr,
        key=api_key
    )

    staticResponse = requests.head(static_url)
    rtResponse = requests.head(rt_url)

    results[dateStr] = {
        "static": staticResponse.status_code,
        "rt": rtResponse.status_code
    }

    print(f"{dateStr} - static={staticResponse.status_code}, rt={rtResponse.status_code}")

    current += timedelta(days=1)

# Build summary 

ready = []
preparing = []
errors = []

for date, r in results.items():
    s = r["static"]
    rt = r["rt"]

    if s == 200 and rt == 200:
        ready.append(date)
    elif s == 202 or rt == 202:
        preparing.append(date)
    else:
        errors.append((date, s, rt))

# Print Summary
print("\n==============================")
print("           SUMMARY")
print("==============================")

print("\nREADY (both static & rt = 200):")
for d in ready:
    print("  -", d)

print("\nPREPARING (either static OR rt = 202):")
for d in preparing:
    print("  -", d)

print("\nERRORS (anything not 200/202):")
for (d, s, rt) in errors:
    print(f"  - {d}: static={s}, rt={rt}")