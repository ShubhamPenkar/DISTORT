# Plan for a real-chart evaluation set

[OCR recovery and eligible coverage](ocr.md)

**Pew 42 is a development set.** Matching was adjusted after inspecting its unresolved charts. The 0/27 fitted false-positive result is in-sample. Reserve all 50 pilot articles from independent evaluation.

[Final independent evaluation protocol](final-plan.md) · [Updated Pew coverage](matching.md)

## Single-reviewer prevalence pilot

The local pew50-review.csv matched all 50 unique codes from [the random draw](pew50.md) across 50 articles. The reviewer marked 49 yes, 1 no (P37, origin 1), 0 unclear and 0 excluded. Recorded coverage was 50/50. Nonzero prevalence was **1/50 = 2.0%** (two-sided 95% Wilson interval **0.35%–10.50%**).

The evidence differs across records. For 42 charts the reviewer inferred zero from bar proportions without a numerical axis. Under the strict tick-based protocol below these remain indeterminate. Only 8/50 (16%) have axis evidence, with 7 zero and 1 nonzero (12.5%, Wilson 95% interval 2.24%–47.09%). This small conditional estimate does not characterize all Pew charts. The intervals quantify sampling uncertainty only.

Reserve these 50 articles from independent testing. Use the 42 provisional negatives as a [false-alarm diagnostic](noise.md). Shared geometric reasoning between reviewer and detector limits independence. Pew alone is unlikely to provide enough positives for recall. Report a separately sourced, independently double-reviewed positive challenge set separately from random prevalence samples. No review CSV or images are distributed.

## Overlap check before sampling

The reference frame is 5,224 Chart-to-Text Statista sources (5,200 screened plus 24 original). It includes all 745 retained tables, of which 579 trained the scaled classifier. Source IDs belong to different namespaces. Equal numeric filenames are not evidence of shared charts.

### ChartQA training pool

