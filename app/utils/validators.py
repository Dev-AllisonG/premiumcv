"""Validação e sanitização de entrada."""
import re

# Limites de tamanho (caracteres)
LIMITES = {
    'nome': 100,
    'email': 120,
    'profissao': 100,
    'telefone': 20,
    'idade': 20,
    'cidade': 100,
    'objetivo': 2000,
    'escolaridade': 100,
    'instituicao': 150,
    'habilidades': 500,
    'empresa': 150,
    'cargo': 100,
    'periodo': 50,
    'atividades': 1000,
    'cor': 10,
}

# Padrão para cor hex
COR_HEX = re.compile(r'^#[0-9A-Fa-f]{6}$')


def sanitizar_texto(valor, limite=500):
    """Remove caracteres perigosos e limita tamanho."""
    if valor is None:
        return ''
    valor = str(valor).strip()
    # Remove null bytes e caracteres de controle
    valor = ''.join(c for c in valor if ord(c) >= 32 or c in '\n\r\t')
    return valor[:limite] if limite else valor


def validar_email(email):
    """Valida formato de e-mail."""
    if not email or len(email) > LIMITES['email']:
        return False
    padrao = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(padrao, email))


def validar_senha(senha):
    """Valida senha (mínimo 6 caracteres)."""
    return bool(senha and len(senha) >= 6 and len(senha) <= 128)


def validar_cor(cor):
    """Valida cor hex."""
    if not cor:
        return True
    return bool(COR_HEX.match(cor.strip()))


def sanitizar_dados_curriculo(dados):
    """Sanitiza todos os campos do currículo."""
    return {
        'nome': sanitizar_texto(dados.get('nome'), LIMITES['nome']),
        'profissao': sanitizar_texto(dados.get('profissao'), LIMITES['profissao']),
        'email': sanitizar_texto(dados.get('email'), LIMITES['email']),
        'telefone': sanitizar_texto(dados.get('telefone'), LIMITES['telefone']),
        'idade': sanitizar_texto(dados.get('idade'), LIMITES['idade']),
        'cidade': sanitizar_texto(dados.get('cidade'), LIMITES['cidade']),
        'objetivo': sanitizar_texto(dados.get('objetivo'), LIMITES['objetivo']),
        'escolaridade': sanitizar_texto(dados.get('escolaridade'), LIMITES['escolaridade']),
        'instituicao': sanitizar_texto(dados.get('instituicao'), LIMITES['instituicao']),
        'habilidades': sanitizar_texto(dados.get('habilidades'), LIMITES['habilidades']),
    }


def sanitizar_experiencias(empresas, cargos, periodos, atividades):
    """Sanitiza listas de experiência."""
    resultado = []
    for i in range(min(len(empresas), 20)):  # Máx 20 experiências
        resultado.append({
            'empresa': sanitizar_texto(empresas[i] if i < len(empresas) else '', LIMITES['empresa']),
            'cargo': sanitizar_texto(cargos[i] if i < len(cargos) else '', LIMITES['cargo']),
            'periodo': sanitizar_texto(periodos[i] if i < len(periodos) else '', LIMITES['periodo']),
            'atividades': sanitizar_texto(atividades[i] if i < len(atividades) else '', LIMITES['atividades']),
        })
    return resultado
