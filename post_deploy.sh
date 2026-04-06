#!/usr/bin/env bash
set -o errexit

echo "🚀 Running Django post-deploy task . . ."

# # --- Temporary Cleaning the database ---
# echo "🧹 Cleaning Database . . ."
# python manage.py flush --noinput

# --- Apply migrations ---
echo "📦 Applying database migrations . . ."
python manage.py migrate --noinput

# --- Collect static files ---
echo "🗂️ Collecting static files"
python manage.py collectstatic --noinput

# --- Run Django system checks ---
echo "🔍 Running system checks . . ."
python manage.py check --deploy

# --- Superuser Creation (only if not exists) ---
echo "👤 Ensuring superuser exists"
python manage.py shell <<EOF
from django.contrib.auth import get_user_model
import os

User = get_user_model()
email = os.getenv("DJANGO_SUPERUSER_EMAIL")
password = os.getenv("DJANGO_SUPERUSER_PASSWORD")

if email and password:
    if not User.objects.filter(email=email).exists():
        User.objects.create_superuser(email=email, password=password)
        print("✅ Superuser created")
    else:
        print("ℹ️ Superuser already exists")
else:
    print("⚠️ Missing superuser env vars")
EOF

# --- OAuth App Creation (only if not exists) ---
echo "🔑 Ensuring OAuth app exists"
python manage.py shell <<EOF
from oauth2_provider.models import Application
from django.contrib.auth import get_user_model

User = get_user_model()
admin = User.objects.filter(is_superuser=True).first()

if admin:
    if not Application.objects.filter(name="Dare_Service").exists():
        app = Application.objects.create(
            name="Dare_Service",
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_PASSWORD,
            hash_client_secret=False,
            user=admin
        )
        print("✅ OAuth app created")
        print("Client ID:", app.client_id)
        print("Client Secret", app.client_secret)
    else:
        print("ℹ️ OAuth app already exists")
else:
    print("⚠️ No superuser found")
EOF

# --- Seed only if DB is empty ---
echo "🌱 Checking if database needs seeding..."

python manage.py shell <<EOF
from book.models import Book
from django.core.management import call_command

if not Book.objects.exists():
    print("🌱 Empty DB → loading fixtures...")
    call_command("loaddata", "book/fixtures/languages_seed.json")
    call_command("loaddata", "book/fixtures/formats_seed.json")
    call_command("loaddata", "book/fixtures/themes_seed.json")
    call_command("loaddata", "book/fixtures/genres_seed.json")
    call_command("loaddata", "book/fixtures/authors_seed.json")
    call_command("loaddata", "book/fixtures/books_seed.json")
    print("✅ Fixtures loaded")
else:
    print("📚 DB already populated → skipping seed")
EOF

echo "🎉 Post-deploy task completed successfully!"