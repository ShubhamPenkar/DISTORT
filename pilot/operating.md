# Operating points for truncation review

## Horizontal false alarms

I inspected the published images and OCR coordinates for all three false positives in the [previous pilot](horizontal.md). Coordinates are in source pixels.

| ID | Why the prior horizontal fit fired | Revised decision |
|---|---|---|
|1569|Three adjacent vertical charts have top ticks 60%, 80%, 100% at x = 48, 441, 850 and y = 106–108. They form a plausible row despite belonging to different scales. Each panel has a zero at the bottom.|Review|
|1723|In the last medal-table row the rank 5 and counts 8 and 10 at x = 88, 490, 763 and y = 1147–1151 fit a rising line. The other count 2 and total 20 were outliers. Extrapolating the selected subset put zero off the left edge.|Review|
|2325|A paired dot plot of ownership and renting has nine real ticks from 30% to 70%. The fit correctly extrapolates zero outside the image. Dots encode positions without a shared bar base. Treating this as a bar-length warning is a scope error.|Still flagged|

The shared failure is a minimal three-point fit among many annotations. Require at least four distinct inliers to **flag** a horizontal scale. This can miss genuine three-tick axes and cannot guarantee that a sequence is an axis. No change to zero detection. No image exceptions or exclusions. The guard was developed on validation. Its benefit remains exploratory.

## Where the other five printed-value cases stopped

Only 48 of the six printed-value cases reached a valid fit. These observations use cached OCR, the [bar extractor](../geometry.py) and the [printed-label matcher](../printed.py).

| ID | First obstacle | Evidence |
|---|---|---|
|120|OCR segmentation|Ten temperatures became four tokens 80838479, 716260, 5854 and 56. No repeated bar group was detected either.|
|1535|Bar detection before matching|OCR recovered 387851, 298659 and 293897. Neither color nor contrast grouping returned a bar set.|
|1635|Too few distinct values|48% and 51% matched lengths 86 and 263 px. Two points cannot check linearity.|
|1720|Bar detection before matching, also insufficient values|No group in either pass. OCR read $31,853 and $37,208. The $5,355 difference is a callout. Even perfect matching leaves only two values.|
|1735|Wrong value-to-bar match|All 11 labels were read. The strip matcher picked jersey number 27 instead of 2.92 for bar six (428 px). The fitted slope was −0.508 px/unit, rejected before R². Manually replacing that one value would give R² 0.9732. This counterfactual was excluded from scoring.|

None of these five was lost at the R² or offset cutoffs. Lowering those thresholds alone cannot recover them.

## Synthetic calibration

The [calibration script](../calibrate.py) uses only 721 accepted Statista tables with distinct source hashes and their fixed fit/check assignments. For each, render the first theme in its original orientation, once with a zero baseline and once each at 35%, 70% and 90% of the minimum value. This gives 2,884 images. No other distortions enter the comparison.

The renderer prints axis labels but omits bar values. Supply numeric tokens at the known bar endpoints (six decimal places, twelve for tiny values) with perfect confidence. Detect bars and measure lengths from actual pixels, then run the same matching and regression. This tests geometry conditional on supplied labels. It bypasses OCR, label placement variability and distracting numbers. Unusable fits count as no flag. Precision reflects the deliberately high 75% positive share.

On 561 fit tables maximize recall under an empirical control false-positive rate ≤2%. Break ties by fewer false alarms then higher R², pixel and relative cutoffs in that order. Search 216 combinations. The [frozen choice](thresholds.json) requires **R² ≥ 0.999, offset ≥ 2 px and offset ≥ 0.5% of the longest matched bar**. Keep the prior fit eligibility and implied-origin checks. Freeze before scoring 160 separate check tables. See [all grid scores](calibration.json).

| Synthetic split | Fits / images | TN | FP | FN | TP | Precision | Recall | Control FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Fit|2055 / 2244|558|3|182|1501|99.8%|89.2%|0.53%|
|Check|593 / 640|160|0|46|434|100%|90.4%|0%|

Zero observed errors among 160 controls still allows a 95% Wilson upper bound of 2.34%. The 2% target is an empirical selection criterion. These data cannot establish a population guarantee.

## Misviz validation pilot

All 112 images retained, 22 positive and 90 negative. Review counts as no flag. Matrices use actual negative then positive rows and predicted negative then positive columns. Vertical includes the inverted rule. Geometry runs as a fallback only for unresolved axes in C. Its standalone row shows the same frozen cutoffs without axis gating.

| Operating point | Matrix [[TN, FP], [FN, TP]] | Precision | Recall |
|---|---|---:|---:|
|A · Vertical only|[[90, 0], [12, 10]]|100%|45.5%|
|B · Vertical + horizontal|[[89, 1], [9, 13]]|92.9%|59.1%|
|C · Both axes + geometry|[[87, 3], [8, 14]]|82.4%|63.6%|
|Geometry alone|[[88, 2], [16, 6]]|75.0%|27.3%|

B adds hits 42, 1003 and 1697 and false alarm 2325. C adds hit 48 and false alarms 375 and 2073. The latter clears the lower offsets with just 2.85 px (0.79%) despite R² above 0.99999. No post-replay retuning. The [prior cascade](horizontal.md) had four false alarms. Two disappeared with the horizontal guard and one new one appeared with calibration.

**Use B for review triage** if a false misleading claim costs more than a miss. On this sample moving from B to C trades two false alarms for one recovered case. If one false alarm costs more than three misses, A has lower observed cost than B. The app still displays C as exploratory evidence. Verify flags manually before making claims.

These are repeated comparisons on validation. Earlier rule design and the horizontal guard used validation, so scores may be optimistic even with synthetic threshold selection. Misviz test stayed untouched.

For reproduction run **python calibrate.py** after [source preparation](README.md), then **python rule_replay.py** with cached validation images and OCR. Compare [per-image decisions](operating-replay.json) with the [previous replay](rule-replay.json).
