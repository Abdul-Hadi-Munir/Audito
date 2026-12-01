import pytest
from flaskr.db import get_db
from werkzeug.security import check_password_hash

@pytest.mark.smoke
def test_register(client, app):
    response = client.post("/auth/register", data={"username": "ali", "password": "123456"})
    assert response.location.endswith("/auth/login")
    with app.app_context():
        user = get_db().execute("SELECT * FROM user WHERE username = ?", ("ali",)).fetchone()
        assert user["password"] != "123456"
        assert check_password_hash(user["password"], "123456")


def test_empty_username(client):
    response = client.post("/auth/register", data={"username": "", "password": "123456"})
    assert b"Username is required." in response.data


def test_empty_password(client):
    response = client.post("/auth/register", data={"username": "ali", "password": ""})
    assert b"Password is required." in response.data


def test_one_character_credentials(client):
    # Flaskr accepts non-empty credentials, even one character.
    response = client.post("/auth/register", data={"username": "a", "password": "b"})
    assert response.status_code == 302
    response = client.post("/auth/login", data={"username": "a", "password": "b"})
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session["user_id"] == 1


def test_duplicate_username(logged_in, app):
    response = logged_in.post("/auth/register", data={"username": "ali", "password": "123456"})
    assert b"already registered" in response.data
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM user").fetchone()[0] == 1


def test_unknown_username(client):
    response = client.post("/auth/login", data={"username": "unknown", "password": "123456"})
    assert b"Incorrect username." in response.data
    with client.session_transaction() as session:
        assert "user_id" not in session


@pytest.mark.regression
def test_wrong_password(client):
    client.post("/auth/register", data={"username": "ali", "password": "123456"})
    response = client.post("/auth/login", data={"username": "ali", "password": "wrong"})
    assert b"Incorrect password." in response.data
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_login_session(logged_in):
    with logged_in.session_transaction() as session:
        assert session["user_id"] == 1


def test_logout_session(logged_in):
    logged_in.get("/auth/logout")
    with logged_in.session_transaction() as session:
        assert "user_id" not in session
    assert logged_in.get("/create").location.endswith("/auth/login")
