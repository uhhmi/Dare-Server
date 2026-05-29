from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "").split()
CSRF_TRUSTED_ORIGINS = os.environ.get("CSRF_TRUSTED_ORIGINS", "").split()

MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DATABASE_NAME"),
        "USER": os.environ.get("DATABASE_USER"),
        "PASSWORD": os.environ.get("DATABASE_PASSWORD"),
        "HOST": os.environ.get("DATABASE_HOST"),
        "PORT": "5432",
        "OPTIONS": {
            "sslmode": "require",
        }
    }
}

# Converts http entrance to https (subdomain and preload list on browsers)
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", 0))
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Use secure settings
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Base paths prefix
BASE_URL = os.environ.get("BASE_URL")

# Media Files Config
MEDIA_ROOT = None

# Cors Settings
CORS_ALLOWED_ORIGINS = os.getenv("CORS_ALLOWED_ORIGINS", "").split()

# Optionally allow credentials (cookies) to be sent
CORS_ALLOW_CREDENTIALS = True

AWS_S3_SIGNATURE_VERSION = "s3v4"

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": os.getenv("AWS_STORAGE_BUCKET_NAME"),
            "endpoint_url": os.getenv("AWS_S3_ENDPOINT_URL"),
            "region_name": os.getenv("AWS_S3_REGION_NAME"),
            "querystring_auth": os.getenv("AWS_QUERYSTRING_AUTH", "False") == "True",
            "querystring_expire": int(os.getenv("AWS_QUERYSTRING_EXPIRE", 3600)),
            "addressing_style": "path",
        }
    },
    # Static files optimization
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    }
}

# DEBUG ASSERTION
if DEBUG:
    raise RuntimeError("DEBUG must be False in production")

if not BASE_URL.startswith("https://"):
    raise RuntimeError("BASE_URL must use https in production")

# REQUIRED ENV VARS
required_env_vars = [
    "DJANGO_SETTINGS_MODULE",
    "SECRET_KEY",
    "ALLOWED_HOSTS",
    "CSRF_TRUSTED_ORIGINS",
    "DATABASE_NAME",
    "DATABASE_USER",
    "DATABASE_PASSWORD",
    "DATABASE_HOST",
    "AWS_STORAGE_BUCKET_NAME",
    "AWS_S3_ENDPOINT_URL",
    "AWS_S3_REGION_NAME",
]

missing = [
    var for var in required_env_vars
    if not os.environ.get(var) or os.environ.get(var).strip() == ""
]

if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")


if any("localhost" in origin or "127.0.0.1" in origin for origin in CORS_ALLOWED_ORIGINS):
    raise RuntimeError("Localhost origins present in CORS_ALLOWED_ORIGINS in production")

if os.environ.get("RENDER") is None:
    raise RuntimeError("Production settings loaded outside Render")
