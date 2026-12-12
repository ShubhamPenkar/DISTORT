import sys, unittest, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from uncertainty import factor, radius
from unittest.mock import patch
from partial_labels import partial_endpoints
from audit_view import LIMITS, gate
from PIL import Image


class FreezeTests(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(radius("10.00%"), 0.005)
        self.assertEqual(radius("$11,000"), 0.5)
        f = factor(dict(values=[95, 100], lengths=[5, 10]), endpoint_px=0)
        self.assertAlmostEqual(f["lower"], 94.5 / 6)
        self.assertAlmostEqual(f["upper"], 95.5 / 4)
        self.assertTrue(f["wide"])
        self.assertTrue(factor(dict(values=[1, 100], lengths=[1, 100]))["includes_one"])
        self.assertIsNotNone(factor(dict(values=[1, 1000], lengths=[1, 500]))["value"])
        self.assertIsNone(factor(dict(values=[4, 4.3], lengths=[10, 20]))["upper"])
        f = factor(dict(values=[1000, 1001], lengths=[30, 60], rounding=[0.005, 0.005]), endpoint_px=0)
        self.assertFalse(f["wide"])
        self.assertLess(f["upper"], 1100)
        f = factor(dict(values=[95, 100], lengths=[5, 10]), (1, 0))
        self.assertLess(f["lower"], f["value"])
        self.assertGreater(f["upper"], f["value"])

    def test_pixels(self):
        g = dict(values=[10, 20], lengths=[10, 20], rounding=[0, 0])
        f = factor(g)
        self.assertAlmostEqual(f["lower"], 16 / 14 - 1)
        self.assertAlmostEqual(f["upper"], 24 / 6 - 1)
        self.assertTrue(f["includes_one"] and f["wide"])
        g["lengths"] = [4, 4]
        f = factor(g)
        self.assertEqual(f["lower"], 0)
        self.assertIsNone(f["upper"])
        json.dumps(f, allow_nan=False)

    def test_gap(self):
        im = Image.new("RGB", (400, 240))
        bars = [[10, 20 + 40 * j, w, 20] for j, w in enumerate([40, 60, 80, 100])]
        boxes = [
            ([[x + w + 3, y + 10]] * 4, t, 0.99)
            for (x, y, w, h), t in zip(bars, ["12%", "13..2%", "14%", "15%"])
        ]
        with patch("partial_labels.groups", return_value=[("horizontal", bars)]):
            g, f = partial_endpoints(im, boxes, LIMITS)
            self.assertTrue(f["flag"])
            self.assertTrue(gate(im, boxes, g, [], {}))
            self.assertEqual(partial_endpoints(im, boxes[:-1], LIMITS), (None, None))
            boxes[1] = (boxes[1][0], "92%", 0.99)
            self.assertEqual(partial_endpoints(im, boxes, LIMITS), (None, None))

    def test_replay(self):
        rows = json.loads((root / "pilot/freeze-replay.json").read_text())
        self.assertEqual(len(rows["validation"]), 112)
        self.assertEqual(len(rows["pew"]), 42)
        self.assertEqual(
            [r["id"] for rr in rows.values() for r in rr if r["before_C"] != r["C"]],
            [158],
        )
        self.assertTrue(
            all(r["before_B"] == r["B"] for rr in rows.values() for r in rr)
        )
        self.assertEqual(
            [
                sum(r[k] and r["truth"] for r in rows["validation"])
                for k in ("B", "before_C", "C")
            ],
            [13, 15, 16],
        )
