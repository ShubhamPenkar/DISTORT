"""Offline regression tests for the rule and the unlabeled sampling inventory."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from detector import check_truncation, infer


def axis(values):
    return [
        ([[12, y - 4], [40, y - 4], [40, y + 4], [12, y + 4]], str(v), 0.99)
        for y, v in zip([40, 140, 240], values)
    ]


class Review(unittest.TestCase):
    def test_inverted_only_when_extrapolation_excludes_zero(self):
        shape = (280, 440)
        readings = axis([170, 180, 190])
        self.assertEqual(infer(shape, readings)[0], "review")
        self.assertEqual(check_truncation(shape, readings)[0], "inverted flag")
        for v in ([0, 10, 20], [1, 11, 21], [10, 20]):
            self.assertEqual(check_truncation(shape, axis(v))[0], "review")
        self.assertEqual(check_truncation(shape, axis([20, 10, 0]))[0], "zero visible")
        self.assertEqual(check_truncation(shape, axis([190, 180, 170]))[0], "flag")

    def test_miss_log(self):
        data = json.loads((ROOT / "pilot/replay.json").read_text())
        old = json.loads((ROOT / "pilot/predictions.json").read_text())["validation"]
        self.assertEqual(
            {r["row"] for r in data["misses"]},
            {r["row"] for r in old if r["truth"] and r["ocr"] != "flag"},
        )
        self.assertEqual([x["row"] for x in data["changed"]], [1694])
        self.assertEqual([x["row"] for x in data["misses"] if x["pilot_flag"]], [1694])
        self.assertFalse(any(x["scaled_flag"] for x in data["misses"]))

    def test_candidate_inventory(self):
        data = json.loads((ROOT / "pilot/overlap.json").read_text())
        signals = list(data["pew"]["signals"])
        pool = data["candidates"]
        self.assertEqual(len(pool), 807)
        self.assertTrue(
            all(
                not set(row) & {"axis", "label", "truth", "prediction", "baseline"}
                for row in pool
            )
        )
        filtered = [x for x in pool if not any(x[k] for k in signals)]
        self.assertEqual(len(filtered), 732)
        self.assertEqual(len({r["article"] for r in filtered}), 605)
        self.assertEqual(data["chartqa"]["match_retained"], 730)
        self.assertEqual(
            data["statista"]["accepted"]["n"] + data["statista"]["rejected"]["n"], 5200
        )


if __name__ == "__main__":
    unittest.main()
