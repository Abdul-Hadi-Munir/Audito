import pytest
from flaskr.db import get_db

def test_guest_cannot_create(client):
    response = client.post("/create", data={"title": "Guest", "body": "Hello"})
    assert response.status_code == 302
    assert response.location.endswith("/auth/login")


def test_other_user_cannot_edit(other_user, app):
    assert other_user.get("/1/update").status_code == 403
    response = other_user.post("/1/update", data={"title": "Changed", "body": "No"})
    assert response.status_code == 403
    with app.app_context():
        assert get_db().execute("SELECT title FROM post WHERE id = 1").fetchone()[0] == "First Post"


@pytest.mark.regression
def test_other_user_cannot_delete(other_user, app):
    assert other_user.post("/1/delete").status_code == 403
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 1
