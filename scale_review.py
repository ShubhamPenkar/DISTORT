"""Reconcile Chart-to-Text training CSVs against ChartQA training annotations, without using row position."""

import csv
import hashlib
import io
import json
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation

import numpy as np
from fetch_scale import BASE, DIR, cf, get, sample
from PIL import Image

WORK = DIR.parent
OUT = BASE / "pilot"
OUT.mkdir(exist_ok=True)


def key(s):
    return " ".join(unicodedata.normalize("NFKC", str(s)).casefold().split())


def table(b):
    return list(csv.reader(io.StringIO(b.decode("utf-8-sig"))))


def index(rows):
    header = key(rows[0][1])
    labels = [key(r[0]) for r in rows[1:]]
    return header, tuple(sorted(labels))


def amount(x):
    s = str(x).strip().replace("−", "-")
    v = Decimal(s.removesuffix("%"))
    if not v.is_finite():
        raise ValueError("nonfinite")
    return v, s.endswith("%")


def join(rows, record):
    m = record["models"]
    if not isinstance(m, list) or len(m) != 1:
        return "annotation structure"
    m = m[0]
    if any(len(m.get(k, [])) != len(rows) for k in ("x", "y", "bboxes", "colors")):
        return "annotation lengths"
    labels = list(map(key, m["x"]))
    if len(set(labels)) != len(labels) or set(labels) != set(rows):
        return "annotation category"
    try:
        for k, val in zip(labels, m["y"]):
            if amount(val) != amount(rows[k][1]):
                return "annotation value"
    except (InvalidOperation, ValueError):
        return "annotation value"
    return labels


def audit(n):
    refs = defaultdict(list)
    z = zipfile.ZipFile(WORK / "tables.zip")
    ann = zipfile.ZipFile(WORK / "annotations.zip")
    for f in z.namelist():
        if not f.startswith("two_col_"):
            continue
        t = table(z.read(f))
        if len(t) > 1 and all(len(r) == 2 for r in t):
            refs[index(t)].append(f)
    checks = {}
    good = {}
    seen = set()
    for old in csv.DictReader((BASE / "Pair-review.csv").open()):
        prev = table((DIR / (old["id"] + ".csv")).read_bytes())[1:]
        seen.add(tuple(sorted((key(k), amount(v)) for k, v in prev)))
    for i, ori in sample()[:n]:

        def inspect():
            p = DIR / f"{i}.csv"
            if not p.exists():
                return "CSV unavailable"
            try:
                t = table(p.read_bytes())
            except (UnicodeError, csv.Error):
                return "CSV encoding"
            if not t or not all(len(r) == 2 for r in t):
                return "CSV structure"
            if not 2 <= len(t) - 1 <= 30:
                return "row count"
            header, labels = index(t)
            if "" in labels or not header:
                return "blank category or unit"
            if len(set(labels)) != len(labels):
                return "duplicate category"
            rows = {key(r[0]): r for r in t[1:]}
            try:
                v = [amount(r[1]) for r in t[1:]]
            except (InvalidOperation, ValueError):
                return "non-numeric"
            if len(set(u for _, u in v)) != 1:
                return "mixed units"
            if min(x for x, _ in v) <= 0 or len(set(v)) == 1:
                return "nonpositive or constant"
            cand = refs[header, labels]
            if not cand:
                return "no reference"
            if len(cand) > 1:
                return "ambiguous reference"
            name = cand[0][:-3] + "json"
            a = json.loads(ann.read(name))
            if a["type"] != dict(column="v_bar", bar="h_bar")[ori]:
                return "orientation"
            k = join(rows, a)
            if isinstance(k, str):
                return k
            ident = tuple((x, amount(rows[x][1])) for x in labels)
            if ident in seen:
                return "duplicate table"
            seen.add(ident)
            m = a["models"][0]
            order = sorted(
                range(len(k)),
                key=lambda j: m["bboxes"][j]["x" if ori == "column" else "y"],
            )
            display = [k[j] for j in order]
            good[i] = dict(
                id=i,
                orientation=ori,
                ref=name,
                hash=hashlib.sha256(p.read_bytes()).hexdigest(),
                title=t[0][1],
                names=[rows[x][0] for x in display],
                values=[float(amount(rows[x][1])[0]) for x in display],
                reordered=display != list(rows),
            )
            return "matched"

        checks[i] = inspect()
    print(Counter(checks.values()), flush=True)
    return checks, good, ann


def check_pixels(im, m):
    rgb = np.asarray(im.convert("RGB"))
    for b, col in zip(m["bboxes"], m["colors"]):
        x, y, w, h = [b[t] for t in "xywh"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > im.width or y + h > im.height:
            return "bar bounds"
        px = rgb[int(y + h * 0.5), int(x + w * 0.5)]
        if not col.startswith("#"):
            return "color format"
        target = list(bytes.fromhex(col[1:]))
        if np.max(np.abs(px - target)) > 25:
            return "bar pixel"
    return "pass"


def finish(n):
    checks, good, ann = audit(n)
    with cf.ThreadPoolExecutor(8) as pool:
        print(Counter(pool.map(get, [str(i) + ".png" for i in good])), flush=True)
    seen = {
        r["image_sha256"] for r in csv.DictReader((BASE / "Pair-review.csv").open())
    }
    audit_rows = []
    accepted = []
    for i, ori in sample()[:n]:
        status = checks[i]
        path = DIR / f"{i}.csv"
        entry = dict(
            id=i,
            axis=ori,
            source=hashlib.sha256(path.read_bytes()).hexdigest()
            if path.exists()
            else "-",
        )
        if status == "matched":
            r = good[i]
            p = DIR / f"{i}.png"
            entry.update(reference=r["ref"], reordered=r["reordered"])
            if not p.exists():
                status = "image missing"
            else:
                sha = hashlib.sha256(p.read_bytes()).hexdigest()
                entry["image"] = sha
                try:
                    with Image.open(p) as im:
                        status = check_pixels(
                            im, json.loads(ann.read(r["ref"]))["models"][0]
                        )
                except (IndexError, ValueError, OSError):
                    status = "image decode or color"
                if status == "pass":
                    if sha in seen:
                        status = "duplicate image"
                    else:
                        seen.add(sha)
                        accepted.append(r)
        entry["status"] = status
        audit_rows.append(entry)
    # Hash assignment by source table, not by variant.
    for r in accepted:
        r["split"] = "check" if int(r["hash"][:8], 16) % 4 == 0 else "fit"
    groups = {r["id"]: r["split"] for r in accepted}
    for row in audit_rows:
        if row["id"] in groups:
            row["split"] = groups[row["id"]]
    (WORK / "accepted.json").write_text(json.dumps(accepted))
    (OUT / "integrity.json").write_text(json.dumps(audit_rows, indent=1))
    print(
        Counter(r["status"] for r in audit_rows),
        Counter((r["orientation"], r["split"]) for r in accepted),
    )


if __name__ == "__main__":
    finish(int(sys.argv[1]))
