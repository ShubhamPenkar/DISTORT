"""Offline invariants for the frozen pilot."""

from pathlib import Path
import sys, json, unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from noise_replay import replay


def load(name):
    return json.loads((ROOT / "pilot" / name).read_text())


class Noise(unittest.TestCase):
    def test_freeze(self):
        data = load("noise-calibration.json")
        self.assertEqual(len(data["grid"]), 324)
        choice = max(
            ((t, s) for t, s in data["grid"] if s["fpr"] <= 0.02),
            key=lambda p: (p[1]["tp"], -p[1]["fp"], p[0]),
        )
        self.assertEqual(choice, (load("noise-thresholds.json"), data["fit"]))
        for split, n in [("fit", 561), ("check", 160)]:
            row = data[split]
            self.assertEqual(row["tn"] + row["fp"], n)
            self.assertEqual(row["tp"] + row["fn"], 3 * n)

    def test_real_sets(self):
        data = load("noise-replay.json")
        self.assertEqual(len(set(r["id"] for r in data["pew"])), 42)
        self.assertFalse(any(r["truth"] for r in data["pew"]))
        self.assertEqual(
            {str(r["id"]) for r in data["validation"]}, set(load("cohort.json"))
        )
        self.assertEqual(
            data["validation"],
            replay(
                load("extraction-replay.json"),
                load("thresholds.json"),
                load("noise-thresholds.json"),
            ),
        )
