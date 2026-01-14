from django.db import models
from django.contrib.auth.models import User

# Favorite Route/Line stop model
class FavoriteRouteStop(models.Model):
    class Meta:
        db_table = "favorite_route_stop"

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    stop_id = models.BigIntegerField()
    stop_name = models.CharField(max_length=255)
    
    route_id = models.CharField(max_length=20)
    route_short_name = models.CharField(max_length=50)
    route_long_name = models.CharField(max_length=255, blank=True, null=True)  
    
    direction_id = models.IntegerField()
    direction_name = models.CharField(max_length=255, blank=True, null=True) 
    
    window_start = models.TimeField()
    window_end = models.TimeField()
    days_of_week = models.JSONField(default=list)