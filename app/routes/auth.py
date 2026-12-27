from urllib.parse import urlparse
from email_validator import validate_email, EmailNotValidError
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import User, Profile
from app.services.resume_service import clean_str, clean_url

auth_bp = Blueprint('auth', __name__)


def _is_safe_next_url(target):
    if not target:
        return False
    parsed = urlparse(target)
    return not parsed.scheme and not parsed.netloc and target.startswith('/') and not target.startswith('//')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        name = clean_str(request.form.get('name', ''), 100)
        raw_email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not raw_email or not password:
            flash('All fields are required.', 'danger')
            return render_template('auth/register.html', name=name, email=raw_email)

        try:
            validated = validate_email(raw_email, check_deliverability=False)
            email = validated.normalized.lower()
        except EmailNotValidError:
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/register.html', name=name, email=raw_email)

        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'danger')
            return render_template('auth/register.html', name=name, email=email)

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html', name=name, email=email)

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists. Please log in.', 'warning')
            return redirect(url_for('auth.login'))

        # Create clean fresh user & empty profile — no predefined sample resume
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.flush()

        profile = Profile(user_id=new_user.id)
        db.session.add(profile)
        db.session.commit()

        login_user(new_user)
        flash('Account created! Start fresh by creating your first resume.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            next_page = request.args.get('next', '')
            flash(f'Welcome back, {user.name}!', 'success')
            if _is_safe_next_url(next_page):
                return redirect(next_page)
            return redirect(url_for('dashboard.index'))
        flash('Invalid email or password. Please try again.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    flash('You have been logged out safely.', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_profile = current_user.profile
    if not user_profile:
        user_profile = Profile(user_id=current_user.id)
        db.session.add(user_profile)
        db.session.commit()

    if request.method == 'POST':
        name = clean_str(request.form.get('name', ''), 100)
        if not name:
            flash('Full name cannot be empty.', 'danger')
            return render_template('auth/profile.html', user=current_user, profile=user_profile)

        current_user.name = name
        user_profile.phone = clean_str(request.form.get('phone', ''), 30)
        user_profile.location = clean_str(request.form.get('location', ''), 120)
        user_profile.headline = clean_str(request.form.get('headline', ''), 150)
        user_profile.linkedin = clean_url(request.form.get('linkedin', ''), 255)
        user_profile.github = clean_url(request.form.get('github', ''), 255)
        user_profile.portfolio = clean_url(request.form.get('portfolio', ''), 255)

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html', user=current_user, profile=user_profile)
