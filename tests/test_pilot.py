"""Regression checks for the scaling pilot. No network or raw datasets."""

import json
import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bootstrap_pilot import metrics
from scale_review import join, key
from sklearn.metrics import average_precision_score, confusion_matrix


class PilotChecks(unittest.TestCase):
    def test_category_join(self):
        rows = {key(k): [k, v] for k, v in [("North A", "14%"), ("South", "31%")]}
        m = dict(
            x=["SOUTH", " north   a "],
            y=["31.0%", "14%"],
            bboxes=[{}, {}],
            colors=["", ""],
        )
        self.assertEqual(join(rows, {"models": [m]}), ["south", "north a"])
        for vals in [["14%", "31%"], ["31", "14%"]]:
            self.assertEqual(
                join(rows, {"models": [dict(m, y=vals)]}), "annotation value"
            )
        self.assertEqual(
            join(rows, {"models": [dict(m, x=["South", "south"])]}),
            "annotation category",
        )

    def test_group_split(self):
        a = json.loads((ROOT / "pilot/integrity.json").read_text())
        self.assertEqual(len(set(row["id"] for row in a)), 5200)
        kept = [row for row in a if row["status"] == "pass"]
        self.assertEqual(len(set(r["source"] for r in kept)), 721)
        self.assertEqual(Counter(r["split"] for r in kept), {"fit": 561, "check": 160})
        preds = json.loads((ROOT / "pilot/predictions.json").read_text())
        self.assertEqual(
            {row[0] for row in preds["extra"]["pilot"]},
            {r["id"] for r in kept if r["split"] == "check"},
        )
        self.assertEqual(len({r["row"] for r in preds["validation"]}), 112)

    def test_results(self):
        p = json.loads((ROOT / "pilot/predictions.json").read_text())
        c = json.loads((ROOT / "pilot/statistics.json").read_text())["cohorts"]
        for name, group in c.items():
            for model in ["pilot", "scaled"]:
                if name == "misviz":
                    y = [r["truth"] for r in p["validation"]]
                    score = [r[model] for r in p["validation"]]
                else:
                    _, y, score = zip(*p[name][model])
                method = group["methods"][model]
                cm = confusion_matrix(y, np.array(score) >= 0)
                self.assertEqual(cm.tolist(), method["cm"])
                self.assertAlmostEqual(
                    average_precision_score(y, score),
                    method["metrics"]["average_precision"]["point"],
                )
                for k, v in metrics(cm.reshape(1, 4)).items():
                    self.assertAlmostEqual(v[0], method["metrics"][k]["point"])

    def test_ocr_first(self):
        d = json.loads((ROOT / "pilot/predictions.json").read_text())["validation"]
        out = json.loads((ROOT / "pilot/statistics.json").read_text())["cohorts"][
            "misviz"
        ]["methods"]
        self.assertEqual(sum(r["truth"] for r in d), 22)
        for name in ("pilot", "scaled"):
            for rule in ("tick", "existing"):
                y = [r["truth"] for r in d]
                base = [
                    r["tick_proxy"]
                    if rule == "tick"
                    else {"flag": 1, "zero visible": 0, "review": None}[r["ocr"]]
                    for r in d
                ]
                decisions = [
                    v if v is not None else int(r[name] >= 0) for r, v in zip(d, base)
                ]
                self.assertEqual(
                    confusion_matrix(y, decisions).tolist(),
                    out[rule + "+" + name]["cm"],
                )


if __name__ == "__main__":
    unittest.main()
