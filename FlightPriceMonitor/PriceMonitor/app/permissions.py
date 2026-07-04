from rest_framework.permissions import BasePermission

from .models import UserProfile


class IsAdminUser(BasePermission):
    """Allow access only to users whose profile role is ADMIN.

    Regular (role=USER) authenticated users receive 403.
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and hasattr(user, 'profile')
            and user.profile.role == UserProfile.Role.ADMIN
        )
