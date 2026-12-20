import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-change-me')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql+pymysql://root@localhost/condition_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AS_OF_TIME = os.getenv('AS_OF_TIME', '2026-06-30 10:00:00')
    CONSECUTIVE_READINGS = int(os.getenv('CONSECUTIVE_READINGS', '3'))
    TREND_FACTOR = float(os.getenv('TREND_FACTOR', '1.3'))
    SILENT_MINUTES = int(os.getenv('SILENT_MINUTES', '30'))
    DETECTION_WINDOW_DAYS = int(os.getenv('DETECTION_WINDOW_DAYS', '14'))
    MAX_CONTENT_LENGTH = 1024 * 1024

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

class ProductionConfig(Config):
    DEBUG = False
