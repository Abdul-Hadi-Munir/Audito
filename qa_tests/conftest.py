import os
import shutil
import threading
from pathlib import Path

import pytest


@pytest.fixture
def app(tmp_path):
    from flaskr import create_app
    from flaskr.db import init_db

    # Every test gets its own empty database.
    app = create_app({"TESTING": True, "SECRET_KEY": "testing-only", "DATABASE": str(tmp_path / "test.sqlite")})
    with app.app_context():
        init_db()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def logged_in(client):
    assert client.post("/auth/register", data={"username": "ali", "password": "123456"}).status_code == 302
    assert client.post("/auth/login", data={"username": "ali", "password": "123456"}).status_code == 302
    return client


@pytest.fixture
def post_client(logged_in):
    assert logged_in.post("/create", data={"title": "First Post", "body": "Hello"}).status_code == 302
    return logged_in


@pytest.fixture
def other_user(post_client):
    post_client.get("/auth/logout")
    assert post_client.post("/auth/register", data={"username": "bob", "password": "123456"}).status_code == 302
    assert post_client.post("/auth/login", data={"username": "bob", "password": "123456"}).status_code == 302
    return post_client


@pytest.fixture
def browser(app):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from werkzeug.serving import make_server

    server = make_server("127.0.0.1", 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    driver = None
    try:
        if os.getenv("BROWSER", "chrome") == "firefox":
            from selenium.webdriver.firefox.options import Options as FirefoxOptions
            firefox = FirefoxOptions()
            if os.getenv("HEADLESS", "1") != "0":
                firefox.add_argument("-headless")
            driver = webdriver.Firefox(options=firefox)
            driver.set_window_size(1280, 900)
            yield driver, f"http://127.0.0.1:{server.server_port}"
            return

        options = Options()
        if os.getenv("HEADLESS", "1") != "0":
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-dev-shm-usage")
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            options.add_argument("--no-sandbox")
        binary = os.getenv("CHROME_BINARY") or shutil.which("chromium")
        if binary:
            options.binary_location = binary
        path = shutil.which("chromedriver")
        if path:
            driver = webdriver.Chrome(service=Service(path), options=options)
        else:
            driver = webdriver.Chrome(options=options)
        yield driver, f"http://127.0.0.1:{server.server_port}"
    finally:
        try:
            if driver is not None:
                driver.quit()
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()


@pytest.fixture
def page(browser):
    from pages import BlogPage
    driver, url = browser
    return BlogPage(driver, url)


@pytest.fixture
def signed_in_page(page):
    page.register()
    assert page.heading() == "Log In"
    page.login()
    assert "Log Out" in page.nav_text()
    return page


# Save an actual screenshot if a browser test fails, before closing Chrome.
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and "browser" in item.funcargs and (report.failed or os.getenv("SAVE_EVIDENCE") == "1"):
        driver, _ = item.funcargs["browser"]
        folder = Path(os.getenv("EVIDENCE_DIR", "reports/screenshots"))
        folder.mkdir(parents=True, exist_ok=True)
        try:
            name = report.outcome + "_" + item.nodeid.replace("/", "_").replace(":", "_").replace("[", "_").replace("]", "_")
            driver.save_screenshot(str(folder / f"{name}.png"))
        except Exception:
            pass  # A broken browser must not hide the original test failure.
