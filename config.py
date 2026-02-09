"""
Flask application configuration
"""
import os
from datetime import timedelta


class Config:
    """Base configuration"""

    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Session configuration
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_FILE_DIR = os.path.join(os.path.dirname(__file__), 'flask_session')
    SESSION_FILE_THRESHOLD = 500

    # Ben Engine configuration
    BEN_API_URL = os.environ.get('BEN_API_URL', 'http://localhost:8085')
    BEN_TIMEOUT = 10  # seconds

    # Game configuration
    DEFAULT_DIFFICULTY = 'medium'
    ENABLE_HINTS = True

    # Application
    TEMPLATES_AUTO_RELOAD = True


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_TYPE = 'redis'  # Switch to Redis in production
    SESSION_REDIS = None  # Will be set in app factory if Redis is used


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
