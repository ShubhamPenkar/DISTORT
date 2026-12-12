import sys, json, unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ocr_retry import normalized, currency, retry_boxes
from audit_view import LIMITS, gate


class Retry(unittest.TestCase):
    def test_numeric_formats(self):
        tokens = [([], v, 0.99) for v in ["6,78", "6,57", "8,54", "1,000"]]
        self.assertEqual(normalized(tokens[:2]), tokens[:2])
        self.assertEqual(
            [t[1] for t in normalized(tokens)], ["6.78", "6.57", "8.54", "1,000"]
        )
        self.assertEqual(
            [t[1] for t in currency([([], v, 0.99) for v in ["$1.68b", "$934.0m"]])],
            ["$1680.00m", "$934.0m"],
        )
        self.assertEqual(currency([([], "$1b", 0.99), ([], "€1m", 0.99)])[0][1], "$1b")

    def test_retry(self):
        class Model:
            def text_rec(self, items):
                return [("6", 0.99), ("7", 0.99)], 0

        with (
            patch("ocr_retry.main_group", return_value=("", [])),
            patch("ocr_retry.proposals", return_value=[([[1, 1]] * 4, [None, None])]),
        ):
            result, info = retry_boxes(None, [], Model)
            self.assertEqual(result, [])
        self.assertTrue(
            gate(
                None,
                [],
                dict(source="Printed labels", ocr_retry={"attempts": 1}),
                [],
                {},
            )
        )

    def test_locked_replay(self):
        def read(n):
            return json.loads((ROOT / "pilot" / n).read_text())

        self.assertEqual(LIMITS, [0.98, 12, 0.01])
        old = read("matching-replay.json")
        new = read("ocr-replay.json")
        eligibility = read("printed-eligibility.json")
        self.assertEqual(set(eligibility), set(read("cohort.json")))
        self.assertEqual(
            sum(v == "no printed bar values" for v in eligibility.values()), 40
        )
        for name, n, before, after in [("validation", 60, 20, 24), ("pew", 42, 27, 32)]:
            rows = new[name]
            self.assertEqual(sum(r["eligible"] for r in rows), n)
            self.assertEqual(sum(r["before"] for r in rows), before)
            self.assertEqual(sum(r["after"] for r in rows), after)
            self.assertTrue(all(not r["after"] or r["eligible"] for r in rows))
            self.assertTrue(all(not r["before"] or r["after"] for r in rows))
            self.assertEqual(
                [
                    (r["id"], r["after"], r["geometry"], r["B"], r["C"])
                    for r in old[name]
                ],
                [(r["id"], r["before"], r["geometry"], r["B"], r["C"]) for r in rows],
            )
