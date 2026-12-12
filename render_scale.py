"""Render existing recipes. Keep compact HOG features locally, never commit pixels or weights."""

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from generate import DEST, render, specs
from transfer import features

WORK = DEST.parent
CACHE = WORK / "scaled_features"


def encode(r):
    f = CACHE / (r["hash"] + ".npz")
    if f.exists():
        return
    features_out = []
    recipe = []
    hashes = []
    for theme in range(3):
        for kind, q in specs(r["values"]):
            im, m = render(
                r["names"],
                r["values"],
                r["title"],
                r["orientation"] == "bar",
                kind,
                q,
                theme,
            )
            if [b["value"] for b in m["bars"]] != r["values"]:
                raise ValueError("numbers changed")
            if [b["category"] for b in m["bars"]] != r["names"]:
                raise ValueError("categories changed")
            hashes.append(hashlib.sha256(im.tobytes()).hexdigest())
            features_out.append(features(im))
            recipe.append(kind)
    if len(recipe) != 27:
        raise ValueError("unexpected count")
    np.savez_compressed(f, X=features_out, kind=recipe, hashes=hashes)


def prepare(workers):
    CACHE.mkdir(exist_ok=True)
    rows = json.loads((WORK / "accepted.json").read_text())
    if len(rows) < 500:
        raise ValueError("too few passed")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for j, _ in enumerate(pool.map(encode, rows)):
            if j % 50 == 0:
                print(j, len(rows), flush=True)
    print("complete", len(rows))


if __name__ == "__main__":
    prepare(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
