from flask import g
from flaskr.auth import login_required

@login_required
def private_page():
    return "Allowed"


def test_guest_is_redirected(app):
    with app.test_request_context("/create"):
        g.user = None
        response = private_page()
        assert response.status_code == 302
        assert response.location.endswith("/auth/login")


def test_logged_in_user_is_allowed(app):
    with app.test_request_context("/create"):
        g.user = {"id": 1}
        assert private_page() == "Allowed"
