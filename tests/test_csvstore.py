import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from csvstore import SqliteStore, quote_identifier


class QuoteIdentifierTest(unittest.TestCase):
    def test_accepts_plain_name(self):
        self.assertEqual(quote_identifier("rows"), '"rows"')

    def test_rejects_space(self):
        with self.assertRaises(ValueError):
            quote_identifier("bad name")

    def test_rejects_leading_digit(self):
        with self.assertRaises(ValueError):
            quote_identifier("1rows")


class SqliteStoreTest(unittest.TestCase):
    def test_replace_counts_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SqliteStore(Path(tmp) / "rows.db", "shells")
            written = store.replace([{"name": "ada", "shell": "bash"}, {"name": "lin", "shell": "zsh"}])
            self.assertEqual(written, 2)
            self.assertEqual(store.count(), 2)

    def test_replace_overwrites_previous_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SqliteStore(Path(tmp) / "rows.db")
            store.replace([{"name": "ada"}])
            store.replace([{"name": "lin"}])
            self.assertEqual(store.count(), 1)

    def test_empty_rows_raise(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                SqliteStore(Path(tmp) / "rows.db").replace([])


if __name__ == "__main__":
    unittest.main()
