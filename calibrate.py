"""Synthetic calibration only. Render theme zero and supply oracle bar-end labels."""

import json, itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import cv2
from generate import render, DEST
from geometry import original_measure as measure
from printed import printed

P = Path(__file__).resolve().parent / "pilot"


def simulate(r):
    cv2.setNumThreads(1)
    rows = []
    for q in [0, 0.35, 0.7, 0.9]:
        im, m = render(
            r["names"],
            r["values"],
            r["title"],
            r["orientation"] == "bar",
            "truncation" if q else "control",
            q,
            0,
        )
        assert m["baseline"] == q * min(r["values"])
        boxes = [
            (
                [b["end"]] * 4,
                format(b["value"], "f")
                if abs(b["value"]) >= 1e-4
                else f"{b['value']:.12f}",
                1,
            )
            for b in m["bars"]
        ]
        f = printed(im, boxes, measure(im, boxes), limits=(0, 0, 0))
        if f:
            f.pop("flag")
        rows.append((q > 0, f))
    return rows


def score(rows, t):
    tn = fp = fn = tp = 0
    for y, f in rows:
        flag = bool(
            f
            and f["within"]
            and f["r2"] >= t[0]
            and f["zero_offset_px"] >= t[1]
            and f["fraction"] >= t[2]
        )
        if y:
            tp += flag
            fn += not flag
        else:
            fp += flag
            tn += not flag
    return dict(
        tn=tn,
        fp=fp,
        fn=fn,
        tp=tp,
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / (tp + fn),
        fpr=fp / (tn + fp),
        fits=sum(bool(f) for _, f in rows),
    )


if __name__ == "__main__":
    tables = json.loads((DEST.parent / "accepted.json").read_text())
    assert len({r["hash"] for r in tables}) == len(tables) == 721
    with ProcessPoolExecutor(4) as pool:

        def collect(split):
            return [
                row
                for group in pool.map(
                    simulate, [r for r in tables if r["split"] == split], chunksize=3
                )
                for row in group
            ]

        train = collect("fit")
        grid = list(
            itertools.product(
                [0.90, 0.95, 0.98, 0.99, 0.995, 0.999],
                [1, 2, 4, 8, 12, 16],
                [0.005, 0.01, 0.02, 0.05, 0.10, 0.20],
            )
        )
        scores = [(t, score(train, t)) for t in grid]
        t, s = max(
            ((t, s) for t, s in scores if s["fpr"] <= 0.02),
            key=lambda p: (p[1]["tp"], -p[1]["fp"], p[0]),
        )
        print(t, s, flush=True)
        (P / "thresholds.json").write_text(json.dumps(t))
        result = dict(
            thresholds=t, fit=s, check=score(collect("check"), t), grid=scores
        )
        print(result["check"])
        (P / "calibration.json").write_text(json.dumps(result, indent=1))
