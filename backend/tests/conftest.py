
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("DB_NAME", "test")

from user_backend.__main__ import app
from user_backend.db import session as db_session
from user_backend.models.base import Base
from user_backend.models.user import User

USERS = [
    {"id": 1, "name": "Ivan Ivanov", "age": 30, "male": True},
    {"id": 2, "name": "Petr Petrov", "age": 25, "male": True},
]


@pytest.fixture()
def client(monkeypatch):
    """TestClient поверх приложения с подменённой БД (SQLite в памяти)."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    maker = sessionmaker(bind=engine, autoflush=False)

    monkeypatch.setattr(db_session, "engine", engine)
    monkeypatch.setattr(db_session, "_session", maker)

    with maker() as session:
        session.add_all([User(**user) for user in USERS])
        session.commit()

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(engine)
    engine.dispose()
