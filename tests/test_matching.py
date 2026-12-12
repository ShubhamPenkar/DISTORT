import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from recovery import horizontal_labels


class Matching(unittest.TestCase):
    def test_shared_unit_and_ambiguity(self):
        bars = [[20, 20 + i * 40, w, 20] for i, w in enumerate([120, 100, 80])]
        labels = [
            (20 + w / 2, 30 + i * 40, w / 2, "%" if i == 0 else "")
            for i, w in enumerate([120, 100, 80])
        ]

        def match(tokens):
            return horizontal_labels(400, tokens, [("horizontal", bars)])

        self.assertTrue(match(labels)["inferred_percent"])
        self.assertIsNone(match(labels[:-1]))
        self.assertIsNone(match(labels + [(100, 30, 70, "")]))
        self.assertIsNone(match(labels[:-1] + [(60, 110, 40, "$")]))

    def test_locked_comparison(self):
        def load(name):
            return json.loads((ROOT / "pilot" / name).read_text())

        data = load("noise-calibration.json")
        for k, t in enumerate(data["thresholds"]):
            axis = sorted({p[k] for p, s in data["grid"]})
            self.assertLess(axis[0], t)
            self.assertGreater(axis[-1], t)
        before = load("noise-replay.json")
        after = load("matching-replay.json")
        for name, n, old, new in [("pew", 42, 17, 27), ("validation", 112, 20, 20)]:
            rows = after[name]
            self.assertEqual(len(rows), n)
            self.assertEqual(sum(r["before"] for r in rows), old)
            self.assertEqual(sum(r["after"] for r in rows), new)
            self.assertEqual(
                [
                    (r["id"], r["fitted"], r["geometry"], r["B"], r["C"])
                    for r in before[name]
                ],
                [(r["id"], r["before"], r["geometry"], r["B"], r["C"]) for r in rows],
            )
            self.assertFalse(any(r["before"] and not r["after"] for r in rows))
