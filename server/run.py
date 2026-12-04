import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Only load .env file if NOT running in Docker
# Docker sets its own env vars via docker-compose.yml
if not os.environ.get('DOCKER_ENV'):
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))

from app import create_app
from app.logger import logger

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5000))
    logger.info('=== Cinema Tickets API Starting ===')
    logger.info(f'Port: {port}')
    logger.info(f'Database: {os.environ.get("DB_USER")}@{os.environ.get("DB_HOST")}/{os.environ.get("DB_NAME")}')
    logger.info(f'Email: {"Configured" if os.environ.get("SMTP_USER") else "Disabled (logs to console)"}')
    logger.info('===================================')
    debug = os.environ.get('FLASK_ENV', 'production') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)