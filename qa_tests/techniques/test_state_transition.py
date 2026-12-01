import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.technique

def test_guest_user_guest(client):
    assert client.get("/create").location.endswith("/auth/login")
    client.post("/auth/register", data={"username": "ali", "password": "pass"})
    client.post("/auth/login", data={"username": "ali", "password": "pass"})
    assert client.get("/create").status_code == 200
    client.get("/auth/logout")
    assert client.get("/create").location.endswith("/auth/login")

def test_post_lifecycle(logged_in, app):
    assert logged_in.post("/create", data={"title": "Draft", "body": "Text"}).status_code == 302
    assert b"Draft" in logged_in.get("/").data
    assert logged_in.post("/1/update", data={"title": "Edited", "body": "Text"}).status_code == 302
    assert b"Edited" in logged_in.get("/").data
    assert logged_in.post("/1/delete").status_code == 302
    assert logged_in.get("/1/update").status_code == 404
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0
