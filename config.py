"""
Configuration module for Work Order Reconciliation System
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""

    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Oracle Database (NISC ABS)
    ORACLE_USER = os.getenv('ORACLE_USER')
    ORACLE_PASSWORD = os.getenv('ORACLE_PASSWORD')
    ORACLE_DSN = os.getenv('ORACLE_DSN')

    # Application Settings
    WORK_ORDER_THRESHOLD = float(os.getenv('WORK_ORDER_THRESHOLD', 1000.00))
    VARIANCE_TOLERANCE_PERCENT = float(os.getenv('VARIANCE_TOLERANCE_PERCENT', 5.0))

    # RUS Compliance Settings
    RUS_MAJOR_PLANT_ADDITIONS_THRESHOLD = 100000.00  # Threshold for major additions

    @staticmethod
    def get_oracle_connection_string():
        """Generate Oracle connection string"""
        return f"{Config.ORACLE_USER}/{Config.ORACLE_PASSWORD}@{Config.ORACLE_DSN}"


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
