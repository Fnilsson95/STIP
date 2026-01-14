"""
The point of this script is combining all of the parts of the data pipeline so that it can be run with one command.
"""

from django.core.management.base import BaseCommand
import shutil
import sys
from datetime import date, datetime, timedelta
import subprocess
from pathlib import Path
from django.db import connection
import time

# Import resource monitoring utilities
try:
    from .utils import check_system_resources, log_resource_usage
except ImportError:
    # Fallback if utils not available
    def check_system_resources(min_memory_gb=2, min_disk_gb=5):
        return True, "Resource monitoring not available"
    def log_resource_usage():
        pass


class Command(BaseCommand):
    help = 'Run the full data pipeline for historical bus data'

    def add_arguments(self, parser):
        parser.add_argument('start_date', type=str, help='Start date (YYYY-MM-DD)')
        parser.add_argument('end_date', type=str, help='End date (YYYY-MM-DD)')
        parser.add_argument('week_interval', type=int, help='Week interval (e.g., 1 for every week, 3 for every 3rd week)')

    def handle(self, *args, **options):
        start_date_str = options['start_date']
        end_date_str = options['end_date']
        week_interval = options['week_interval']
        
        self.run_full_pipeline(start_date_str, end_date_str, week_interval)
        self.stdout.write(self.style.SUCCESS('Pipeline completed successfully!'))

    def check_date_exists(self, day: date):
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM pg_catalog.pg_tables
                        WHERE schemaname = 'public'
                        AND tablename = 'bus_data'
                    )
                """)
                table_exists = cursor.fetchone()[0]

                if not table_exists:
                    self.stdout.write("Table 'bus_data' does not exist.")
                    return False

                cursor.execute(
                    "SELECT EXISTS(SELECT 1 FROM bus_data WHERE date = %s)",
                    (str(day),)
                )
                exists = cursor.fetchone()[0]

            if exists:
                self.stdout.write(f"Date {day} already exists, skipping...")
            return bool(exists)
        
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Database error: {e}"))
            return False

    def run_pipeline(self, date: date, base_dir: Path):
        self.stdout.write(f"\nProcessing date: {date}")
        
        # Check system resources before starting
        can_continue, message = check_system_resources(min_memory_gb=2, min_disk_gb=5)
        if not can_continue:
            self.stdout.write(self.style.WARNING(f"WARNING: {message}"))
            self.stdout.write("Waiting 30 seconds for system to recover...")
            time.sleep(30)
        else:
            self.stdout.write(self.style.SUCCESS(message))
        
        log_resource_usage()

        scripts = [
            "download_historical_static_data.py",
            "clean_data.py",
            "final_delay_extract.py",
            "select_features.py",
            "db_interaction.py"
        ]

        # Run download script separately with --start-date argument
        self.stdout.write("Running: download_historical_rt_data.py")
        log_resource_usage()
        subprocess.run(
            [sys.executable, str(base_dir / "download_historical_rt_data.py"), "--start-date", str(date)], 
            check=True
        )

        # Run the rest of the scripts with date argument
        for script in scripts:
            script_path = base_dir / script
            self.stdout.write(f"Running: {script}")
            log_resource_usage()
            subprocess.run([sys.executable, str(script_path), str(date)], check=True)
            
            # Small delay between scripts to let system breathe
            time.sleep(2)
        
        log_resource_usage()
        self.stdout.write(self.style.SUCCESS(f"Completed processing for {date}"))

    def delete_old_data(self):
        parent_dir = Path(__file__).parent.parent
        folders = ["output", "raw"]

        for folder_name in folders:
            folder_path = parent_dir / folder_name
            if folder_path.exists() and folder_path.is_dir():
                shutil.rmtree(folder_path)
                self.stdout.write(f"Deleted folder: {folder_path}")
            else:
                self.stdout.write(f"Folder does not exist: {folder_path}")

    def run_full_pipeline(self, startDateStr: str, endDateStr: str, weekInterval: int):
        self.stdout.write(self.style.SUCCESS(f"Starting data pipeline for dates: {startDateStr} - {endDateStr}..."))

        startDate = datetime.strptime(startDateStr, "%Y-%m-%d").date()
        endDate = datetime.strptime(endDateStr, "%Y-%m-%d").date()

        # Base directory for scripts - management/commands/
        base_dir = Path(__file__).parent

        currentDate = startDate

        while currentDate <= endDate:
            days_until_sunday = 6 - currentDate.weekday()
            week_end = min(currentDate + timedelta(days=days_until_sunday), endDate)

            # Generate all dates for this week
            week = [currentDate + timedelta(days=i) for i in range((week_end - currentDate).days + 1)]

            for day in week:
                if self.check_date_exists(day):
                    continue
                
                self.stdout.write(f"\n{'='*60}")
                self.stdout.write(f"Processing day: {day}")
                self.stdout.write(f"{'='*60}\n")
                
                self.run_pipeline(day, base_dir)
                self.delete_old_data()
                
                # Give system time to recover between days
                self.stdout.write("\nWaiting 5 seconds before next day...")
                time.sleep(5)

            currentDate = week_end + timedelta(days=1)
            currentDate += timedelta(weeks=weekInterval - 1)
        
        # Run calc_avg_hist_delay at the end
        self.stdout.write("\nRunning final calculation: calc_avg_hist_delay.py")
        log_resource_usage()
        subprocess.run([sys.executable, str(base_dir / "calc_avg_hist_delay.py")], check=True)
        
        self.stdout.write(self.style.SUCCESS("\n" + "="*60))
        self.stdout.write(self.style.SUCCESS("PIPELINE COMPLETED SUCCESSFULLY"))
        self.stdout.write(self.style.SUCCESS("="*60))
