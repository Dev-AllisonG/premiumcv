"""Configuração do pytest."""
import pytest

from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    """Cria aplicação para testes."""
    return create_app('testing')


@pytest.fixture
def client(app):
    """Cliente de teste."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Runner para comandos CLI."""
    return app.test_cli_runner()


@pytest.fixture
def db_session(app):
    """Sessão do banco para testes."""
    with app.app_context():
        db.create_all()
        yield db
        db.session.remove()
        db.drop_all()


@pytest.fixture
def user(app, db_session):
    """Usuário de teste."""
    with app.app_context():
        u = User(email='teste@teste.com', nome='Teste')
        u.set_password('senha123')
        db.session.add(u)
        db.session.commit()
        u = db.session.get(User, u.id)
        yield u


@pytest.fixture
def auth_client(client, user):
    """Cliente autenticado."""
    client.post('/login', data={
        'email': user.email,
        'password': 'senha123',
    })
    return client
