# Why the original rule missed 13 validation positives

Of 112 available Misviz validation bar records, 22 carried the truncation label. The original rule flagged nine. **All 13 remaining positives were referred for review.** They count as false negatives in the full-cohort comparison. None had an explicit "zero visible" decision.

I inspected the source images and cached OCR boxes for all 13 and replayed the pinned detector. This is a retrospective review of the same validation cohort. IDs below use the zero-based source JSON row and the filename stem before annotation suffixes. The [replay log](replay.json) and [image hashes](cohort.json) identify the exact inputs.

## One primary cause per image

| Cause | Count | Rows |
|---|---:|---|
| No numerical tick sequence | 7 | 7, 48, 120, 1535, 1635, 1720, 1735 |
| Horizontal value scale | 4 | 42, 158, 1003, 1697 |
| Inverted vertical scale | 1 | 1694 |
| Disputed benchmark positive | 1 | 258 |
| Total | 13 | |

No clear broken-axis marker was visible. OCR errors co-occurred with several failures, but fixing text alone would not give the original rule an ordinary, left-side, positive truncated scale in those cases. No printed scale means the origin may be unobservable. It does not prove a zero or nonzero baseline.

## Image-level findings

| Row | Image ID | What failed |
|---:|---|---|
| 7 | 000124_bec0c03f1b9e26c3 | The emissions graphic labels a reference bar “Baseline” and shows 8%, 18% and 21% reductions on arrows. OCR recovered those and the years. They describe changes, not tick positions, so the value origin cannot be fitted. |
| 42 | 000808_b878c7ce183165ce | The basketball graphic has rotated **bottom** labels from 6,000 to 8,400. OCR read all five. Their position varies across x, while the detector needs a vertical sequence. |
| 48 | 000868_ee91914ec76a3c91 | The BBC graphic prints amounts on three columns. OCR read 208m, 198m and 194m, but no calibrated vertical scale is printed. The surrounding post also contains unrelated numbers. |
| 120 | 002109_d5e92b1e1ee19518 | The weather display prints temperatures above columns. OCR merged adjacent values into tokens such as 80838479 and 716260. The decorative left strip has no numeric ticks even if the values are separated. |
| 158 | 002838_851df8ce73511a66 | The forecast comparison has horizontal bars and a visible 70% origin at lower left. OCR read 70%, but there is no three-tick vertical sequence. An overlay also obscures part of the graphic. |
| 258 | 004586_aa352d6a6a6a6cac | Both printed scales appear to run from 0 to 100. OCR missed the zeroes. The left-axis fit retained 40, 60, 80 and 100 and projected zero inside the image, so the conservative rule deferred. The lowest-tick proxy flagged it despite the visible zero. Preserve the source label and request independent adjudication. |
| 1003 | 95851327193 | The MBA graphic puts 70%–100% along the **top** of horizontal bars. OCR also substituted x for % at 80 and 100. Even corrected ticks would still lie on the wrong axis for the original rule. |
| 1535 | asodtm | A photographed presentation shows horizontal bars, endpoint scores and a large headline score. OCR recovered 387851, 298659 and 293897. Background guides lack numeric tick labels. |
| 1635 | idvuig | The newspaper poll shows only 48% and 51% beside two horizontal bars. OCR read both. There is no labelled scale, and even counting the two outcomes would not meet the three-tick minimum. |
| 1694 | mtl0iu | The height chart shows 170 at the top, 180 in the middle and 190 at the bottom. OCR read all three with high confidence. The original fitter rejected values increasing downward before fitting a line. |
| 1697 | muwj8n | The sleep chart's bottom scale runs from 6.60 to 8.60. OCR recovered the sequence. The grouped horizontal values appear at bar tips, leaving no usable vertical scale. |
| 1720 | oa79u9 | Salary packaging is illustrated with two dollar amounts and a circular $5,355 difference callout. All three were read, but the bubble is not a third tick. The shared line has no numeric label. |
| 1735 | pmiwxu | The baseball graphic prints durations over each bar and descending years below. OCR found both series. The years are categories and the durations are data labels. Neither identifies a numeric vertical origin. |

## Decision on the classifier

The pilot classifier added one labelled hit (1694) and one false alarm (2432, a horizontal follower-count chart with a visible 0M tick) when the rule deferred. The scaled classifier added zero hits and seven false alarms. **No classifier-only case remained after the inversion check.**

The app uses [check_truncation](../detector.py). When the existing rule cannot fit any ticks, it reflects OCR y coordinates and applies the same fit and outside-image zero check. Only a positive reverse fit triggers an inverted-axis warning. The app suppresses automatic bar estimates for this case so a reviewer can inspect the original. In a replay of the 112 images only row 1694 changed. This is a post-hoc regression check, not a new estimate of generalization.

The [original comparison](results.md) and historical classifier code remain reproducible. No SVM is used for live truncation decisions. To replay after preparing the frozen validation OCR cache, run **python replay_validation.py** from the repository root. Source images are not distributed.
