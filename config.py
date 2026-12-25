import os
from dotenv import load_dotenv

# Membaca konfigurasi dari file .env
load_dotenv()


class Config:
    # Secret key untuk session dan CSRF
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Secret key untuk JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

        # Konfigurasi database
    database_url = os.getenv(
        "DATABASE_URL",
        "sqlite:///siakad.db"
    )

    # Menggunakan driver psycopg untuk PostgreSQL
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1
        )

    SQLALCHEMY_DATABASE_URI = database_url

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi keamanan cookie
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("FLASK_DEBUG", "False").lower() != "true"
    )