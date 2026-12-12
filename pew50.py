"""Draw once, no replacements. Do not load detector code or labels."""

from pathlib import Path
import csv, random, json, base64, hashlib

P = Path(__file__).resolve().parent


def select():
    raw = json.loads((P / "pilot/overlap.json").read_text())
    candidates = sorted(
        [r for r in raw["candidates"] if not any(r[k] for k in raw["pew"]["signals"])],
        key=lambda r: r["pew_id"],
    )
    assert len(candidates) == 732
    return random.Random(20261216).sample(candidates, 50)


if __name__ == "__main__":
    sample = select()
    manifest = []
    images = []
    for j, r in enumerate(sample, 1):
        sid = f"P{j:02}"
        b = (
            P.parent / "work" / "pew_screen" / "imgs" / f"{r['pew_id']}.png"
        ).read_bytes()
        assert hashlib.sha256(b).hexdigest() == r["sha256"]
        manifest.append(
            dict(code=sid, pew_id=r["pew_id"], sha256=r["sha256"], article=r["article"])
        )
        images.append("data:image/png;base64," + base64.b64encode(b).decode())
    (P / "pilot/pew50.json").write_text(json.dumps(manifest, indent=1))
    target = P / "Pew50.html"
    target.write_text(
        (P / "review_template.html")
        .read_text(encoding="utf8")
        .replace("/*IMAGES*/[]", json.dumps(images)),
        encoding="utf8",
    )
    sheet = P / "Pew50-blank.csv"
    if not sheet.exists():
        with sheet.open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow(["code", "starts_at_zero", "note"])
            w.writerows([r["code"], "", ""] for r in manifest)
    print(len(images), len(set(r["article"] for r in manifest)), target.stat().st_size)
