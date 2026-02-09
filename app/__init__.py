"""
Flask application factory
"""
import os
from flask import Flask
from flask_session import Session


def create_app(config_name='default'):
    """
    Create and configure Flask application

    Args:
        config_name: Configuration to use ('development', 'production', or 'default')

    Returns:
        Flask application instance
    """
    app = Flask(__name__)

    # Load configuration
    from config import config
    app.config.from_object(config[config_name])

    # Ensure flask_session directory exists for filesystem sessions
    if app.config['SESSION_TYPE'] == 'filesystem':
        session_dir = app.config.get('SESSION_FILE_DIR')
        if session_dir and not os.path.exists(session_dir):
            os.makedirs(session_dir)

    # Initialize Flask-Session
    Session(app)

    # Register blueprints
    from app.routes import main, game, api
    app.register_blueprint(main.main_bp)
    app.register_blueprint(game.game_bp)
    app.register_blueprint(api.api_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return "Strona nie znaleziona", 404

    @app.errorhandler(500)
    def internal_error(error):
        return "Wewnętrzny błąd serwera", 500

    return app
