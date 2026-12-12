# Pilot results · confusion counts and uncertainty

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

## Misviz validation

112 images · 22 positives · 90 negatives · 112 resampling units.

| Method | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Lowest tick | 73 | 17 | 12 | 10 |
| Pilot SVM | 87 | 3 | 18 | 4 |
| Scaled SVM | 80 | 10 | 17 | 5 |
| Lowest tick → pilot | 72 | 18 | 11 | 11 |
| Lowest tick → scaled | 69 | 21 | 12 | 10 |
| Existing OCR | 90 | 0 | 13 | 9 |
| Existing OCR → pilot | 89 | 1 | 12 | 10 |
| Existing OCR → scaled | 83 | 7 | 13 | 9 |

| Method | precision | recall | F1 |
|---|---|---|---|
| Lowest tick | 37.0 [18.8, 56.5] | 45.5 [24.0, 66.7] | 40.8 [22.2, 57.6] |
| Pilot SVM | 57.1 [16.7, 100.0] | 18.2 [4.2, 36.0] | 27.6 [7.1, 48.3] |
| Scaled SVM | 33.3 [9.5, 58.8] | 22.7 [5.9, 41.7] | 27.0 [7.1, 45.5] |
| Lowest tick → pilot | 37.9 [20.0, 56.4] | 50.0 [28.6, 71.4] | 43.1 [24.5, 59.4] |
| Lowest tick → scaled | 32.3 [16.1, 50.0] | 45.5 [24.0, 66.7] | 37.7 [20.0, 54.0] |
| Existing OCR | 100.0 [100.0, 100.0] | 40.9 [20.0, 61.9] | 58.1 [33.3, 76.5] |
| Existing OCR → pilot | 90.9 [70.0, 100.0] | 45.5 [24.0, 66.7] | 60.6 [37.5, 78.3] |
| Existing OCR → scaled | 56.2 [30.8, 80.0] | 40.9 [20.0, 61.9] | 47.4 [25.0, 66.7] |

| Method | specificity | balanced accuracy | accuracy |
|---|---|---|---|
| Lowest tick | 81.1 [72.8, 88.8] | 63.3 [51.9, 74.8] | 74.1 [66.1, 82.1] |
| Pilot SVM | 96.7 [92.3, 100.0] | 57.4 [49.7, 66.2] | 81.2 [74.1, 88.4] |
| Scaled SVM | 88.9 [82.1, 94.8] | 55.8 [46.9, 65.7] | 75.9 [67.9, 83.0] |
| Lowest tick → pilot | 80.0 [71.6, 87.8] | 65.0 [53.4, 76.4] | 74.1 [66.1, 82.1] |
| Lowest tick → scaled | 76.7 [67.8, 85.0] | 61.1 [49.5, 72.6] | 70.5 [61.6, 78.6] |
| Existing OCR | 100.0 [100.0, 100.0] | 70.5 [60.0, 81.0] | 88.4 [82.1, 93.8] |
| Existing OCR → pilot | 98.9 [96.5, 100.0] | 72.2 [61.5, 82.8] | 88.4 [82.1, 93.8] |
| Existing OCR → scaled | 92.2 [86.3, 97.5] | 66.6 [55.8, 77.7] | 82.1 [75.0, 89.3] |

| Method | average precision |
|---|---|
| Pilot SVM | 38.5 [21.7, 56.9] |
| Scaled SVM | 32.1 [18.6, 52.9] |

## Original six-table holdout

153 images · 45 positives · 108 negatives · 6 resampling units.

| Method | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Pilot SVM | 81 | 27 | 6 | 39 |
| Scaled SVM | 105 | 3 | 1 | 44 |

| Method | precision | recall | F1 |
|---|---|---|---|
| Pilot SVM | 59.1 [41.4, 71.6] | 86.7 [60.0, 100.0] | 70.3 [51.9, 81.8] |
| Scaled SVM | 93.6 [79.4, 100.0] | 97.8 [93.3, 100.0] | 95.7 [87.1, 99.1] |

| Method | specificity | balanced accuracy | accuracy |
|---|---|---|---|
| Pilot SVM | 75.0 [65.7, 82.4] | 80.8 [67.6, 89.8] | 78.4 [70.6, 85.8] |
| Scaled SVM | 97.2 [93.5, 100.0] | 97.5 [94.9, 99.5] | 97.4 [94.1, 99.4] |

| Method | average precision |
|---|---|
| Pilot SVM | 79.1 [53.0, 93.9] |
| Scaled SVM | 99.4 [96.9, 100.0] |

## Additional 160-table holdout

4320 images · 1440 positives · 2880 negatives · 160 resampling units.

