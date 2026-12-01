import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.technique

# Minimum accepted title length is one. Flaskr specifies no maximum.
@pytest.mark.parametrize("length", [0, 1, 2])
def test_title_minimum(logged_in, app, length):
    title = "a" * length
    response = logged_in.post("/create", data={"title": title, "body": ""})
    with app.app_context():
        posts = get_db().execute("SELECT title FROM post").fetchall()
    if length == 0:
        assert b"Title is required." in response.data
        assert len(posts) == 0
    else:
        assert response.status_code == 302
        assert posts[0]["title"] == title

@pytest.mark.parametrize("length", [0, 1, 2])
def test_username_minimum(client, length):
    response = client.post("/auth/register", data={"username": "a" * length, "password": "pass"})
    assert response.status_code == (200 if length == 0 else 302)
    if length == 0:
        assert b"Username is required." in response.data

@pytest.mark.parametrize("length", [0, 1, 2])
def test_password_minimum(client, length):
    response = client.post("/auth/register", data={"username": "user", "password": "x" * length})
    assert response.status_code == (200 if length == 0 else 302)
    if length == 0:
        assert b"Password is required." in response.data
