import time

import app as contact_app


def build_valid_payload(app_module):
    token = app_module.build_csrf_token()
    started_at = str(int((time.time() - 5) * 1000))
    return {
        "nom": "Alice",
        "email": "alice@example.com",
        "message": "Bonjour, ceci est un message valide.",
        "website": "",
        "form_started_at": started_at,
        "csrf_token": token,
    }


def create_client(monkeypatch):
    contact_app.app.config["TESTING"] = True
    contact_app.rate_limit_buckets.clear()
    contact_app.alert_buckets.clear()
    monkeypatch.setattr(contact_app, "send_contact_email", lambda **kwargs: None)
    return contact_app.app.test_client()


def test_contact_success(monkeypatch):
    client = create_client(monkeypatch)
    response = client.post("/api/contact", json=build_valid_payload(contact_app))

    assert response.status_code == 200
    assert response.get_json()["ok"] is True


def test_contact_rejects_honeypot(monkeypatch):
    client = create_client(monkeypatch)
    payload = build_valid_payload(contact_app)
    payload["website"] = "spam.example"

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_contact_rejects_invalid_csrf(monkeypatch):
    client = create_client(monkeypatch)
    payload = build_valid_payload(contact_app)
    payload["csrf_token"] = "invalid-token"

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_contact_rate_limit(monkeypatch):
    client = create_client(monkeypatch)

    for _ in range(contact_app.CONTACT_RATE_LIMIT_MAX_REQUESTS):
        response = client.post("/api/contact", json=build_valid_payload(contact_app))
        assert response.status_code == 200

    blocked = client.post("/api/contact", json=build_valid_payload(contact_app))

    assert blocked.status_code == 429
    assert blocked.get_json()["ok"] is False


def test_contact_validation_email(monkeypatch):
    client = create_client(monkeypatch)
    payload = build_valid_payload(contact_app)
    payload["email"] = "adresse-invalide"

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 400
    assert "adresse e-mail valide" in response.get_json()["error"]