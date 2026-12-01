import os
from pathlib import Path
import pytest


def capture(page, name):
    if os.getenv("SAVE_EVIDENCE") == "1":
        folder = Path(os.getenv("EVIDENCE_DIR", "reports/screenshots"))
        folder.mkdir(parents=True, exist_ok=True)
        page.driver.save_screenshot(str(folder / (name + ".png")))

pytestmark = pytest.mark.ui

@pytest.mark.smoke
@pytest.mark.regression
def test_create_edit_delete(signed_in_page):
    page = signed_in_page
    capture(page, "workflow_01_logged_in")
    page.create_post()
    assert page.post_titles() == ["My Post"]
    assert page.post_bodies() == ["Hello"]
    capture(page, "workflow_02_created")
    page.edit_post()
    assert page.post_titles() == ["Edited Post"]
    assert page.post_bodies() == ["Updated body"]
    capture(page, "workflow_03_edited")
    page.delete_post()
    assert page.heading() == "Posts"
    assert page.post_titles() == []
    capture(page, "workflow_04_deleted")
