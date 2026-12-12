"""Replay frozen geometry before and after matching on identical cached OCR."""

import json, hashlib
from pathlib import Path
from PIL import Image
from geometry import original_measure, measure
from printed import printed
from detector import axis_review
from benchmark import ROOT
from audit_view import LIMITS

P = Path(__file__).resolve().parent / "pilot"


def load(n):
    return json.loads((P / n).read_text())


def run():
    assert LIMITS == [0.98, 12, 0.01]
    sources = {r["code"]: r for r in load("pew50.json")}
    hashes = load("cohort.json")
    records = load("noise-replay.json")
    assert len(records["pew"]) == 42 and {
        str(r["id"]) for r in records["validation"]
    } == set(hashes)
    results = {}
    for name, rows in records.items():
        out = []
        for r in rows:
            i = r["id"]
            if name == "pew":
                item = sources[i]
                path = ROOT / "pew_screen" / "imgs" / f"{item['pew_id']}.png"
                cache = ROOT / "pew_ocr" / f"{i}.json"
                digest = item["sha256"]
            else:
                path = ROOT / f"{i}.img"
                cache = path.with_suffix(".json")
                digest = hashes[str(i)]
            d = json.loads(cache.read_text())
            assert (
                d["sha256"] == digest == hashlib.sha256(path.read_bytes()).hexdigest()
            )
            boxes = d["boxes"]
            status = axis_review(d["size"], boxes)[0]
            b = status.endswith("flag")
            assert b == r["B"]
            with Image.open(path) as im:
                old = original_measure(im, boxes)
                f = printed(im, boxes, old, limits=LIMITS)
                assert (
                    bool(f) == r["fitted"] and bool(f and f["flag"]) == r["geometry"]
                ), i
                new = measure(im, boxes)
                after = printed(im, boxes, new, limits=LIMITS) if old != new else f
            triggered = bool(after and after["flag"])
            result = dict(
                id=i,
                truth=r["truth"],
                before=bool(f),
                after=bool(after),
                geometry=triggered,
                B=b,
                C=b or (status == "review" and triggered),
            )
            if old != new:
                print(i, new["values"], new["lengths"], after, flush=True)
                result.update(
                    method=new["matching"],
                    n=len(new["bars"]),
                    inferred_percent=new["inferred_percent"],
                    fit=after,
                )
            out.append(result)
        print(
            name,
            {
                k: sum(r[k] for r in out)
                for k in ["before", "after", "geometry", "B", "C"]
            },
            flush=True,
        )
        results[name] = out
    (P / "matching-replay.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    run()
