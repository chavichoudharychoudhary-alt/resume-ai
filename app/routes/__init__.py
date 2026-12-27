from app.routes.auth import auth_bp
from app.routes.dashboard import dashboard_bp
from app.routes.resume import resume_bp
from app.routes.ai import ai_bp
from app.routes.analyzer import analyzer_bp

__all__ = [
    'auth_bp',
    'dashboard_bp',
    'resume_bp',
    'ai_bp',
    'analyzer_bp'
]
