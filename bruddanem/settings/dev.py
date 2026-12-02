from .base import *
from dotenv import load_dotenv

load_dotenv()
print("Your running in Development.")

DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS += ["django_extensions"] # SSL

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get("LOCAL_DB_NAME"),
        'USER': os.environ.get("LOCAL_DB_USER"),
        'PASSWORD': os.environ.get("LOCAL_DB_PASSWORD"),
        'HOST': os.environ.get("LOCAL_DB_HOST"),
        'PORT': os.environ.get("LOCAL_DB_PORT"),
    }
}

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

BASE_URL = "https://127.0.0.1:8000/"

MEDIA_URL = 'media/'
MEDIA_ROOT = os.path.join(BASE_DIR / "media")

CORS_ALLOW_ALL_ORIGINS = True

# Optionally allow credentials (cookies) to be sent
CORS_ALLOW_CREDENTIALS = True
