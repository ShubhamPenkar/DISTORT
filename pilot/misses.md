# Remaining truncation misses · validation pilot

Both configurations saw the same 112 pinned validation images, including 22 positives. Rows use the [original image identifiers](errors.md). C includes B. A review without a flag counts as a miss on positives.

| Row | B before | C before | Primary diagnosis | Reachable with fixed rules? |
|---|---|---|---|---|
|7|Miss|Miss|No numerical axis or direct heights. Percentages label reductions relative to a reference bar.|No. Inferring levels would require a different semantic rule.|
|48|Miss|Hit|No numerical axis. Printed 208m, 198m and 194m support the existing C fit.|Already recovered by C. B requires ticks.|
|120|Miss|Miss|No ticks. OCR joins temperatures and color segmentation merges bars.|Extraction can improve but a manual ten-bar check still misses the fit cutoff. No detector change.|
|158|Miss|Miss|Horizontal origin 70% is visible and read, but there is only one tick. An obstruction turns a tip label into 73.4.1%.|Yes for C. One malformed label can be omitted before fitting without guessing its value. B still lacks a tick sequence.|
|258|Miss|Miss|Two scales appear to start at zero. OCR missed the zeroes, but the fitted origin lies inside the image.|Disputed positive and dual axes. Correct reading would not justify a flag. Keep the benchmark label pending independent adjudication.|
|1535|Miss|Hit|No numerical axis. Printed scores and horizontal color separation support the existing C fit.|Already recovered by C. No extra B evidence.|
|1635|Miss|Miss|No ticks and only 48% and 51% on two bars.|No. A two-point line cannot check linearity.|
|1720|Miss|Miss|No ticks and only two salaries. The third amount is a difference callout.|No. Recovering both bar lengths would still leave two data values.|
|1735|Miss|Miss|No ticks. All 11 printed durations already matched. Fit R² = 0.9732.|No clear extraction defect. Below 0.98 even after correcting the earlier jersey-number error.|

The dot plot 2325 is a false positive. The single stack 465 is also flagged. Neither belongs in this missed-positive audit. An OCR mistake alone does not make a positive recoverable.

## Diagnostic checks

For 120 I read the displayed values as 80, 83, 84, 79, 71, 62, 60, 58, 54 and 56. Approximate heights in source pixels were 129, 128, 140, 144, 74, 61, 48, 25, 21 and 33. Their illustrative least-squares R² is 0.952. Perspective and image quality make this approximate. No manual values were supplied to scoring. A crop, discarded bars or chosen subset could make the fit look better but would change the question.

The only new [extraction path](../partial_labels.py) applies to C on unresolved axes after existing fits fail. A unique horizontal group must have a single numeric-looking token aligned with every detected right tip. Exactly one must be unreadable, with compatible unit. Omit it before regression. A valid numeric outlier cannot be removed. No subset search or guessed digits. Partial evidence always stays low confidence, with reconstruction disabled.

For 158 the uppermost bar is obscured and outside the detected group. Of six detected bars, five usable labels remain. Lengths 190, 58, 31, 29 and 22 px match 76.13%, 71.89%, 71.02%, 71% and 70.73%. Estimated origin 70.038%, R² 0.99993. This case motivated the change and cannot independently validate it.

## Before and after

| Configuration | TN | FP | FN | TP | Recall | Precision |
|---|---:|---:|---:|---:|---:|---:|
| B before and after |89|1|9|13|59.1%|92.9%|
| C before |88|2|7|15|68.2%|88.2%|
| C candidate |88|2|6|16|72.7%|88.9%|

Only 158 changed. C gained 4.5 percentage points of recall (1/22). No additional alarms appeared on the 42 in-sample Pew development negatives. No threshold or source label changed. These are repeated validation measurements, not independent evidence of generalization. Run **python freeze_replay.py** for the [paired decisions](freeze-replay.json), then **python flag_evidence.py** for [intervals](evidence.md). No test records are loaded.