The [pinned ChartQA archive](https://huggingface.co/datasets/ahmed-masry/ChartQA/tree/af8b6f5c08c95085271561c2a3f9d15f2b5a9031) has 15,581 training records annotated as horizontal or vertical bars. Of these, 12,433 yielded comparable two-column mappings with unique normalized categories and finite numeric values. We compared complete unordered category–value mappings, preserving percent units. This screen does not require identical titles.

- 1,698 ChartQA records matched a screened Statista mapping, including **730** matching retained sources and **568** matching fit sources. These counts are nested, not additive.
- All 721 ChartQA records used to reconcile the scaled pilot were also found in the bar inventory. Quarantine those IDs even if their table serialization changes.
- The mapping test misses reworded categories, subsets and rounded values. Identical common series may also be coincidences. Treat matches as exclusion signals. The 3,148 noncomparable records are unresolved.

### Pew candidate pool

We used the [Chart-to-Text Pew simple-chart metadata](https://github.com/vis-nlp/Chart-to-text/tree/cf30579a466f79049e71a106bd7664b8a66dc6c8/pew_dataset/dataset) and corresponding published images. This is a separate pool from ChartQA. We used the supplied chart type, not a newly assigned axis label.

| Step | Result |
|---|---:|
| Candidate bar records / distinct article URLs | 807 / 662 |
| Same normalized title or URL as a Statista source | 0 |
| Exact image SHA-256 matches against 1,988 cached Statista screenshots, including all 745 retained | 0 |
| Perceptual near-match candidates against Statista | 8 |
| Later duplicates or close variants within Pew | 67, including 26 exact repeats |
| Preliminary candidates after exclusions | **732 from 605 articles** |

For visual screening, composite transparency onto white, resize to 32 × 32 grayscale, take the upper-left 8 × 8 DCT block without DC and threshold its 63 coefficients at their median. Flag Hamming distance ≤6. This is a conservative review trigger, not proof of copying. Pew 142 was close to retained Statista 25163. Withhold all eight flagged Pew images. Within Pew, retain only the first item in metadata order and withhold later matching items. Group related items before sampling. A secondary ZIP size/CRC comparison to ChartQA training PNGs returned no matches and cannot rule out re-encoded images.

**Limitation.** Most Pew candidates (800 of 807) have a no_data source ID. There is no reliable full numeric join for that pool. Title, URL and image similarity cannot exclude redrawn versions of the same data. Review provenance and related chart families manually before admitting images. Even a cleared sample estimates performance on this source mix only.

## Proposed labelling protocol

1. **Freeze the sampling frame.** Screen flagged near matches manually without model outputs. Exclude shared source tables, duplicates, and previously reviewed Misviz development or validation images. Keep unrelated unknowns in a separate provenance queue. Never use the Misviz test split for duplicate screening. Group by normalized article URL, shared graphic and repeated series. Select at most one image per group. Keep a dated manifest of IDs, hashes, source links and reasons.
2. **Target 240 binary decisions.** From eligible Pew articles, take 20 separate calibration examples, then a random initial batch of 320 articles using seed 20261215. Select one candidate per article uniformly. If fewer than 240 are resolvable, add batches of 40 from the same shuffled reserve in order. Keep every reviewed case in a coverage ledger, including indeterminate ones. Stop at the first completed batch reaching the target or at exhaustion. Do not replace difficult examples selectively. If more articles are needed, use a separately reported ChartQA supplement with verified non-Statista provenance after excluding all mapping hits, pilot references and unresolved overlaps. Repeat image and article checks across pools. Do not claim 200+ usable charts until that count is observed.
3. **Assign the question precisely.** “Does the displayed value scale start at zero at the shared bar baseline?” Here *start* means the common bar origin, not the first label encountered when reading. Inspect x for horizontal bars and y for vertical bars. Record orientation, baseline value, evidence location and any break marker separately. Do not treat a misleading chart label as an answer.
4. **Use three outcomes plus exclusions.** Yes requires an explicit zero at the origin or an unambiguous interpolation to zero using at least two calibrated ticks and a visible baseline. No requires evidence of a nonzero origin, including on inverted axes. An offset first printed tick alone is insufficient. If rounding, a break, a crop or missing ticks prevent a unique answer, record indeterminate. Numbers only at bar tips do not suffice. Permit grouped bars with one common scale. Exclude non-bars, multiple incompatible scales, floating/range bars and panels without a unique shared origin, recording reasons. For signed scales, evaluate the actual bar origin, not the lower axis limit.
5. **Blind review.** Two people independently review original-resolution images under random IDs, without annotations, detector output, source filenames or each other's answers. Refine the rubric on calibration cases only and lock it before the main sample. A third reviewer adjudicates disagreements using written evidence and can leave them unresolved. Retain both raw votes. Report agreement, a three-way confusion table, Cohen's kappa and class counts before adjudication.
6. **Freeze the rule and report coverage.** Lock thresholds before viewing labels. Treat “no” as the positive outcome. Report performance on all determinate cases, the number of manual referrals and separate coverage on the whole pool. Show class counts, precision, recall, F1 and 95% article-cluster intervals by orientation and source. Preserve natural prevalence. If nonzero cases are rare, report wide intervals or undefined metrics. Do not rebalance silently. A prevalence-enriched challenge set would need separate reporting.

## Reproduce screening

[Overlap evidence and candidate IDs](overlap.json) · [Screening code](../screen_pool.py) · [Pew fetcher](../fetch_pew.py)

After preparing the pilot's Statista and ChartQA inputs, run **python fetch_pew.py** followed by **python screen_pool.py**. The latter uses the original 24 screenshots, the first 1,400 candidates cached during acquisition and every reference-matched screenshot. A new checkout also needs the first 1,400 files via **python fetch_scale.py 1400 --images**. Check the returned image hashes against the committed manifest. Keep publisher assets local. No source images are included here.
