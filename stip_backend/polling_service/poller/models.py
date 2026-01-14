from django.db import models

# polling_service/poller/models.py
from django.db import models

class GTFSRoute(models.Model):
    route_id = models.CharField(max_length=255, primary_key=True)
    route_short_name = models.CharField(max_length=50)
    route_long_name = models.CharField(max_length=255)
    
    def __str__(self):
        return f"{self.route_short_name} - {self.route_long_name}"

class GTFSTrip(models.Model):
    trip_id = models.CharField(max_length=50, primary_key=True)
    route = models.ForeignKey(GTFSRoute, on_delete=models.CASCADE)
    direction_id = models.IntegerField()
    service_id = models.CharField(max_length=50)
    trip_headsign = models.CharField(max_length=255, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['route', 'direction_id']),
        ]
    
    def __str__(self):
        return f"{self.trip_id} - Direction {self.direction_id}"

class GTFSStop(models.Model):
    stop_id = models.BigIntegerField(primary_key=True)
    stop_name = models.CharField(max_length=255)
    stop_lat = models.FloatField()
    stop_lon = models.FloatField()
    
    def __str__(self):
        return self.stop_name
