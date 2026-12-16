def test_health_and_ready(client):
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200

def test_api_key_and_jwt(client):
    assert client.post("/v1/auth/token", json={"api_key":"wrong-key"}).status_code == 401
    response = client.post("/v1/auth/token", json={"api_key":"admin-test-key"})
    assert response.status_code == 200
    assert client.get("/v1/questions").status_code == 401

def test_question_and_persistence(client, auth_headers):
    response = client.post("/v1/questions", json={"question":"What is in the document?"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert client.get("/v1/questions", headers=auth_headers).status_code == 200

def test_role_permissions(client):
    from tests.conftest import token
    reader = token(client, "reader-test-key")
    headers = {"Authorization": f"Bearer {reader}"}
    assert client.delete("/v1/questions/1", headers=headers).status_code == 403

def test_document_upload(client, auth_headers):
    response = client.post("/v1/documents",
        files={"file":("notes.txt",b"FastAPI is a Python web framework.","text/plain")},
        headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["original_filename"] == "notes.txt"

def test_reject_bad_upload(client, auth_headers):
    response = client.post("/v1/documents",
        files={"file":("bad.exe",b"malware","application/octet-stream")},
        headers=auth_headers)
    assert response.status_code == 400

def test_report_idempotency(client, auth_headers):
    headers = {**auth_headers, "Idempotency-Key":"same-request-key-001"}
    first = client.post("/v1/reports", headers=headers)
    second = client.post("/v1/reports", headers=headers)
    assert first.status_code == 200 and second.status_code == 200
    assert first.json()["id"] == second.json()["id"]

def test_job_not_found(client, auth_headers):
    assert client.get("/v1/jobs/999", headers=auth_headers).status_code == 404

def test_stream(client, auth_headers):
    response = client.post("/v1/ask/stream", json={"question":"Summarize this."}, headers=auth_headers)
    assert response.status_code == 200
    assert "[DONE]" in response.text
