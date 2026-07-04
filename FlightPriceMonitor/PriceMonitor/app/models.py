from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Extra per-user data (role) attached to Django's built-in User."""

    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        USER = 'user', 'User'

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile'
    )
    role = models.CharField(
        max_length=10, choices=Role.choices, default=Role.USER
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} ({self.role})'


class PriceAlert(models.Model):
    """A user's request to be notified when a route drops below a price."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        TRIGGERED = 'triggered', 'Triggered'

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='alerts'
    )
    origin = models.CharField(max_length=10)       # e.g. 'DEL'
    destination = models.CharField(max_length=10)  # e.g. 'BOM'
    threshold_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ACTIVE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.origin}-{self.destination} @ ₹{self.threshold_price}'


class NotificationLog(models.Model):
    """Record of a fired notification, written by send_notification."""

    alert = models.ForeignKey(
        PriceAlert, on_delete=models.CASCADE, related_name='notifications'
    )
    triggered_price = models.DecimalField(max_digits=10, decimal_places=2)
    message = models.TextField()
    notified_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Notification for alert {self.alert_id} @ ₹{self.triggered_price}'
