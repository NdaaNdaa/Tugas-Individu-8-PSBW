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
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///siakad.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi keamanan cookie
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("FLASK_DEBUG", "False").lower() != "true"
    )