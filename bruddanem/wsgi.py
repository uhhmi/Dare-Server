"""
WSGI config for bruddanem project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""
import os
from django.core.wsgi import get_wsgi_application
from dotenv import load_dotenv

load_dotenv(".env.prod")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "bruddanem.settings.dev"
)

application = get_wsgi_application()
