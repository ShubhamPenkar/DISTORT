from pathlib import Path
import hashlib, json
from PIL import Image
from detector import axis_review, check_truncation
from geometry import original_measure as measure
from printed import printed
from benchmark import ROOT
from collections import Counter

P = Path(__file__).parent / "pilot"


def run():
    hashes = json.loads((P / "cohort.json").read_text())
    val = json.loads((P / "predictions.json").read_text())["validation"]
    assert len(val) == len(hashes) == 112 and {str(r["row"]) for r in val} == set(
        hashes
    )
    rows = []
    for r in val:
        i = r["row"]
        p = ROOT / f"{i}.img"
        d = json.loads(p.with_suffix(".json").read_text())
        assert (
            hashlib.sha256(p.read_bytes()).hexdigest() == hashes[str(i)] == d["sha256"]
        )
        args = d["size"], d["boxes"]
        old = check_truncation(*args)[0]
        new, ticks = axis_review(*args)
        with Image.open(p) as im:
            g = measure(im, args[1])
            fit = printed(im, args[1], g)
        triggered = bool(fit and fit["flag"])
        rows.append(
            dict(
                row=i,
                truth=r["truth"],
                previous=old.endswith("flag"),
                axis=new.endswith("flag"),
                geometry=triggered,
                combined=new.endswith("flag") or (new == "review" and triggered),
                axis_status=new,
                recovered=g if g and "matching" in g else None,
                ticks=ticks,
                fit=fit,
            )
        )
    for k in ["previous", "axis", "geometry", "combined"]:
        print(
            k,
            Counter((r["truth"], r[k]) for r in rows),
            [r["row"] for r in rows if r[k] and not r["previous"]],
        )
    print(
        [
            (r["row"], r["axis_status"], r["fit"])
            for r in rows
            if r["row"] in [48, 1535, 1735, 42, 1003, 1697]
        ]
    )
    (P / "extraction-replay.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    run()
