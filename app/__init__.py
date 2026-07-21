import os
from flask import Flask, render_template, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-secret-key-fintrack-2026'),
        DATABASE_PATH=os.getenv('DATABASE_PATH', os.path.join(app.root_path, '..', 'fintrack.db')),
    )

    if test_config:
        app.config.update(test_config)

    CORS(app)

    # Teardown database connections
    from app.db import close_db, init_db
    app.teardown_appcontext(close_db)

    # Initialize DB schema if it doesn't exist
    init_db(app)

    # Register Blueprints
    from app.auth import auth_bp
    from app.routes.categories import categories_bp
    from app.routes.transactions import transactions_bp
    from app.routes.budgets import budgets_bp
    from app.routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(reports_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'Internal server error'}), 500

    return app
