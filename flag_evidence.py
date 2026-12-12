"""Log evidence for all validation warnings. No images are exported."""

from audit_view import audit, annotated
from benchmark import ROOT
from pathlib import Path
from PIL import Image
import json, hashlib

P = Path(__file__).parent / "pilot"
if __name__ == "__main__":
    hashes = json.loads((P / "cohort.json").read_text())
    out = []
    for row in json.loads((P / "noise-replay.json").read_text())["validation"]:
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
            a = audit(im, d, True)
            assert a["status"].endswith("flag") and annotated(im, a)
        out.append(dict(row=i, **a))
        print(i, a["lie_factor"]["value"], a["blocked"], flush=True)
    (P / "flag-evidence.json").write_text(json.dumps(out, indent=1))

    lines = [
        "# Evidence on Misviz validation warnings",
        "",
        "B is the default. C adds geometry when axes are unresolved. This table covers every C warning, including all B warnings. These are exploratory measurements on validation. See [decision metrics](noise.md) and [raw measurements](flag-evidence.json).",
        "",
        "For a reproducible pair, take the smallest measured data value as reference and the largest as comparison. Break ties by first occurrence. The lie factor is |(L2/L1 − 1) / (V2/V1 − 1)|. The app withholds the factor for mixed signs, nonpositive references or a smallest value at most 1% of the largest. This scale-invariant display guard avoids unstable relative effects and leaves detection unchanged. The app reports reversed direction separately. A factor of 1 means proportional change. This describes the chosen pair and does not measure perceived harm or intent. Selecting a different pair can change the result.",
        "",
        "See the [case-by-case confidence audit](matching.md). Moderate confidence requires the redraw checks and at least 1% data change. Low includes partial groups, estimates based on the axis itself, and uncertain matches. These are evidence labels, not probabilities. The fallback for thin bars or a panel uses the detected tick scale and is restricted to measurement. Chart 42 covers a subset, 1461 covers the left panel, and 1697 covers a subset of grouped bars. Verify these manually. Chart 1694 reverses direction.",
        "",
        "| Row | Rule | Bars | Visual change | Data change | Factor | Confidence | Reconstruction |",
        "|---|---|---|---:|---:|---:|---|---|",
    ]
    for row in out:
        f = row["lie_factor"]
        rule = "C only" if row["status"] == "geometry flag" else "B + C"
        if f["value"] is None:
            values = "— | — | — | —"
        else:
            values = f"{f['pair'][0]} to {f['pair'][1]} | {f['visual_pct']:+.2f}% | {f['data_pct']:+.2f}% | {f['value']:.2f}×"
        reason = row["blocked"] or "Requires complete-series confirmation"
        lines.append(
            f"| {row['row']} | {rule} | {values} | {f['confidence']} | {reason} |"
        )
    lines.extend(
        [
            "",
            "465 is a single stacked column. 2325 is a paired dot plot. Neither has two comparable bars. The overlay shows only measurable evidence. No numerical factor is assigned.",
            "",
            "## Reading an overlay",
            "",
            "Gold lines measure bar lengths. Green shows the median bar base, pink shows fitted zero. Coordinates use source pixels from the top left. When zero lies beyond the image, the dashed edge marker gives direction and the lower scale strip shows true relative spacing against the white image span. The image itself is never stretched to bring zero into view.",
            "",
            "## Reconstruction gate",
            "",
            "The [app](../app.py) requires a single series with a distinct OCR token for each bar, matching units, at least three distinct values, OCR scores ≥0.90, positive slope and R² ≥0.999. Unexplained numeric tokens, a larger competing group or inconsistent tick calibration block redraw. This stricter display gate does not change the detector. Users must confirm every bar exactly once because OCR can miss a bar and its label together. Manual, edited, axis-derived and partial measurements remain evidence only. Zero-based bars use source order and OCR units where read. Category names are not inferred.",
            "",
            "Reproduce with **python flag_evidence.py** after the [frozen replay](noise.md). Publisher images stay local.",
        ]
    )
    (P / "evidence.md").write_text("\n".join(lines) + "\n", encoding="utf8")
