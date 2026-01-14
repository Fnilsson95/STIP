from rest_framework.permissions import BasePermission

class IsServiceAuthenticated(BasePermission):
    """
    Permission class for internal service endpoints
    """
    def has_permission(self, request, view):
        return (
            hasattr(request.user, 'is_service') and 
            request.user.is_service
        )