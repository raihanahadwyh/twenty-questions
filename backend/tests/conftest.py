import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
base = os.environ.get("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/twenty_questions")
os.environ["DATABASE_URL"] = base.rsplit("/", 1)[0] + "/twenty_questions_test"
os.environ["LLM_PROVIDER"] = "fake"
os.environ["LLM_MODEL"] = "fake"

import psycopg
import pytest
from fastapi.testclient import TestClient

from api.database import ensure_database, plain_url


@pytest.fixture(scope="session", autouse=True)
def fresh_database():
    ensure_database()
    with psycopg.connect(plain_url, autocommit=True) as conn:
        conn.execute("drop schema public cascade")
        conn.execute("create schema public")


@pytest.fixture(scope="session")
def client(fresh_database):
    from api.main import app
    with TestClient(app) as test_client:
        yield test_client


counter = {"n": 0}


@pytest.fixture
def make_player(client):
    def build():
        counter["n"] += 1
        n = counter["n"]
        own = TestClient(client.app)
        reply = own.post("/api/auth/register", json={
            "email": f"p{n}@example.com", "username": f"player_{n}", "password": "password123"})
        assert reply.status_code == 201, reply.text
        return own, reply.json()
    return build
