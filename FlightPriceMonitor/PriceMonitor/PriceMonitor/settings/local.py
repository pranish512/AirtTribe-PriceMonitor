"""Local development settings."""

import os

from .base import *  # noqa: F401,F403
from .base import BASE_DIR

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']


# Database
# --------
# Defaults to the PostgreSQL service defined in docker-compose.yml.
# Set USE_SQLITE=1 to run against a local SQLite file instead -- handy for
# running the test suite without Docker (the ORM logic is identical).

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

