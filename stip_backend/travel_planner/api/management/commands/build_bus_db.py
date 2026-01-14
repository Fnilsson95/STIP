from django.core.management.base import BaseCommand
from pathlib import Path
import pandas as pd
import shutil
from django.db import connection
import subprocess
import sys


class Command(BaseCommand):
    help = 'Build bus database from GTFS static data'

    def handle(self, *args, **options):
        from .download_static_data import main as download_gtfs
        
        self.stdout.write("Downloading GTFS static data...")
        
        try:
            # Call download function and get GTFS directory path
            GTFS_DIR = download_gtfs()
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to download GTFS: {e}"))
            return
        
        self.stdout.write(f"GTFS directory: {GTFS_DIR}")

        
        # Load GTFS files
        try:
            routes = pd.read_csv(GTFS_DIR / "routes.txt", dtype=str)
            trips = pd.read_csv(GTFS_DIR / "trips.txt", dtype=str)
            stop_times = pd.read_csv(GTFS_DIR / "stop_times.txt", dtype=str)
            stops = pd.read_csv(GTFS_DIR / "stops.txt", dtype=str)
        except FileNotFoundError as e:
            self.stdout.write(self.style.ERROR(f"Missing GTFS file: {e}"))
            return

        # Ensure route_type is string
        if "route_type" in routes.columns:
            routes["route_type"] = routes["route_type"].astype(str)

        # Filter bus routes (route_type = 700)
        bus_routes = routes[routes["route_type"] == "700"].copy()
        self.stdout.write(f"Number of bus routes (route_type=700): {len(bus_routes)}")

        # Join routes and trips
        bus_trips = trips.merge(
            bus_routes[["route_id", "route_short_name"]],
            on="route_id",
            how="inner",
        )

        # Count stops per trip
        stop_counts = stop_times.groupby("trip_id").size().reset_index(name="n_stops")
        bus_trips = bus_trips.merge(stop_counts, on="trip_id", how="inner")

        # Handle missing direction_id
        if "direction_id" not in bus_trips.columns:
            bus_trips["direction_id"] = "0"

        bus_trips["n_stops"] = bus_trips["n_stops"].astype(int)

        # Select representative trip per route+direction (highest stop count)
        bus_trips["rank"] = bus_trips.groupby(
            ["route_id", "direction_id"]
        )["n_stops"].rank(method="first", ascending=False)

        selected_trips = bus_trips[bus_trips["rank"] == 1][
            ["route_id", "route_short_name", "trip_id", "direction_id", "trip_headsign"]
        ]

        self.stdout.write(f"Selected trips: {len(selected_trips)}")

        # Get ordered stops
        ordered_stops = selected_trips.merge(stop_times, on="trip_id", how="inner")
        ordered_stops["stop_sequence"] = ordered_stops["stop_sequence"].astype(int)

        # Handle stop_headsign
        if "stop_headsign" in ordered_stops.columns:
            ordered_stops["stop_headsign"] = ordered_stops["stop_headsign"].fillna(
                ordered_stops["trip_headsign"]
            )
        else:
            ordered_stops["stop_headsign"] = ordered_stops["trip_headsign"]

        # Join stop names
        ordered_stops = ordered_stops.merge(
            stops[["stop_id", "stop_name"]],
            on="stop_id",
            how="left",
        )

        # Sort
        ordered_stops = ordered_stops.sort_values(
            by=["route_short_name", "direction_id", "stop_sequence"]
        )

        # Final output
        final_output = ordered_stops[
            ["route_short_name", "route_id", "direction_id", "stop_headsign", 
             "stop_sequence", "stop_id", "stop_name"]
        ].copy()

        self.stdout.write(f"Total rows: {len(final_output)}")

        # Write to PostgreSQL using Django connection
        try:
            with connection.cursor() as cursor:
                # Drop existing table (clears any partial data)
                self.stdout.write("Dropping existing table...")
                cursor.execute("DROP TABLE IF EXISTS bus_stop_sequence CASCADE")
                
                # Create bus_stop_sequence table
                self.stdout.write("Creating table...")
                cursor.execute("""
                    CREATE TABLE bus_stop_sequence (
                        route_short_name TEXT,
                        route_id TEXT,
                        direction_id TEXT,
                        stop_headsign TEXT,
                        stop_sequence INTEGER,
                        stop_id TEXT,
                        stop_name TEXT
                    )
                """)
                
                # Prepare all data as tuples for batch insert
                self.stdout.write("Preparing data for batch insert...")
                data_to_insert = [
                    (
                        row['route_short_name'],
                        row['route_id'],
                        row['direction_id'],
                        row['stop_headsign'],
                        row['stop_sequence'],
                        row['stop_id'],
                        row['stop_name']
                    )
                    for _, row in final_output.iterrows()
                ]
            
                self.stdout.write("Inserting data in batch...")
                insert_query = """
                    INSERT INTO bus_stop_sequence 
                    (route_short_name, route_id, direction_id, stop_headsign, 
                     stop_sequence, stop_id, stop_name)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                
                cursor.executemany(insert_query, data_to_insert)
                self.stdout.write(f"Inserted {len(data_to_insert)} rows")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Database error: {e}"))
            return

        self.stdout.write(self.style.SUCCESS("Bus database built successfully!"))
        
        # Cleanup GTFS directory
        if GTFS_DIR.exists():
            shutil.rmtree(GTFS_DIR)
            self.stdout.write("Cleaned up GTFS directory")