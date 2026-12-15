import os
import sqlite3
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from seed import seed_database


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "test_student_study.db"
    return str(path)


@pytest.fixture
def app(database_path):
    seed_database(database_path)
    application = create_app({
        "TESTING": True,
        "DATABASE": database_path,
        "SECRET_KEY": "pytest-secret",
    })
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def repository(app):
    return app.extensions["data_repository"]
