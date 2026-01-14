from django.core.management.base import BaseCommand
from django.conf import settings
import time
import requests
import jwt
import pika
import json
from google.transit import gtfs_realtime_pb2
from datetime import datetime
from poller.models import GTFSTrip, GTFSRoute, GTFSStop
from django.conf import settings
from datetime import time as dt_time

# Set the threshold for when the delay message should be sent.
# We don't want to notify user is delay is only a few seconds, for example
DELAY_THRESHOLD = 5

# Runs the delay monitoring service
class Command(BaseCommand):
    def __init__(self):
        super().__init__()
        self.service_token = self.generate_service_token()

    # Generate JWT token for authenticating with user service
    def generate_service_token(self):
        return jwt.encode(
            {'service': 'polling-service'},
            settings.SERVICE_SECRET_KEY,
            algorithm='HS256'
        )

    # Get all favorites from user service
    def fetch_favorites(self):
        try:
            response = requests.get(
                f'{settings.USER_SERVICE_URL}/api/internal/favorites/',
                headers={'X-Service-Token': self.service_token},
                timeout=10
            )
            response.raise_for_status()
            return response.json()['favorites']
        except requests.RequestException as e:
            self.stdout.write(self.style.ERROR(f'Error fetching favorites: {e}'))
            return []

    # Check TripUpdates.pb for delays
    def fetch_trip_updates(self):
        try:
            response = requests.get(settings.GTFS_REALTIME_URL, timeout=10)
            response.raise_for_status()
            
            feed = gtfs_realtime_pb2.FeedMessage()
            feed.ParseFromString(response.content)
            
            delays = []
            for entity in feed.entity:
                if entity.HasField('trip_update'):
                    trip_update = entity.trip_update
                    trip_id = trip_update.trip.trip_id
                    
                    # Look up trip in static data to get direction_id
                    try:
                        trip = GTFSTrip.objects.select_related('route').get(trip_id=trip_id)
                        
                        for stop_time_update in trip_update.stop_time_update:
                            if stop_time_update.HasField('arrival'):
                                delay_seconds = stop_time_update.arrival.delay
                                stop_id = int(stop_time_update.stop_id)
                                
                                delays.append({
                                    'trip_id': trip_id,
                                    'route_id': trip.route.route_id,
                                    'route_short_name': trip.route.route_short_name,
                                    'direction_id': trip.direction_id,
                                    'direction_name': trip.trip_headsign,
                                    'stop_id': stop_id,
                                    'delay_minutes': delay_seconds / 60,
                                })
                    except GTFSTrip.DoesNotExist:
                        continue
            
            return delays
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error fetching trip updates: {e}'))
            return []

    # This only runs if TEST_MODE in .env is set to True. 
    # If a valid stop_id, route_id and direction_id exists in database, an email will be sent as if a delay has occured
    def fetch_trip_updates_test_mode(self):
        self.stdout.write(self.style.WARNING('TEST MODE: Generating fake delays'))

        favorites = self.fetch_favorites()
        
        delays = []
        for fav in favorites:
            delays.append({
                'trip_id': f'test_trip_{fav["id"]}',
                'route_id': fav['route_id'],
                'route_short_name': fav.get('route_short_name', fav['route_id']),
                'direction_id': fav['direction_id'],
                'direction_name': fav.get('direction_name', ''), 
                'stop_id': fav['stop_id'],
                'stop_name': fav.get('stop_name', ''), 
                'delay_minutes': settings.TEST_DELAY_MINUTES,
            })
        
        return delays


    # Publish delay event to RabbitMQ
    def publish_to_rabbitmq(self, event):
        try:
            credentials = pika.PlainCredentials(
                settings.RABBITMQ_USER,
                settings.RABBITMQ_PASS
            )
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=settings.RABBITMQ_HOST,
                    port=settings.RABBITMQ_PORT,
                    credentials=credentials
                )
            )
            channel = connection.channel()
            
            # Declare queue
            channel.queue_declare(queue='delay_notifications', durable=True)
            
            # Publish message
            channel.basic_publish(
                exchange='',
                routing_key='delay_notifications',
                body=json.dumps(event),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                )
            )
            
            connection.close()
            self.stdout.write(self.style.SUCCESS(f'Published event for user {event["user_id"]}'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error publishing to RabbitMQ: {e}'))

    # Check if current time is within the favorite's time window specified by user
    def is_in_time_window(self, current_time, window_start, window_end):
        start = dt_time.fromisoformat(window_start)
        end = dt_time.fromisoformat(window_end)
        return start <= current_time <= end

    # If match - send message to notification service
    def match_and_notify(self):
        favorites = self.fetch_favorites()

        # Check for test mode - if on, delay will always happen given a valid id-combo in the user-service database
        if settings.TEST_MODE:
            delays = self.fetch_trip_updates_test_mode()
        else:
            delays = self.fetch_trip_updates()

        
        if not favorites:
            self.stdout.write(self.style.WARNING('No favorites found'))
            return
        
        if not delays:
            self.stdout.write(self.style.WARNING('No delay data available'))
            return
        
        current_time = datetime.now().time()
        current_day = datetime.now().strftime('%a').upper()[:3]
        
        matches_found = 0
        
        for delay in delays:
            # Only process significant delays
            if delay['delay_minutes'] < DELAY_THRESHOLD:
                continue
            
            # Find matching favorites
            for fav in favorites:
                # Check if delay matches favorite
                if (str(fav['stop_id']) == str(delay['stop_id']) and
                    str(fav['route_id']) == str(delay['route_id']) and
                    fav.get('direction_id') == delay.get('direction_id') and
                    current_day in fav['days_of_week'] and
                    self.is_in_time_window(current_time, fav['window_start'], fav['window_end'])):
                    
                    matches_found += 1
                    
                    # Publish to RabbitMQ
                    event = {
                        'user_id': fav['user_id'],
                        'favorite_id': fav['id'],
                        'route_id': delay['route_id'],
                        'route_short_name': delay.get('route_short_name'), 
                        'stop_id': delay['stop_id'],
                        'stop_name': fav.get('stop_name'),  
                        'direction_id': delay.get('direction_id'),
                        'direction_name': delay.get('direction_name'),  
                        'delay_minutes': round(delay['delay_minutes'], 1),
                        'timestamp': datetime.now().isoformat(),
                    }
                    
                    self.publish_to_rabbitmq(event)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Poll complete: {len(delays)} delays, {len(favorites)} favorites, {matches_found} matches'
            )
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting polling service...'))
        self.stdout.write(f'User service URL: {settings.USER_SERVICE_URL}')
        self.stdout.write(f'RabbitMQ: {settings.RABBITMQ_HOST}:{settings.RABBITMQ_PORT}')
        self.stdout.write(f'Polling interval: {settings.POLLING_INTERVAL} seconds')
        
        while True:
            try:
                self.stdout.write(self.style.WARNING(f'\n--- Polling at {datetime.now()} ---'))
                self.match_and_notify()
                
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING('\nShutting down polling service...'))
                break
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Unexpected error: {e}'))
            
            # Wait before next poll
            time.sleep(settings.POLLING_INTERVAL)