"""Local-only review input and OCR cache. No reviewer notes in exports."""

import csv, json, hashlib, sys
from pathlib import Path
from PIL import Image
from extract import ROOT, RapidOCR, extract
from geometry import original_measure as measure
from printed import printed
from detector import axis_review

P = Path(__file__).resolve().parent / "pilot"


def run(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    manifest = {r["code"]: r for r in json.loads((P / "pew50.json").read_text())}
    assert len(rows) == len(manifest) == 50 and {r["code"] for r in rows} == set(
        manifest
    )
    assert (
        sum(r["starts_at_zero"] == "yes" for r in rows) == 49
        and sum(r["starts_at_zero"] == "no" for r in rows) == 1
    )
    cache = ROOT / "pew_ocr"
    cache.mkdir(exist_ok=True)
    results = []
    engine = None
    for r in rows:
        if not r["note"].startswith("[no axis]"):
            continue
        assert r["starts_at_zero"] == "yes"
        code = r["code"]
        item = manifest[code]
        path = ROOT / "pew_screen" / "imgs" / f"{item['pew_id']}.png"
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"]
        file = cache / (code + ".json")
        if not file.exists():
            if engine is None:
                engine = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
            file.write_text(json.dumps(extract(engine, data)))
        d = json.loads(file.read_text())
        assert d["sha256"] == item["sha256"]
        with Image.open(path) as im:
            g = measure(im, d["boxes"])
            f = printed(im, d["boxes"], g, limits=(0.999, 2, 0.005))
        results.append(
            dict(code=code, axis=axis_review(d["size"], d["boxes"])[0], fit=f, group=g)
        )
        print(code, f and f["flag"], flush=True)
    assert len(results) == 42
    (cache / "baseline.json").write_text(json.dumps(results))


if __name__ == "__main__":
    run(sys.argv[1])
