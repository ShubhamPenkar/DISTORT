"""Noisy synthetic pilot. Fixed noise and grid, no real outcomes used."""

import json, itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import cv2
import random, math
from PIL import Image, ImageDraw
from io import BytesIO


def disturb(im, m, rng):
    draw = ImageDraw.Draw(im)
    hor = m["orientation"] == "horizontal"
    boxes = []
    for bar in m["bars"]:
        x, y = map(round, bar["end"])
        dx, dy = (1, 0) if hor else (0, -1)
        jitter = rng.randint(-3, 3)
        if bar["pixels"] > 10 and jitter:
            color = (
                im.getpixel((x - 5 * dx, y - 5 * dy)) if jitter > 0 else (255, 255, 255)
            )
            a, b = bar["polygon"][2:4]
            draw.rectangle(
                (
                    min(round(a[0]), round(b[0]) + jitter * dx),
                    min(round(a[1]), round(b[1]) + jitter * dy),
                    max(round(a[0]), round(b[0]) + jitter * dx),
                    max(round(a[1]), round(b[1]) + jitter * dy),
                ),
                fill=color,
            )
        v = bar["value"]
        decimals = max(0, rng.choice([2, 3, 4]) - 1 - math.floor(math.log10(v)))
        label = f"{v:.{decimals}f}"
        u = rng.random()
        if u < 0.05:
            continue
        if u < 0.08:
            j = rng.choice([i for i, c in enumerate(label) if c.isdigit()])
            label = (
                label[:j]
                + str((int(label[j]) + rng.randint(1, 9)) % 10)
                + label[j + 1 :]
            )
        boxes.append(([[x + rng.randint(-5, 5), y + rng.randint(-5, 5)]] * 4, label, 1))
    size = im.size
    im = im.resize(
        tuple(round(0.75 * n) for n in size), Image.Resampling.LANCZOS
    ).resize(size, Image.Resampling.LANCZOS)
    buf = BytesIO()
    im.save(buf, "JPEG", quality=rng.choice([60, 75, 90]))
    return Image.open(buf).convert("RGB"), boxes


from generate import render, DEST
from geometry import original_measure as measure
from printed import printed
from calibrate import score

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
        im, boxes = disturb(im, m, random.Random("DISTORT-v1-" + r["hash"] + str(q)))
        f = printed(im, boxes, measure(im, boxes), limits=(0, 0, 0))
        if f:
            f.pop("flag")
        rows.append((q > 0, f))
    return rows


if __name__ == "__main__":
    tables = json.loads((DEST.parent / "accepted.json").read_text())
    assert len({r["hash"] for r in tables}) == len(tables) == 721
    with ProcessPoolExecutor(3) as pool:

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
                [1, 2, 4, 8, 12, 16, 24, 32, 48],
                [0.005, 0.01, 0.02, 0.05, 0.10, 0.20],
            )
        )
        scores = [(t, score(train, t)) for t in grid]
        t, s = max(
            ((t, s) for t, s in scores if s["fpr"] <= 0.02),
            key=lambda p: (p[1]["tp"], -p[1]["fp"], p[0]),
        )
        print(t, s, flush=True)
        (P / "noise-thresholds.json").write_text(json.dumps(t))
        result = dict(
            thresholds=t, fit=s, check=score(collect("check"), t), grid=scores
        )
        print(result["check"])
        (P / "noise-calibration.json").write_text(json.dumps(result, indent=1))
