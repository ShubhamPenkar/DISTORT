# Noise-aware geometric pilot

**Pew 42 is a development set.** Matching was adjusted after inspecting its unresolved charts. The 0/27 fitted false-positive result is in-sample. Reserve all 50 pilot articles from independent evaluation.

## Protocol

Only the 721 previously accepted source tables enter [calibration](../noise_calibrate.py). For every table render theme 0 at zero and at 35%, 70% and 90% of the minimum. Keep all four renders together. Seeds are deterministic from source hash and severity.

- Perturb the rasterized end by up to 3 px for bars longer than 10 px. Resample to 75% and back with Lanczos, then JPEG at quality 60, 75 or 90.
- Simulate bar-end OCR tokens from source values with a randomly chosen two to four significant digit target, retaining integer places. Move token centers up to 5 px per dimension. Drop 5% of tokens in expectation and substitute one digit in another 3%.
- These are assumed stress levels. The renderer does not draw bar numbers, so this simulates OCR outputs and runs actual pixel segmentation. It does not estimate the OCR engine's real error distribution.
- Search 324 combinations on the 561 fit tables. Maximize recall subject to ≤2% empirical control FPR. Break ties by fewer false alarms, then higher R², absolute and relative cutoffs in that order. Keep the positive-slope, spread and implied-origin requirements. Freeze before scoring the 160 held-out tables. No-fit cases are nonflags in every matrix.
- Compare the old and frozen decisions using exactly the same extracted fits. Use real OCR for the 42 Pew charts selected by the review notes and the [112 validation records](extraction-replay.json). Only the threshold predicate changes. Misviz test is excluded.

## Reproduction

After source preparation, run the commands below from the repository root. The local CSV and publisher assets are excluded. The final replay uses cached sufficient statistics and checks that every original flag is reproduced.

```sh
python pew_audit.py /path/to/pew50-review.csv
python noise_calibrate.py
python noise_replay.py
```

[Grid and split results](noise-calibration.json) · [Frozen settings](noise-thresholds.json) · [Real-chart decisions](noise-replay.json) · [Pew sampling limitations](evaluation-plan.md)

## Pew diagnostic

With the original extractor the geometric false-positive count was **0/17 fitted provisional negatives** (two-sided 95% Wilson interval 0–18.43%). Fit coverage was **17/42 (40.5%)**. The other 25 are unresolved. For 23, the extractor returned no matched group. P04 had only two values. P10 had four but the lengths spanned 15 px, below the 20 px minimum. A nonflag on these cases is not a verification of proportionality. The [review](evaluation-plan.md) itself relied on proportionality, so these data cannot independently validate that method.

The frozen noise-aware settings also produced **0/17 measurable false positives** with the same interval. See the [subsequent matching replay](matching.md). All 42 received review from B. No positive examples enter this diagnostic, so recall and precision are undefined.

## Frozen decision

R² ≥ 0.98, offset ≥ 12 pixels **and** ≥ 1% of longest bar. Each dimension is interior to the 324-point grid. The adjacent R² settings were 0.95 and 0.99, pixel settings 8 and 16, and relative settings 0.5% and 2%. No grid extension or retuning was triggered. These cutoffs were selected on synthetic fit only. No real-set adjustments.

| Misviz validation, n=112 | TN | FP | FN | TP | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Old geometry alone |87|3|15|7|70.0%|31.8%|
| Frozen geometry alone |89|1|15|7|87.5%|31.8%|
| B, both axes |89|1|9|13|92.9%|59.1%|
| C, previous fallback |86|4|7|15|78.9%|68.2%|
| C, frozen fallback |88|2|7|15|88.2%|68.2%|

**Product default B** includes vertical, inverted and horizontal ticks. It minimizes false warnings among B and C on this pilot. C is explicitly opt-in for greater recall. C adds two hits (48 and 1535) and one false alarm (375) beyond B's false alarm on 2325. Choosing B reflects a preference to avoid false accusations. It has lower observed cost if a false warning costs more than two misses. Both rules can abstain. These repeated validation comparisons are optimistic and cannot establish superiority on independent data.

| Noisy synthetic split | Fits / images | TN | FP | FN | TP | Precision | Recall | Control FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fit |1355 / 2244|551|10|814|869|98.86%|51.63%|1.78%|
| Held out |370 / 640|157|3|257|223|98.67%|46.46%|1.875%|

The empirical target was met on 160 held-out controls but three false alarms leave considerable uncertainty. Precision depends on the 75% synthetic positive fraction. The fall in recall compared with the clean pilot is consistent with extraction failures. This experiment changes multiple factors together and cannot isolate the cause.
