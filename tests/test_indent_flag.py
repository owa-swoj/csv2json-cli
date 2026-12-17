import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from csv2json import main


class IndentFlagTest(unittest.TestCase):
    def test_indented_output_spans_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "rows.csv"
            source.write_text("name\nada\n", encoding="utf-8")
            target = root / "rows.json"
            code = main([str(source), "--out", str(target), "--indent", "2"])
            self.assertEqual(code, 0)
            text = target.read_text(encoding="utf-8")
            self.assertGreater(len(text.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
