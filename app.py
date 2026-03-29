"""
Life Dashboard — app.py
Flask application factory. Compatible with both local dev and Vercel serverless.
"""

import os
from flask import Flask
from extensions import db, login_manager
from context_processors import inject_now

# ── Detect environment ─────────────────────────────────────────────────────────
IS_VERCEL = os.environ.get('VERCEL', False)

# On Vercel the filesystem is read-only except /tmp.
# Locally we write next to app.py as usual.
if IS_VERCEL:
    DB_PATH = 'sqlite:////tmp/life_dashboard.db'
else:
    DB_PATH = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'life_dashboard.db')


def create_app():
    """Application factory — safe for Vercel serverless cold starts."""
    app = Flask(
        __name__,
        # Tell Flask where static/templates live relative to THIS file,
        # which matters when the entrypoint is api/index.py
        template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
        static_folder=os.path.join(os.path.dirname(__file__), 'static'),
    )

    # ── Config ─────────────────────────────────────────────────────────────────
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-in-prod')

    # Support Postgres on Vercel (set DATABASE_URL env var) or fall back to SQLite
    database_url = os.environ.get('DATABASE_URL', DB_PATH)
    # Heroku/some hosts give postgres:// but SQLAlchemy needs postgresql://
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # ── Extensions ──────────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access your dashboard.'
    login_manager.login_message_category = 'info'

    # ── Context processors ──────────────────────────────────────────────────────
    app.context_processor(inject_now)

    # ── Blueprints ──────────────────────────────────────────────────────────────
    from routes.auth import auth_bp
    from routes.tasks import tasks_bp
    from routes.expenses import expenses_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(dashboard_bp)

    # ── DB init: safe lazy approach ─────────────────────────────────────────────
    # We use before_request + a flag instead of create_all() at import time.
    # This prevents crashes on Vercel where DB might not be ready at cold start.
    _db_initialised = False

    @app.before_request
    def init_db_once():
        nonlocal _db_initialised
        if not _db_initialised:
            db.create_all()
            _db_initialised = True

    return app


# Module-level `app` — required by Vercel AND by `python app.py` locally
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
