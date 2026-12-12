# DISTORT scaling pilot

**Historical validation comparison.** The app does not use the classifier. See the [miss review](errors.md), [selection profile](selection.md) and [evaluation plan](evaluation-plan.md). The additional inverted-axis check was motivated by validation errors. It is excluded from the original scores.

**More tables improved performance on charts made by our renderer. We saw no clear improvement on Misviz.** Using 579 instead of 18 training tables raised classifier F1 from 67.9% to 89.8% on the same 160 additional held-out tables. On Misviz it changed from 27.6% to 27.0% (paired change −0.6 percentage points, 95% interval −24.4 to +23.4). The larger classifier found one more true positive and made seven more false alarms.

**Best observed Misviz F1:** the existing conservative OCR rule followed by the pilot classifier on undecided images scored 60.6% [37.5, 78.3]. Its advantage over existing OCR alone, +2.5 points [−5.1, +13.8], is uncertain. After scaling, existing OCR alone had the highest observed F1 of the scaled comparison at 58.1%. The literal lowest-tick rule and its cascades are also reported separately below.

[Raw counts, 95% intervals and paired changes](results.md) · [All screening outcomes](screening.md) · [Unrounded results](statistics.json) · [Predictions](predictions.json)

## Who was counted?

| Misviz validation scope | Truncated | Other | Total |
|---|---:|---:|---:|
| All chart types | 34 | 362 | 396 |
| Includes bar as any type | 25 | 121 | 146 |
| Bar only, original pilot definition | 24 | 111 | 135 |
| Bar only, available images | **22** | **90** | **112** |
| Bar only, missing images | 2 | 21 | 23 |

