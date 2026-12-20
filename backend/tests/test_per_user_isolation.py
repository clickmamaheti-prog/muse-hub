"""Per-user workspace isolation: admin, member A and member B never cross."""

import uuid


def _register(client, name):
    username = f"{name}-{uuid.uuid4().hex[:8]}"
    response = client.post("/api/auth/register", json={
        "username": username,
        "password": "member-test-password",
        "confirm_password": "member-test-password",
    })
    assert response.status_code == 201, response.text
    token = response.json()["data"]["access_token"]
    return username, {"Authorization": f"Bearer {token}"}


def _make_agent(client, headers, handle):
    response = client.post("/api/agents", json={
        "handle": handle,
        "display_name": handle.title(),
        "role": "worker",
        "system_prompt": "Agen tes isolasi.",
        "transport": "external_mcp",
        "capabilities": ["chat"],
    }, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["data"]


def test_member_workspaces_are_isolated(client, admin_headers):
    suffix = uuid.uuid4().hex[:8]
    _user_a, headers_a = _register(client, "membera")
    _user_b, headers_b = _register(client, "memberb")

    # Each member starts with exactly one own #general channel.
    channels_a = client.get("/api/channels", headers=headers_a).json()["data"]["items"]
    channels_b = client.get("/api/channels", headers=headers_b).json()["data"]["items"]
    assert len(channels_a) == 1 and len(channels_b) == 1
    assert channels_a[0]["id"] != channels_b[0]["id"]
    channel_a, channel_b = channels_a[0]["id"], channels_b[0]["id"]

    agent_a = _make_agent(client, headers_a, f"agent-a-{suffix}")
    agent_b = _make_agent(client, headers_b, f"agent-b-{suffix}")

    # Lists only contain own data.
    agents_a = client.get("/api/agents", headers=headers_a).json()["data"]["items"]
    assert [a["id"] for a in agents_a] == [agent_a["id"]]
    agents_admin = client.get("/api/agents", headers=admin_headers).json()["data"]["items"]
    assert agent_a["id"] not in [a["id"] for a in agents_admin]

    # Cross reads and writes are 404, never data.
    assert client.get(f"/api/agents/{agent_b['id']}", headers=headers_a).status_code == 404
    assert client.patch(f"/api/agents/{agent_b['id']}", json={"display_name": "Bajak"},
                        headers=headers_a).status_code == 404
    assert client.delete(f"/api/agents/{agent_b['id']}", headers=headers_a).status_code == 404
    assert client.get(f"/api/channels/{channel_b}", headers=headers_a).status_code == 404
    assert client.get(f"/api/channels/{channel_b}/messages", headers=headers_a).status_code == 404
    assert client.post(f"/api/channels/{channel_b}/messages",
                       json={"content": "bajak"}, headers=headers_a).status_code == 404
    assert client.post(f"/api/channels/{channel_a}/members",
                       json={"agent_id": agent_b["id"]}, headers=headers_a).status_code == 404

    # Own channel, message, task and memory work.
    added = client.post(f"/api/channels/{channel_a}/members",
                        json={"agent_id": agent_a["id"]}, headers=headers_a)
    assert added.status_code == 201, added.text
    message = client.post(f"/api/channels/{channel_a}/messages",
                          json={"content": "halo agen saya"}, headers=headers_a)
    assert message.status_code == 201, message.text

    task = client.post("/api/tasks", json={
        "channel_id": channel_a, "title": "Tugas A", "instruction": "Kerjakan.",
        "assignee_agent_id": agent_a["id"],
    }, headers=headers_a)
    assert task.status_code == 201, task.text
    task_a = task.json()["data"]["id"]
    assert client.get(f"/api/tasks/{task_a}", headers=headers_b).status_code == 404
    assert client.get("/api/tasks", headers=headers_b).json()["data"]["total"] == 0
    assert client.post("/api/tasks", json={
        "channel_id": channel_b, "title": "Bajak", "instruction": "x",
    }, headers=headers_a).status_code == 404

    memory = client.post("/api/personal-memories", json={
        "category": "fact", "content": "Rahasia A",
    }, headers=headers_a)
    assert memory.status_code == 201, memory.text
    memories_b = client.get("/api/personal-memories", headers=headers_b).json()["data"]["items"]
    assert all(item["content"] != "Rahasia A" for item in memories_b)

    job = client.post("/api/scheduled-jobs", json={
        "channel_id": channel_a, "title": "Ingatkan A", "prompt": "Halo",
        "schedule_type": "interval", "interval_seconds": 3600,
    }, headers=headers_a)
    assert job.status_code == 201, job.text
    job_a = job.json()["data"]["id"]
    assert client.delete(f"/api/scheduled-jobs/{job_a}", headers=headers_b).status_code == 404
    assert client.get("/api/scheduled-jobs", headers=headers_b).json()["data"]["total"] == 0

    overview_a = client.get("/api/overview", headers=headers_a)
    assert overview_a.status_code == 200, overview_a.text
    assert overview_a.json()["data"]["agents_summary"]["total"] == 1

    # Global admin settings stay closed, but Muse direct VNC login is
    # restored for every user on their own agents.
    assert client.get("/api/settings", headers=headers_a).status_code == 403
    direct = client.post("/api/agents", json={
        "handle": f"direct-{suffix}", "display_name": "Direct", "transport": "muse_direct",
    }, headers=headers_a)
    assert direct.status_code == 201, direct.text
    direct_id = direct.json()["data"]["id"]
    assert client.get(f"/api/agents/{direct_id}/cloud-login/status",
                      headers=headers_a).status_code == 200
    assert client.get(f"/api/agents/{direct_id}/cloud-login/status",
                      headers=headers_b).status_code == 404
    assert client.post(f"/api/agents/{direct_id}/cloud-login/start",
                       headers=headers_b).status_code == 404
    assert client.post("/api/agents", json={
        "handle": f"hosted-{suffix}", "display_name": "Hosted", "transport": "hosted",
    }, headers=headers_a).status_code == 403

    # Media uploaded by A cannot be read by B.
    upload = client.post("/api/media/upload", files={"file": ("a.txt", b"rahasia-a", "text/plain")},
                         headers=headers_a)
    assert upload.status_code == 200, upload.text
    file_id = upload.json()["data"]["file_id"]
    assert client.get(f"/api/media/{file_id}", headers=headers_a).status_code == 200
    assert client.get(f"/api/media/{file_id}", headers=headers_b).status_code == 403
