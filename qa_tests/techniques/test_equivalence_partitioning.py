import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.technique

@pytest.mark.parametrize("username,password,expected", [
    ("new_user", "valid123", 302),
    ("", "valid123", 200),
    ("new_user", "", 200),
], ids=["valid-class", "missing-name-class", "missing-password-class"])
def test_registration_classes(client, app, username, password, expected):
    result = client.post("/auth/register", data={"username": username, "password": password})
    assert result.status_code == expected
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM user").fetchone()[0] == (1 if expected == 302 else 0)

@pytest.mark.parametrize("name,password,expected", [
    ("ali", "123456", True), ("ali", "bad", False), ("unknown", "123456", False),
], ids=["valid", "wrong-password", "unknown-user"])
def test_login_classes(client, name, password, expected):
    client.post("/auth/register", data={"username": "ali", "password": "123456"})
    client.post("/auth/login", data={"username": name, "password": password})
    with client.session_transaction() as session:
        assert ("user_id" in session) == expected
