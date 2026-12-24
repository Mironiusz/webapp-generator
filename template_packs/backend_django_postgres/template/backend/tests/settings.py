"""
Ustawienia testów i mypy: zmyślone zmienne środowiskowe i ustawienia aplikacji.
Zmienne procesu wygrywają z plikami env, więc testy nie zależą od lokalnej konfiguracji i nie łączą się z bazą projektu.
"""

import os

os.environ.update(
    {
        "DJANGO_SECRET_KEY": "test-secret-key-for-pytest-only-0123456789",
        "DJANGO_ALLOWED_HOSTS": '["backend.example.com"]',
        "DJANGO_LOG_LEVEL": "DEBUG",
        "POSTGRES_PASSWORD": "test-password-for-pytest-only-0123456789",
        "POSTGRES_HOST": "database-test",
        "POSTGRES_PORT": "5432",
        "CORS_ALLOWED_ORIGINS": '["http://localhost:3000"]',
        "ACCESS_TOKEN_LIFETIME_MINUTES": "45",
    }
)

from config.settings import *
