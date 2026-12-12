# Printed-value extraction pilot

The [fallback](../recovery.py) runs when ordinary bar measurement returns no group. For vertical charts it looks for a unique shared row of same-unit numbers above the bars. For horizontal charts it checks individual RGB planes for bright rectangular regions with similar heights, a shared left edge and one nearby label per tip. Competing complete label assignments are rejected. The app identifies experimental matches and includes the method in the audit JSON. Check the outlines and labels manually. Detected groups can cover only a subset.

## Misviz validation

These checks were developed after inspecting validation errors. All 112 validation images were retained (22 positive, 90 negative). Thresholds stayed at [the synthetic settings](thresholds.json). The previous synthetic estimates describe the earlier extractor. No new independent evaluation was performed.

| Decision rule | TN | FP | FN | TP | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Both axes only |89|1|9|13|92.9%|59.1%|
| Previous combined |87|3|8|14|82.4%|63.6%|
| Combined with recovery |86|4|7|15|78.9%|68.2%|

The updated app shows exploratory warnings. Prefer both axes alone for high-precision screening. One additional hit cost one extra false alarm. The four groups below are candidate measurements, with no independent pixel ground truth.

| ID | What changed |
|---|---|
|682|Five horizontal bars recovered. R² 0.9801 falls below the threshold.|
|1535|Color separation recovered 728, 382 and 363 px for 387851, 298659 and 293897. The implied origin around 200333 triggered a true positive.|
|1595|Nine of twelve horizontal bars recovered. The 8.20 px offset is only 1.31% of the longest detected bar but clears the frozen thresholds. This is a false positive.|
|1735|A shared row assigns 2.92 to the sixth bar instead of jersey number 27. All eleven values now match. R² 0.9732 still fails the cutoff.|

OCR merging on 120 and insufficient distinct values on 1635 and 1720 remain unresolved. No attempt was made to infer missing digits or fit two-point lines.

Run **python rule_replay.py** with the cached validation images and OCR. Compare the [new measurements](extraction-replay.json) to the [frozen previous replay](operating-replay.json). The [earlier report](operating.md) documents the original failure analysis.
