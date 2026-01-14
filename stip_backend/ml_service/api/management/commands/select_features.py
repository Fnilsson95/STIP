"""
This script takes the .csv file with cleaned data and appended ground truth and extracts the features
we are training the model on, along with some additional data like 'date'
"""

import sys
import os

# Fix numpy import issue by cleaning up sys.path
# Remove the script's directory from sys.path to avoid conflicts
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if os.path.abspath(p) != script_dir]

from pathlib import Path
import pandas as pd
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent


# Check which season the processed data/day belongs to
def get_season(date_obj):
    month = date_obj.month
    if month in [12, 1, 2]:
        return 0  # winter
    elif month in [3, 4, 5]:
        return 1  # spring
    elif month in [6, 7, 8]:
        return 2  # summer
    else:
        return 3  # autumn

def build_paths_from_date(service_date):
    """
    Given a date string like '2025-01-01', construct input and output paths
    """
    input_csv = BASE_DIR / f"output/bus_data_with_delays_{service_date}.csv"
    output_csv = BASE_DIR / f"output/bus_data_feature_selected_{service_date}.csv"

    return input_csv, output_csv


# Convert the csv with cleaned data and ground truth into the format that should go in the DB
def transform_csv(input_csv: str, output_csv: str, date_str: str):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    day_of_week = dt.weekday()
    season = get_season(dt)

    print(f"Loading data from: {input_csv}")
    
    # Process in chunks to avoid loading entire CSV into memory
    chunksize = 100000 
    first_chunk = True
    total_rows = 0
    
    for chunk_num, chunk in enumerate(pd.read_csv(input_csv, chunksize=chunksize), 1):
        print(f"  Processing chunk {chunk_num}...")
        
        # Apply transformations to chunk
        if "route_short_name" in chunk.columns:
            chunk["line_name"] = chunk["route_short_name"].astype(str).str.strip()
        else:
            chunk["line_name"] = None

        # Extract ground_truth (i.e. final_delay)
        chunk["ground_truth"] = chunk["final_delay"]

        # Extract hour from departure_time
        chunk["hour"] = chunk["departure_time"].str[:2].astype(int)

        # Rename direction_id to route_direction
        chunk = chunk.rename(columns={"direction_id": "route_direction"})

        # Remove route variant suffix from route_id
        chunk["route_id"] = chunk["route_id"].astype(str)
        chunk["route_id"] = chunk["route_id"].str.split("-").str[0]
        chunk["route_id"] = chunk["route_id"].astype(int)

        # Add static fields
        chunk["day_of_week"] = day_of_week
        chunk["season"] = season
        chunk["date"] = dt

        # Select columns
        out_chunk = chunk[
            [
                "date",
                "route_id",
                "route_type",
                "route_direction",
                "hour",
                "day_of_week",
                "stop_sequence",
                "season",
                "ground_truth",
                "line_name",
            ]
        ]

        # Write chunks incrementally to avoid memory buildup
        mode = 'w' if first_chunk else 'a'
        header = first_chunk
        out_chunk.to_csv(output_csv, mode=mode, header=header, index=False)
        
        total_rows += len(out_chunk)
        first_chunk = False
        
        print(f"    Wrote {len(out_chunk)} rows (total so far: {total_rows})")

    print(f"\nSaved transformed data to {output_csv}")
    print(f"Total rows processed: {total_rows}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python select_features.py YYYY-MM-DD")
        sys.exit(1)

    service_date = sys.argv[1]

    # Build paths from date
    input_csv, output_csv = build_paths_from_date(service_date)

    print(f"Input CSV: {input_csv}")
    print(f"Output CSV: {output_csv}\n")

    transform_csv(input_csv, output_csv, service_date)