from pathlib import Path
import sqlite3
ROOT = Path(__file__).resolve().parents[2]

def test_schema_creates_expected_tables():
    # SQLite schema execution is a dynamic database check, not a static review.
    with sqlite3.connect(":memory:") as db:
        db.executescript((ROOT / "flaskr/schema.sql").read_text())
        tables = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        assert {("user",), ("post",)} <= set(tables)
