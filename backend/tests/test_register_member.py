"""Pendaftaran user biasa dan isolasi member dari workspace admin."""

import uuid


def _payload(username=None, **overrides):
    payload = {
        "username": username or f"user-{uuid.uuid4().hex[:10]}",
        "password": "kata-sandi-kuat-123",
        "confirm_password": "kata-sandi-kuat-123",
    }
    payload.update(overrides)
    return payload


def test_register_creates_member_and_login_works(client):
    payload = _payload()
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert data["user"]["username"] == payload["username"]
    assert data["user"]["role"] == "member"
    assert "password_hash" not in response.text

    login = client.post(
        "/api/auth/login",
        json={"username": payload["username"].upper(), "password": payload["password"]},
    )
    assert login.status_code == 200, login.text
    assert login.json()["data"]["user"]["role"] == "member"


def test_register_duplicate_case_insensitive_and_admin_reserved(client):
    payload = _payload()
    assert client.post("/api/auth/register", json=payload).status_code == 201
    duplicate = client.post("/api/auth/register", json=_payload(payload["username"].upper()))
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "Nama pengguna sudah dipakai"

    admin = client.post("/api/auth/register", json=_payload("ADMIN"))
    assert admin.status_code == 400
    assert admin.json()["detail"] == "Nama pengguna sudah dipakai"


def test_register_cannot_request_admin_role(client):
    response = client.post("/api/auth/register", json=_payload(role="admin"))
    assert response.status_code == 422


def test_register_password_mismatch_rejected(client):
    response = client.post("/api/auth/register", json=_payload(confirm_password="beda-kata-sandi-123"))
    assert response.status_code == 422


def test_member_gets_own_empty_workspace_not_admin(client):
    payload = _payload()
    registered = client.post("/api/auth/register", json=payload)
    assert registered.status_code == 201, registered.text
    token = registered.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["data"]["role"] == "member"

    # Member workspace is own and empty; admin settings stay closed.
    assert client.get("/api/agents", headers=headers).json()["data"]["total"] == 0
    channels = client.get("/api/channels", headers=headers).json()["data"]["items"]
    assert len(channels) == 1 and channels[0]["name"] == "#general"
    assert client.get("/api/tasks", headers=headers).json()["data"]["total"] == 0
    assert client.get("/api/overview", headers=headers).status_code == 200
    assert client.get("/api/settings", headers=headers).status_code == 403
