import os
import tempfile

import pytest

import database.db as db

# app.py creates and seeds the database at import time, so point it at a
# throwaway file before importing, to keep the real expense_tracker.db untouched.
db.DB_PATH = os.path.join(tempfile.mkdtemp(), "import.db")

from app import app as flask_app  # noqa: E402


@pytest.fixture
def app(tmp_path):
    """A fresh, seeded database for every test. pytest-flask builds `client` from this."""
    db.DB_PATH = str(tmp_path / "test.db")
    db.init_db()
    db.seed_db()
    flask_app.config.update(TESTING=True)
    return flask_app


def login(client, email="demo@spendly.com", password="demo123"):
    return client.post("/login", data={"email": email, "password": password})
