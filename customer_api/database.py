import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from .logger import logger

package_env = os.path.join(os.path.dirname(__file__), ".env")
root_env = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))

if os.path.exists(root_env):
    dotenv_path = root_env
else:
    dotenv_path = package_env

load_dotenv(dotenv_path)

DB_USER = os.getenv("POSTGRES_USER")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB")

if not DB_USER or not DB_PASSWORD or not DB_NAME:
    raise RuntimeError("Missing required database environment variables: POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        logger.info("Database connection opened")
        yield db
    finally:
        db.close()
        logger.info("Database connection closed")