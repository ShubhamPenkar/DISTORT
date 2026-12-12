"""Cluster bootstrap for fixed predictions. This script needs neither images nor model weights."""

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "pilot"
B = 10000
SEED = 20261214


def divide(a, b):
    return np.divide(a, b, out=np.full(np.shape(a), np.nan), where=b != 0)


def metrics(c):
    tn, fp, fn, tp = c.T
    p = divide(tp, tp + fp)
    r = divide(tp, tp + fn)
    s = divide(tn, tn + fp)
    return dict(
        precision=p,
        recall=r,
        specificity=s,
        F1=divide(2 * tp, 2 * tp + fn + fp),
        balanced_accuracy=(s + r) / 2,
        accuracy=(tp + tn) / c.sum(axis=1),
        prevalence=(tp + fn) / c.sum(axis=1),
    )


def ap(y, score, idx, w):
    order = np.argsort(-score)
    y = y[order]
    idx = idx[order]
    last = np.r_[np.diff(score[order]) != 0, True]
    result = []
    for batch in np.array_split(w, 100):
        weights = batch[:, idx]
        tp = np.cumsum(weights * y, axis=1)[:, last]
        total = np.cumsum(weights, axis=1)[:, last]
        prec = np.nan_to_num(divide(tp, total))
        result.extend(
            divide((np.diff(tp, axis=1, prepend=0) * prec).sum(axis=1), tp[:, -1])
        )
    return np.array(result)


def summarize(series):
    result = {}
    for metric, draws in series.items():
        draws = np.asarray(draws)
        valid = draws[1:][np.isfinite(draws[1:])]
        result[metric] = dict(
            point=float(draws[0]),
            low=float(np.percentile(valid, 2.5)),
            high=float(np.percentile(valid, 97.5)),
            undefined=B - len(valid),
        )
    return result


def differences(a, b):
    return {k: a[k] - b[k] for k in a if k in b}


def run(data):
    rng = np.random.default_rng(SEED)
    output = dict(resamples=B, seed=SEED, cohorts={}, contrasts={})
    samples = {}

    def cohort(name, ids, y, preds):
        groups, ix = np.unique(ids, return_inverse=True)
        g = len(groups)
        y = np.array(y, int)
        # Row zero represents the original sample. All methods get the same replicates.
        w = np.vstack((np.ones(g, int), rng.multinomial(g, np.full(g, 1 / g), size=B)))
        out = dict(
            groups=g,
            n=len(y),
            positive=int(y.sum()),
            negative=int(len(y) - y.sum()),
            methods={},
        )
        samples[name] = {}
        for key, (pred, margin) in preds.items():
            pred = np.asarray(pred, int)
            cell = 2 * y + pred
            count = np.bincount(ix * 4 + cell, minlength=g * 4).reshape(g, 4)
            cm = w @ count
            m = metrics(cm)
            if margin is not None:
                m["average_precision"] = ap(y, np.array(margin), ix, w)
            samples[name][key] = m
            out["methods"][key] = dict(
                cm=cm[0].reshape(2, 2).tolist(), metrics=summarize(m)
            )
        output["cohorts"][name] = out

    for name, block in [("original", data["original"]), ("extra", data["extra"])]:
        a, b = block["pilot"], block["scaled"]
        assert [r[:2] for r in a] == [r[:2] for r in b]
        cohort(
            name,
            [r[0] for r in a],
            [r[1] for r in a],
            {
                k: ([s >= 0 for _, _, s in v], [s for _, _, s in v])
                for k, v in block.items()
            },
        )
    items = data["validation"]
    preds = {}
    for method in ("pilot", "scaled"):
        scores = [x[method] for x in items]
        preds[method] = ([v >= 0 for v in scores], scores)
    # Primary: bottom numeric tick as baseline proxy. Secondary: original conservative extrapolation.
    for label, rule in [
        ("tick", [r["tick_proxy"] for r in items]),
        (
            "existing",
            [{"flag": 1, "zero visible": 0, "review": None}[r["ocr"]] for r in items],
        ),
    ]:
        preds[label] = ([v == 1 for v in rule], None)
        for method in ("pilot", "scaled"):
            preds[label + "+" + method] = (
                [v if v is not None else p for v, p in zip(rule, preds[method][0])],
                None,
            )
    cohort("misviz", [r["row"] for r in items], [r["truth"] for r in items], preds)
    diff = output["contrasts"]
    val = samples["misviz"]
    ext = differences(val["scaled"], val["pilot"])
    diff["misviz.scaled-pilot"] = summarize(ext)
    for kind in ("tick", "existing"):
        diff[kind + ".hybrid_change"] = summarize(
            differences(val[kind + "+scaled"], val[kind + "+pilot"])
        )
        for stage in ("scaled", "pilot"):
            for ref in (kind, stage):
                diff[kind + "+" + stage + " minus " + ref] = summarize(
                    differences(val[kind + "+" + stage], val[ref])
                )
    for name in ("original", "extra"):
        v = samples[name]
        change = differences(v["scaled"], v["pilot"])
        diff[name + ".scaled-pilot"] = summarize(change)
        for method in ("pilot", "scaled"):
            diff[name + ".gap." + method] = summarize(
                differences(v[method], val[method])
            )
        diff[name + ".gap_change"] = summarize(differences(change, ext))
    return output


if __name__ == "__main__":
    data = json.loads((OUT / "predictions.json").read_text())
    results = run(data)
    (OUT / "statistics.json").write_text(json.dumps(results, indent=2, allow_nan=False))
    for name, group in results["cohorts"].items():
        for k, v in group["methods"].items():
            print(name, k, v["cm"], v["metrics"]["F1"])
