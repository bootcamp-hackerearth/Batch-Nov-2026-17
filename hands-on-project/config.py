import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-key")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5001")


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///dev.db")


class TestConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")
    DATABASE_URL = os.environ.get("DATABASE_URL")
    REQUIRED = ("SECRET_KEY", "DATABASE_URL")  # checked in create_app
