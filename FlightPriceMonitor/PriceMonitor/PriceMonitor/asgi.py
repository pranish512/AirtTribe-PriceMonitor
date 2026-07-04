"""ASGI config for PriceMonitor project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PriceMonitor.settings.local')

application = get_asgi_application()
