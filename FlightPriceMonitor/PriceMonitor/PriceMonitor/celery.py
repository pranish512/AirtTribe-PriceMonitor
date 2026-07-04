"""Celery application for PulseNotify."""

import os

from celery import Celery

# Use the same settings module the rest of the project uses. Falls back to
# local settings when the env var is not set (e.g. a bare `celery` invocation).
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PriceMonitor.settings.local')

app = Celery('PriceMonitor')

# Read CELERY_* settings from Django settings.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks.py in each installed app.
app.autodiscover_tasks()
