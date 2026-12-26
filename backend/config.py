import os
import secrets
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def env_bool(name, default=False):
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


def local_secret():
    path = BASE_DIR / "instance" / ".local-secret"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x") as file:
            file.write(secrets.token_hex(32))
    except FileExistsError:
        pass
    # Another startup process may have created the file but not finished writing.
    for attempt in range(10):
        value = path.read_text().strip()
        if len(value) >= 32:
            return value
        time.sleep(0.05)
    raise RuntimeError("Local secret file is incomplete; set SECRET_KEY explicitly.")


PRODUCTION = env_bool("PRODUCTION") or os.getenv("APP_ENV") == "production"
SECRET_KEY = os.getenv("SECRET_KEY")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if PRODUCTION and (len(SECRET_KEY or "") < 32 or len(JWT_SECRET_KEY or "") < 32):
    raise RuntimeError("Production requires SECRET_KEY and JWT_SECRET_KEY of at least 32 characters.")
if not SECRET_KEY:
    SECRET_KEY = local_secret()
if not JWT_SECRET_KEY:
    JWT_SECRET_KEY = SECRET_KEY


class Config:
    SECRET_KEY = SECRET_KEY
    JWT_SECRET_KEY = JWT_SECRET_KEY
    PRODUCTION = PRODUCTION
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///placement_portal.db")
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
    EXPORT_FOLDER = os.getenv("EXPORT_FOLDER", str(BASE_DIR / "instance" / "exports"))
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
    BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5000").rstrip("/")
    CORS_ORIGINS = [origin.strip() for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",") if origin.strip()]
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", REDIS_URL)
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", REDIS_URL)

    SMT_host = os.getenv("SMTP_HOST", "localhost")
    SMT_port = int(os.getenv("SMTP_PORT", 1025))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SMTP_STARTTLS = env_bool("SMTP_STARTTLS")
    FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@example.invalid")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

    DEMO_ENABLED = env_bool("DEMO_ENABLED", True)
    DEMO_ONLY = env_bool("DEMO_ONLY", False)
    DEMO_SESSION_MINUTES = int(os.getenv("DEMO_SESSION_MINUTES", 120))
    DEMO_MAX_SESSIONS = int(os.getenv("DEMO_MAX_SESSIONS", 150))
    DEMO_STORAGE_FOLDER = os.getenv("DEMO_STORAGE_FOLDER", str(BASE_DIR / "instance" / "demo"))

    DEMO_MAX_MUTATIONS = int(os.getenv("DEMO_MAX_MUTATIONS", 250))
    DEMO_MAX_BODY_MB = int(os.getenv("DEMO_MAX_BODY_MB", 32))

