from flaskr.db import get_db

def test_data_survives_new_request(post_client, app):
    new_client = app.test_client()
    response = new_client.get("/")
    assert b"First Post" in response.data
    assert b"Hello" in response.data
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM post").fetchone()[0] == 1

def test_new_client_has_no_login_session(logged_in, app):
    assert logged_in.get("/create").status_code == 200
    assert app.test_client().get("/create").location.endswith("/auth/login")

def test_two_posts_have_distinct_ids(logged_in, app):
    for title in ["First", "Second"]:
        assert logged_in.post("/create", data={"title": title, "body": ""}).status_code == 302
    with app.app_context():
        rows = get_db().execute("SELECT id, title FROM post ORDER BY id").fetchall()
    assert [row["title"] for row in rows] == ["First", "Second"]
    assert rows[0]["id"] != rows[1]["id"]
