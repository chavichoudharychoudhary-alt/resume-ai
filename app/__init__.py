import os
from flask import Flask, render_template, jsonify, request, flash, redirect, url_for
from flask_wtf.csrf import CSRFError
from sqlalchemy import inspect, text
from config import config_by_name
from app.extensions import db, csrf, login_manager


def _ensure_sqlite_schema():
    """Safely add newly introduced columns on existing SQLite databases."""
    if db.engine.dialect.name != 'sqlite':
        return
    inspector = inspect(db.engine)
    if 'resumes' not in inspector.get_table_names():
        return
    existing_cols = {col['name'] for col in inspector.get_columns('resumes')}
    migrations = {
        'accent_color': "ALTER TABLE resumes ADD COLUMN accent_color VARCHAR(20) NOT NULL DEFAULT '#0f172a'",
        'font_family': "ALTER TABLE resumes ADD COLUMN font_family VARCHAR(80) NOT NULL DEFAULT \"'Calibri', sans-serif\"",
    }
    for col_name, ddl in migrations.items():
        if col_name not in existing_cols:
            db.session.execute(text(ddl))
    db.session.commit()


def create_app(config_name=None, config_overrides=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))
    if config_overrides:
        app.config.update(config_overrides)

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.resume import resume_bp
    from app.routes.ai import ai_bp
    from app.routes.analyzer import analyzer_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(analyzer_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/favicon.ico')
    def favicon():
        return app.send_static_file('images/favicon.svg')

    @app.route('/api/health')
    def health_check():
        try:
            db.session.execute(text('SELECT 1'))
            db_ok = True
        except Exception:
            db_ok = False
        status_code = 200 if db_ok else 503
        return jsonify({
            'status': 'ok' if db_ok else 'degraded',
            'database': 'connected' if db_ok else 'error',
            'ai_mode': 'gemini' if app.config.get('GEMINI_API_KEY') else 'rule_based',
        }), status_code

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        return response

    def _wants_json():
        return (
            request.is_json
            or request.path.startswith('/api/')
            or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
            or request.accept_mimetypes.best == 'application/json'
        )

    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        if _wants_json():
            return jsonify({'status': 'error', 'message': 'Security token expired. Please refresh the page.'}), 400
        flash('Security token expired or missing. Please try again.', 'danger')
        return redirect(request.referrer or url_for('index'))

    @app.errorhandler(404)
    def handle_404(e):
        if _wants_json():
            return jsonify({'status': 'error', 'message': str(getattr(e, 'description', 'Not found.'))}), 404
        return render_template('error.html', code=404, title='Page Not Found', message=str(getattr(e, 'description', 'The requested resource does not exist.'))), 404

    @app.errorhandler(403)
    def handle_403(e):
        if _wants_json():
            return jsonify({'status': 'error', 'message': 'Forbidden.'}), 403
        return render_template('error.html', code=403, title='Access Denied', message='You do not have permission to access this resource.'), 403

    @app.errorhandler(500)
    def handle_500(e):
        db.session.rollback()
        if _wants_json():
            return jsonify({'status': 'error', 'message': 'Internal server error.'}), 500
        return render_template('error.html', code=500, title='Server Error', message='Something went wrong on the server. Please try again.'), 500

    # Create tables & ensure SQLite columns are up to date
    with app.app_context():
        db.create_all()
        _ensure_sqlite_schema()

    return app
