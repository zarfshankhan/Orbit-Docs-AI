from fastapi.testclient import TestClient
from aiapi.main import app

client = TestClient(app)
for path in ["/health", "/ready", "/docs", "/openapi.json"]:
    response = client.get(path)
    print(path, response.status_code)
