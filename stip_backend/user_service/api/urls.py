from django.urls import path, include
from .views import RegisterView, FavoriteViewSet, CustomTokenObtainPairView, health_check, InternalViewSet, DeleteMeView
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.routers import DefaultRouter

# Default router
router = DefaultRouter()
router.register(r'favorites', FavoriteViewSet, basename='favorites')

# Internal router for service communication
internal_router = DefaultRouter()
internal_router.register(r'internal', InternalViewSet, basename='internal')

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('health/', health_check, name='health_check'),
    path('me/', DeleteMeView.as_view(), name='delete_me'),
    path('', include(router.urls)),
    path('', include(internal_router.urls)),
]


