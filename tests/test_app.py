import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.database import get_db, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine_test = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine_test
)

Base.metadata.create_all(bind=engine_test)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_register_user():
    response = client.post("/auth/register", json={
        "username": "pytestuser",
        "email": "pytest@example.com",
        "password": "testpass123"
    })
    assert response.status_code == 200


def test_login_user():
    client.post("/auth/register", json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "testpass123"
    })
    response = client.post("/auth/login", json={
        "username": "loginuser",
        "password": "testpass123"
    })
    assert response.status_code == 200
    assert "session_token" in response.cookies


def test_create_habit_unauthorized():
    response = client.post("/habits/", json={
        "name": "Test",
        "frequency": "daily"
    })
    assert response.status_code in [303, 401]


def test_habit_validation_error():
    client.post("/auth/register", json={
        "username": "valuser",
        "email": "val@example.com",
        "password": "testpass123"
    })
    login_resp = client.post("/auth/login", json={
        "username": "valuser",
        "password": "testpass123"
    })

    response = client.post("/habits/", json={
        "name": "a",
        "frequency": "daily"
    }, cookies=login_resp.cookies)
    assert response.status_code == 422


def test_import_csv_invalid_file():
    client.post("/auth/register", json={
        "username": "impuser",
        "email": "imp@example.com",
        "password": "testpass123"
    })
    login_resp = client.post("/auth/login", json={
        "username": "impuser",
        "password": "testpass123"
    })

    files = {"file": ("test.txt", b"not a csv")}
    response = client.post("/import/csv", files=files, cookies=login_resp.cookies)
    assert response.status_code == 400