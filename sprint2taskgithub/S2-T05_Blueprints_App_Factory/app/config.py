import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-this")
    DEBUG = False

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True
    DEBUG = True

config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
}
