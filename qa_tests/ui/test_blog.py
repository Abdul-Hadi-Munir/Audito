import pytest

pytestmark = pytest.mark.ui

def test_cancel_delete(signed_in_page):
    page = signed_in_page
    page.create_post()
    page.delete_post(confirm=False)
    page.open()
    assert page.post_titles() == ["My Post"]


def test_required_title(signed_in_page):
    page = signed_in_page
    page.create_post(title="")
    assert page.heading() == "New Post"
    assert page.title_is_required()
    page.open()
    assert page.post_titles() == []


def test_other_user_cannot_edit(signed_in_page):
    page = signed_in_page
    page.create_post()
    page.logout()
    page.register(name="bob")
    page.login(name="bob")
    assert page.post_titles() == ["My Post"]
    assert not page.can_edit()
