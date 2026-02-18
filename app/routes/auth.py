"""Rotas de autenticação."""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db, limiter
from app.models import User
from app.utils import validar_email, validar_senha, sanitizar_texto

bp = Blueprint('auth', __name__, url_prefix='')


@bp.route('/registro', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        nome = request.form.get('nome', '').strip()

        if not email or not password:
            flash('Preencha e-mail e senha.', 'danger')
            return redirect(url_for('auth.registro'))
        if not validar_email(email):
            flash('E-mail inválido.', 'danger')
            return redirect(url_for('auth.registro'))
        if User.query.filter_by(email=email).first():
            flash('E-mail já cadastrado.', 'danger')
            return redirect(url_for('auth.registro'))
        if not validar_senha(password):
            flash('Senha deve ter entre 6 e 128 caracteres.', 'danger')
            return redirect(url_for('auth.registro'))

        nome = sanitizar_texto(nome, 100) if nome else email.split('@')[0]
        user = User(email=email, nome=nome)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Conta criada com sucesso!', 'success')
        return redirect(url_for('dashboard.dashboard'))
    return render_template('registro.html')


@bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Login realizado!', 'success')
            return redirect(url_for('dashboard.dashboard'))
        flash('E-mail ou senha incorretos.', 'danger')
    return render_template('login.html')


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('dashboard.index'))
