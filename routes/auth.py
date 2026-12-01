from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import limiter
from models import User, registrations_for_user

auth_bp=Blueprint('auth',__name__)
def validate(email,name,password):
    if not email or '@' not in email or len(email)>255:return 'Некорректный email'
    if not name or len(name.strip())<2 or len(name)>150:return 'Имя должно быть от 2 до 150 символов'
    if len(password)<8 or len(password)>128:return 'Пароль должен быть от 8 до 128 символов'
    return None
@auth_bp.route('/register',methods=['GET','POST'])
@limiter.limit('10/hour',methods=['POST'])
def register():
    if current_user.is_authenticated:return redirect(url_for('main.index'))
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); name=request.form.get('name','').strip(); password=request.form.get('password',''); confirm=request.form.get('confirm','')
        err=validate(email,name,password)
        if err or password!=confirm or User.by_email(email):
            flash(err or ('Пароли не совпадают' if password!=confirm else 'Пользователь с таким email уже существует'),'error')
            return render_template('auth/register.html'),400
        user=User.create(email,name,password); login_user(user,remember=True); flash(f'Добро пожаловать, {user.name}!','success'); return redirect(url_for('main.index'))
    return render_template('auth/register.html')
@auth_bp.route('/login',methods=['GET','POST'])
@limiter.limit('20/15minute',methods=['POST'])
def login():
    if current_user.is_authenticated:return redirect(url_for('main.index'))
    if request.method=='POST':
        user=User.by_email(request.form.get('email','').strip().lower()); password=request.form.get('password','')
        if not user or not user.check_password(password) or not user.is_active:
            flash('Неверный email или пароль','error'); return render_template('auth/login.html'),401
        login_user(user,remember=True); nxt=request.args.get('next','')
        return redirect(nxt if nxt.startswith('/') and not nxt.startswith('//') else url_for('main.index'))
    return render_template('auth/login.html')
@auth_bp.route('/logout',methods=['POST'])
@login_required
def logout(): logout_user(); flash('Вы вышли из аккаунта','info'); return redirect(url_for('main.index'))

@auth_bp.route('/profile')
@login_required
def profile():
    events=registrations_for_user(current_user.id)
    return render_template('auth/profile.html',events=events)