| Method | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Pilot SVM | 2464 | 416 | 487 | 953 |
| Scaled SVM | 2709 | 171 | 126 | 1314 |

| Method | precision | recall | F1 |
|---|---|---|---|
| Pilot SVM | 69.6 [65.8, 73.8] | 66.2 [60.2, 72.0] | 67.9 [64.2, 71.3] |
| Scaled SVM | 88.5 [85.7, 91.2] | 91.2 [87.4, 94.7] | 89.8 [87.4, 92.1] |

| Method | specificity | balanced accuracy | accuracy |
|---|---|---|---|
| Pilot SVM | 85.6 [82.5, 88.6] | 75.9 [73.2, 78.4] | 79.1 [77.0, 81.1] |
| Scaled SVM | 94.1 [92.4, 95.6] | 92.7 [90.7, 94.5] | 93.1 [91.5, 94.6] |

| Method | average precision |
|---|---|
| Pilot SVM | 68.8 [64.9, 73.7] |
| Scaled SVM | 96.3 [94.6, 97.7] |

Average precision uses continuous classifier margins. Rules and cascades only issue binary decisions. Undefined draws are omitted per metric (eight for the pilot SVM's Misviz precision). The existing OCR rule had zero observed false positives. Its 100–100 bootstrap precision interval reflects resampling those same cases, not certainty on future charts.

## Paired changes and transfer gaps

Percentage points, with 95% intervals. Changes are scaled minus pilot. A positive gap is internal minus Misviz. Gap change is the change in that difference. Internal and external draws are independent of one another, paired across models within each cohort.

| Contrast | F1 | Recall | Balanced accuracy |
|---|---|---|---|
| misviz.scaled-pilot | -0.6 [-24.4, 23.4] | 4.5 [-15.4, 25.0] | -1.6 [-12.3, 9.0] |
| tick.hybrid_change | -5.4 [-13.0, -0.6] | -4.5 [-15.0, 0.0] | -3.9 [-9.4, -0.5] |
| tick+scaled minus tick | -3.1 [-6.6, -0.6] | 0.0 [0.0, 0.0] | -2.2 [-4.5, -0.5] |
| tick+scaled minus scaled | 10.7 [-4.7, 27.5] | 22.7 [5.9, 41.4] | 5.3 [-4.1, 15.5] |
| tick+pilot minus tick | 2.3 [-2.2, 9.9] | 4.5 [0.0, 15.0] | 1.7 [-1.6, 7.1] |
| tick+pilot minus pilot | 15.6 [-4.8, 37.4] | 31.8 [12.0, 52.6] | 7.6 [-3.1, 18.9] |
| existing.hybrid_change | -13.2 [-25.2, -4.1] | -4.5 [-15.0, 0.0] | -5.6 [-11.4, -1.6] |
| existing+scaled minus existing | -10.7 [-19.4, -3.6] | 0.0 [0.0, 0.0] | -3.9 [-6.8, -1.2] |
| existing+scaled minus scaled | 20.3 [5.8, 36.9] | 18.2 [4.0, 35.3] | 10.8 [3.0, 19.6] |
| existing+pilot minus existing | 2.5 [-5.1, 13.8] | 4.5 [0.0, 15.0] | 1.7 [-1.6, 7.1] |
| existing+pilot minus pilot | 33.0 [12.9, 54.1] | 27.3 [9.1, 47.1] | 14.7 [5.5, 24.6] |
| original.scaled-pilot | 25.4 [14.5, 41.7] | 11.1 [-6.7, 40.0] | 16.7 [6.9, 30.1] |
| original.gap.pilot | 42.7 [15.0, 67.9] | 68.5 [36.3, 93.3] | 23.4 [7.9, 36.1] |
| original.gap.scaled | 68.6 [48.8, 88.5] | 75.1 [55.6, 92.0] | 41.7 [31.5, 51.0] |
| original.gap_change | 25.9 [-1.0, 54.6] | 6.6 [-23.2, 41.0] | 18.3 [2.9, 35.3] |
| extra.scaled-pilot | 22.0 [18.9, 25.2] | 25.1 [19.7, 30.7] | 16.8 [14.4, 19.2] |
| extra.gap.pilot | 40.3 [19.5, 61.7] | 48.0 [29.6, 63.9] | 18.4 [9.2, 26.6] |
| extra.gap.scaled | 62.8 [44.1, 82.5] | 68.5 [49.1, 85.5] | 36.8 [26.7, 46.0] |
| extra.gap_change | 22.6 [-1.6, 46.3] | 20.5 [-0.4, 40.8] | 18.4 [7.6, 29.1] |
