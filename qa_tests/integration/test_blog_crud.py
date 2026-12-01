import pytest
from flaskr.db import get_db

def test_create_post(post_client, app):
    with app.app_context():
        post = get_db().execute("SELECT * FROM post").fetchone()
        assert post["title"] == "First Post"
        assert post["body"] == "Hello"
        assert post["author_id"] == 1


def test_blank_post_title(logged_in, app):
    response = logged_in.post("/create", data={"title": "", "body": "Hello"})
    assert b"Title is required." in response.data
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0


def test_empty_body_is_allowed(logged_in, app):
    response = logged_in.post("/create", data={"title": "A", "body": ""})
    assert response.status_code == 302
    with app.app_context():
        assert get_db().execute("SELECT body FROM post").fetchone()[0] == ""


def test_update_post(post_client, app):
    response = post_client.post("/1/update", data={"title": "Updated", "body": "New body"})
    assert response.status_code == 302
    with app.app_context():
        post = get_db().execute("SELECT * FROM post WHERE id = 1").fetchone()
        assert post["title"] == "Updated"
        assert post["body"] == "New body"


@pytest.mark.regression
def test_invalid_update_keeps_old_post(post_client, app):
    response = post_client.post("/1/update", data={"title": "", "body": "Changed"})
    assert b"Title is required." in response.data
    with app.app_context():
        assert get_db().execute("SELECT title FROM post WHERE id = 1").fetchone()[0] == "First Post"


@pytest.mark.smoke
def test_delete_post(post_client, app):
    response = post_client.post("/1/delete")
    assert response.status_code == 302
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0
