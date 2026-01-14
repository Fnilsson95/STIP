from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from api.views import InternalViewSet
from rest_framework.routers import DefaultRouter

def health_check(request):
    return JsonResponse({"status": "healthy"})

# Internal router at root level
internal_router = DefaultRouter()
internal_router.register(r'', InternalViewSet, basename='internal')

urlpatterns = [
    path("admin/", admin.site.urls),
    path('api/user/', include("api.urls")),
    path('api/internal/', include(internal_router.urls)),
    path("", health_check),
]