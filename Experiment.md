# Controlled rendering and transfer pilot

**Decision: keep the classifier experimental.** It detected 39 of 45 rendered truncations on new source tables but only 4 of 22 annotated truncations on published validation images. The experiment shows a transfer gap. It does not identify a single cause.

## Data and controls

The [Chart-to-Text](https://aclanthology.org/2022.acl-long.277/) sample uses 24 two-column training tables, 12 per orientation. This was a sanity check for the pipeline. The 228 visible numbers checked across 22 screenshots were correlated observations, not independent validation. Two more charts had no printed bar values. One table includes a negative value. See the locally generated Pair-review.csv and [source hashes](Source-hashes.txt). Source values and units are retained. Percent strings are rendered in percentage points. Categories may be shortened for display. Display order was aligned to the sampled charts, including the year sequence in 20080.

Sort source CSV hashes separately for each orientation. Reserve the first three in each orientation for a same-renderer check. All variants and palettes from one table stay together. This creates 18 fit tables (486 images) and 6 check tables (153 images), not 639 independent observations. Each treatment has a matched control with identical data, canvas, typography and palette. No label or source ID appears as a filename cue. The classifier reads pixels only.

| Treatment | Images | Parameter and meaning |
|---|---:|---|
| Control | 72 | Linear scale including zero |
| Positive baseline truncation | 207 | Baseline at 35%, 70% or 90% of the smallest positive value on all-positive tables. The signed table is excluded from this treatment. |
| Axis inversion | 72 | Reverse the value axis including the zero position. Binary transformation. |
| Uneven scale | 144 | First half of numeric range occupies 35% or 20% of the axis. Equal data intervals have unequal pixel spacing. |
| Perspective | 144 | Pinhole projection of a receding chart plane with 18% or 36% far-edge scale loss. This represents foreshortening, not extruded 3D bars. |

The local manifest records table hash, palette, transformation parameter, axis bounds, ticks, categories, values, projected polygons, endpoints, and lengths in pixels. Coordinates describe the intended geometry before raster rounding. Tick text is rounded. The parameter is exact within its transformation family, not a universal measure of perceived deception. Some changes can be subtle. Inversion is not inherently deceptive.

Verification checks source values, group isolation, distinct rendered file hashes, dimensions, bar bounds, axes, tick spacing and projected lengths. The checks cannot certify legibility or the severity perceived by readers. The generator uses three palettes but only one layout engine. A second renderer and a broader table sample would help separate layout cues from geometry.

## Frozen exploratory comparison

The binary task is lower-axis truncation versus every other variant. A histogram of oriented gradients (HOG) descriptor on a 160 × 112 grayscale letterboxed image feeds a class-balanced linear SVM with C=1. The threshold is zero. The model sees no image names, OCR, table data or real images during fitting. The [Misviz](https://aclanthology.org/2026.acl-long.398/) comparison uses the 112 available validation records from the original 135 bar-only IDs. The previous audit had already inspected these images. Official test images remain sealed. All original labels were retained, including disputed row 258. There was no threshold search.

| Cohort | TP | FP | FN | TN | Precision | Recall | F1 | Balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New tables, same renderer | 39 | 27 | 6 | 81 | 59.1% | 86.7% | 70.3% | 80.8% |
| Misviz validation | 4 | 3 | 18 | 87 | 57.1% | 18.2% | 27.6% | 57.4% |

See [machine-readable metrics](transfer.json) and locally generated per-image margins in transfer.csv. Margins are not probabilities. These are classification results for truncation only. The other treatments have not been independently evaluated on real charts. Differences in layout, label definitions, class balance and availability could all affect transfer. The earlier OCR rule flagged 9 of 22 positives with no false positives on the same available cohort. This classifier is not an upgrade.

## Before the next confirmatory study

Keep the reviewed validation cohort for error analysis. Choose a larger, separately reviewed table sample, diversify rendering engines and freeze eligibility rules before examining new predictions. Test rules that verify axis values and bar geometry against a pixel-only baseline. Track performance by chart orientation and axis visibility. Evaluate measured geometric severity against independent numeric and endpoint annotations. A human perception claim requires a separate reader study.
