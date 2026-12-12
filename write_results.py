"""Regenerate human-readable tables with all confusion counts and intervals."""

import json
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parent / "pilot"
s = json.loads((P / "statistics.json").read_text())
names = {
    "tick": "Lowest tick",
    "pilot": "Pilot SVM",
    "scaled": "Scaled SVM",
    "tick+pilot": "Lowest tick → pilot",
    "tick+scaled": "Lowest tick → scaled",
    "existing": "Existing OCR",
    "existing+pilot": "Existing OCR → pilot",
    "existing+scaled": "Existing OCR → scaled",
}
cohorts = {
    "misviz": "Misviz validation",
    "original": "Original six-table holdout",
    "extra": "Additional 160-table holdout",
}


def fmt(result):
    return "{:.1f} [{:.1f}, {:.1f}]".format(
        *(100 * result[k] for k in ("point", "low", "high"))
    )


def estimates(methods, fields):
    text = (
        "| Method | "
        + " | ".join(f.replace("_", " ") for f in fields)
        + " |\n"
        + "|---" * (len(fields) + 1)
        + "|\n"
    )
    for k, v in methods.items():
        text += (
            "| "
            + names[k]
            + " | "
            + " | ".join(
                fmt(v["metrics"][f]) if f in v["metrics"] else "—" for f in fields
            )
            + " |\n"
        )
    return text + "\n"


out = """# Pilot results · confusion counts and uncertainty

[Study design](README.md) · [Raw predictions](predictions.json) · [Unrounded statistics](statistics.json)

**[Candidate replay](misses.md)** · B remained at 13/22 recall. C moved from 15/22 to 16/22 after a partial extraction on 158. This validation-informed change left false positives unchanged. [Combined measurement bounds](evidence.md) and [pre-registration](freeze.md).

**[OCR recovery](ocr.md)** · Eligible Misviz validation coverage rose from 20/60 to 24/60. Pew 42 is a development set. Both the 0/27 and 0/32 fitted false-positive estimates are in-sample. No warning decisions changed.

**[Matching pilot](matching.md)** · B recorded 89 TN, 1 FP, 9 FN and 13 TP. C recorded 88 TN, 2 FP, 7 FN and 15 TP. Matching development used the Pew diagnostics. Treat those results as exploratory.

**[Synthetic calibration and operating points](operating.md)** · The earlier combined pilot on the same validation images yielded 87 TN, 3 FP, 8 FN and 14 TP. The horizontal guard used validation. Geometry thresholds were selected on synthetic fit tables only.

**[Earlier rule pilot](horizontal.md)** on the same 112 images yielded 86 TN, 4 FP, 8 FN and 14 TP. Both horizontal ticks and printed-value geometry were developed on validation. The historical comparisons below remain frozen.

**Five validation-informed rule changes** covered inverted axes, horizontal ticks, the printed-value fallback, the four-tick horizontal guard and the partial-label fallback developed on chart 158. Subsequent extraction changes also used validation errors. [Noisy calibration and replay](noise.md) used synthetic data for threshold selection. The same validation set cannot provide an independent estimate.

**Validation selection warning.** Six method comparisons were made on this same validation cohort (rule, classifier and hybrid for each of two training sizes, with the rule shared). The table also includes the alternative OCR convention and its cascades. The best validation scores are optimistic after method selection. These intervals do not correct for multiple comparisons or inspection of errors. This is not an independent test result.

[Review of the 13 missed charts](errors.md) · [Next evaluation plan](evaluation-plan.md)

The positive class is axis truncation. Confusion matrices are flattened in row-major order, **[[TN, FP], [FN, TP]]**. Rows are actual classes (negative first), columns are predicted classes (negative first). Brackets contain percentile 95% intervals from 10,000 paired bootstrap draws. Internal draws sample tables with all variants together. Misviz draws sample images. All estimates below are percentages. Arrow means use the SVM only when the indicated rule cannot decide.

"""
for key, title in cohorts.items():
    d = s["cohorts"][key]
    out += f"## {title}\n\n{d['n']} images · {d['positive']} positives · {d['negative']} negatives · {d['groups']} resampling units.\n\n"
    rows = d["methods"]
    if key == "misviz":
        rows = {k: rows[k] for k in names}
    out += "| Method | TN | FP | FN | TP |\n|---|---:|---:|---:|---:|\n"
    for k, v in rows.items():
        out += "| " + names[k] + " | " + " | ".join(map(str, sum(v["cm"], []))) + " |\n"
    out += (
        "\n"
        + estimates(rows, ["precision", "recall", "F1"])
        + estimates(rows, ["specificity", "balanced_accuracy", "accuracy"])
    )
    out += estimates(
        {k: v for k, v in rows.items() if k in ("pilot", "scaled")},
        ["average_precision"],
    )
