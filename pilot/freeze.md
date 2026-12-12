# Proposed freeze · 12 December 2026

Two annotated release-candidate tags point at the same implementation. Select the configuration explicitly as recorded below. These are candidates for approval, not authorization to unseal the test set.

| Tag | Role | Application switch | Audit argument |
|---|---|---|---|
| distort-b-v0.9.0-rc.1 | Primary, default | C unchecked | experimental=False |
| distort-c-v0.9.0-rc.1 | Secondary, experimental | C checked | experimental=True with the RapidOCR engine |

Freeze the code at the tags, source-image hashing, image preprocessing, OCR settings and weights, numeric parsing, segmentation, matching and partial-label logic, minimum tick counts, inversion and horizontal checks, configuration precedence, review handling, [geometry thresholds](noise-thresholds.json), [rounding bounds](rounding.md), confidence and redraw gates. Freeze the primary endpoint (B recall with precision and false positives reported), secondary C comparison, conditional coverage denominators, exclusion rules, annotation rubric and [scoring plan](final-plan.md). Keep the paired [development replay](freeze-replay.json) as regression evidence only.

The reference environment used Python 3.12.6, RapidOCR ONNX Runtime 1.4.4, ONNX Runtime 1.29.0, NumPy 2.1.0, OpenCV 4.10.0.84, Pillow 10.4.0, Streamlit 1.44.0 and pandas 2.2.3. Verify the [model digests](ocr-models.json) before the final run. Any implementation change gets a new candidate and reruns development checks before approval. Preserve old tags.

## Proposed challenge-set calendar

| Dates | Work and exit check |
|---|---|
| 14–18 Dec 2026 | Request access to Vanderbilt and Internet Archive TV News. Confirm storage, annotation and publication permissions, secure two independent reviewers and an adjudicator. Record access failures. |
| 21 Dec 2026–8 Jan 2027 | Screen broadcasts from at least three outlets across two archives. Target 30 verified positives. Randomly pair each with a zero-origin control from the same broadcaster and calendar quarter. Use the locked seed and deduplicate by story. Record reasons for exclusions and unmatched cases. |
| 11–15 Jan 2027 | Train reviewers on excluded examples. Lock the rubric. Independently double-label all candidate originals under random IDs without detector results. Preserve raw votes, confidence and tick evidence. |
| 18–22 Jan 2027 | Compute agreement, adjudicate conflicts, retain indeterminate cases, verify permissions, lock manifest and scoring script, and review the candidate tags. |
| 25 Jan 2027 or later | Only after explicit final approval, open Misviz test once for the sealed evaluation. Quarantine overlapping external families during that run. Score B and C together and report both sources separately. No subsequent tuning on those outcomes. |

Timing assumes access and reviewer availability. If either is delayed, move the dates and report the shortfall. Do not fill gaps with Pew, validation images or mismatched controls. With only 30 positives the recall interval can be about ±17 percentage points.
