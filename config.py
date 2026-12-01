import os
from datetime import timedelta
class Config:
    SECRET_KEY=os.environ.get("SECRET_KEY")
    SESSION_COOKIE_HTTPONLY=True
    SESSION_COOKIE_SAMESITE="Lax"
    SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV")=="production"
    PERMANENT_SESSION_LIFETIME=timedelta(days=7)
    WTF_CSRF_ENABLED=True
    WTF_CSRF_TIME_LIMIT=None
    BASE_URL=os.environ.get("BASE_URL","http://localhost:5000")
    EVENTS_PER_PAGE=12
    MAX_CONTENT_LENGTH=2*1024*1024
    RATELIMIT_STORAGE_URI=os.environ.get("RATELIMIT_STORAGE_URI","memory://")
class DevelopmentConfig(Config): DEBUG=True
class ProductionConfig(Config): DEBUG=False
def get_config(): return ProductionConfig if os.environ.get("FLASK_ENV")=="production" else DevelopmentConfig
