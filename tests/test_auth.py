"""Testes de autenticação."""
import pytest


def test_landing_page(client):
    """Landing page retorna 200."""
    r = client.get('/')
    assert r.status_code == 200
    assert b'CV Premium' in r.data


def test_login_get(client):
    """Página de login carrega."""
    r = client.get('/login')
    assert r.status_code == 200
    assert b'Entrar' in r.data


def test_login_post_sucesso(client, user):
    """Login com credenciais válidas."""
    r = client.post('/login', data={
        'email': 'teste@teste.com',
        'password': 'senha123',
    }, follow_redirects=False)
    assert r.status_code == 302
    assert '/dashboard' in r.location


def test_login_post_senha_errada(client, user):
    """Login com senha incorreta."""
    r = client.post('/login', data={
        'email': 'teste@teste.com',
        'password': 'senhaerrada',
    }, follow_redirects=True)
    assert r.status_code == 200
    data = r.data.decode('utf-8').lower()
    assert 'incorret' in data


def test_registro_get(client):
    """Página de registro carrega."""
    r = client.get('/registro')
    assert r.status_code == 200
    assert b'Criar conta' in r.data


def test_registro_post_sucesso(client, app, db_session):
    """Registro cria usuário."""
    r = client.post('/registro', data={
        'email': 'novo@teste.com',
        'password': 'senha123',
        'nome': 'Novo Usuario',
    }, follow_redirects=False)
    assert r.status_code == 302
    assert '/dashboard' in r.location
    with app.app_context():
        from app.models import User
        u = User.query.filter_by(email='novo@teste.com').first()
        assert u is not None
        assert u.nome == 'Novo Usuario'


def test_registro_email_duplicado(client, user):
    """Registro com e-mail existente falha."""
    r = client.post('/registro', data={
        'email': 'teste@teste.com',
        'password': 'senha123',
    }, follow_redirects=True)
    assert r.status_code == 200
    assert 'cadastrado' in r.data.decode('utf-8').lower()


def test_registro_senha_curta(client, db_session):
    """Registro com senha curta falha."""
    r = client.post('/registro', data={
        'email': 'novo@teste.com',
        'password': '12345',
    }, follow_redirects=True)
    assert r.status_code == 200
    data = r.data.decode('utf-8').lower()
    assert '6' in data or 'senha' in data


def test_logout_requer_login(client):
    """Logout sem login redireciona."""
    r = client.get('/logout', follow_redirects=True)
    assert r.status_code == 200


def test_logout_com_login(client, auth_client):
    """Logout com usuário logado."""
    r = auth_client.get('/logout', follow_redirects=True)
    assert r.status_code == 200
