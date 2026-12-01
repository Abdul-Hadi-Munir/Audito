import pytest

pytestmark = pytest.mark.ui

def test_guest_home(page):
    page.open()
    assert page.heading() == "Posts"
    assert "Register" in page.nav_text()
    assert "Log In" in page.nav_text()


def test_guest_redirect(page):
    page.open("/create")
    assert page.heading() == "Log In"
