from django.apps import AppConfig as DjangoAppConfig


class AppConfig(DjangoAppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'

    def ready(self):
        # Connect the post_save signal that auto-creates UserProfile.
        from . import signals  # noqa: F401
