from .base import *
from dotenv import load_dotenv

load_dotenv()

DEBUG = True
ALLOWED_HOSTS = ["*"]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db_backup.sqlite3',
    }
}

MEDIA_URL = 'media/'
MEDIA_ROOT = os.path.join(BASE_DIR / "media")

CORS_ALLOW_ALL_ORIGINS = True

# Optionally allow credentials (cookies) to be sent
CORS_ALLOW_CREDENTIALS = True