import os

for key, val in {
    "DB_USER": "test",
    "DB_PASSWORD": "test",
    "DB_ADDR": "localhost",
    "DB_PORT": "5432",
    "DB_NAME": "test",
    "SERVER_ADDR": "127.0.0.1",
    "SERVER_PORT": "8000",
}.items():
    os.environ.setdefault(key, val)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import user_backend.db.session as db_session
from user_backend.__main__ import app
from user_backend.models.base import Base
from user_backend.models.user import User  # noqa: F401

BASE = "/api/v1/users"


@pytest.fixture(autouse=True)
def test_db(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(db_session, "_session", TestingSession)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


client = TestClient(app)


def test_create_and_get_user():
    payload = {"name": "Ivan Ivanov", "age": 20, "male": True}
    create_resp = client.post(f"{BASE}/", json=payload)
    assert create_resp.status_code == 201
    user_id = create_resp.json()
    assert isinstance(user_id, int)

    get_resp = client.get(f"{BASE}/{user_id}")
    assert get_resp.status_code == 200
    assert get_resp.json() == {"id": user_id, **payload}


def test_get_unexisted_user():
    resp = client.get(f"{BASE}/99999")
    assert resp.status_code == 404


def test_get_users_list():
    client.post(f"{BASE}/", json={"name": "Ivan Ivanov", "age": 20, "male": True})
    client.post(f"{BASE}/", json={"name": "Anna Petrova", "age": 21, "male": False})
    resp = client.get(f"{BASE}/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_update_user():
    user_id = client.post(
        f"{BASE}/", json={"name": "Ivan Ivanov", "age": 20, "male": True}
    ).json()
    upd_resp = client.put(f"{BASE}/{user_id}", json={"name": "Petr Petrov"})
    assert upd_resp.status_code == 204
    assert client.get(f"{BASE}/{user_id}").json()["name"] == "Petr Petrov"


def test_delete_user():
    user_id = client.post(
        f"{BASE}/", json={"name": "Ivan Ivanov", "age": 20, "male": True}
    ).json()
    del_resp = client.delete(BASE, params={"user_id": user_id})
    assert del_resp.status_code == 204
    assert client.get(f"{BASE}/{user_id}").status_code == 404
