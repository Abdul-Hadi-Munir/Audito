import pytest
from flask import g
from werkzeug.exceptions import Forbidden, NotFound
from flaskr.blog import get_post
from flaskr.db import get_db

@pytest.fixture
def sample_post(app):
    # Insert simple test data directly, so the function tests do not need HTTP.
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO user (username, password) VALUES (?, ?)", ("ali", "unused"))
        db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)", ("First Post", "Hello", 1))
        db.commit()
    return app


def test_get_post_as_owner(sample_post):
    with sample_post.app_context():
        g.user = {"id": 1}
        post = get_post(1)
        assert post["title"] == "First Post"
        assert post["username"] == "ali"


def test_get_post_missing(sample_post):
    with sample_post.app_context():
        g.user = {"id": 1}
        with pytest.raises(NotFound):
            get_post(999)


def test_get_post_wrong_author(sample_post):
    with sample_post.app_context():
        g.user = {"id": 2}
        with pytest.raises(Forbidden):
            get_post(1)


def test_get_post_without_author_check(sample_post):
    with sample_post.app_context():
        g.user = {"id": 2}
        assert get_post(1, check_author=False)["title"] == "First Post"
