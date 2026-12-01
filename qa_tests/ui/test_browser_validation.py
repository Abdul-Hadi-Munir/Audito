import pytest

pytestmark = pytest.mark.ui

@pytest.mark.parametrize("name,password,missing", [
    ("", "123456", "username"), ("ali", "", "password"),
])
def test_required_registration_field(page, name, password, missing):
    page.register(name, password)
    assert page.heading() == "Register"
    assert page.required_missing(missing)

def test_refresh_preserves_post(signed_in_page):
    page = signed_in_page
    page.create_post(title="Persistent")
    page.refresh()
    assert page.post_titles() == ["Persistent"]
    assert "Log Out" in page.nav_text()

def test_edit_form_has_existing_values(signed_in_page):
    page = signed_in_page
    page.create_post(title="Original", body="Content")
    page.open_edit()
    assert page.field_value("title") == "Original"
    assert page.field_value("body") == "Content"
