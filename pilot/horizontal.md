# Truncation pilot on Misviz validation

Both new rules were developed on this validation set after inspecting misses. Scores are optimistic. The Misviz test set remained untouched. These 112 images include 22 truncated and 90 negative examples. Review counts as no flag. Rows below give the confusion matrix in TN, FP, FN, TP order.

| Rule | TN | FP | FN | TP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Previous vertical including inverted |90|0|12|10|100%|45.5%|62.5%|
| Plus horizontal |87|3|9|13|81.3%|59.1%|68.4%|
| Printed geometry alone |89|1|16|6|85.7%|27.3%|41.4%|
| Both additions in sequence |86|4|8|14|77.8%|63.6%|70.0%|

The [original 13 misses](errors.md) predate the inverted rule, which recovered 1694. Compared with the previous rule, the combined detector makes eight extra alerts. Four are correct. The number of errors stays at 12. Treat the new warnings as prompts for human review.

## What changed

On unresolved images the [horizontal check](../detector.py) searches near the top and bottom for at least three aligned, increasing numeric ticks spanning at least 22% of image width. It flags a positive scale whose extrapolated zero lies more than 2% of image width beyond the left edge. It skips bare four-digit years from 1800 to 2199 and treats an x suffix on short integers as a possible OCR percent sign. Category numbers can mimic a scale. Added hits were 42, 1003 and 1697. New false positives were 1569, 1723 and 2325.

The [printed-value check](../printed.py) uses OCR labels matched to measured bars. Fit pixel length L = aV + b by least squares with three or more distinct positive values, value spread at least 5% of maximum, length spread at least 20 px and positive slope. Flag only if R² ≥ 0.98, the extrapolated zero falls behind the bar base by at least **max(12 px, 20% of longest matched bar)** and the implied starting value −b/a lies strictly between zero and the smallest matched value. This exploratory cutoff requires both a close fit and a substantial offset. A tight fit cannot establish that OCR chose the right bars.

Across all 112 images, 16 yielded fits. Geometry alone caught 48, 299, 341, 1003, 1471 and 1652. Five were already flagged by axis checks. As a fallback only on unresolved axes it added **48** and one false positive, **375** (three matches, R² 0.99997, offset 27.7 px or 30.4%). A visible zero stops the cascade.

## Seven misses without a numerical tick sequence

Six have printed bar values. One produced a flag.

| Misviz ID | Printed evidence | Outcome |
|---|---|---|
|7|Only percentage reductions from a reference bar|No comparable series of absolute values|
|48|208m, 198m, 194m|Flagged. Three matches, R² 0.99993, implied start 184.94m, extrapolated offset 1,437 px. The narrow value range makes extrapolation sensitive.|
|120|Ten temperatures|OCR merges adjacent readings into strings such as 80838479. No reliable matches.|
|1535|387,851, 298,659 and 293,897|No reliable group of measured bars|
|1635|48% and 51%|Two points always fit a line|
|1720|$31,853 and $37,208|The $5,355 difference is a callout, leaving only two bars|
|1735|Eleven baseball figures including 3.13 and 2.78|Nearby jersey number 27 competes with 2.92 for the sixth bar. No qualifying fit.|

Run **python rule_replay.py** with the cached validation OCR and images. The [replay](../rule_replay.py) checks [cohort hashes](cohort.json) and records [per-image outcomes and fits](rule-replay.json). Historical [pilot estimates](results.md) use the earlier rules.
