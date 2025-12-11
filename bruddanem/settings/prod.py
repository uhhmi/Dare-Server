from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", default=["mydomain.com"])
CSRF_TRUSTED_ORIGINS = os.environ.get("CSRF_TRUSTED_ORIGINS", default=["https://mydomain.com"])

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Use secure settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Static files optimization
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media Files Config
MEDIA_ROOT = None

# Cors Settings
CORS_ALLOWED_ORIGINS = [
    "https://localhost:5173",
    "http://localhost:5173",
    "https://127.0.0.1:5173",
    "http://127.0.0.1:5173",
]

# Optionally allow credentials (cookies) to be sent
CORS_ALLOW_CREDENTIALS = True