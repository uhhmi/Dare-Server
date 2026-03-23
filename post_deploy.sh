#!/usr/bin/env bash
set -o errexit

echo "🚀 Running Django post-deploy task . . ."

# --- Apply Database cleanup ---
python manage.py flush --no-input

# --- Apply migrations ---
echo "📦 Applying database migrations . . ."
python manage.py migrate --noinput

# --- Collecting static files ---
echo "🗂️ Collecting static files"
python manage.py collectstatic --noinput

# --- Run Django system checks ---
echo "🔍 Running system checks . . ."
python manage.py check --deploy

# --- Superuser Creation
echo "👤 Superuser creation"
python manage.py shell <<EOF
from django.contrib.auth import get_user_model
import os
User = get_user_model()
email = os.getenv("DJANGO_SUPERUSER_EMAIL")
password = os.getenv("DJANGO_SUPERUSER_PASSWORD")
if not email or not password:
    print("⚠️ DJANGO_SUPERUSER_EMAIL or PASSWORD not set. Skipping superuser creation.")
else:
    if not User.objects.filter(email=email).exists():
        User.objects.create_superuser(email=email, password=password)
        print("Superuser successfully created ✅")
    else:
        print("Superuser already exists ℹ️")
EOF

# --- Create default OAuth app ---
echo "🔑 Ensuring DARE_APP exists . . ."
python manage.py shell <<EOF
from oauth2_provider.models import Application
from django.contrib.auth import get_user_model
User = get_user_model()
admin = User.objects.filter(is_superuser=True).first()
if admin and not Application.objects.filter(name="Dare_Service").exists():
    app = Application.objects.create(
        name="DARE_APP",
        client_type=Application.CLIENT_CONFIDENTIAL,
        authorization_grant_type=Application.GRANT_PASSWORD,
        user=admin
    )
    print("✅ OAuth app created.")
    print("   Client ID:", app.client_id)
    print("   Client Secret:", app.client_secret)
else:
    print("ℹ️ OAuth app already exists or no admin found.")
EOF

echo "🎉 Post-deploy task completed successfully!"

echo "🌱 Checking if database needs seeding..."

python manage.py shell <<EOF
from book.models import Book

if Book.objects.exists():
    print("📚 Database already populated → skipping fixtures")
else:
    print("🌱 Empty database → loading fixtures...")
    import os
    os.system("python manage.py loaddata book/fixtures/language_seed.json")
    os.system("python manage.py loaddata book/fixtures/genres_seed.json")
    os.system("python manage.py loaddata book/fixtures/authors_seed.json")
    os.system("python manage.py loaddata book/fixtures/books_seed.json")
EOF