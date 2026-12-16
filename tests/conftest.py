import os
os.environ["DATABASE_URL"] = "sqlite:///./test_orbit_docs.db"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough"
os.environ["API_KEYS"] = "admin-test-key:admin,reader-test-key:reader,editor-test-key:editor"
os.environ["OPENAI_API_KEY"] = ""
os.environ["UPLOAD_DIR"] = "./test_storage/uploads"
os.environ["REPORT_DIR"] = "./test_storage/reports"

import pytest
from fastapi.testclient import TestClient
from aiapi.main import app
from aiapi.database import engine
from aiapi.models import SQLModel

@pytest.fixture()
def client():
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    with TestClient(app) as test_client:
        yield test_client

def token(client, key="admin-test-key"):
    response = client.post("/v1/auth/token", json={"api_key": key})
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture()
def auth_headers(client):
    return {"Authorization": f"Bearer {token(client)}"}
