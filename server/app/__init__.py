from flask import Flask
from flask_cors import CORS
from app.logger import logger, setup_request_logging
from app.routes.movies import movies_bp
from app.routes.screens import screens_bp
from app.routes.showtimes import showtimes_bp
from app.routes.bookings import bookings_bp
from app.routes.stats import stats_bp
from app.routes.auth import auth_bp

def create_app():
    app = Flask(__name__)
    CORS(app)

    from app.routes.auth import auth_bp

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(movies_bp, url_prefix='/api/movies')
    app.register_blueprint(screens_bp, url_prefix='/api/screens')
    app.register_blueprint(showtimes_bp, url_prefix='/api/showtimes')
    app.register_blueprint(bookings_bp, url_prefix='/api/bookings')
    app.register_blueprint(stats_bp, url_prefix='/api/stats')

    # Request logging
    setup_request_logging(app)

    @app.route('/api/health')
    def health():
        return {'status': 'ok'}

    @app.errorhandler(404)
    def not_found(e):
        return {'error': 'Not found'}, 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error(f'500: {str(e)}')
        return {'error': 'Internal server error'}, 500

    logger.info('Flask app initialized')
    return app

