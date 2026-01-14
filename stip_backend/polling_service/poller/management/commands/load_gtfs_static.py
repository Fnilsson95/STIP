from django.core.management.base import BaseCommand
from django.conf import settings
from poller.models import GTFSRoute, GTFSTrip, GTFSStop
import requests
import zipfile
import csv
import io

# Loads TFS static data from ZIP file
class Command(BaseCommand):
    def handle(self, *args, **options):
        self.stdout.write('Downloading GTFS static data...')
        
        try:
            response = requests.get(settings.GTFS_STATIC_URL, timeout=30)
            response.raise_for_status()
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # Load stops
                self.stdout.write('Loading stops...')
                with z.open('stops.txt') as f:
                    reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'))
                    stops_created = 0
                    for row in reader:
                        GTFSStop.objects.update_or_create(
                            stop_id=int(row['stop_id']),
                            defaults={
                                'stop_name': row['stop_name'],
                                'stop_lat': float(row['stop_lat']),
                                'stop_lon': float(row['stop_lon']),
                            }
                        )
                        stops_created += 1
                    self.stdout.write(self.style.SUCCESS(f'Loaded {stops_created} stops'))
                
                # Load routes
                self.stdout.write('Loading routes...')
                with z.open('routes.txt') as f:
                    reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'))
                    routes_created = 0
                    for row in reader:
                        GTFSRoute.objects.update_or_create(
                            route_id=row['route_id'],
                            defaults={
                                'route_short_name': row.get('route_short_name', ''),
                                'route_long_name': row.get('route_long_name', ''),
                            }
                        )
                        routes_created += 1
                    self.stdout.write(self.style.SUCCESS(f'Loaded {routes_created} routes'))
                
                # Load trips
                self.stdout.write('Loading trips...')
                with z.open('trips.txt') as f:
                    reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'))
                    trips_created = 0
                    for row in reader:
                        GTFSTrip.objects.update_or_create(
                            trip_id=row['trip_id'],
                            defaults={
                                'route_id': row['route_id'],
                                'direction_id': int(row['direction_id']),
                                'service_id': row['service_id'],
                                'trip_headsign': row.get('trip_headsign', ''),
                            }
                        )
                        trips_created += 1
                    self.stdout.write(self.style.SUCCESS(f'Loaded {trips_created} trips'))

                # Load stop_times to get headsigns
                self.stdout.write('Loading stop times with headsigns...')
                with z.open('stop_times.txt') as f:
                    reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'))
                    
                    # Build a mapping of trip_id to headsign from first stop
                    trip_headsigns = {}
                    for row in reader:
                        trip_id = row['trip_id']
                        headsign = row.get('stop_headsign', '').strip()
                        
                        # Only store the first headsign we see for each trip
                        if headsign and trip_id not in trip_headsigns:
                            trip_headsigns[trip_id] = headsign

                # Update trips with headsigns
                self.stdout.write('Updating trips with headsigns...')
                updated = 0
                for trip_id, headsign in trip_headsigns.items():
                    GTFSTrip.objects.filter(trip_id=trip_id).update(trip_headsign=headsign)
                    updated += 1

                self.stdout.write(self.style.SUCCESS(f'Updated {updated} trips with headsigns'))
            
            self.stdout.write(self.style.SUCCESS('GTFS static data loaded successfully!'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error loading GTFS data: {e}'))