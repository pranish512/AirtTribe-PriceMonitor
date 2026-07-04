# Ensure the Celery app is loaded when Django starts so that shared_task
# uses this app and Celery Beat / workers can find it.
from .celery import app as celery_app

__all__ = ('celery_app',)
