import pymysql
import time
from app.config import Config


def get_connection():
    """Get a database connection with retry for Docker startup."""
    retries = 5
    delay = 2

    for attempt in range(retries):
        try:
            return pymysql.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False
            )
        except pymysql.err.OperationalError as e:
            if attempt < retries - 1:
                print(f"DB connection attempt {attempt + 1} failed, retrying in {delay}s...")
                time.sleep(delay)
            else:
                raise e