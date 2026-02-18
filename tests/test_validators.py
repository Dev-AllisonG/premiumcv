"""Testes dos validadores."""
import pytest

from app.utils.validators import (
    sanitizar_texto,
    validar_email,
    validar_senha,
    validar_cor,
    sanitizar_dados_curriculo,
    sanitizar_experiencias,
)


def test_sanitizar_texto_remove_null_bytes():
    """Remove null bytes."""
    assert sanitizar_texto('test\x00e') == 'teste'


def test_sanitizar_texto_limita_tamanho():
    """Limita tamanho do texto."""
    assert len(sanitizar_texto('a' * 1000, 10)) == 10


def test_validar_email_valido():
    """E-mail válido."""
    assert validar_email('user@example.com') is True
    assert validar_email('teste@dominio.com.br') is True


def test_validar_email_invalido():
    """E-mail inválido."""
    assert validar_email('') is False
    assert validar_email('invalido') is False
    assert validar_email('@semlocal.com') is False
    assert validar_email('sem@dominio') is False


def test_validar_senha():
    """Validação de senha."""
    assert validar_senha('123456') is True
    assert validar_senha('senha123') is True
    assert validar_senha('12345') is False
    assert validar_senha('') is False


def test_validar_cor():
    """Validação de cor hex."""
    assert validar_cor('#8a0b51') is True
    assert validar_cor('#FFFFFF') is True
    assert validar_cor('#fff') is False
    assert validar_cor('8a0b51') is False
    assert validar_cor('') is True
    assert validar_cor(None) is True


def test_sanitizar_dados_curriculo():
    """Sanitiza dados do currículo."""
    dados = {
        'nome': '  João  ',
        'email': 'joao@teste.com',
        'objetivo': 'A' * 3000,
    }
    result = sanitizar_dados_curriculo(dados)
    assert result['nome'] == 'João'
    assert result['email'] == 'joao@teste.com'
    assert len(result['objetivo']) <= 2000


def test_sanitizar_experiencias_limita_quantidade():
    """Limita a 20 experiências."""
    empresas = [f'Empresa {i}' for i in range(30)]
    result = sanitizar_experiencias(empresas, [], [], [])
    assert len(result) == 20
