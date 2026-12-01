import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.technique

# Username present? Password present? Expected action.
@pytest.mark.parametrize("username,password,message", [
    ("", "", "Username is required."),
    ("", "pass", "Username is required."),
    ("user", "", "Password is required."),
    ("user", "pass", None),
], ids=["both-missing", "name-missing", "password-missing", "both-present"])
def test_registration_decisions(client, username, password, message):
    response = client.post("/auth/register", data={"username": username, "password": password})
    if message:
        assert response.status_code == 200
        assert message.encode() in response.data
    else:
        assert response.status_code == 302
        assert response.location.endswith("/auth/login")

# Signed in? Title present? Can create?
@pytest.mark.parametrize("authenticated,title,expected", [
    (False, "", 302), (False, "Valid", 302),
    (True, "", 200), (True, "Valid", 302),
], ids=["guest-empty", "guest-valid", "user-empty", "user-valid"])
def test_create_decisions(client, app, authenticated, title, expected):
    if authenticated:
        client.post("/auth/register", data={"username": "ali", "password": "pass"})
        client.post("/auth/login", data={"username": "ali", "password": "pass"})
    response = client.post("/create", data={"title": title, "body": "body"})
    assert response.status_code == expected
    if not authenticated:
        assert response.location.endswith("/auth/login")
    elif not title:
        assert b"Title is required." in response.data
    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0]
    assert count == (1 if authenticated and title else 0)
