"""Optional security requirements beyond the tutorial app's baseline.
Run separately with -m hardening; report failures as findings, not regressions.
"""
import pytest
from flaskr.db import get_db

pytestmark = pytest.mark.hardening

def test_csrf_protection_for_create(logged_in, app):
    # A production-style requirement: no state change without a CSRF token.
    logged_in.post("/create", data={"title": "No token", "body": ""})
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0

def test_login_errors_do_not_reveal_account(client):
    client.post("/auth/register", data={"username": "ali", "password": "pass"})
    wrong_name = client.post("/auth/login", data={"username": "missing", "password": "bad"})
    wrong_pass = client.post("/auth/login", data={"username": "ali", "password": "bad"})
    # A generic message avoids revealing whether an account exists.
    assert b"Incorrect username." not in wrong_name.data
    assert b"Incorrect password." not in wrong_pass.data
