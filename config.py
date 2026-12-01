import os
from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or (
        f"mysql+pymysql://{os.getenv('MARIADB_USER')}:"
        f"{os.getenv('MARIADB_PASSWORD')}@{os.getenv('DB_HOST', 'localhost')}:"
        f"{os.getenv('DB_PORT', '3306')}/{os.getenv('MARIADB_DATABASE')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False