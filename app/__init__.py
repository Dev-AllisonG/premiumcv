"""Application factory - padrão microserviço."""
from flask import Flask

from app.config import config
from app.extensions import db, login_manager, limiter, csrf
from app.models import User
from app.routes import auth_bp, dashboard_bp
from app.security import init_security_headers


def create_app(config_name=None):
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(config[config_name or 'default'])

    # Inicializa extensões
    db.init_app(app)
    login_manager.init_app(app)
    limiter.init_app(app)
    csrf.init_app(app)
    init_security_headers(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Faça login para acessar esta página.'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Registra blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)

    # Inicializa banco e migrações
    with app.app_context():
        db.create_all()
        _run_migrations(db)

    return app


def _run_migrations(db_instance):
    """Executa migrações manuais (ex: novas colunas)."""
    try:
        db_instance.session.execute(
            db_instance.text(
                "ALTER TABLE curriculo ADD COLUMN cor_curriculo VARCHAR(10) DEFAULT '#8a0b51'"
            )
        )
        db_instance.session.commit()
    except Exception:
        db_instance.session.rollback()
