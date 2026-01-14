"""
Local routing for the travel_planner

Whenever we get a call for the URLs below (/api/trips or /api/stops/)
Django sends the request to the correct view.
"""

# Travel_planner/api/urls.py - url list
from django.urls import path
from . import views

urlpatterns = [
    path("health/", views.health_check, name="health"),
    path("stops/search/", views.stop_search, name="stop-search"),
    path("trips/search/", views.trip_search, name="trip-search"),
    path("full-trip/search/", views.full_trip_search, name="full_trip_search"),
    path("bus-lines/", views.bus_lines, name="bus-lines"),
]
