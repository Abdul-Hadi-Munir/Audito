import pytest

pytestmark = [pytest.mark.ui, pytest.mark.nonfunctional]

@pytest.mark.parametrize("route", ["/auth/login", "/auth/register"])
def test_auth_form_has_labels(page, route):
    page.open(route)
    assert page.has_label("username")
    assert page.has_label("password")
    assert page.password_is_masked()

def test_post_form_has_labels(signed_in_page):
    page = signed_in_page
    page.open_create()
    assert page.has_label("title")
    assert page.has_label("body")
