"""Replay all validation and Pew development images without loading any test registry."""

import hashlib, json
from pathlib import Path
from PIL import Image
from collections import Counter
from ocr_replay import engine, load, ROOT, P
from audit_view import audit, LIMITS


def run():
    assert LIMITS == [0.98, 12, 0.01]
    old = load("ocr-replay.json")
    hashes = load("cohort.json")
    assert len(old["validation"]) == len(hashes) == 112 and {
        str(r["id"]) for r in old["validation"]
    } == set(hashes)
    pew = {r["code"]: r for r in load("pew50.json")}
    out = {}
    for name, rows in old.items():
        out[name] = []
        for r in rows:
            i = r["id"]
            if name == "validation":
                p = ROOT / f"{i}.img"
                cache = p.with_suffix(".json")
                sha = hashes[str(i)]
            else:
                p = ROOT / "pew_screen" / "imgs" / f"{pew[i]['pew_id']}.png"
                cache = ROOT / "pew_ocr" / f"{i}.json"
                sha = pew[i]["sha256"]
            d = json.loads(cache.read_text())
            assert d["sha256"] == sha == hashlib.sha256(p.read_bytes()).hexdigest()
            with Image.open(p) as im:
                a = audit(im, d, True, engine)
                b = audit(im, d, False)
            result = dict(
                id=i,
                truth=r["truth"],
                before_B=r["B"],
                before_C=r["C"],
                B=b["status"].endswith("flag"),
                C=a["status"].endswith("flag"),
                partial=bool(a["group"] and a["group"].get("partial")),
            )
            if result["partial"] or result["C"] != r["C"]:
                print(result, a["fit"], flush=True)
            out[name].append(result)
        for key in ["before_B", "B", "before_C", "C"]:
            print(
                name, key, Counter((r["truth"], r[key]) for r in out[name]), flush=True
            )
    (P / "freeze-replay.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    run()
