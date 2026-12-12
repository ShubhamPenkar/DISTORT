import sys, unittest, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from detector import axis_review
from printed import fit
from pew50 import select


class Rules(unittest.TestCase):
    def test_rows(self):
        for y in (20, 280):
            for vals, status in [
                ([40, 50, 60], "review"),
                ([40, 50, 60, 70], "horizontal flag"),
                ([0, 10, 20], "zero visible"),
                ([2010, 2015, 2020], "review"),
            ]:
                boxes = [
                    ([[x, y]] * 4, str(v), 0.99)
                    for x, v in zip([80, 200, 320, 440], vals)
                ]
                self.assertEqual(axis_review([300, 500], boxes)[0], status)

    def test_offsets(self):
        self.assertIsNone(fit([40, 50], [20, 30]))
        self.assertIsNone(fit([1, 2, 3], [80, 50, 20]))
        self.assertTrue(fit([40, 50, 60], [20, 40, 60])["flag"])
        self.assertFalse(fit([10, 20, 30], [20, 40, 60])["flag"])
        self.assertFalse(fit([10, 20, 30], [9, 19, 29])["flag"])

    def test_sample(self):
        data = json.loads((root / "pilot/pew50.json").read_text())
        self.assertEqual([r["sha256"] for r in select()], [r["sha256"] for r in data])
        self.assertEqual(len(set(r["article"] for r in data)), 50)

    def test_calibration(self):
        data = json.loads((root / "pilot/calibration.json").read_text())
        self.assertLessEqual(data["fit"]["fpr"], 0.02)
        self.assertEqual(
            data["thresholds"], json.loads((root / "pilot/thresholds.json").read_text())
        )
        self.assertFalse(fit([10, 20, 30], [997, 1997, 2997])["flag"])
        self.assertTrue(fit([10, 20, 30], [5, 15, 25])["flag"])
        rows = json.loads((root / "pilot/operating-replay.json").read_text())
        for key, expected in zip(
            ["previous", "axis", "combined"],
            [[90, 0, 12, 10], [89, 1, 9, 13], [87, 3, 8, 14]],
        ):
            self.assertEqual(
                [
                    sum(r["truth"] == t and r[key] == p for r in rows)
                    for t in (0, 1)
                    for p in (0, 1)
                ],
                expected,
            )

    def test_counts(self):
        data = json.loads((root / "pilot/rule-replay.json").read_text())
        self.assertEqual(
            [
                sum(r["truth"] == t and r["combined"] == p for r in data)
                for t in (0, 1)
                for p in (0, 1)
            ],
            [86, 4, 8, 14],
        )
