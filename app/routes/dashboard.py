"""Rotas do dashboard e currículos."""
import json
import os

from flask import Blueprint, render_template, request, send_file, redirect, url_for
from flask_login import login_required, current_user

from app.extensions import db, limiter
from app.models import Curriculo
from app.services import gerar_pdf
from app.utils import sanitizar_dados_curriculo, sanitizar_experiencias, validar_cor

bp = Blueprint('dashboard', __name__, url_prefix='')


def _get_dados_form():
    """Extrai e sanitiza dados do formulário."""
    raw = {
        'nome': request.form.get('nome'),
        'profissao': request.form.get('profissao'),
        'telefone': request.form.get('telefone'),
        'idade': request.form.get('idade'),
        'cidade': request.form.get('cidade'),
        'email': request.form.get('email'),
        'objetivo': request.form.get('objetivo') or request.form.get('sobre'),
        'escolaridade': request.form.get('escolaridade') or request.form.get('curso'),
        'instituicao': request.form.get('instituicao'),
        'habilidades': request.form.get('habilidades')
    }
    return sanitizar_dados_curriculo(raw)


def _get_experiencias():
    """Extrai e sanitiza listas de experiência."""
    empresas = request.form.getlist('empresa[]')
    cargos = request.form.getlist('cargo[]')
    periodos = request.form.getlist('periodo[]')
    atividades = request.form.getlist('atividades[]')
    exp_list = sanitizar_experiencias(empresas, cargos, periodos, atividades)
    empresas = [e['empresa'] for e in exp_list]
    cargos = [e['cargo'] for e in exp_list]
    periodos = [e['periodo'] for e in exp_list]
    atividades = [e['atividades'] for e in exp_list]
    return empresas, cargos, periodos, atividades, exp_list


def _build_exp_json(exp_list):
    """Monta JSON de experiências."""
    return json.dumps(exp_list, ensure_ascii=False)


def _get_cor_segura():
    """Retorna cor validada ou padrão."""
    cor = request.form.get('cor_curriculo', '#8a0b51')
    return cor if validar_cor(cor) else '#8a0b51'


@bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    return render_template('landing.html')


@bp.route('/dashboard')
@login_required
def dashboard():
    curriculos = Curriculo.query.filter_by(
        user_id=current_user.id
    ).order_by(Curriculo.id.desc()).all()
    return render_template('dashboard.html', curriculos=curriculos)


@bp.route('/dashboard/criar', methods=['GET', 'POST'])
@login_required
def criar_curriculo():
    if request.method == 'POST':
        dados_form = _get_dados_form()
        empresas, cargos, periodos, atividades, exp_list = _get_experiencias()
        exp_json = _build_exp_json(exp_list)
        cor_curriculo = _get_cor_segura()

        curriculo = Curriculo(
            user_id=current_user.id,
            nome=dados_form['nome'],
            profissao=dados_form['profissao'],
            email=dados_form['email'],
            telefone=dados_form['telefone'],
            idade=dados_form['idade'],
            cidade=dados_form['cidade'],
            objetivo=dados_form['objetivo'],
            escolaridade=dados_form['escolaridade'],
            instituicao=dados_form['instituicao'],
            habilidades=dados_form['habilidades'],
            cor_curriculo=cor_curriculo,
            experiencias=exp_json
        )
        db.session.add(curriculo)
        db.session.commit()

        exibir_exp = request.form.get('exibir_exp') == 'on'
        exibir_edu = request.form.get('exibir_edu') == 'on'
        pdf = gerar_pdf(dados_form, empresas, cargos, periodos, atividades,
                        exibir_exp, exibir_edu, cor_curriculo)
        pdf_path = os.path.join(os.getcwd(), f"curriculo_{curriculo.id}.pdf")
        pdf.output(pdf_path)
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"curriculo_{dados_form.get('nome', 'cv')}.pdf"
        )

    return render_template('criar_curriculo.html', curriculo=None, experiencias=None)


@bp.route('/dashboard/curriculo/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar_curriculo(id):
    curriculo = Curriculo.query.filter_by(
        id=id, user_id=current_user.id
    ).first_or_404()

    if request.method == 'POST':
        dados_form = _get_dados_form()
        empresas, cargos, periodos, atividades, exp_list = _get_experiencias()
        exp_json = _build_exp_json(exp_list)

        curriculo.nome = dados_form['nome']
        curriculo.profissao = dados_form['profissao']
        curriculo.email = dados_form['email']
        curriculo.telefone = dados_form['telefone']
        curriculo.idade = dados_form['idade']
        curriculo.cidade = dados_form['cidade']
        curriculo.objetivo = dados_form['objetivo']
        curriculo.escolaridade = dados_form['escolaridade']
        curriculo.instituicao = dados_form['instituicao']
        curriculo.habilidades = dados_form['habilidades']
        curriculo.experiencias = exp_json
        curriculo.cor_curriculo = _get_cor_segura()
        db.session.commit()

        exibir_exp = request.form.get('exibir_exp') == 'on'
        exibir_edu = request.form.get('exibir_edu') == 'on'
        cor_curriculo = curriculo.cor_curriculo or '#8a0b51'
        pdf = gerar_pdf(dados_form, empresas, cargos, periodos, atividades,
                        exibir_exp, exibir_edu, cor_curriculo)
        pdf_path = os.path.join(os.getcwd(), f"curriculo_{curriculo.id}.pdf")
        pdf.output(pdf_path)
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"curriculo_{dados_form.get('nome', 'cv')}.pdf"
        )

    try:
        experiencias = json.loads(curriculo.experiencias or '[]')
    except (json.JSONDecodeError, TypeError):
        experiencias = []
    return render_template(
        'criar_curriculo.html',
        curriculo=curriculo,
        experiencias=experiencias
    )


@bp.route('/dashboard/curriculo/<int:id>/download')
@login_required
def baixar_curriculo(id):
    curriculo = Curriculo.query.filter_by(
        id=id, user_id=current_user.id
    ).first_or_404()

    try:
        experiencias = json.loads(curriculo.experiencias or '[]')
    except (json.JSONDecodeError, TypeError):
        experiencias = []

    empresas = [e.get('empresa', '') for e in experiencias]
    cargos = [e.get('cargo', '') for e in experiencias]
    periodos = [e.get('periodo', '') for e in experiencias]
    atividades = [e.get('atividades', '') for e in experiencias]
    dados_form = {
        'nome': curriculo.nome,
        'profissao': curriculo.profissao,
        'email': curriculo.email,
        'telefone': curriculo.telefone,
        'idade': curriculo.idade,
        'cidade': curriculo.cidade,
        'objetivo': curriculo.objetivo,
        'escolaridade': curriculo.escolaridade,
        'instituicao': curriculo.instituicao,
        'habilidades': curriculo.habilidades
    }
    cor_curriculo = curriculo.cor_curriculo or '#8a0b51'
    pdf = gerar_pdf(
        dados_form, empresas, cargos, periodos, atividades,
        exibir_exp=True, exibir_edu=True, cor_curriculo=cor_curriculo
    )
    pdf_path = os.path.join(os.getcwd(), f"curriculo_{curriculo.id}.pdf")
    pdf.output(pdf_path)
    nome_arquivo = f"curriculo_{curriculo.nome or 'cv'}.pdf".replace(' ', '_')
    return send_file(pdf_path, as_attachment=True, download_name=nome_arquivo)
