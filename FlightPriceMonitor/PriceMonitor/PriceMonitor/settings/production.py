"""Production settings. All secrets must come from the environment."""

import os

from .base import *  # noqa: F401,F403

DEBUG = False

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
    # 'default': {
    #     'ENGINE': 'django.db.backends.postgresql',
    #     'NAME': os.environ['POSTGRES_DB'],
    #     'USER': os.environ['POSTGRES_USER'],
    #     'PASSWORD': os.environ['POSTGRES_PASSWORD'],
    #     'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
    #     'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    # }
}

# Security hardening for production.
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
