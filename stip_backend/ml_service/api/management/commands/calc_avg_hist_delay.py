import sys
import time
import os
import psycopg2

def update_hist_avg_delay():
    start_time = time.time()
    
    # Get connection parameters from environment
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = int(os.environ.get('DB_PORT', '5432'))
    db_user = os.environ.get('DB_USER')
    db_password = os.environ.get('DB_PASSWORD')
    db_name = os.environ.get('ML_DB_NAME')
    
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            dbname=db_name
        )
        
        with conn.cursor() as cursor:
            # Add column if needed
            try:
                cursor.execute("""
                    ALTER TABLE bus_data 
                    ADD COLUMN IF NOT EXISTS hist_avg_delay REAL
                """)
                conn.commit()
            except Exception as e:
                print(f"Note: {e}")
                conn.rollback()

            # Create index
            print("Creating index on route_id, route_direction...")
            try:
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_route_direction 
                    ON bus_data(route_id, route_direction)
                """)
                conn.commit()
            except Exception as e:
                print(f"Index note: {e}")

            # Get all unique route combinations
            print("Getting unique routes...")
            cursor.execute("""
                SELECT DISTINCT route_id, route_direction 
                FROM bus_data 
                WHERE hist_avg_delay IS NULL
                ORDER BY route_id, route_direction
            """)
            routes = cursor.fetchall()
            total_routes = len(routes)
            print(f"Found {total_routes} routes to process")

            # Process in batches
            batch_size = 100
            for i in range(0, total_routes, batch_size):
                batch = routes[i:i+batch_size]
                print(f"Processing routes {i+1}-{min(i+batch_size, total_routes)} of {total_routes}...")
                
                for route_id, route_direction in batch:
                    # Calculate average for this route
                    cursor.execute("""
                        SELECT AVG(ground_truth) 
                        FROM bus_data 
                        WHERE route_id = %s AND route_direction = %s
                    """, (route_id, route_direction))
                    
                    avg_delay = cursor.fetchone()[0]
                    
                    # Update all rows for this route
                    cursor.execute("""
                        UPDATE bus_data 
                        SET hist_avg_delay = %s 
                        WHERE route_id = %s 
                          AND route_direction = %s 
                          AND hist_avg_delay IS NULL
                    """, (avg_delay, route_id, route_direction))
                
                # Commit after each batch
                conn.commit()
                print(f"  Committed batch {i//batch_size + 1}")
        
        conn.close()
        
    except Exception as e:
        print(f"Database error: {e}")
        if conn:
            conn.rollback()
        sys.exit(1)

    elapsed = time.time() - start_time
    print(f"Calculation took {elapsed:.2f} seconds.")

if __name__ == "__main__":
    update_hist_avg_delay()