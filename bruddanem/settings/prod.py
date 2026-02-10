from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", default=["mydomain.com"])
CSRF_TRUSTED_ORIGINS = os.environ.get("CSRF_TRUSTED_ORIGINS", default=["https://mydomain.com"])

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DATABASE_NAME"),
        "USER": os.environ.get("DATABASE_USER"),
        "PASSWORD": os.environ.get("DATABASE_PASSWORD"),
        "HOST": os.environ.get("DATABASE_HOST"),
        "PORT": "5432"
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

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": os.getenv("AWS_STORAGE_BUCKET_NAME"),
            "endpoint_url": os.getenv("AWS_S3_ENDPOINT_URL"),
            "region_name": os.getenv("AWS_S3_REGION_NAME"),
            "querystring_auth": False,
        }
    }
}

# DEBUG ASSERTION
if DEBUG:
    raise RuntimeError("DEBUG must be False in production")

# REQUIRED ENV VARS
required_env_vars = [
    "DATABASE_NAME",
    "DATABASE_USER",
    "DATABASE_PASSWORD",
    "DATABASE_HOST",
    "AWS_STORAGE_BUCKET_NAME",
    "AWS_S3_ENDPOINT_URL",
]

missing = [var for var in required_env_vars if not os.environ.get(var)]

if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")


if any("localhost" in origin or "127.0.0.1" in origin for origin in CORS_ALLOWED_ORIGINS):
    raise RuntimeError("Localhost origins present in CORS_ALLOWED_ORIGINS in production")

if os.environ.get("RENDER") is None:
    raise RuntimeError("Production settings loaded outside Render")
