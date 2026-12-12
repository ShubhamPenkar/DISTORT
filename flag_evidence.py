"""Log evidence for all validation warnings. No images are exported."""

from audit_view import audit, annotated
from uncertainty import interval_text, factor
from ocr_replay import engine
from benchmark import ROOT
from pathlib import Path
from PIL import Image
import json, hashlib

P = Path(__file__).parent / "pilot"
if __name__ == "__main__":
    hashes = json.loads((P / "cohort.json").read_text())
    out = []
    for row in json.loads((P / "freeze-replay.json").read_text())["validation"]:
        if not row["C"]:
            continue
        i = row["id"]
        assert str(i) in hashes
        path = ROOT / f"{i}.img"
        d = json.loads(path.with_suffix(".json").read_text())
        assert (
            hashlib.sha256(path.read_bytes()).hexdigest()
            == hashes[str(i)]
            == d["sha256"]
        )
        with Image.open(path) as im:
            a = audit(im, d, True, engine=engine)
            assert a["status"].endswith("flag") and annotated(im, a)
        a["rounding_only"] = factor(a["group"], endpoint_px=0)
        old = a["rounding_only"]
        if old["value"] is not None and not a["blocked"] and not old["wide"] and not old["includes_one"]:
            old["confidence"] = "Moderate"
        out.append(dict(row=i, **a))
        print(i, a["lie_factor"]["value"], a["blocked"], flush=True)
    (P / "flag-evidence.json").write_text(json.dumps(out, indent=1))

    lines = [
        "# Evidence on Misviz validation warnings",
        "",
        "B is the default. C adds geometry when axes are unresolved. This table covers every C warning, including all B warnings. These are exploratory measurements on validation. See [decision metrics](misses.md) and [raw measurements](flag-evidence.json).",
        "",
        "For a reproducible pair, take the smallest measured data value as reference and the largest as comparison. Break ties by first occurrence. The lie factor is |(L2/L1 − 1) / (V2/V1 − 1)|. Each displayed value is varied by half its last printed unit. Combined bounds add ±2 px per endpoint. See [interval method](rounding.md) for tick estimates and edge cases. The app reports reversed direction separately. A factor of 1 means proportional change. This describes the chosen pair and does not measure perceived harm or intent. Selecting a different pair can change the result.",
        "",
        "See the [case-by-case confidence audit](matching.md). Moderate confidence requires the redraw checks and a finite interval excluding 1 with width at most 25% of the point estimate. Low includes partial groups, estimates based on the axis itself, and uncertain matches. These are evidence labels, not probabilities. The fallback for thin bars or a panel uses the detected tick scale and is restricted to measurement. Chart 42 covers a subset, 1461 covers the left panel, and 1697 covers a subset of grouped bars. Verify these manually. Chart 1694 reverses direction.",
        "",
        "| Row | Rule | Bars | Visual change | Data change | Rounding only | Combined | Confidence | Reconstruction |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for row in out:
        f = row["lie_factor"]
        rule = "C only" if row["status"] == "geometry flag" else "B + C"
        if f["value"] is None:
            values = "— | — | — | — | —"
        else:
            values = f"{f['pair'][0]} to {f['pair'][1]} | {f['visual_pct']:+.2f}% | {f['data_pct']:+.2f}% | {interval_text(row['rounding_only'])} | {interval_text(f)}"
        reason = row["blocked"] or "Requires complete-series confirmation"
        lines.append(
            f"| {row['row']} | {rule} | {values} | {f['confidence']} | {reason} |"
        )
    lines.extend(
        [
            "",
            "Chart 158 compares 22 and 190 px. Allowing 18–26 and 186–194 px widens the interval from 99.83–100.22× to 80.44–128.32×. Its partial match already warranted low confidence. Only 48 changes confidence, from moderate to low because the combined width exceeds 25%. Of 18 warnings, 15 are low, 1652 is moderate and two lack a factor.\n\n465 is a single stacked column. 2325 is a paired dot plot. Neither has two comparable bars. The overlay shows only measurable evidence. No numerical factor is assigned.",
            "",
            "## Reading an overlay",
            "",
            "Gold lines measure bar lengths. Green shows the median bar base, pink shows fitted zero. Coordinates use source pixels from the top left. When zero lies beyond the image, the dashed edge marker gives direction and the lower scale strip shows true relative spacing against the white image span. The image itself is never stretched to bring zero into view.",
            "",
            "## Reconstruction gate",
            "",
            "The [app](../app.py) requires a single series with a distinct OCR token for each bar, matching units, at least three distinct values, OCR scores ≥0.90, positive slope and R² ≥0.999. Unexplained numeric tokens, a larger competing group or inconsistent tick calibration block redraw. This stricter display gate does not change the detector. Users must confirm every bar exactly once because OCR can miss a bar and its label together. Manual, edited, axis-derived and partial measurements remain evidence only. Zero-based bars use source order and OCR units where read. Category names are not inferred.",
            "",
            "Reproduce with **python flag_evidence.py** after the [candidate replay](misses.md). Publisher images stay local.",
        ]
    )
    (P / "evidence.md").write_text("\n".join(lines) + "\n", encoding="utf8")
