# Pre-registration and frozen protocol · 12 December 2026

Two annotated release-candidate tags point at the same implementation. Select the configuration explicitly as recorded below. No test access is authorized by this registration. Run once only after explicit approval.

| Tag | Role | Application switch | Audit argument |
|---|---|---|---|
| distort-b-v0.9.0-rc.3 | Primary, default | C unchecked | experimental=False |
| distort-c-v0.9.0-rc.3 | Secondary, experimental | C checked | experimental=True with the RapidOCR engine |

Freeze the code at the tags, source-image hashing, image preprocessing, OCR settings and weights, numeric parsing, segmentation, matching and partial-label logic, minimum tick counts, inversion and horizontal checks, configuration precedence, review handling, [geometry thresholds](noise-thresholds.json), [rounding and endpoint bounds](rounding.md), confidence and redraw gates. Freeze the primary endpoint (B recall with precision and false positives reported), secondary C comparison, conditional coverage denominators, exclusion rules, annotation rubric and [scoring plan](final-plan.md). Keep the paired [development replay](freeze-replay.json) as regression evidence only.

The reference environment used Python 3.12.6, RapidOCR ONNX Runtime 1.4.4, ONNX Runtime 1.29.0, NumPy 2.1.0, OpenCV 4.10.0.84, Pillow 10.4.0, Streamlit 1.44.0 and pandas 2.2.3. Verify the [model digests](ocr-models.json) before the final run. Any implementation change gets a new candidate and reruns development checks before approval. Preserve old tags.

## Confirmatory question and decision

Can B flag genuine nonzero bar origins while keeping false alarms uncommon? B is primary because it requires axis evidence and a false warning can unfairly discredit a chart. C is exploratory because its printed-value inference adds assumptions and includes the fifth validation-informed change, the partial-label fallback for 158. See [development history](results.md). No selecting the better configuration after scoring.

### Amendment A1 · 12 December 2026 · before test access

No Misviz test records, labels, images or predictions were accessed for this amendment. No test evaluation has run. The [rc.2 protocol](https://github.com/ShubhamPenkar/DISTORT/blob/distort-b-v0.9.0-rc.2/pilot/freeze.md) assigned both gates to Misviz. It left the challenge interpretation implicit. Even zero false positives among 30 controls gives a 95% Wilson upper limit of 11.35%, so a standalone challenge gate below 10% would be impossible. We prospectively change the FPR gate to pooled negatives and retain Misviz as the primary recall population. The [shared hashes](detection-sha256.json) and [regression test](../tests/test_detection_lock.py) lock detection to rc.2 for both rc.3 tags.

The unit is one image. Preserve the complete published Misviz test split and its original truncation labels, including disputed cases. Count reviews, abstentions, missing and unreadable inputs as nonflags and disclose counts by class. Only automatic warnings count as flags. Use unrounded two-sided 95% Wilson score limits without continuity correction (z = 1.95996398454). No manual corrections.

**Pilot success requires both B gates below.**

1. **Misviz test recall** TP/(TP+FN) must have a lower limit strictly above 30%.
2. **Pooled Misviz test and independent challenge FPR** must have an upper limit strictly below 10%. Sum FP counts and divide by the sum N of Misviz test negatives and retained matched challenge controls. Count each image once after overlap quarantine. With N negatives, the maximum passing FP count is ceil(0.10N − z√(0.09N)) − 1 by Wilson score inversion. A negative maximum means no passing result. For example, 4/100 passes and 5/100 fails. At final scoring publish both component counts, N, the integer cutoff and observed FP. This is a fixed sample mixture with source weights proportional to negative counts. The pooled interval is a nominal screening rule and can obscure source differences. Do not infer deployment FPR.

**Challenge set alone.** Secondary replication of the same recall target requires at least **14/30** positives detected (lower limit 30.23% versus 27.38% for 13/30). At a different positive count apply the same strict Wilson rule and disclose the shortfall. Challenge FPR is descriptive only at the planned 30 controls. If at least 60 controls are locked before scoring, also report the standalone <10% upper-limit check as secondary (at 60, at most one FP). Neither secondary check changes the primary decision.

A failed primary bound means the joint target was not met. Missing required classes or a missing source makes the joint assessment inconclusive. No substitution of C or post hoc changes to pooling. These are feasibility targets without user-cost validation. No deployment claim.

## Reporting commitment

Publish both configurations separately for each source regardless of outcome, including failures, exclusions and deviations. Report class totals, TN/FP/FN/TP, recall, false-positive rate, precision TP/(TP+FP) with 95% Wilson intervals, reviews, OCR failures, geometric fits per eligible chart and per image, interval availability and confidence counts. Use [eligibility](eligibility.md) independently of extraction success. Undefined denominators stay undefined. Report C minus B paired differences in recall and false-positive rate. Only the specified FPR guard pools sources. Never infer prevalence from the enriched sample.

Use 10,000 paired percentile bootstrap draws (NumPy default_rng seed 20261212, 2.5th and 97.5th percentiles) for secondary differences and sensitivity intervals on rates. Resample Misviz images and external matched story pairs separately with replacement. Keep both predictions together. Omit undefined draws per metric and report their number. For the external replication report matched pairs, unmatched counts, archive and outlet composition, reviewer agreement (raw and Cohen’s kappa before adjudication), indeterminates, and permission gaps. Follow [sampling and overlap rules](final-plan.md). Remove both members of any contaminated external pair from matched analysis. Report shortfalls even if zero pairs are available.

## Challenge-set calendar

| Dates | Work and exit check |
|---|---|
| 12–18 Dec 2026 | First prepare [Vanderbilt](https://blog.tvnews.vanderbilt.edu/contact/) and [Internet Archive](https://archive.org/about/contact) access inquiries. Drafts only pending sender action. Confirm remote access from India, fees, storage, annotation and publication rights before collection. |
| 19 Dec–10 Jan 2027 | Holiday buffer. No dependency on staff replies during closures. |
| 11–29 Jan | Allow three more weeks for access decisions and permissions. Confirm reviewers and a separate faculty adjudicator. Log refusals. |
| 1–19 Feb | Screen permitted originals across ≥3 broadcasters and ≥2 archives. Target 30 positives and 30 same-broadcaster, same-quarter controls. Randomize candidate order with seed 20261212, deduplicate by story and retain selection logs. |
| 22 Feb–5 Mar | Annotator A (student researcher) and annotator B (independent visualization-trained peer) practice on excluded examples, then independently label every randomized candidate, blind to predictions, selection status and each other’s votes. Record origin, tick evidence and confidence. Roles pending recruitment. |
| 8–19 Mar | Adjudicate disagreements, report agreement, retain indeterminates in the flow log. Match verified controls using the fixed seed. Lock manifest, permissions, evaluator and scoring script after fixture checks. |
| 22 Mar 2027 or later | Only with explicit approval, screen overlaps and score both frozen configurations together in the single final evaluation. Preserve tags and report all outcomes without retuning. |

Shift the schedule if permissions or staffing slip. Never substitute development charts or unmatched controls. At 15/30 positives detected, the Wilson interval spans roughly ±17 percentage points.