Only the same [112 frozen images](cohort.json) were scored in every comparison. Missing charts were not treated as negatives. One disputed positive (row 258) and suspected chart-type errors retain their original labels. This is a previously reviewed validation sample. The Misviz test split was not sampled, downloaded or scored. See the [previous input review](../Dataset-review.md). The raw validation counts refer to the pinned [Misviz annotation revision](https://github.com/UKPLab/acl2026-misviz/tree/6a6612b4a3216ea4eaef157043347c0405d70f0a). Annotation-derived outputs follow CC BY-SA 4.0.

## Three approaches on identical images

- **Rule.** Both rule versions use the same cached RapidOCR boxes, verified against source image hashes. The [existing detector](../detector.py) fits a descending left-side numeric axis with at least three aligned ticks. The requested simple rule flags a nonzero bottom fitted tick, a proxy for the baseline. It resolved 33 images and failed to fit 79. Missing a zero tick can create a false positive. The existing rule is more conservative. It flags a positive fitted minimum only when the inferred zero lies below 102% of image height, accepts a visible zero and otherwise requests review. It resolved 16 and deferred 96. Standalone rules count all deferrals as no flag for full-cohort scoring.
- **Image classifier.** Grayscale 160 × 112 letterbox, the same HOG descriptor, class-balanced linear SVM, C=1, seed 0 and threshold zero. Only positive lower-baseline truncation is the target. No real Misviz images were used to train it. All four existing distortion families and the control were retained.
- **Hybrid.** Use the rule's decision when present. Only when no decision exists does the SVM supply a prediction. A visible zero never triggers fallback. For the lowest-tick comparison, the pilot hybrid scored 43.1% F1 versus 40.8% for the standalone proxy. With the scaled classifier it scored 37.7%. The two rule versions differ in when they defer. Neither can directly certify that a tick is the true physical baseline.

### Main confusion counts

Each matrix is **[[TN, FP], [FN, TP]]**. True class defines rows, predicted class defines columns. All reported F1 values use the positive class. The [full tables](results.md) include the same precision, recall, specificity, balanced accuracy, accuracy, F1 and intervals for every rule, classifier and cascade.

| Classifier cohort | Positive / negative | Pilot counts | Scaled counts | Pilot → scaled F1 |
|---|---:|---|---|---|
| Original 6 internal tables | 45 / 108 | [[81, 27], [6, 39]] | [[105, 3], [1, 44]] | 70.3% → 95.7% |
| New 160 internal tables | 1,440 / 2,880 | [[2464, 416], [487, 953]] | [[2709, 171], [126, 1314]] | 67.9% → 89.8% |
| Misviz validation | 22 / 90 | [[87, 3], [18, 4]] | [[80, 10], [17, 5]] | 27.6% → 27.0% |

## Source reconciliation

We sampled 2,600 horizontal and 2,600 vertical candidates from the two-column [Chart-to-Text Statista training pool](https://github.com/vis-nlp/Chart-to-text/tree/main/statista_dataset/dataset), excluding the pilot IDs. Sampling used seed 20261213 and was extended in batches to exceed 500 accepted tables. The audit stopped at the first failed check per source. **721 of 5,200 passed (13.9%)**, including 386 horizontal and 335 vertical tables. The [screening report](screening.md) accounts for all 4,479 rejections. Most often we could not identify a unique reference. These filters select a restricted population and should not be read as an estimate of data error rates.

1. Check CSV shape, 2–30 rows, distinct categories and a nonempty measure header, numeric consistency, positive values and variation. These restrictions allow all three positive baseline cuts.
2. Find one [ChartQA training reference](https://huggingface.co/datasets/ahmed-masry/ChartQA/tree/af8b6f5c08c95085271561c2a3f9d15f2b5a9031) by normalized measure header and unordered category set. Normalize Unicode NFKC, whitespace and case. Never disambiguate references using values.
3. Require one compatible annotated series, unique matching category keys and exact decimal and percentage-unit agreement **by category**. Sort accepted categories by annotated bar positions for rendering. In 233 accepted tables, CSV order differed from visual order. The 721 tables contained 7,269 category–value pairs.
4. Check duplicate category–value mappings and image hashes against pilot and added sources. Confirm positive in-bounds boxes and screenshot center colors within 25 per RGB channel. The category join checks separately packaged annotations from the same publisher. It cannot establish independent factual accuracy. Center colors do not verify every endpoint, and similar images may evade exact hashing.

The original 24 tables remain a sanity check. They were kept unchanged to reproduce the old training and evaluation cohorts. The new category checks apply to the added sample. [Source-level audit with IDs, hashes, exclusions and splits](integrity.json).

## Split, uncertainty and interpretation

The original 18 fit tables (486 images) were retained. The first eight hex digits of the added CSV SHA-256 modulo four assigned remainder zero to the holdout. All palettes and variants of each source share one split. We rendered 19,467 additional images in memory, using the existing renderer and recording features locally. Of these, 561 training tables contributed 15,147 images for a total of 15,633. Both classifiers were scored on the original six tables (153 renders) and, separately, the new 160 tables (4,320 renders). We did not select the split with the larger gain.

The bootstrap draws source tables with replacement and keeps their complete variants together. Misviz draws individual images with replacement. Models share each draw within a cohort. For a gap we subtract Misviz from internal scores with independent draws across cohorts. The change in that gap uses paired changes within each cohort. Percentile endpoints use 10,000 draws with seed 20261214. Intervals condition on fixed fitted models and the observed sources. They omit training variability, unavailable images and annotation uncertainty. The six-table intervals are especially fragile. Comparisons are exploratory and unadjusted for multiplicity.

| Internal reference | Pilot F1 gap | Scaled F1 gap | Paired change in gap, points [95% interval] |
|---|---:|---:|---:|
| Original 6 | 42.7 | 68.6 | +25.9 [−1.0, +54.6] |
| Additional 160 | 40.3 | 62.8 | +22.6 [−1.6, +46.3] |

The point estimates widened, but both F1 gap-change intervals include zero. Internal gains are consistent with learning renderer-specific cues. This pilot cannot isolate that mechanism from differences in source mix, layout, class prevalence, or label ambiguity. No new model or distortion was introduced.

## Reproduce

To recompute counts and intervals offline from the committed prediction records, install the [requirements](../requirements.txt) and run from the repo root:

    python bootstrap_pilot.py
    python write_results.py
    python -m unittest discover -s tests -v

In predictions.json, original and extra rows are [source ID, binary truth, SVM margin] in render order. Validation rows store the Misviz ID, annotation, conservative OCR result, simple tick decision (null means failure) and both margins. Raw datasets, chart images and weights remain excluded under the repository policy.

For a full rebuild, use Python 3.12 and a fresh local work directory. Follow the [original source setup](../README.md) through review_statista.py, generate.py, verify_render.py, benchmark.py val and extract.py val. Check the validation image hashes against cohort.json. No test data is needed. Then run:

    python fetch_reference.py
    python fetch_scale.py 5200
    python scale_review.py 5200
    python render_scale.py 4
    python fit_pilot.py
    python bootstrap_pilot.py
    python write_results.py

Review the regenerated integrity.json against the committed file before fitting. Use a fresh scaled_features directory if the renderer or dependencies change. The reference download reads only training table and annotation entries from the pinned ChartQA archive using HTTP ranges. The image hosts and Chart-to-Text branch can change. A different manifest is a different experiment. Keep source assets private and respect attribution and publisher terms.
