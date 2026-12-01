import pytest

pytestmark = [pytest.mark.ui, pytest.mark.nonfunctional]

# Basic viewport smoke, not a full visual or cross-device audit.
@pytest.mark.parametrize("width,height", [(1280, 900), (800, 900)])
def test_login_form_at_viewports(page, width, height):
    page.resize(width, height)
    page.register()
    page.login()
    assert page.heading() == "Posts"
    assert "Log Out" in page.nav_text()
    assert not page.horizontal_overflow()
