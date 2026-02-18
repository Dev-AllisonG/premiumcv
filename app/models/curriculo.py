"""Modelo de currículo."""
from app.extensions import db


class Curriculo(db.Model):
    """Currículo do usuário."""
    __tablename__ = 'curriculo'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    nome = db.Column(db.String(100))
    profissao = db.Column(db.String(100))
    email = db.Column(db.String(100))
    telefone = db.Column(db.String(20))
    idade = db.Column(db.String(20))
    cidade = db.Column(db.String(100))
    objetivo = db.Column(db.Text)
    escolaridade = db.Column(db.String(100))
    instituicao = db.Column(db.String(150))
    habilidades = db.Column(db.Text)
    cor_curriculo = db.Column(db.String(10), default='#8a0b51')
    experiencias = db.Column(db.Text)  # JSON string
