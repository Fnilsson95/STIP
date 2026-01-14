from django.shortcuts import render
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from .serializers import RegisterSerializer, FavoriteSerializer
from django.contrib.auth.models import User
from .models import FavoriteRouteStop
from django.contrib.auth import authenticate, login
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView   
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.decorators import action
from .authentication import ServiceTokenAuthentication
from .permissions import IsServiceAuthenticated
from django.contrib.auth.models import User

class RegisterView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

# Custom Token to include is_staff/is_superuser to the login response and JWT payload
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["is_staff"] = self.user.is_staff
        data["is_superuser"] = self.user.is_superuser
        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

def health_check(request):
    return JsonResponse({
        "status": "ok",
        "service": "user-service",
        "message": "User Service is healthy and running!"
    }, status=200)

class FavoriteViewSet(ModelViewSet):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return FavoriteRouteStop.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

# Internal API endpoints for service-to-service communication
class InternalViewSet(ViewSet):
    authentication_classes = [ServiceTokenAuthentication]
    permission_classes = [IsServiceAuthenticated]
    
    # Get all favorites across all users. 
    # Used by polling service to match with real-time delays
    @action(detail=False, methods=['get'], url_path='favorites')
    def get_all_favorites(self, request):
        favorites = FavoriteRouteStop.objects.select_related('user').all()
        
        data = []
        for fav in favorites:
            data.append({
                'id': fav.id,
                'user_id': fav.user.id,
                'stop_id': fav.stop_id,
                'stop_name': fav.stop_name,
                'route_id': fav.route_id,
                'route_short_name': fav.route_short_name, 
                'direction_id': fav.direction_id,
                'direction_name': fav.direction_name,  
                'window_start': fav.window_start.isoformat(),
                'window_end': fav.window_end.isoformat(),
                'days_of_week': fav.days_of_week,
            })
        
        return Response({'favorites': data})
    
    # Get user information by user IDs. Used by notification service to send emails
    @action(detail=False, methods=['post'], url_path='users')
    def get_users_by_ids(self, request):
        user_ids = request.data.get('user_ids', [])
        
        if not isinstance(user_ids, list):
            return Response(
                {'error': 'user_ids must be a list'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        users = User.objects.filter(id__in=user_ids)
        
        data = []
        for user in users:
            data.append({
                'id': user.id,
                'email': user.email,
                'username': user.username,
            })
        
        return Response({'users': data})

# required for clear Postman creation dummies
class DeleteMeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