out += """Average precision uses continuous classifier margins. Rules and cascades only issue binary decisions. Undefined draws are omitted per metric (eight for the pilot SVM's Misviz precision). The existing OCR rule had zero observed false positives. Its 100–100 bootstrap precision interval reflects resampling those same cases, not certainty on future charts.

## Paired changes and transfer gaps

Percentage points, with 95% intervals. Changes are scaled minus pilot. A positive gap is internal minus Misviz. Gap change is the change in that difference. Internal and external draws are independent of one another, paired across models within each cohort.

| Contrast | F1 | Recall | Balanced accuracy |
|---|---|---|---|
"""
for k, r in s["contrasts"].items():
    out += (
        "| "
        + k
        + " | "
        + " | ".join(fmt(r[f]) for f in ["F1", "recall", "balanced_accuracy"])
        + " |\n"
    )
(P / "results.md").write_text(out, encoding="utf8")
audit = json.loads((P / "integrity.json").read_text())
reasons = {
    "CSV unavailable": "CSV absent after retrieval attempts",
    "CSV encoding": "Unable to parse the text or CSV",
    "CSV structure": "Expected two columns throughout",
    "row count": "Outside 2–30 data rows",
    "blank category or unit": "Missing normalized category or measure header",
    "duplicate category": "Category key not unique after normalization",
    "non-numeric": "Missing, unparseable or nonfinite value",
    "mixed units": "Mixed percent and plain numeric notation",
    "nonpositive or constant": "Not eligible for all three positive cuts or no variation",
    "no reference": "No ChartQA training table keyed by the same measure header and category set",
    "ambiguous reference": "Multiple candidate references. Values were not used to break ties",
    "orientation": "ChartQA type disagrees with Chart-to-Text bar or column metadata",
    "annotation structure": "Expected one annotated bar series",
    "annotation lengths": "Category, value, box or color count differs from row count",
    "annotation category": "Annotation labels do not form the expected one-to-one set",
    "annotation value": "At least one category has a conflicting or unreadable value or percent unit",
    "duplicate table": "Same normalized category–value mapping as a prior candidate or pilot source",
    "image missing": "No screenshot available",
    "image decode or color": "Screenshot decoding or sample parsing failed",
    "bar bounds": "Nonpositive bounding box or box outside screenshot",
    "color format": "Unsupported reference color encoding",
    "bar pixel": "A bar center differs from the reference by more than 25 in a color channel",
    "duplicate image": "Same image hash as a pilot or previously accepted image",
    "pass": "All applicable checks passed",
}
assert all(a["status"] in reasons for a in audit)
txt = """# Pilot source review

[Selection bias and acceptance profile](selection.md)

Each record has one outcome. Failure counts are first exits in the order shown. A rejection can reflect a missing reference or a conservative filter, not a bad source. Only unique category-key matches proceed to screenshot checks. Downloaded files cached for exploration do not change the screening denominator.

| First outcome | Horizontal | Vertical | Total | Definition |
|---|---:|---:|---:|---|
"""
counts = Counter((r["status"], r["axis"]) for r in audit)
for status, reason in reasons.items():
    h, v = [counts[status, k] for k in ("bar", "column")]
    txt += f"| {status} | {h} | {v} | {h + v} | {reason} |\n"
txt += "\n[Source IDs, hashes, outcomes and passing splits](integrity.json) · [Methods](README.md)\n"
(P / "screening.md").write_text(txt, encoding="utf8")
