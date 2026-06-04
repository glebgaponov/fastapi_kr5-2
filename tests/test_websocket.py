import pytest


def test_connect_to_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "join"
        assert msg["username"] == "alice"
        assert msg["room_id"] == "python"


def test_send_and_receive_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join event
        ws.send_json({"type": "message", "text": "Hello"})
        msg = ws.receive_json()
        assert msg["type"] == "message"
        assert msg["text"] == "Hello"
        assert msg["username"] == "alice"


def test_two_clients_same_room_broadcast(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()  # alice join
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws1.receive_json()  # bob join received by alice
            ws2.receive_json()  # bob join received by bob
            ws1.send_json({"type": "message", "text": "Hi everyone"})
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            assert msg1["text"] == "Hi everyone"
            assert msg2["text"] == "Hi everyone"


def test_different_rooms_no_cross_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()  # join
        with client.websocket_connect("/ws/rooms/java?username=bob") as ws2:
            ws2.receive_json()  # join
            # Check room user lists are isolated
            python_resp = client.get("/rooms/python/users").json()
            java_resp = client.get("/rooms/java/users").json()
            assert "alice" in python_resp["users"]
            assert "bob" not in python_resp["users"]
            assert "bob" in java_resp["users"]
            assert "alice" not in java_resp["users"]


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join
        ws.send_json({"type": "message", "text": "x" * 301})
        msg = ws.receive_json()
        assert msg["type"] == "error"
        assert msg["detail"] == "Message is too long"


def test_disconnect_removes_user_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join

    resp = client.get("/rooms/python/users")
    assert "alice" not in resp.json()["users"]
