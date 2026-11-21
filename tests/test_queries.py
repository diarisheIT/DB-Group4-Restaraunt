"""Checks schema.sql + seed.sql load, and every feature query returns rows with its defaults.
Run from the project folder:  python3 -m unittest discover tests
"""
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from queries import FEATURES  # noqa: E402


class TestQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(":memory:")
        cls.db.execute("PRAGMA foreign_keys = ON")
        for name in ("schema.sql", "seed.sql"):
            cls.db.executescript((ROOT / "database" / name).read_text())
        bad_fks = cls.db.execute("PRAGMA foreign_key_check").fetchall()
        assert not bad_fks, bad_fks

    def test_tables_have_enough_rows(self):
        small = {"diets"}  # fixed list of values, allowed fewer than 10
        for (table,) in self.db.execute("SELECT name FROM sqlite_master WHERE type = 'table'"):
            n = self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            self.assertGreaterEqual(n, 1 if table in small else 10, table)

    def test_every_feature_returns_rows(self):
        self.assertGreaterEqual(len(FEATURES), 8)
        for f in FEATURES:
            with self.subTest(f["title"]):
                self.assertTrue(f["sql"].strip().upper().startswith("SELECT"))
                # Form values arrive as strings, so test with strings too.
                params = {fld["name"]: str(fld["default"]) for fld in f["fields"]}
                rows = self.db.execute(f["sql"], params).fetchall()
                self.assertTrue(rows, "query returned no rows with the default inputs")


if __name__ == "__main__":
    unittest.main()
