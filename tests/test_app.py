from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_config_route_returns_defaults(monkeypatch):
    monkeypatch.delenv("PARCELWING_API_KEY", raising=False)
    monkeypatch.delenv("PARCELWING_BASE_URL", raising=False)

    response = client.get("/api/config")

    assert response.status_code == 200
    assert response.json() == {
        "hasEnvApiKey": False,
        "defaultBaseUrl": "https://parcelwing.com",
    }

def test_send_email_requires_api_key(monkeypatch):
    monkeypatch.delenv("PARCELWING_API_KEY", raising=False)

    response = client.post(
        "/api/send-test-email",
        json={
            "from": "Acme <hello@example.com>",
            "to": "person@example.com",
            "subject": "Hello",
            "text": "It works.",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Enter a Parcel Wing API key."


def test_send_email_uses_sdk(monkeypatch):
    sent_payload = {}

    class FakeEmails:
        def send(self, **kwargs):
            sent_payload.update(kwargs)
            return [{"object": "email", "id": "msg_123", "to": "person@example.com", "status": "queued"}]

    class FakeParcelWing:
        def __init__(self, **kwargs):
            sent_payload["client_options"] = kwargs
            self.emails = FakeEmails()

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return None

    monkeypatch.setattr("app.main.ParcelWing", FakeParcelWing)

    response = client.post(
        "/api/send-test-email",
        json={
            "apiKey": "pw_live_test",
            "from": "Acme <hello@example.com>",
            "to": "person@example.com",
            "subject": "Hello",
            "text": "It works.",
        },
    )

    assert response.status_code == 202
    assert response.json()["result"][0]["id"] == "msg_123"
    assert sent_payload["client_options"]["api_key"] == "pw_live_test"
    assert sent_payload["from_"] == "Acme <hello@example.com>"
    assert sent_payload["to"] == "person@example.com"
    assert sent_payload["tags"] == {"source": "parcelwing-python-example"}
