import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.technique

def test_missing_form_key(client):
    response = client.post("/auth/register", data={"username": "ali"})
    assert response.status_code == 400

@pytest.mark.parametrize("path", ["/abc/update", "/-1/update", "/999/delete"])
def test_unusual_routes(logged_in, path):
    response = logged_in.post(path)
    assert response.status_code == 404

def test_unicode_and_quotes(logged_in, app):
    title = "Urdu اردو & O'Reilly"
    response = logged_in.post("/create", data={"title": title, "body": "Line 1\nLine 2"})
    assert response.status_code == 302
    with app.app_context():
        assert get_db().execute("SELECT title FROM post").fetchone()[0] == title

def test_repeated_delete(post_client):
    assert post_client.post("/1/delete").status_code == 302
    assert post_client.post("/1/delete").status_code == 404
