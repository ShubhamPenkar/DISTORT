# OCR recovery pilot

The [eligibility inventory](eligibility.md) was frozen before this change in commit 2493378. Misviz validation informed development. **Pew 42 is in-sample development data** because matching was adjusted after review. Neither cohort measures independent performance. No Misviz test data were accessed.

| Printed-label geometric fit coverage | Before | After |
|---|---:|---:|
| Misviz, eligible |20/60 (33.3%)|24/60 (40.0%)|
| Misviz, any printed bar values |20/72 (27.8%)|24/72 (33.3%)|
| Misviz, full validation cohort |20/112 (17.9%)|24/112 (21.4%)|
| Pew 42, development |27/42 (64.3%)|32/42 (76.2%)|

Of the 88 Misviz charts without a fit after recovery, 40 lack printed bar values, 12 have noncomparable or insufficient labels, and 36 are eligible failures. The latter include segmentation, matching and regression failures. For example 120 has merged temperatures but no detected group, 158 had conflicting OCR retries, 1768 recovered a merged label but did not yield a usable fit, and 515 has too little value spread. An eligible fit can cover a subset and does not imply the values are correct. Row 2545 uses five measured bars.

## What changed

We prioritized validation gaps with detectable bars and neighboring printed labels. Only retry if there is no existing fit. Use the same RapidOCR recognizer on enlarged grayscale and binary crops located from the median position and size of neighboring labels. Require identical text from both passes and the existing numeric parser using the better score. Remove thin border-connected horizontal strokes from retry crops. These can resemble minus signs, so the fallback is intended for positive series and remains provisional. Split merged digits only if the separately recognized parts concatenate to the original text. Handle repeated decimal commas with one or two decimal places, preserving thousands separators. Convert mixed million and billion suffixes for one currency to millions.

| New fits | Evidence |
|---|---|
| Misviz 2125 | Grid line had been read as a trailing dash after 273596. |
| Misviz 2344 | Recovered short-bar labels 6 and 7. |
| Misviz 2292 | Seven comma-decimal values including 6,78 were parsed consistently. |
| Misviz 2545 | Reconciled dollar amounts reported in billions and millions. |
| Pew P03, P30, P31, P35 | Re-read missing small labels. |
| Pew P41 | Separated 335311 into 335 and 311 using two bar-aligned crops. |

All nine new groups were checked through the app's C audit function. Retry matches are low confidence and cannot generate corrected charts. B stays axis-only. The lie factor is suppressed if the smallest measured value is nonpositive or at most 1% of the largest, including mixed signs. This guard applies to measured values and cannot discover a sign that OCR missed.

## Decision impact

The frozen [settings](noise-thresholds.json) remain R² ≥ 0.98, offset ≥ 12 px and ≥ 1% of the longest bar. All prior fits were retained. No previously ineligible chart produced a fit. Geometry, B and C flags were identical image by image. B still had 13 true and one false positive on Misviz, C had 15 true and two false positives. Pew false alarms were 0/27 and 0/32 among fitted cases (two-sided Wilson 95% upper endpoints 12.46% and 10.72%). These are descriptive in-sample results. Ten Pew cases remain unresolved.

Run **python ocr_replay.py** after [matching replay](matching.md) with cached sources and OCR. The [per-image log](ocr-replay.json) records fit status, retries and decisions. The eligibility ledger is used only for reporting. The extractor receives no image ID, annotation or benchmark label.
