import pytest
from fastapi.testclient import TestClient
from app.main import app, room_manager
from app.storage import task_storage


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_state():
    task_storage.clear()
    room_manager.rooms.clear()
    yield
    task_storage.clear()
    room_manager.rooms.clear()
