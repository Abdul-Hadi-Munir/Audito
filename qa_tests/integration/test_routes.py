import pytest


@pytest.mark.smoke
def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Posts" in response.data


def test_post_not_found(logged_in):
    assert logged_in.get("/999/update").status_code == 404


def test_delete_requires_post_method(post_client):
    assert post_client.get("/1/delete").status_code == 405
