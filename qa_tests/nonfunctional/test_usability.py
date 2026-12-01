import pytest

pytestmark = [pytest.mark.ui, pytest.mark.nonfunctional]


def test_login_feedback_allows_recovery(page):
    page.register()
    page.login(password="wrong")
    assert page.message() == "Incorrect password."
    assert page.heading() == "Log In"
    page.login()
    assert page.heading() == "Posts"
    assert "Log Out" in page.nav_text()
