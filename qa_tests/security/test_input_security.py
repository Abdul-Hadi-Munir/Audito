from flaskr.db import get_db

def test_sql_like_username_is_literal(client, app):
    # A harmless synthetic string, only against our temporary local database.
    name = "O'Reilly"
    assert client.post("/auth/register", data={"username": name, "password": "pass"}).status_code == 302
    assert client.post("/auth/login", data={"username": name, "password": "pass"}).status_code == 302
    with app.app_context():
        assert get_db().execute("SELECT username FROM user").fetchone()[0] == name

def test_markup_is_escaped(logged_in):
    logged_in.post("/create", data={"title": "<b>Title</b>", "body": "<i>Text</i>"})
    html = logged_in.get("/").data
    assert b"&lt;b&gt;Title&lt;/b&gt;" in html
    assert b"<b>Title</b>" not in html
    assert b"&lt;i&gt;Text&lt;/i&gt;" in html

def test_cookie_is_http_only(client):
    client.post("/auth/register", data={"username": "ali", "password": "pass"})
    response = client.post("/auth/login", data={"username": "ali", "password": "pass"})
    assert "HttpOnly" in response.headers["Set-Cookie"]

def test_guest_cannot_update(client):
    response = client.post("/1/update", data={"title": "No", "body": "No"})
    assert response.location.endswith("/auth/login")
