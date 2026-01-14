from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
import pika
import json
import requests
import jwt

class Command(BaseCommand):
    def __init__(self):
        super().__init__()
        self.service_token = self.generate_service_token()

    # Generate JWT token for authenticating with user service
    def generate_service_token(self):
        return jwt.encode(
            {'service': 'notification-service'},
            settings.SERVICE_SECRET_KEY,
            algorithm='HS256'
        )

    # Fetch user data from user service
    def fetch_user_data(self, user_ids):
        try:
            response = requests.post(
                f'{settings.USER_SERVICE_URL}/api/internal/users/',
                headers={'X-Service-Token': self.service_token},
                json={'user_ids': user_ids},
                timeout=10
            )
            response.raise_for_status()
            return response.json()['users']
        except requests.RequestException as e:
            self.stdout.write(self.style.ERROR(f'Error fetching user data: {e}'))
            return []

    # Send email for delay
    def send_delay_email(self, user, event):
        route_name = event.get('route_short_name') or event['route_id']
        stop_name = event.get('stop_name') or f"Stop {event['stop_id']}"
        direction = event.get('direction_name') or f"Direction {event.get('direction_id', 'Unknown')}"
        delay = int(event['delay_minutes'])
        
        subject = f'Delay Alert: Line {route_name}'
        
        message = f'''Hi {user.get("first_name") or user["username"]},

Your Line {route_name} at {stop_name} is delayed by {delay} minutes.

Direction: {direction}

Safe travels!
'''
        
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email='noreply@stip.com',
                recipient_list=[user['email']],
                fail_silently=False,
            )
            self.stdout.write(self.style.SUCCESS(f'Email sent to {user["email"]}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to send email: {e}'))

    # Process incoming delay notification
    def process_message(self, ch, method, properties, body):
        try:
            event = json.loads(body)
            self.stdout.write(f'\n--- New delay event received ---')
            self.stdout.write(f'Route: {event["route_id"]}, Stop: {event["stop_id"]}, Delay: {event["delay_minutes"]} min')
            
            # Fetch user data
            users = self.fetch_user_data([event['user_id']])
            
            if users:
                self.send_delay_email(users[0], event)
            else:
                self.stdout.write(self.style.WARNING(f'User {event["user_id"]} not found'))
            
            # Acknowledge message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error processing message: {e}'))
            # Reject and requeue message
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting notification service...'))
        self.stdout.write(f'User service URL: {settings.USER_SERVICE_URL}')
        self.stdout.write(f'RabbitMQ: {settings.RABBITMQ_HOST}:{settings.RABBITMQ_PORT}')
        self.stdout.write(self.style.SUCCESS('Waiting for messages...\n'))
        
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
            
            # Set QoS to process one message at a time
            channel.basic_qos(prefetch_count=1)
            
            # Start consuming
            channel.basic_consume(
                queue='delay_notifications',
                on_message_callback=self.process_message
            )
            
            channel.start_consuming()
            
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\nShutting down notification service...'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Connection error: {e}'))