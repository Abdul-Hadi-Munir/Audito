import pytest

pytestmark = pytest.mark.ui

def test_register(page):
    page.register()
    assert page.heading() == "Log In"


def test_duplicate_registration(page):
    page.register()
    page.register()
    assert "already registered" in page.message()


def test_wrong_login(page):
    page.register()
    page.login(password="wrong")
    assert page.message() == "Incorrect password."
    assert page.heading() == "Log In"


def test_unknown_username(page):
    page.login(name="unknown")
    assert page.message() == "Incorrect username."


@pytest.mark.smoke
def test_login_and_logout(signed_in_page):
    page = signed_in_page
    assert "ali" in page.nav_text()
    assert "Log Out" in page.nav_text()
    page.logout()
    assert "Log In" in page.nav_text()
    assert "Log Out" not in page.nav_text()
