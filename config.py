import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _database_uri() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    user = quote_plus(os.getenv("MYSQL_USER", "root"))
    pwd = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
    host = os.getenv("MYSQL_HOST", "localhost")
    port = os.getenv("MYSQL_PORT", "3306")
    name = os.getenv("MYSQL_DATABASE", "eliant_food_court")
    return f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{name}?charset=utf8mb4"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _database_uri()
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 12 * 1024 * 1024  # 12 MB uploads (phone photos)
    SEND_FILE_MAX_AGE_DEFAULT = 60 * 60 * 24 * 30  # cache static files 30 days
    ALLOWED_IMAGE_EXT = {"png", "jpg", "jpeg", "webp", "gif"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # set SECURE_COOKIES=1 in .env on the live (HTTPS) site
    SESSION_COOKIE_SECURE = os.getenv("SECURE_COOKIES", "0") == "1"
    CURRENCY = "Rs."
