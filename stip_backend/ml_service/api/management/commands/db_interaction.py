"""
This script takes the final feature selected CSV and uploads it to the PostgreSQL database
under the table 'bus_data'. If the table does not exist, it is created, otherwise it appends to it.
"""

from pathlib import Path
import pandas as pd
import os
import sys
import io
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parent

def build_paths_from_date(service_date):
    """
    Given a date string like '2025-01-01', construct CSV path.
    """
    data_dir = BASE_DIR.parent
    csv_path = data_dir / f"output/bus_data_feature_selected_{service_date}.csv"
    return csv_path

def get_sqlalchemy_engine():
    """Create SQLAlchemy engine for pandas to_sql"""
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = os.environ.get('DB_PORT', '5432')
    db_user = os.environ.get('DB_USER')
    db_password = os.environ.get('DB_PASSWORD')
    db_name = os.environ.get('ML_DB_NAME')
    
    db_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    return create_engine(db_url)

def load_final_bus_csv_to_db(csv_path: str, date: str) -> None:
    print(f"Loading CSV into DataFrame: {csv_path}")

    if not os.path.exists(csv_path):
        print(f"ERROR: CSV file not found: {csv_path}")
        return

    try:
        df = pd.read_csv(csv_path)
        print(f"Loaded {len(df):,} rows from CSV.")
    except Exception as e:
        print(f"ERROR reading CSV: {e}")
        return

    table_name = "bus_data"
    print(f"Writing data into PostgreSQL table '{table_name}'...")

    try:
        import psycopg2
        
        db_host = os.environ.get('DB_HOST', 'localhost')
        db_port = int(os.environ.get('DB_PORT', '5432'))
        db_user = os.environ.get('DB_USER')
        db_password = os.environ.get('DB_PASSWORD')
        db_name = os.environ.get('ML_DB_NAME')
        
        conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            dbname=db_name
        )
        
        cursor = conn.cursor()
        
        # Create table if it doesn't exist
        print("Ensuring table exists...")
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                date DATE,
                route_id BIGINT,
                route_type INTEGER,
                route_direction TEXT,
                hour INTEGER,
                day_of_week INTEGER,
                stop_sequence INTEGER,
                season INTEGER,
                ground_truth REAL,
                line_name TEXT,
                hist_avg_delay REAL
            )
        """)
        conn.commit()
        
        # Convert DataFrame to CSV in memory
        buffer = io.StringIO()
        df.to_csv(buffer, index=False, header=False)
        buffer.seek(0)
        
        cursor.copy_from(
            buffer,
            table_name,
            sep=',',
            columns=df.columns.tolist(),
            null=''
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"Successfully wrote {len(df):,} rows to table '{table_name}'.")
        print("\nPreview of stored data:")
        print(df.head())
        
    except Exception as e:
        print(f"ERROR writing to PostgreSQL: {e}")
        return

    print("Database operation completed.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage:")
        print("  python db_interaction.py YYYY-MM-DD")
        print("Example:")
        print("  python db_interaction.py 2025-01-01")
        sys.exit(1)

    service_date = sys.argv[1]
    
    # Build path from date
    csv_path = build_paths_from_date(service_date)
    
    print(f"Input CSV: {csv_path}\n")

    load_final_bus_csv_to_db(csv_path, service_date)