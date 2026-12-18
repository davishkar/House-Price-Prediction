import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'house-price-secret-2026-xampp'
    # XAMPP MySQL default: root with no password on port 3306
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:@localhost:3306/house_price_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True,
    }
