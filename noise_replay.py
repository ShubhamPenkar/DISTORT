"""Apply frozen cutoffs to unthresholded fits. Never optimize against either real set."""

from pathlib import Path
import json
from collections import Counter

P = Path(__file__).resolve().parent / "pilot"


def flag(f, t):
    return bool(
        f
        and f["within"]
        and f["r2"] >= t[0]
        and f["zero_offset_px"] >= t[1]
        and f["fraction"] >= t[2]
    )


def replay(rows, old, new):
    output = []
    for r in rows:
        f = r["fit"]
        before = flag(f, old)
        assert not f or before == f["flag"]
        axis = r.get("axis_status", r["axis"])
        after = flag(f, new)
        output.append(
            dict(
                id=r.get("code", r.get("row")),
                truth=r.get("truth", 0),
                fitted=bool(f),
                old_geometry=before,
                geometry=after,
                B=axis.endswith("flag"),
                C=axis.endswith("flag") or (axis == "review" and after),
            )
        )
    return output


if __name__ == "__main__":

    def load(n):
        return json.loads((P / n).read_text())

    old, new = load("thresholds.json"), load("noise-thresholds.json")
    assert new == load("noise-calibration.json")["thresholds"]
    pew = load("../../work/pew_ocr/baseline.json")
    mis = load("extraction-replay.json")
    assert (
        len(pew) == 42
        and len(mis) == 112
        and {str(r["row"]) for r in mis} == set(load("cohort.json"))
    )
    result = {}
    for name, rows in [("pew", pew), ("validation", mis)]:
        out = replay(rows, old, new)
        if name == "pew":
            for item, row in zip(out, rows):
                g = row["group"]
                item["stage"] = (
                    "fit"
                    if row["fit"]
                    else (
                        "no usable bar group or assignment"
                        if not g
                        else "no eligible printed fit"
                    )
                )
                if row["fit"]:
                    item["fit_summary"] = {
                        k: row["fit"][k]
                        for k in ("n", "r2", "zero_offset_px", "fraction")
                    }
        result[name] = out
        print(name, sum(r["fitted"] for r in out))
        for key in ("old_geometry", "geometry", "B", "C"):
            print(
                key,
                Counter((r["truth"], r[key]) for r in out),
                [r["id"] for r in out if r[key] and not r["truth"]],
            )
    (P / "noise-replay.json").write_text(json.dumps(result, indent=1))
