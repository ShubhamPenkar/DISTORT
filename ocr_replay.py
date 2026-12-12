"""Replay the frozen geometry rule before and after local OCR recovery."""

import json, hashlib
from pathlib import Path
from PIL import Image
from geometry import measure
from extract import RapidOCR
from functools import lru_cache
from ocr_retry import recover_fit
from printed import printed
from detector import axis_review
from benchmark import ROOT
from audit_view import LIMITS

P = Path(__file__).resolve().parent / "pilot"


def load(n):
    return json.loads((P / n).read_text())


@lru_cache
def engine():
    return RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)


def run():
    assert LIMITS == [0.98, 12, 0.01]
    sources = {r["code"]: r for r in load("pew50.json")}
    hashes = load("cohort.json")
    records = load("matching-replay.json")
    assert len(records["pew"]) == 42 and {
        str(r["id"]) for r in records["validation"]
    } == set(hashes)
    results = {}
    eligibility = load("printed-eligibility.json")
    for name in ["validation", "pew"]:
        rows = records[name]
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
                g = measure(im, boxes)
                prior = printed(im, boxes, g, limits=LIMITS)
                assert (
                    bool(prior) == r["after"]
                    and bool(prior and prior["flag"]) == r["geometry"]
                ), i
                new, f, info = recover_fit(im, boxes, g, prior, engine, LIMITS)
            flag = bool(f and f["flag"])
            item = dict(
                id=i,
                eligible=name == "pew" or eligibility[str(i)] == "eligible",
                truth=r["truth"],
                before=bool(prior),
                after=bool(f),
                geometry=flag,
                B=b,
                C=b or (status == "review" and flag),
                retry=info,
            )
            if f and not prior:
                print(i, info, new["values"], new["lengths"], f, flush=True)
                item.update(fit=f)
            out.append(item)
        print(
            name,
            {
                k: sum(r[k] for r in out)
                for k in ["before", "after", "geometry", "B", "C"]
            },
            flush=True,
        )
        results[name] = out
    (P / "ocr-replay.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    run()
