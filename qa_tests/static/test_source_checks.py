from pathlib import Path
import pytest

pytestmark = pytest.mark.static
ROOT = Path(__file__).resolve().parents[2]

def test_application_python_syntax():
    for file in (ROOT / "flaskr").glob("*.py"):
        compile(file.read_text(encoding="utf-8"), str(file), "exec")

def test_automation_python_syntax():
    for file in list((ROOT / "qa_tests").rglob("*.py")) + [ROOT / "pages.py"]:
        compile(file.read_text(encoding="utf-8"), str(file), "exec")

def test_required_templates_exist():
    for name in ["base.html", "auth/login.html", "auth/register.html", "blog/index.html", "blog/create.html", "blog/update.html"]:
        assert (ROOT / "flaskr" / "templates" / name).is_file()

def test_original_license_present():
    assert (ROOT / "LICENSE.txt").is_file()
