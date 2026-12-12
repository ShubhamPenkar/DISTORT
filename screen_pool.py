"""Pre-label screening. Never runs OCR or derives an axis target on candidates."""

import csv
import hashlib
import io
import json
import statistics
import zipfile
import zlib
from collections import defaultdict
from decimal import InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

import cv2
import numpy as np
from fetch_pew import CACHE, pool
from fetch_reference import ROOT, SIZE, TAIL, read_range
from PIL import Image
from scale_review import BASE, DIR, OUT, amount, key, table


def sha(b):
    return hashlib.sha256(b).hexdigest()


def readcsv(f):
    with f.open(encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def mapping(t):
    if len(t) < 3 or any(len(row) != 2 for row in t):
        return None
    try:
        pairs = [(key(label), amount(num)) for label, num in t[1:]]
        if any(not k for k, v in pairs) or len({k for k, v in pairs}) != len(pairs):
            return None
        return tuple(sorted(pairs))
    except (ValueError, InvalidOperation):
        return None


def url(s):
    u = urlsplit(s)
    return (u.hostname or "").removeprefix("www.") + u.path.rstrip("/")


def imagehash(f):
    b = f.read_bytes()
    with Image.open(io.BytesIO(b)) as im:
        im = im.convert("RGBA")
        g = Image.new("RGBA", im.size, "white")
        g.alpha_composite(im)
        a = np.asarray(
            g.convert("L").resize((32, 32), Image.Resampling.LANCZOS), np.float32
        )
        p = cv2.dct(a)[:8, :8].flatten()[1:]
        ph = sum(int(val) << j for j, val in enumerate(p > np.median(p)))
    return sha(b), ph, (len(b), zlib.crc32(b))


def desc(ids, stats):
    d = [stats[i] for i in ids]
    return dict(
        n=len(d),
        median_rows=statistics.median(v[0] for v in d),
        median_label_length=statistics.median(v[1] for v in d),
        rows_above_15=sum(v[0] > 15 for v in d),
        rows_above_30=sum(v[0] > 30 for v in d),
        label_above_40=sum(v[1] > 40 for v in d),
        horizontal=sum(v[2] == "bar" for v in d),
        percent=sum(v[3] for v in d),
    )


def run():
    # ZIP directory only. No image labels read from candidates.
    tail = ROOT / "qa-tail.bin"
    if not tail.exists():
        tail.write_bytes(read_range(SIZE - TAIL, SIZE - 1))
    qa = zipfile.ZipFile(io.BytesIO(tail.read_bytes()))
    bybytes = defaultdict(list)
    for f in qa.infolist():
        if "/train/png/" in f.filename and not f.is_dir():
            bybytes[f.file_size, f.CRC].append(Path(f.filename).stem)
    ann = zipfile.ZipFile(ROOT / "annotations.zip")
    bars = {
        Path(f).stem
        for f in ann.namelist()
        if json.loads(ann.read(f)).get("type") in ["h_bar", "v_bar"]
    }
    tz = zipfile.ZipFile(ROOT / "tables.zip")
    inventory = json.loads((OUT / "integrity.json").read_text())
    passing = {r["id"] for r in inventory if r["status"] == "pass"}
    rejected = {r["id"] for r in inventory if r["status"] != "pass"}
    original = {int(r["id"]) for r in readcsv(BASE / "Pair-review.csv")}
    source = {r["id"]: r["source"] for r in inventory}
    source.update(
        {int(r["id"]): r["csv_sha256"] for r in readcsv(BASE / "Pair-review.csv")}
    )
    allids = set(source)
    used = passing | original
    fit = {r["id"] for r in inventory if r.get("split") == "fit"}
    pred = json.loads((OUT / "predictions.json").read_text())
    fit |= original - {r[0] for r in pred["original"]["pilot"]}
    assert len(fit) == 579 and len(used) == 745
    meta = {
        int(r["id"]): r for r in readcsv(DIR / "metadata.csv") if int(r["id"]) in allids
    }
    ref = defaultdict(set)
    stats = {}
    images = {}
    crc = set()
    # The previous audit cached the first 1,400 candidates, all unique matches,
    # and the original pilot. Pin that set for reproducibility.
    image_ids = (
        original
        | {r["id"] for r in inventory[:1400]}
        | {r["id"] for r in inventory if "image" in r}
    )
    assert len(image_ids) == 1988
    expected = {r["id"]: r["image"] for r in inventory if "image" in r}
    expected.update(
        {int(r["id"]): r["image_sha256"] for r in readcsv(BASE / "Pair-review.csv")}
    )
    for i in sorted(allids):
        b = (DIR / f"{i}.csv").read_bytes()
        assert sha(b) == source[i]
        t = table(b)
        if (m := mapping(t)) is not None:
            ref[m].add(i)
        stats[i] = (
            len(t) - 1,
            max([len(r[0].strip()) for r in t[1:]] or [0]),
            meta[i]["chartType"],
            any(r[1].strip().endswith("%") for r in t[1:]),
        )
        if i in image_ids:
            h, p, c = imagehash(DIR / f"{i}.png")
            assert h == expected.get(i, h)
            images[i] = (h, p)
            crc.update(bybytes[c])
    assert used <= set(images)
    print("Statista images", len(images), flush=True)
    overlap = {}
    eligible = 0
    filenames = set(tz.namelist())
    for stem in sorted(bars):
        if stem + ".csv" not in filenames:
            continue
        t = table(tz.read(stem + ".csv"))
        m = mapping(t)
        if m is None:
            continue
        eligible += 1
        if m in ref:
            overlap[stem] = sorted(ref[m])
    known = {Path(r["reference"]).stem for r in inventory if r["id"] in passing}
    assert known <= bars
    qareport = dict(
        bars=len(bars),
        comparable=eligible,
        known_refs=len(known),
        exact_mapping_charts=len(overlap),
        match_retained=sum(bool(used.intersection(v)) for v in overlap.values()),
        match_fit=sum(bool(fit.intersection(v)) for v in overlap.values()),
        crc_size_matches=len(crc & bars),
        matches=overlap,
    )
    urls = {url(r["URL"]) for r in meta.values()}
    titles = {key(r["title"]) for r in meta.values() if key(r["title"])}
    checks = []
    seen = {}
    phashes = {}
    for r in pool():
        i = int(r["id"])
        h, p, c = imagehash(CACHE / r["imgPath"])
        exact = [k for k, (hh, pp) in images.items() if h == hh]
        near = [k for k, (hh, pp) in images.items() if (p ^ pp).bit_count() <= 6]
        item = dict(
            pew_id=i,
            sha256=h,
            article=sha(url(r["URL"]).encode()),
            chartqa_crc_size=bybytes[c],
            same_url=url(r["URL"]) in urls,
            same_title=bool(key(r["title"])) and key(r["title"]) in titles,
            statista_sha=exact,
            statista_phash=near,
            duplicate=seen.get(h),
            similar_to=[k for k, v in phashes.items() if (p ^ v).bit_count() <= 6],
        )
        checks.append(item)
        seen[h] = i
        phashes[i] = p
    signals = [
        "same_url",
        "same_title",
        "statista_sha",
        "statista_phash",
        "duplicate",
        "similar_to",
        "chartqa_crc_size",
    ]
    preliminary = [x for x in checks if not any(x[k] for k in signals)]
    summary = dict(
        checked=len(checks),
        article_count=len({x["article"] for x in checks}),
        statista_metadata=len(allids),
        statista_images=len(images),
        retained_images=len(used),
        signals={k: sum(bool(x[k]) for x in checks) for k in signals},
        preliminary=len(preliminary),
        distinct_articles_after=len({x["article"] for x in preliminary}),
    )
    comparison = {"accepted": desc(passing, stats), "rejected": desc(rejected, stats)}
    for orient in ("column", "bar"):
        for label, ids in [("accepted", passing), ("rejected", rejected)]:
            comparison[orient + "_" + label] = desc(
                [i for i in ids if stats[i][2] == orient], stats
            )
    for label, ids in [("accepted", passing), ("rejected", rejected)]:
        comparison["eligible_size_" + label] = desc(
            [i for i in ids if 2 <= stats[i][0] <= 30], stats
        )
    summary["near_retained"] = [
        r["pew_id"] for r in checks if set(r["statista_phash"]) & used
    ]
    summary["unique_files"] = len(seen)
    summary["metadata_sha256"] = sha((CACHE / "metadata.csv").read_bytes())
    print(summary, comparison, {k: v for k, v in qareport.items() if k != "matches"})
    (OUT / "overlap.json").write_text(
        json.dumps(
            dict(
                pew=summary,
                statista=comparison,
                chartqa=qareport,
                candidates=checks,
                statista_image_hashes={i: h for i, (h, p) in images.items()},
            ),
            indent=1,
        )
    )


if __name__ == "__main__":
    run()
