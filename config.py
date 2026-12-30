import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

INSTANCE_DIR = BASE_DIR / 'instance'
INSTANCE_DIR.mkdir(exist_ok=True)


def _resolve_database_uri():
    """Normalize SQLite URLs so flask CLI and python app.py always share one DB."""
    raw_url = os.environ.get('DATABASE_URL', '').strip()
    if not raw_url:
        return f"sqlite:///{(INSTANCE_DIR / 'resumify.db').as_posix()}"
    if raw_url.startswith('postgres://'):
        return raw_url.replace('postgres://', 'postgresql://', 1)
    if raw_url.startswith('sqlite:///') and raw_url != 'sqlite:///:memory:':
        db_part = raw_url[len('sqlite:///'):]
        db_path = Path(db_part)
        if not db_path.is_absolute():
            return f"sqlite:///{(INSTANCE_DIR / db_path).as_posix()}"
    return raw_url


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-only-change-secret-key-in-production'
    SQLALCHEMY_DATABASE_URI = _resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '').strip()
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash-lite').strip()
    WTF_CSRF_TIME_LIMIT = 3600
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
