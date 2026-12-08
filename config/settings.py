"""The one settings module (D-044). `DJANGO_ENV` picks the mode (D-043).

- development: debug on, emails printed to the terminal, values read from a local `.env`.
- test: set by CI; made-up values are fine.
- production: strict. Anything else, or no DJANGO_ENV at all, also means production,
  so a typo can only make the app stricter. A missing required variable stops startup
  with an error that names the variable and never prints a value.
"""

import os
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Real environment variables always win over the file. ENV_FILE exists so tests can
# point somewhere else.
environ.Env.read_env(os.environ.get("ENV_FILE", str(BASE_DIR / ".env")))

env = environ.Env()

DJANGO_ENV = env.str("DJANGO_ENV", default="production")
if DJANGO_ENV not in ("development", "test"):
    DJANGO_ENV = "production"
IS_PRODUCTION = DJANGO_ENV == "production"

# Variables the app can't run without in production. Names only: values are never
# put in an error message.
REQUIRED_IN_PRODUCTION = (
    "DJANGO_SECRET_KEY",
    "DATABASE_URL",
    "ALLOWED_HOSTS",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_MODEL",
    "RESEND_API_KEY",
)

if IS_PRODUCTION:
    _missing = [name for name in REQUIRED_IN_PRODUCTION if not os.environ.get(name)]
    if _missing:
        raise ImproperlyConfigured(
            "Missing required environment variable(s): " + ", ".join(_missing)
        )

DEBUG = DJANGO_ENV == "development"

SECRET_KEY = env.str(
    "DJANGO_SECRET_KEY",
    default="" if IS_PRODUCTION else "insecure-development-and-test-key-only",
)
ALLOWED_HOSTS = env.list(
    "ALLOWED_HOSTS", default=[] if IS_PRODUCTION else ["localhost", "127.0.0.1"]
)

PRODUCT_NAME = env.str("PRODUCT_NAME", default="Profile Benchmark")

# AI settings. Only the `ai` app reads these. The key is optional outside production.
ANTHROPIC_API_KEY = env.str("ANTHROPIC_API_KEY", default="")
ANTHROPIC_MODEL = env.str("ANTHROPIC_MODEL", default="claude-sonnet-5-5")
RESEND_API_KEY = env.str("RESEND_API_KEY", default="")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_q",
    # accounts comes before allauth so its sign-in templates win.
    "accounts",
    "allauth",
    "allauth.account",
    "allauth.mfa",
    "roles",
    "bank",
    "ai",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "accounts.middleware.NoIndexMiddleware",
    "accounts.middleware.AdminTwoFactorMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "accounts.context_processors.product_name",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default="postgres://app:app@localhost:5432/app",
    )
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Slow work runs on the worker with the Postgres (ORM) broker, no Redis (D-029).
# D-051: stop a job at 5 minutes and never re-run one by itself (max_attempts 1).
# `retry` must be longer than `timeout`.
Q_CLUSTER = {
    "name": "default",
    "orm": "default",
    "workers": 2,
    "timeout": 300,
    "retry": 360,
    "max_attempts": 1,
    "queue_limit": 50,
    "label": "Background jobs",
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Times are stored in UTC.
LANGUAGE_CODE = "en-ca"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Email (D-033, D-045): printed to the terminal in development; in production sent through
# Resend over SMTP, using RESEND_API_KEY as the password. Tests use Django's test outbox.
DEFAULT_FROM_EMAIL = env.str("DEFAULT_FROM_EMAIL", default="sign-in@example.invalid")
if DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
elif IS_PRODUCTION:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = "smtp.resend.com"
    EMAIL_PORT = 465
    EMAIL_USE_SSL = True
    EMAIL_HOST_USER = "resend"
    EMAIL_HOST_PASSWORD = RESEND_API_KEY

# Sign-in (D-013, D-031, D-039): django-allauth, a 6-digit emailed code, no passwords,
# no self sign-up. Only emails on the allowed list get a code (accounts.forms).
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "/admin/"
LOGOUT_REDIRECT_URL = "account_login"
ACCOUNT_ADAPTER = "accounts.adapter.AccountAdapter"
ACCOUNT_FORMS = {"request_login_code": "accounts.forms.RequestLoginCodeForm"}
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*"]
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_PREVENT_ENUMERATION = True
ACCOUNT_EMAIL_UNKNOWN_ACCOUNTS = False  # never email an address that isn't allowed
ACCOUNT_LOGIN_BY_CODE_ENABLED = True
ACCOUNT_LOGIN_BY_CODE_REQUIRED = True
ACCOUNT_LOGIN_BY_CODE_TIMEOUT = 10 * 60  # 10 minutes (D-031)
ACCOUNT_LOGIN_BY_CODE_MAX_ATTEMPTS = 5  # D-039
ACCOUNT_LOGIN_BY_CODE_FORMAT = {"length": 6, "numeric": True, "dashed": False}
ACCOUNT_EMAIL_SUBJECT_PREFIX = ""
# Authenticator-app step and recovery codes (D-031). The admin requires it (accounts.middleware).
MFA_SUPPORTED_TYPES = ["totp", "recovery_codes"]
MFA_RECOVERY_CODES_SHOW_ONCE = True
MFA_TOTP_ISSUER = PRODUCT_NAME

if IS_PRODUCTION:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
