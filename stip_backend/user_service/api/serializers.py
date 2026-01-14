from rest_framework import serializers
from django.contrib.auth.models import User
from .models import FavoriteRouteStop

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "password", "email"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteRouteStop
        fields = [
            'id',
            'user',
            'stop_id',
            'stop_name',
            'route_id',
            'route_short_name', 
            'route_long_name',
            'direction_id',
            'direction_name',
            'window_start',
            'window_end',
            'days_of_week',
        ]
        read_only_fields = ['id', 'user']