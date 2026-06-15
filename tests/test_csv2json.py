import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from csv2json import ConversionError, main, read_rows, to_json


class ReadRowsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text, name="rows.csv"):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_reads_trimmed_records(self):
        path = self.write("name,shell\n ada , bash \n")
        self.assertEqual(read_rows(path), [{"name": "ada", "shell": "bash"}])

    def test_missing_file_raises(self):
        with self.assertRaises(ConversionError):
            read_rows(self.root / "absent.csv")

    def test_duplicate_header_raises(self):
        path = self.write("name,name\nada,bash\n")
        with self.assertRaises(ConversionError):
            read_rows(path)

    def test_blank_header_raises(self):
        path = self.write("name,\nada,bash\n")
        with self.assertRaises(ConversionError):
            read_rows(path)

    def test_extra_columns_raise(self):
        path = self.write("name\nada,bash\n")
        with self.assertRaises(ConversionError):
            read_rows(path)


class JsonTest(unittest.TestCase):
    def test_empty_list_serialises(self):
        self.assertEqual(to_json([]), "[]")

    def test_indent_is_applied(self):
        self.assertIn("\n", to_json([{"a": "1"}], indent=2))


class MainTest(unittest.TestCase):
    def test_bad_input_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main([str(Path(tmp) / "missing.csv")]), 2)

    def test_writes_out_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "rows.csv"
            source.write_text("name\nada\n", encoding="utf-8")
            target = root / "rows.json"
            self.assertEqual(main([str(source), "--out", str(target)]), 0)
            self.assertEqual(target.read_text(encoding="utf-8").strip(), '[{"name": "ada"}]')


if __name__ == "__main__":
    unittest.main()
