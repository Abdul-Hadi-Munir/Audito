import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.nonfunctional


def test_valid_operation_after_invalid_request(logged_in, app):
    invalid = logged_in.post("/create", data={"title": "", "body": ""})
    assert b"Title is required." in invalid.data
    valid = logged_in.post("/create", data={"title": "Recovered", "body": ""})
    assert valid.status_code == 302
    with app.app_context():
        posts = get_db().execute("SELECT title FROM post").fetchall()
        assert [post["title"] for post in posts] == ["Recovered"]
