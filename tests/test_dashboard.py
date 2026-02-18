"""Testes do dashboard."""


def test_dashboard_requer_login(client):
    """Dashboard sem login redireciona para login."""
    r = client.get('/dashboard', follow_redirects=True)
    assert r.status_code == 200
    data = r.data.decode('utf-8').lower()
    assert 'login' in data or 'entrar' in data


def test_dashboard_com_login(auth_client):
    """Dashboard com login exibe página."""
    r = auth_client.get('/dashboard')
    assert r.status_code == 200
    data = r.data.decode('utf-8').lower()
    assert 'curr' in data or 'meus' in data


def test_criar_curriculo_get(auth_client):
    """Formulário de criar currículo carrega."""
    r = auth_client.get('/dashboard/criar')
    assert r.status_code == 200
    assert b'Criar' in r.data


def test_criar_curriculo_post(auth_client, user, app):
    """Criar currículo gera PDF."""
    r = auth_client.post('/dashboard/criar', data={
        'nome': 'João Silva',
        'profissao': 'Desenvolvedor',
        'email': 'joao@teste.com',
        'telefone': '11999999999',
        'idade': '30',
        'cidade': 'São Paulo-SP',
        'sobre': 'Desenvolvedor Python',
        'curso': 'Ciência da Computação',
        'instituicao': 'USP',
        'habilidades': 'Python, Flask',
        'exibir_exp': 'on',
        'exibir_edu': 'on',
        'cor_curriculo': '#8a0b51',
        'empresa[]': ['Empresa X'],
        'cargo[]': ['Dev'],
        'periodo[]': ['2020-2024'],
        'atividades[]': ['Desenvolvimento'],
    }, follow_redirects=False)
    assert r.status_code == 200
    assert r.content_type == 'application/pdf'
    assert b'%PDF' in r.data
    with app.app_context():
        from app.models import Curriculo
        cv = Curriculo.query.filter_by(user_id=user.id).first()
        assert cv is not None
        assert cv.nome == 'João Silva'


def test_baixar_curriculo_outro_usuario(auth_client, user, app, db_session):
    """Não pode baixar currículo de outro usuário."""
    with app.app_context():
        from app.extensions import db
        from app.models import User, Curriculo
        outro = User(email='outro@teste.com', nome='Outro')
        outro.set_password('senha123')
        db.session.add(outro)
        db.session.commit()
        cv = Curriculo(
            user_id=outro.id,
            nome='Outro CV',
            profissao='Dev',
            email='outro@teste.com',
            experiencias='[]'
        )
        db.session.add(cv)
        db.session.commit()
        cv_id = cv.id
    r = auth_client.get(f'/dashboard/curriculo/{cv_id}/download')
    assert r.status_code == 404
