import pytest

USER_HEADERS = {"X-User-Id": "10"}
OTHER_USER_HEADERS = {"X-User-Id": "20"}


def create_task(client, title="Test task", priority=3, status="todo", headers=None):
    if headers is None:
        headers = USER_HEADERS
    return client.post(
        "/tasks",
        json={"title": title, "priority": priority, "status": status},
        headers=headers,
    )


def test_create_task_success(client):
    resp = create_task(client)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10
    assert data["id"] == 1


def test_create_task_short_title(client):
    resp = client.post("/tasks", json={"title": "ab", "priority": 1}, headers=USER_HEADERS)
    assert resp.status_code == 422


def test_create_task_no_auth(client):
    resp = client.post("/tasks", json={"title": "Test task", "priority": 1})
    assert resp.status_code == 401


def test_user_sees_only_own_tasks(client):
    create_task(client, headers=USER_HEADERS)
    create_task(client, title="Other task", headers=OTHER_USER_HEADERS)
    resp = client.get("/tasks", headers=USER_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["owner_id"] == 10


def test_filter_by_status(client):
    create_task(client, status="todo")
    create_task(client, title="In progress", status="in_progress")
    resp = client.get("/tasks?status=todo", headers=USER_HEADERS)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "todo"


def test_filter_by_min_priority(client):
    create_task(client, title="Low", priority=2)
    create_task(client, title="High", priority=5)
    resp = client.get("/tasks?min_priority=4", headers=USER_HEADERS)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == 5


def test_update_task_status(client):
    create_task(client)
    resp = client.patch("/tasks/1/status", json={"status": "done"}, headers=USER_HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_get_other_user_task_404(client):
    create_task(client, headers=OTHER_USER_HEADERS)
    resp = client.get("/tasks/1", headers=USER_HEADERS)
    assert resp.status_code == 404


def test_delete_task(client):
    create_task(client)
    resp = client.delete("/tasks/1", headers=USER_HEADERS)
    assert resp.status_code == 204
    resp2 = client.get("/tasks/1", headers=USER_HEADERS)
    assert resp2.status_code == 404
