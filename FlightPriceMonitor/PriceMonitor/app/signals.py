from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Auto-create a UserProfile (role defaults to USER) whenever a User
    is created. Same pattern as the TeamBoard assignment."""
    if created:
        UserProfile.objects.create(user=instance)
