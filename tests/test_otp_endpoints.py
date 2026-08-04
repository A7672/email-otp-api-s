from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_send_otp_returns_success():
    response = client.post("/api/otp/send", json={"email": "test@example.com"})
    assert response.status_code == 201
    body = response.json()
    assert body["message"] == "OTP sent successfully"
    assert "session_id" in body
