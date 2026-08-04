from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_openapi_includes_otp_routes():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json().get("paths", {})
    assert "/api/otp/send" in paths
    assert "/api/otp/verify" in paths
    assert "/api/otp/resend" in paths
