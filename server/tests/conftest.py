from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

from app import store

ALEMBIC = Config(Path(__file__).parents[1] / "alembic.ini")


@pytest.fixture
def database(tmp_path, monkeypatch):
    """A fresh database built by the real migrations."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    command.upgrade(ALEMBIC, "head")
    return store.open_database()


@pytest.fixture
def session(database):
    with database() as session:
        yield session
