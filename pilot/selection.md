# Selection profile of the 5,200 Statista candidates

**The accepted sample is systematically simpler on observable dimensions, particularly long category labels.** There is insufficient evidence that it is more accurate overall. Tables without a matching reference could be perfectly correct. We cannot compare image quality uniformly because screenshots were checked only for candidates that reached that stage.

## Why 4,479 candidates were rejected

| First rejection group | Count | Share of rejections |
|---|---:|---:|
| No unique ChartQA reference (2,597 missing, 557 ambiguous) | 3,154 | 70.4% |
| Reference series or value disagreement (473 value, 151 category, 110 structure, 30 orientation) | 764 | 17.1% |
| Source or rendering eligibility (250 row count, 214 nonpositive or constant, 41 numeric parsing, 1 blank field) | 506 | 11.3% |
| Screenshot checks (42 center-color conflicts, 11 color formats, 2 out-of-bounds bars) | 55 | 1.2% |

Each chart has one first exit in the [screening ledger](screening.md). The 473 value disagreements are conflicts with a reference, not proof that the source CSV is wrong. A shared category list and measure header can identify the wrong series.

## Direct comparisons

| Feature | Accepted (721) | Rejected (4,479) |
|---|---:|---:|
| Median data rows | 10 | 10 |
| Median longest category, characters | 14 | 14 |
| Over 15 rows | 109 (15.1%) | 1,095 (24.4%) |
| Over 30 rows | 0 | 250 (5.6%) |
| At least one category over 40 characters | 2 (0.3%) | 536 (12.0%) |
| Percent-formatted values | 230 (31.9%) | 1,474 (32.9%) |
| Horizontal bars | 386 (53.5%) | 2,214 (49.4%) |

The row limit explains some selection by construction. Restricting both sides to 2–30 rows leaves 4,229 rejections. Of those, 845 (20.0%) exceed 15 rows and 527 (12.5%) have a label longer than 40 characters. The comparable accepted shares are 15.1% and 0.3%.

The label-length difference is also visible within orientation. Among horizontal charts, 2 of 386 accepted and 482 of 2,214 rejected charts have a label over 40 characters. For vertical charts the counts are 0 of 335 and 54 of 2,265. Trimming and measuring the longest source category per table is a proxy for text complexity, not a direct measure of visual clutter or text legibility.

The accepted pool requires positive variation, one annotated series, agreement by category and an image that matches the annotated boxes and colors. Its synthetic results should not be extrapolated to crowded charts or complex graphics. Retain hard cases and unknown origins in the [next sampling plan](evaluation-plan.md). See the statista section of [overlap.json](overlap.json) and [reproduction code](../screen_pool.py).
