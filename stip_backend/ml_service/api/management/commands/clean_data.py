"""
What does this script do?
- When static data is downloaded, it comes in a directory of many .txt files with varying relations.
- This script converts these files to .csv format and joins them together based on these relations.
- We only keep what we need and discard the rest.
"""

import os
import sys
import pandas as pd
import numpy as np

BUS_ID = 700 # Identifyer for bus mode of transportation


def resolve_abs_path() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def parse_date_from_arg(date) -> str:
    # Prevent TypeError when an argument is None
    for arg in sys.argv[1:]:
        if arg is None:
            return None
        date = (date or "") + str(arg)
    return date


def read_csv(path):
    # Handle missing or invalid CSV files
    try:
        df = pd.read_csv(path)
        return df
    except Exception:
        return None


def join_on_stop_id(processed_df, stops_df):
    # Use left join so rows with missing stop_id do not disappear
    df = pd.merge(processed_df, stops_df, on="stop_id", how="left")
    return df


def join_on_route_id(trip_df, routes_df):
    # Use left join so missing routes keep rows with NaN route_type
    df = pd.merge(trip_df, routes_df, on="route_id", how="left")
    return df


def join_on_trip_id(processed_df, stop_times_df):
    # Use left join so missing trip_id values still appear
    df = pd.merge(processed_df, stop_times_df, on="trip_id", how="left")
    return df


def convert_txt_to_csv(directory_path):
    try:
        for filename in os.listdir(directory_path):
            # For every file with .txt extensions...
            if filename.endswith(".txt"):
                old_path = os.path.join(directory_path, filename)
                # Replaces .txt with .csv extension
                new_filename = filename.replace(".txt", ".csv")
                new_path = os.path.join(directory_path, new_filename)
                os.rename(old_path, new_path)
                # Print the renamed files
                print(f"    Renamed: {old_path} -> {new_path}")
    except FileNotFoundError:
        print(f"Error: Directory not found at {directory_path}")
    except Exception as e:
        print(f"An error occurred: {e}")


def main() -> None:
    # Get the current working dir
    script_dir = resolve_abs_path()
    date = ""

    if len(sys.argv) != 2:
        print("Date arguement not provided. Pls provide in YYYY-MM-DD Format.")
        return
    
    date = parse_date_from_arg(date)
    print(date)

    # Change the relative working dir
    relative_data_path = f"../raw/static/sl_gtfs/{date}" 
    directory_path = os.path.join(script_dir, relative_data_path)

    convert_txt_to_csv(directory_path)
    
    routes_df = read_csv(f"{directory_path}/routes.csv")
    trips_df = read_csv(f"{directory_path}/trips.csv")
    stop_times_df = read_csv(f"{directory_path}/stop_times.csv")
    stops_df = read_csv(f"{directory_path}/stops.csv")

    joined_df = join_on_route_id(trips_df, routes_df)
    del trips_df
    del routes_df
    
    bus_data = joined_df[joined_df['route_type'] == BUS_ID]
    bus_data_with_stop_times = join_on_trip_id(bus_data, stop_times_df)
    del stop_times_df
    del bus_data

    bus_data_with_stop_times_with_location = join_on_stop_id(
        bus_data_with_stop_times, stops_df
    )
    
    parent_dir = os.path.dirname(script_dir)
    output_dir = os.path.join(parent_dir, "output")
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, f"bus_data_cleaned_{date}.csv")
    bus_data_with_stop_times_with_location.to_csv(output_path, index=False)

    print("Saved cleaned file to:", output_path)


if __name__ == "__main__":
    main()
