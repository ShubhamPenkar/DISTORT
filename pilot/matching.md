# Printed-value coverage and confidence audit

[OCR recovery and eligible coverage](ocr.md)

**Pew 42 is a development set.** Matching was adjusted after inspecting its unresolved charts. The 0/27 fitted false-positive result is in-sample. Reserve all 50 pilot articles from independent evaluation.

## Results with fixed thresholds

Coverage means a usable positive-slope regression from printed values before applying warning cutoffs. It includes fits that fail the R² or offset tests. It excludes estimates derived from axis ticks. It measures extraction availability, not accuracy or the proportion flagged.

| Cohort | Before | After | Change |
|---|---:|---:|---:|
| Pew, no visible axis |17/42 (40.5%)|27/42 (64.3%)|+10 (+23.8 percentage points)|
| Misviz validation |20/112 (17.9%)|20/112 (17.9%)|0|

Pew geometric false positives among fitted provisional negatives were **0/17** initially (95% Wilson interval 0–18.43%) and **0/27** after matching (0–12.46%). For zero events the upper endpoint of the two-sided interval is z²/(n+z²), z = 1.959964. The 15 still unresolved are excluded from this rate. The intervals describe sampling uncertainty conditional on coverage. The same proportionality assumption informed the [review labels](evaluation-plan.md) and matching development used these images. This is a diagnostic only.

The [324-point synthetic grid](noise-calibration.json) brackets all three [frozen settings](noise-thresholds.json). R² 0.98 lies between 0.95 and 0.99, 12 px between 8 and 16, and 1% between 0.5% and 2%. No edge triggered an extension. Both passes use identical cached OCR and no changes to warning or fit thresholds. Geometry, B and C flags were unchanged image by image. Misviz B still has 13 TP and 1 FP, C has 15 TP and 2 FP.

## Why these charts failed

One primary diagnosis per image from inspecting images, OCR tokens, group selection and confidence gates. Multiple problems can coexist. Missing labels in the original are separated from OCR errors. Matching includes units, positioning and attribution of extra numbers. Low confidence can reflect an appropriate abstention even after correct extraction.

| Primary issue | Pew | Low-confidence Misviz | Total |
|---|---:|---:|---:|
| Matching |10|3|13|
| OCR |8|2|10|
| Bar detection or group selection |5|2|7|
| Too few printed values or too little spread |2|5|7|
| Tick fit conflicts with bar measurements |0|1|1|

### All 25 previously unresolved Pew charts

| Stage | IDs | Observation |
|---|---|---|
| Matching |P07, P18, P20, P40, P45|Only the first label declares %. The strict unit check dropped the series.|
| Matching |P13, P38, P50|Values printed inside bars away from the tips. P50 also uses a shared %.|
| Matching |P33|Start-aligned labels, shared % and a short bar with its label outside. No common anchor.|
| Matching |P19|Signed tokens were read. The positive-only matcher cannot use a leftward negative series.|
| OCR |P03, P04, P06, P30, P31, P35, P49|Missing individual numbers, including small bars. P04 has only two parsed values. P49 also has a competing text group.|
| OCR |P41|Two adjacent labels merged into 335311.|
| Bar detection |P11, P28, P32|Repeated text components outranked actual bars. P11 and P28 still had a complete smaller bar group.|
| Bar detection |P22, P44|No repeated group survived. P44 also lacks a third parsed value.|
| Too few or insufficient spread |P46, P10|P46 has only two source bars. P10 spans 15 px, below the 20 px requirement.|

### All 13 low-confidence Misviz factors

The [factor table](evidence.md) uses a single pair. Reference is the smallest measured value and comparison is the largest, with first occurrence breaking ties. The magnitude is |(L2/L1 − 1)/(V2/V1 − 1)|. Lengths and values correspond to those same bars. Direction reversal is recorded separately. It is not a range or a statement about unmeasured bars.

| Primary issue | IDs | Reason |
|---|---|---|
| Too few printed values |1, 1373, 1461, 1482, 1694|Bars lack individual value labels. Values come from ticks. 1461 uses the left panel only and 1694 is inverted.|
| Bar detection |42, 1697|Thin or grouped bars were only partially recovered with the evidence-only fallback. The values used are scale estimates.|
| Matching |299, 375, 1535|Category years, competing currencies and annotations, or a duplicated headline value respectively leave unassigned numeric text.|
| OCR |1003|One printed 94% reading scored 0.888, below the 0.90 redraw requirement.|
| OCR |1471|Eight values for ten bars. The confidence gate also detected disagreement with tick calibration.|
| Tick fit conflict |341|Three printed values were present but measured tips disagree with the axis model. The image alone does not isolate the cause.|

By first blocking gate, **7** lacked a directly matched series, **3** had unmatched numeric text, **2** had tick conflicts and **1** failed the OCR score check. The 13 low and two moderate factors are the 15 measurable warnings. A single stacked column (465) and a dot plot (2325) have no comparable pair.

## Matching change and verification

The [fallback](../recovery.py) checks horizontal groups only after ordinary measurement and prior recovery fail. It requires one distinct numeric token per row with a consistent start, middle or end position. It accepts the first token declaring % followed by bare values and marks that inference explicitly. Inferred units block reconstruction. Ambiguity across assignments, conflicting units, missing rows or reused tokens cause abstention. There is no subset search by R².

The ten newly fitted cases are P07, P11, P13, P18, P20, P28, P38, P40, P45 and P50. No previous fit was lost. Run **python matching_replay.py** with the [previous local inputs](noise.md) to verify cached hashes and replay both extractors. [Per-chart results](matching-replay.json) contain no images or review notes.

## B and C in the app

Previously B could show a factor and overlay from an unresolved axis even when the geometry warning was disabled. B now returns before printed-value analysis on any nonflag. A B flag shows the warning, an evidence overlay and the extreme-pair factor with confidence if available. Missing evidence gets a reason. Zero-visible and inconclusive cases show the original image and scale status only. The manual ruler remains independent. C opts into additional printed-value analysis and can warn on unresolved axes. Reconstruction still needs the existing completeness checks and confirmation. The [UI regression](../test_ui.py) exercises an axis warning and switches a synthetic no-axis warning B → C → B, checking warning, metrics and downloads.

[Independent evaluation plan](final-plan.md)
