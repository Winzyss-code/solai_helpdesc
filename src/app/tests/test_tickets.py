from fastapi.testclient import TestClient
from ..main import app

client = TestClient(app)


def test_create_ticket():
    resp = client.post("/tickets", json={"title": "Test", "description": "Need VPN access"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Test"
    assert "id" in data


def test_ai_classify():
    resp = client.post("/ai/classify", json={"text": "Password reset not working"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] is not None




