"""Offline tests for the public checkout. Do not fetch or score source data."""
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory
from shutil import copyfile

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from evidence import comparison
from generate import specs, render


class CheckoutTests(unittest.TestCase):
    def test_app_starts_without_csv(self):
        from streamlit.testing.v1 import AppTest
        with TemporaryDirectory() as tmp:
            app = Path(tmp) / "app.py"
            copyfile(PROJECT / "app.py", app)
            page = AppTest.from_file(str(app), default_timeout=60).run()
            self.assertFalse(page.exception)
            self.assertEqual(len(page.get("file_uploader")), 1)

    def test_exaggeration(self):
        change, length = comparison([98, 102], [2, 6], 0, 1)
        self.assertAlmostEqual(length / change, 49)

    def test_signed_values_skip_positive_baseline(self):
        self.assertNotIn("truncation", {kind for kind, _ in specs([-1, 10])})

    def test_render_preserves_values(self):
        for horizontal in (False, True):
            for kind, q in specs([6, 9]):
                image, meta = render(["A", "B"], [6, 9], "Example", horizontal, kind, q, 0)
                self.assertEqual([bar["value"] for bar in meta["bars"]], [6, 9])
                self.assertEqual(list(image.size), meta["canvas"])


if __name__ == "__main__":
    unittest.main()
