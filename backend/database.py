import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()  # read the secrets from .env

url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(url, echo=True)   # the phone line (echo=True prints the SQL so you can learn)
SessionLocal = sessionmaker(bind=engine, autoflush=False)  # one phone call at a time


class Base(DeclarativeBase):
    pass                                  # every table "inherits" from this


def get_db():
    """Open a phone call, hand it over, hang up when done."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        