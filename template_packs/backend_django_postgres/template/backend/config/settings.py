"""Ustawienia Django. Wartości, które zależą od środowiska, pochodzą z klasy Environment."""

from datetime import timedelta

from config.environment import Environment

environment = Environment()

SECRET_KEY = environment.django_secret_key.get_secret_value()
DEBUG = False
ALLOWED_HOSTS = environment.django_allowed_hosts

INSTALLED_APPS = [
    "corsheaders",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "rest_framework",
    "health",
    "users",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "app",
        "USER": "app",
        "PASSWORD": environment.postgres_password.get_secret_value(),
        "HOST": environment.postgres_host,
        "PORT": environment.postgres_port,
        "CONN_MAX_AGE": 0,
        "OPTIONS": {"connect_timeout": 2},
    }
}

TIME_ZONE = "UTC"

AUTH_USER_MODEL = "users.User"
AUTHENTICATION_BACKENDS = ["django.contrib.auth.backends.AllowAllUsersModelBackend"]

JWT_ALGORITHM = "HS256"
JWT_LIFETIME = timedelta(minutes=environment.access_token_lifetime_minutes)

CORS_ALLOWED_ORIGINS = environment.cors_allowed_origins
CORS_ALLOW_METHODS = ["GET", "POST", "OPTIONS"]
CORS_ALLOW_HEADERS = ["authorization", "content-type"]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["users.authentication.AccessTokenAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_PARSER_CLASSES": ["api.parsers.SafeJSONParser"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_METADATA_CLASS": None,
    "URL_FORMAT_OVERRIDE": None,
    "EXCEPTION_HANDLER": "api.error_handlers.handle_api_error",
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "()": "config.logging.DatabaseSafeFormatter",
            "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout", "formatter": "standard"},
    },
    "root": {"handlers": ["console"], "level": environment.django_log_level},
    "loggers": {
        "django": {"handlers": [], "level": environment.django_log_level},
    },
}
