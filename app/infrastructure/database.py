import os

from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()


SQLALCHEMY_URL_CONNECTION = os.getenv('SQLALCHEMY_URL_CONNECTION', '')

engine = create_engine(url=SQLALCHEMY_URL_CONNECTION)

SessionLocal = sessionmaker(bind=engine, autoflush=True)


class Base(DeclarativeBase):
    ...


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
