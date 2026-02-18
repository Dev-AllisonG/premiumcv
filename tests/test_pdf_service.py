"""Testes do serviço de PDF."""
import pytest

from app.services import gerar_pdf


def test_gerar_pdf_retorna_objeto():
    """gerar_pdf retorna objeto FPDF."""
    dados = {
        'nome': 'Teste',
        'profissao': 'Dev',
        'email': 'teste@teste.com',
        'telefone': '',
        'idade': '',
        'cidade': '',
        'objetivo': '',
        'escolaridade': '',
        'instituicao': '',
        'habilidades': 'Python',
    }
    pdf = gerar_pdf(dados, [], [], [], [])
    assert pdf is not None
    assert hasattr(pdf, 'output')


def test_gerar_pdf_com_experiencia():
    """PDF com experiência profissional."""
    dados = {
        'nome': 'João Silva',
        'profissao': 'Desenvolvedor',
        'email': 'joao@teste.com',
        'telefone': '11999999999',
        'idade': '30',
        'cidade': 'SP',
        'objetivo': 'Desenvolvedor Python',
        'escolaridade': 'Computação',
        'instituicao': 'USP',
        'habilidades': 'Python, Flask',
    }
    pdf = gerar_pdf(
        dados,
        ['Empresa X'],
        ['Dev'],
        ['2020-2024'],
        ['Desenvolvimento'],
        exibir_exp=True,
        exibir_edu=True,
    )
    import tempfile
    import os
    path = os.path.join(tempfile.gettempdir(), 'test_cv.pdf')
    pdf.output(path)
    assert os.path.exists(path)
    assert os.path.getsize(path) > 100
    os.remove(path)


def test_gerar_pdf_com_cor_customizada():
    """PDF aceita cor customizada."""
    dados = {
        'nome': 'Teste',
        'profissao': 'Dev',
        'email': 't@t.com',
        'telefone': '', 'idade': '', 'cidade': '',
        'objetivo': '', 'escolaridade': '', 'instituicao': '', 'habilidades': '',
    }
    pdf = gerar_pdf(dados, [], [], [], [], cor_curriculo='#2563eb')
    assert pdf.cor_principal == (37, 99, 235)
