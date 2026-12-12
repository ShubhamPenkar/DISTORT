# DISTORT dataset decision

**Use the two-column Statista subset of Chart-to-Text for a numerical extraction pilot.** It provides a source table for each sampled image. Use a separate reviewed set for misleading-design warnings. These 24 charts are a sanity check only. They do not validate the dataset or the model.

## Evidence and boundaries

The [Chart-to-Text paper, section 3](https://aclanthology.org/2022.acl-long.277.pdf) describes screenshots of Statista charts and downloaded tables. These support comparisons to the published values. They cannot verify the underlying research or establish a publisher's intent. The authors also describe inferred axis labels, so use the original image to check units. See the [source repository](https://github.com/vis-nlp/Chart-to-text/tree/main/statista_dataset/dataset). Commercial reuse rights were not established. Keep the images out of the public product and repository pending rights review.

| Two-column metadata | Vertical | Horizontal | Total |
|---|---:|---:|---:|
| Train | 11,426 | 5,750 | 17,176 |
| Validation | 2,475 | 1,262 | 3,737 |
| Test | 2,418 | 1,260 | 3,678 |
| All | 16,319 | 8,272 | 24,591 |

The source metadata contains 27,868 two-column records across all chart types. The table counts candidate IDs, not verified downloadable pairs. All two-column IDs mapped to exactly one split. No exact nonempty source URL was shared between candidate splits. This does not eliminate visual duplicates or related series. Only training images and tables were inspected. No DISTORT predictions were generated.

## Sanity check only

Using seed 20261212, draw 12 IDs per orientation from sorted training IDs without replacement. Review the screenshots, compare printed numeric sequences with the source CSV, preserve percentages in display units, and record file hashes. Equal sampling by orientation is deliberate. It does not estimate the dataset-wide failure rate.

- All 24 pairs loaded. The images had distinct SHA-256 hashes, expected orientation and a common publisher style. The 258 table rows had numeric values and unique categories within each chart.
- 14 sequences matched in file order and 8 matched in reverse. All 8 reversals were vertical charts. Example 11754 displays 2010 first (24.83) but the first CSV row is 2020 (21.93). Use category or year as the join key. Never choose the order that maximizes a model score.
- On 22 charts, 228 printed numbers agreed with their table sequences after order alignment. One reviewer performed the check, with access to CSV endpoints. For 7326 the initial thumbnail transcription missed a bar and misread values. Full resolution resolved the discrepancy. This was a consistency review, not blind independent ground truth.
- 20080 and 2824 contain 30 values without printed bar labels. Keep these for separate axis-reading review. In 20080 the 2009 value is negative, so the current positive-only ratio cannot cover the whole chart. The 30 values were not counted as verified.
- The sample showed zero-based axes and similar blue bars. It offers little evidence about misleading baselines, decorated infographics, or mixed scales. Matching printed labels also does not prove correct bar lengths.

## Roles for other sources

| Candidate | Decision |
|---|---|
| [Misviz](https://aclanthology.org/2026.acl-long.398/) | Keep for design-warning research. Resolve disputed labels and distinguish orientation and axis visibility before fresh evaluation. |
| [ChartQA](https://aclanthology.org/2022.findings-acl.177.pdf) | Possible external source, especially non-Statista charts. Shares publishers with Chart-to-Text. Check actual image overlap and table provenance before claiming independence. No pair audit here. |
| Chart-to-Text Pew | Defer for numerical scoring. The authors found source tables for only 143 of 9,285 charts. |

## Acceptance criteria for a larger study

1. Freeze a manifest and audit retrieval, category alignment, units, rounding, negative values, ties and missing rows. Screen exact and near duplicates within and across sources. Group related chart families.
2. Keep printed-label reading separate from geometry-based extraction. Independently annotate actual baselines and bar endpoints on a second-publisher sample before scoring geometry. Require two independent reviews for disputed labels.
3. Use category-matched value error, full-series recovery and abstention rate. Report results by orientation and label availability. A wrong or omitted category counts as a failure, even if a smaller subset is exact.
4. Keep the official test images sealed. Use the current 24 pairs for development only. No model selection should rely on test results.

Run python review_statista.py with requests and Pillow installed. It checks the cached sample in the adjacent work/pairs directory or retrieves missing files from the public repository. Source-hashes.txt records the reviewed bytes. Pair-review.csv records the observations. Only normalized sequence hashes and counts are stored for the 24 IDs.
