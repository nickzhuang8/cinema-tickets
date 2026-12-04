import logging
import os
import time
from flask import request, g

# Create logs directory
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'server.log')

# Setup logger
formatter = logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s', datefmt='%Y-%m-%d %H:%M:%S')

file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

logger = logging.getLogger('cinema')
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.addHandler(console_handler)


def setup_request_logging(app):
    """Add before/after request hooks for logging."""

    @app.before_request
    def before():
        g.start_time = time.time()

    @app.after_request
    def after(response):
        duration = (time.time() - g.start_time) * 1000
        logger.info(f'{request.method} {request.path} {response.status_code} {duration:.0f}ms')
        return response
