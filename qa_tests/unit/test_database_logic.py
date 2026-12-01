import sqlite3
import pytest
from flask import g
from flaskr.db import get_db, close_db, init_db

def test_database_connection_is_reused(app):
    with app.app_context():
        assert get_db() is get_db()


def test_database_connection_is_closed(app):
    with app.app_context():
        db = get_db()
        close_db()
        assert "db" not in g
        with pytest.raises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")


def test_database_initialization(app):
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO user (username, password) VALUES (?, ?)", ("old", "unused"))
        db.commit()
        init_db()
        assert get_db().execute("SELECT COUNT(*) FROM user").fetchone()[0] == 0
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0
