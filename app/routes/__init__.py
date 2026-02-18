"""Rotas da aplicação."""
from app.routes.auth import bp as auth_bp
from app.routes.dashboard import bp as dashboard_bp

__all__ = ['auth_bp', 'dashboard_bp']
