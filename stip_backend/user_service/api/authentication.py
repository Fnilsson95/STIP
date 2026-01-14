from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings
import jwt

"""
Service tokens are used by other services for communication, more specifically
the polling service and notification service to get user data.
"""

class ServiceTokenAuthentication(BaseAuthentication):
    """
    Authentication for service-to-service calls using JWT tokens
    """
    def authenticate(self, request):
        service_token = request.headers.get('X-Service-Token')
        if not service_token:
            return None
        
        try:
            payload = jwt.decode(
                service_token,
                settings.SERVICE_SECRET_KEY,
                algorithms=['HS256']
            )
            
            service_name = payload.get('service')
            if service_name not in settings.TRUSTED_SERVICES:
                raise AuthenticationFailed('Unknown service')
            
            return (ServiceUser(service_name), None)
            
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid service token')


class ServiceUser:
    """Represents an authenticated service"""
    def __init__(self, service_name):
        self.service_name = service_name
        self.is_authenticated = True
        self.is_service = True
        self.is_staff = False
        self.is_superuser = False
    
    def __str__(self):
        return f'Service: {self.service_name}'