from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app.config import Config

db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view     = 'auth.login'
    login_manager.login_message  = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # ── User loader ───────────────────────────────────────────────────────────
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ── Blueprints ────────────────────────────────────────────────────────────
    from app.auth  import auth  as auth_bp
    from app.main  import main  as main_bp
    from app.admin import admin as admin_bp

    # Import routes to register them with blueprints
    from app.auth  import routes as _auth_routes   # noqa
    from app.main  import routes as _main_routes   # noqa
    from app.admin import routes as _admin_routes  # noqa

    app.register_blueprint(auth_bp,  url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # ── Jinja2 template filters ───────────────────────────────────────────────
    @app.template_filter('inr')
    def inr_filter(value):
        if value is None:
            return '₹0'
        if value >= 10_000_000:
            return f'₹{value / 10_000_000:.2f} Cr'
        elif value >= 100_000:
            return f'₹{value / 100_000:.2f} L'
        else:
            return f'₹{value:,.0f}'

    @app.template_filter('dateformat')
    def dateformat_filter(value, fmt='%d %b %Y'):
        if value is None:
            return ''
        return value.strftime(fmt)

    # ── Error handlers ────────────────────────────────────────────────────────
    from flask import render_template

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    # ── Database tables ───────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app
