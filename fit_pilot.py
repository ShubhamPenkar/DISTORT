"""Fit the original SVM with a fixed threshold, twice, on nested fit groups."""

import csv
import json
import sys
from collections import Counter

import numpy as np
from benchmark import ROOT, records
from detector import infer
from generate import DEST, HERE, digest
from render_scale import CACHE
from sklearn.svm import LinearSVC
from transfer import features
from verify_render import verify

OUT = HERE / "pilot"


def arrays(pilot):
    rows = verify()
    original = {}
    for r in rows:
        if r["table_id"] not in original:
            original[r["table_id"]] = r["split"]
        assert original[r["table_id"]] == r["split"]
    assert Counter(original.values()) == {"fit": 18, "check": 6}
    for split in ("fit", "check"):
        subset = [r for r in rows if r["split"] == split]
        arr = np.array([features(DEST / r["file"]) for r in subset])
        y = np.array([int(r["kind"] == "truncation") for r in subset])
        pilot[split] = (arr, y, [int(r["table_id"]) for r in subset])
    # Review original cohort hashes before reading any image. Only explicit val IDs.
    val = dict(records("val"))
    assert (
        len(val) == 135
        and sum("truncated axis" in r["misleader"] for r in val.values()) == 24
    )
    path = OUT / "cohort.json"
    if not path.exists():
        with (HERE / "audit.csv").open() as f:
            hashes = {
                r["row"]: r["sha256"]
                for r in csv.DictReader(f)
                if r["split"] == "val" and r["status"] == "ok"
            }
        path.write_text(json.dumps(hashes, indent=1))
    hashes = json.loads(path.read_text())
    assert len(hashes) == len(set(hashes.values())) == 112
    items = []
    X = []
    for sid, h in hashes.items():
        i = int(sid)
        truth = int("truncated axis" in val[i]["misleader"])
        img = ROOT / f"{i}.img"
        d = json.loads(img.with_suffix(".json").read_text())
        assert digest(img.read_bytes()) == h == d["sha256"]
        status, ticks = infer(d["size"], d["boxes"])
        items.append(
            dict(
                row=i,
                truth=truth,
                ocr=status,
                tick_proxy=None if not ticks else int(min(ticks) != 0),
            )
        )
        X.append(features(img))
    assert sum(r["truth"] for r in items) == 22
    return np.array(X), items


def fit(x, y):
    clf = LinearSVC(
        C=1, class_weight="balanced", random_state=0, dual=True, max_iter=10000
    )
    clf.fit(x, y)
    print("fit", len(y), "iterations", clf.n_iter_, flush=True)
    if clf.n_iter_ >= 10000:
        raise RuntimeError("SVM did not converge")
    return clf


def scored(model, data):
    x, y, groups = data
    return [
        [int(g), int(t), float(s)]
        for g, t, s in zip(groups, y, model.decision_function(x))
    ]


def run(only_old=False):
    pilot = {}
    val, items = arrays(pilot)
    x, y, grp = pilot["fit"]
    old = fit(x, y)
    result = {"pilot": scored(old, pilot["check"])}
    for r, v in zip(items, old.decision_function(val)):
        r["pilot"] = float(v)
    for r, key in [
        (result["pilot"], "same_renderer_new_tables"),
        (
            [(e["row"], e["truth"], e["pilot"]) for e in items],
            "misviz_validation_original_labels",
        ),
    ]:
        cm = Counter((t, int(v >= 0)) for _, t, v in r)
        ref = json.loads((HERE / "transfer.json").read_text())[key]
        assert [cm[0, 0], cm[0, 1], cm[1, 0], cm[1, 1]] == [
            ref[a] for a in ["tn", "fp", "fn", "tp"]
        ]
    print("Reproduced both pilot matrices", flush=True)
    if only_old:
        (ROOT / "initial.json").write_text(
            json.dumps(dict(original=result, validation=items))
        )
        return
    added = json.loads((ROOT / "accepted.json").read_text())
    assert len(set(r["hash"] for r in added)) == len(added)
    assert not {r["id"] for r in added} & {
        g for group in pilot.values() for g in group[2]
    }
    audit = json.loads((OUT / "integrity.json").read_text())
    assert {(r["id"], r["hash"], r["split"]) for r in added} == {
        (r["id"], r["source"], r["split"]) for r in audit if r["status"] == "pass"
    }
    partitions = {"fit": [], "check": []}
    hashes = {"fit": set(), "check": set()}
    for row in added:
        s = row["split"]
        with np.load(CACHE / (row["hash"] + ".npz")) as f:
            hashes[s].update(f["hashes"].tolist())
            partitions[s].append(
                (f["X"], (f["kind"] == "truncation").astype(int), [row["id"]] * 27)
            )
    assert not hashes["fit"] & hashes["check"]

    def combine(blocks):
        a, b, c = zip(*blocks)
        return np.concatenate(a), np.concatenate(b), sum(c, [])

    xx, yy, train = combine([pilot["fit"]] + partitions["fit"])
    more = combine(partitions["check"])
    assert not set(train) & (set(pilot["check"][2]) | set(more[2]))
    large = fit(xx, yy)
    result["scaled"] = scored(large, pilot["check"])
    extra = {k: scored(m, more) for k, m in [("pilot", old), ("scaled", large)]}
    for r, v in zip(items, large.decision_function(val)):
        r["scaled"] = float(v)
    out = dict(
        original=result,
        extra=extra,
        validation=items,
        fit_groups=len(set(train)),
        fit_images=len(yy),
    )
    (OUT / "predictions.json").write_text(json.dumps(out, indent=None))


if __name__ == "__main__":
    run("--pilot" in sys.argv)
