"""
Centralized Configuration for ASCII AI Generator

This module provides configuration management with environment variable support
and sensible defaults for development and production environments.
"""

import os
from pathlib import Path
from typing import Optional, List


class Config:
    """Base configuration class."""

    # Flask settings
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV: str = os.getenv('FLASK_ENV', 'development')
    DEBUG: bool = FLASK_ENV == 'development'

    # Server settings
    HOST: str = os.getenv('HOST', '0.0.0.0')
    PORT: int = int(os.getenv('PORT', '5000'))

    # API Configuration
    API_ORIGIN: str = os.getenv('API_ORIGIN', f'http://localhost:{PORT}')

    # CORS Configuration
    CORS_ORIGINS: List[str] = os.getenv('CORS_ORIGINS', '').split(',') if os.getenv('CORS_ORIGINS') else [
        'http://localhost:3000',
        'http://localhost:5000',
        'http://localhost:8080',
        'http://127.0.0.1:3000',
        'http://127.0.0.1:5000',
        'http://127.0.0.1:8080',
    ]

    # Filter out empty strings
    CORS_ORIGINS = [origin.strip() for origin in CORS_ORIGINS if origin.strip()]

    # In production, allow all origins if not configured (for flexibility)
    # but warn in logs
    if FLASK_ENV == 'production' and not os.getenv('CORS_ORIGINS'):
        import logging
        logging.warning(
            "CORS_ORIGINS not set in production. Using default localhost origins. "
            "Set CORS_ORIGINS environment variable for production domains."
        )

    # Rate Limiting Configuration
    RATELIMIT_ENABLED: bool = os.getenv('RATELIMIT_ENABLED', 'true').lower() == 'true'
    RATELIMIT_DEFAULT: str = os.getenv('RATELIMIT_DEFAULT', '100 per hour')
    RATELIMIT_GENERATE: str = os.getenv('RATELIMIT_GENERATE', '10 per minute')
    RATELIMIT_STORAGE_URL: str = os.getenv('RATELIMIT_STORAGE_URL', 'memory://')

    # Request Size Limits
    MAX_CONTENT_LENGTH: int = int(os.getenv('MAX_CONTENT_LENGTH', '16777216'))  # 16MB
    MAX_JSON_SIZE: int = int(os.getenv('MAX_JSON_SIZE', '1048576'))  # 1MB

    # Logging Configuration
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO' if FLASK_ENV == 'production' else 'DEBUG')
    LOG_FORMAT: str = os.getenv(
        'LOG_FORMAT',
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    LOG_FILE: Optional[str] = os.getenv('LOG_FILE')  # None = stdout only

    # Security Settings
    FORCE_HTTPS: bool = os.getenv('FORCE_HTTPS', 'false').lower() == 'true'
    SECURITY_HEADERS_ENABLED: bool = os.getenv('SECURITY_HEADERS_ENABLED', 'true').lower() == 'true'

    # API Key Authentication (optional)
    API_KEY_ENABLED: bool = os.getenv('API_KEY_ENABLED', 'false').lower() == 'true'
    API_KEY: Optional[str] = os.getenv('API_KEY')  # Set in production

    # AI Service Configuration
    IMAGE_API_CHOICE: str = os.getenv('IMAGE_API_CHOICE', 'pollinations').lower()
    REPLICATE_API_TOKEN: Optional[str] = os.getenv('REPLICATE_API_TOKEN')
    HF_API_TOKEN: Optional[str] = os.getenv('HF_API_TOKEN')
    AI_HORDE_API_KEY: Optional[str] = os.getenv('AI_HORDE_API_KEY')
    NIM_API_TOKEN: Optional[str] = os.getenv('NIM_API_TOKEN')

    # Upload Configuration
    UPLOAD_FOLDER: str = os.getenv('UPLOAD_FOLDER', 'uploads')
    ALLOWED_EXTENSIONS: set = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

    # ASCII Generation Defaults
    DEFAULT_DETAIL_LEVEL: int = 80
    MAX_DETAIL_LEVEL: int = 500
    MIN_DETAIL_LEVEL: int = 10

    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent
    FRONTEND_DIR: Path = BASE_DIR / 'frontend'

    @classmethod
    def validate(cls) -> List[str]:
        """Validate configuration and return list of warnings/errors."""
        warnings = []

        if cls.FLASK_ENV == 'production':
            if cls.SECRET_KEY == 'dev-secret-key-change-in-production':
                warnings.append("SECRET_KEY is using default development value!")

            if not cls.API_KEY_ENABLED:
                warnings.append("API_KEY_ENABLED is false in production. Consider enabling authentication.")

            if not cls.CORS_ORIGINS or 'localhost' in str(cls.CORS_ORIGINS):
                warnings.append("CORS_ORIGINS contains localhost in production!")

            if not cls.FORCE_HTTPS:
                warnings.append("FORCE_HTTPS is false in production. HTTPS is recommended.")

            if cls.IMAGE_API_CHOICE == 'replicate' and not cls.REPLICATE_API_TOKEN:
                warnings.append("REPLICATE_API_TOKEN not set but IMAGE_API_CHOICE is 'replicate'")

            if cls.IMAGE_API_CHOICE == 'huggingface' and not cls.HF_API_TOKEN:
                warnings.append("HF_API_TOKEN not set but IMAGE_API_CHOICE is 'huggingface'")

            if cls.IMAGE_API_CHOICE == 'aihorde' and not cls.AI_HORDE_API_KEY:
                warnings.append("AI_HORDE_API_KEY not set but IMAGE_API_CHOICE is 'aihorde'")

            if cls.IMAGE_API_CHOICE == 'nim' and not cls.NIM_API_TOKEN:
                warnings.append("NIM_API_TOKEN not set but IMAGE_API_CHOICE is 'nim'")

        return warnings


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG: bool = True
    FLASK_ENV: str = 'development'
    LOG_LEVEL: str = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG: bool = False
    FLASK_ENV: str = 'production'
    LOG_LEVEL: str = 'INFO'


class TestingConfig(Config):
    """Testing configuration."""
    TESTING: bool = True
    FLASK_ENV: str = 'testing'
    LOG_LEVEL: str = 'DEBUG'
    RATELIMIT_ENABLED: bool = False
    API_KEY_ENABLED: bool = False


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig,
}


def get_config(env: Optional[str] = None) -> Config:
    """
    Get configuration class for the given environment.

    Args:
        env: Environment name (development, production, testing)

    Returns:
        Configuration class
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')

    return config.get(env, config['default'])


def init_app(app) -> None:
    """
    Initialize Flask app with configuration.

    Args:
        app: Flask application instance
    """
    config_class = get_config()
    app.config.from_object(config_class)

    # Validate configuration
    warnings = config_class.validate()
    for warning in warnings:
        app.logger.warning(f"Configuration warning: {warning}")

    return config_class