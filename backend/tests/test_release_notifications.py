"""Notif update rilis: tampil sekali per user, admin yang menerbitkan."""

import uuid


def _register(client):
    username = f"user-{uuid.uuid4().hex[:10]}"
    response = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "password": "kata-sandi-kuat-123",
            "confirm_password": "kata-sandi-kuat-123",
        },
    )
    assert response.status_code == 201, response.text
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_first_notice_once_per_user_and_member_cannot_publish(client, admin_headers):
    member_a = _register(client)
    member_b = _register(client)

    first_a = client.get("/api/release-notifications/unread", headers=member_a)
    assert first_a.status_code == 200, first_a.text
    notice = first_a.json()["data"]
    assert notice is not None
    assert notice["kind"] in ("server", "apk")
    assert "Muse Hub" in notice["title"] or "update" in notice["title"].lower()

    # Member tidak bisa menerbitkan atau mengubah notif.
    denied = client.post(
        "/api/release-notifications",
        json={"kind": "server", "title": "Coba terbit", "body": "Tidak boleh"},
        headers=member_a,
    )
    assert denied.status_code == 403

    # A membaca, sesudah itu tidak tampil lagi untuk A.
    read = client.post(
        f"/api/release-notifications/{notice['id']}/read", headers=member_a
    )
    assert read.status_code == 200, read.text
    again_a = client.get("/api/release-notifications/unread", headers=member_a)
    assert again_a.json()["data"] is None or again_a.json()["data"]["id"] != notice["id"]

    # B tetap dapat notifnya sendiri, status baca A tidak bocor ke B.
    first_b = client.get("/api/release-notifications/unread", headers=member_b)
    assert first_b.json()["data"] is not None
    assert first_b.json()["data"]["id"] == notice["id"]

    # Admin menerbitkan update APK, A dan B sama sama melihat yang terbaru saja.
    published = client.post(
        "/api/release-notifications",
        json={
            "release_key": f"tes-apk-{uuid.uuid4().hex[:8]}",
            "kind": "apk",
            "title": "APK Muse Hub versi baru",
            "body": "Download APK baru lalu pasang manual.",
            "apk_url": "https://example.com/Muse-Hub.apk",
            "apk_version": "9.9",
        },
        headers=admin_headers,
    )
    assert published.status_code == 201, published.text
    apk_notice = published.json()["data"]
    assert apk_notice["apk_url"].endswith(".apk")

    unread_a = client.get("/api/release-notifications/unread", headers=member_a)
    assert unread_a.json()["data"]["id"] == apk_notice["id"]
    unread_b = client.get("/api/release-notifications/unread", headers=member_b)
    assert unread_b.json()["data"]["id"] == apk_notice["id"]

    # APK tanpa tautan HTTPS ditolak.
    bad = client.post(
        "/api/release-notifications",
        json={"kind": "apk", "title": "APK rusak", "body": "Tanpa tautan aman"},
        headers=admin_headers,
    )
    assert bad.status_code == 422
