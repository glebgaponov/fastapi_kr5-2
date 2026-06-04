import pytest

USER_HEADERS = {"X-User-Id": "10", "X-User-Role": "user"}
ADMIN_HEADERS = {"X-User-Id": "1", "X-User-Role": "admin"}
OTHER_USER_HEADERS = {"X-User-Id": "20", "X-User-Role": "user"}


def test_users_me_returns_current_user(client):
    resp = client.get("/users/me", headers=USER_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_no_user_id_returns_401(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401


def test_regular_user_cannot_access_admin_stats(client):
    resp = client.get("/admin/stats", headers=USER_HEADERS)
    assert resp.status_code == 403


def test_admin_gets_stats(client):
    client.post("/tasks", json={"title": "Task one", "priority": 1}, headers=USER_HEADERS)
    client.post(
        "/tasks",
        json={"title": "Task two", "priority": 2, "status": "done"},
        headers=USER_HEADERS,
    )
    resp = client.get("/admin/stats", headers=ADMIN_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert "by_status" in data
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_others_task(client):
    client.post("/tasks", json={"title": "Task one", "priority": 1}, headers=USER_HEADERS)
    resp = client.delete("/tasks/1", headers=OTHER_USER_HEADERS)
    assert resp.status_code == 404


def test_admin_can_delete_any_task(client):
    client.post("/tasks", json={"title": "Task one", "priority": 1}, headers=USER_HEADERS)
    resp = client.delete("/admin/tasks/1", headers=ADMIN_HEADERS)
    assert resp.status_code == 204


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "env" in data
