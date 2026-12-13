# DISTORT chart checker

Run **python studio.py** or open **Start.cmd** from an activated environment. Visit [the local checker](http://127.0.0.1:8765/). Drop a screenshot, paste an image or select an illustrative example. Only the current image is analyzed. No research dataset is needed.

Choose Evidence to inspect a warning, then Inspect measurements to see the values. Check the original before confirming a reconstruction. The manual ruler lets you select two bars and enter their printed values. Print or save PDF captures the selected view. JSON contains automated findings, not a human verification. New chart returns to standard mode.

## Research workflow and legacy Streamlit interface

The instructions below refer to the optional **python -m streamlit run app.py** research interface, which retains the older measurement editor and cached examples.

## Review inputs before evaluation

**Default B** shows the original image and axis status. Only a vertical, inverted or horizontal axis flag opens the evidence panel, lie factor (when measurable), overlay and gated reconstruction. With inconclusive or zero-visible axes, use the manual ruler or explicitly opt into C. C adds printed-value analysis on unresolved axes. Switching back to B clears C-only outputs. [UI and confidence audit](pilot/matching.md).

Read [the dataset review](Dataset-review.md) before scoring. Run python review_inputs.py and inspect input_review.csv and the chart images before running any new evaluation. Current scores are exploratory. The original test images remain sealed.

# DISTORT · Research preview

After installing dependencies, run the legacy Streamlit command above. Choose row 259 to inspect a flagged chart. Compare row 201 to see a known positive the system leaves for review. Use only trusted files. The app runs locally. Cached OCR and images live in the adjacent work directory.

## Reproduce with Python 3.12

Run from this folder in a fresh environment. Install dependencies in an isolated virtual environment.

    python -m pip install -r requirements.txt
    python benchmark.py dev
    python extract.py dev
    python detector.py dev
    python -m streamlit run app.py --server.address localhost

The fetcher retries missing files on each run. Source availability can change. Preserve dev.csv before repeating. Remove stale OCR caches before changing OCR settings. The row ID is the zero-based index in the pinned source JSON. The SHA-256 column identifies downloaded files.

## Research protocol

[Misviz, ACL 2026](https://aclanthology.org/2026.acl-long.398/) from [UKPLab](https://github.com/UKPLab/acl2026-misviz) at commit 6a6612b4a3216ea4eaef157043347c0405d70f0a. Derived annotations in dev.csv follow [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Original images remain with their owners. Keep cached images local for academic research. Do not publish the work folder.

The target is membership of truncated axis in the annotation list. Include only records whose chart type list is exactly bar chart. Other design issues may still be present in negatives. This is a restricted task and cannot be compared directly with published overall Misviz scores.

The detector checks at least three aligned numeric ticks on the left for a descending linear scale. It flags positive scales whose projected zero falls below the image, identifies a visible zero, or abstains. It does not verify the chart type, actual bar endpoints or baseline. A second axis or unrelated numbers may confuse it. Titles, filenames and labels are excluded from the scoring rule. The manual ratio assumes two positive bars on a shared linear baseline. It measures geometry only.

## Before claiming performance

1. Keep development for engineering. Use validation for thresholds, then freeze code and run test once. Screen exact and near duplicates across splits before scoring. Track retrieval failures by source and label.
2. Compare with an always-negative baseline and a simple lowest-tick rule. Report flag precision, recall including missed positives sent for review, F1, review rate and coverage. Separate missing images from abstentions. Include uncertainty intervals and error breakdowns by orientation, legibility and chart layout.
3. Add bar endpoint verification and support horizontal charts. Test whether these increase automatic coverage at comparable precision. Keep the original bar-chart denominator.
4. Validate the recovered baseline and exaggeration ratio separately using independently double-checked numeric annotations on real charts. Misviz class labels alone cannot validate magnitude or audience perception.
## Version 0.2 · Evidence review

Run python coverage_dev.py after OCR to regenerate measurements.csv and example.png. The original dev.csv measures a different task, left-axis screening. Do not interpret a measurement candidate as a correct detection. Version 0.2 proposed measurements on 10 of 39 retrieved development charts (6 from printed labels, 4 from left-axis calibration). The other 29 require manual input. Four original records are unavailable. No validation or test images were used.

Use the sidebar to upload an image, then compare the numbered length markers with the table. Check every value, especially percentages, decimal separators, and units such as millions. A label read from the wrong series can invalidate the result. A left-axis estimate depends on the same pixels as the length measurement. Neither this estimate nor a printed label independently verifies the source data. Do not use this version for stacks, multiple axes, perspective effects or non-linear scales. Saturation masks can miss neutral or thin bars. On complex charts, only part of a series may be selected.

The comparison divides the relative length change by the relative value change in the selected direction. Reverse the pair and the ratio may change. The [measurement interval](pilot/rounding.md) uses half a displayed unit at the last printed place plus ±2 px at each measured endpoint. Unbounded intervals and intervals including 1 or wider than 25% of the estimate are low confidence. The 5 percentage point message threshold is a display aid, not a statistical test. The manual calculator assumes a linear baseline, without measuring pixels. Save the evidence PNG directly. After verification export the audit JSON. The [reconstruction checks](pilot/evidence.md) must pass before a zero-based PNG is offered. Keep the original image separately with its source and attribution. Do not expose the local server to the internet.
## Version 0.3 · Screen ruler and validation

Open Ruler.html in a modern browser for a standalone offline tool. For the included practice chart, click the baseline marked 96, then the tops of the bars labelled 98 and 102. Expect 49×. Paste a screenshot or drop a PNG, JPEG or WebP to replace the example. Choose the orientation before placing points. Mark the baseline L and ends A and B. Enter the actual positive values from the source in matching units. Undo or select a marker and click a new position. The export includes the original screenshot, so review the image for personal information before sharing. This tool measures displayed pixel lengths even if no ticks are legible. It cannot infer the true values without the user's input.

Start.cmd runs the automatic workflow. Its sidebar includes the screen ruler. Row 201 now works with a contrast-based fallback and can still be checked manually. Version 0.3 adds a brightness mask for vertical bars after the colour pass fails. A consistent subset can be proposed when only a consecutive prefix of at least four printed labels aligns. Numbers refer to outlined bars only. For example, the three outlined bars on validation row 1366 are not consecutive source categories. Evidence PNGs include the measured lengths and baseline coordinates. JSON exports include bounding boxes measured from the top left.

Reproduce the validation scorecard after preparing dev as above.

    python benchmark.py val
    python extract.py val
    python evaluate.py
    python report.py

View Benchmark.html and audit.csv. The pipeline did not access test images. Annotation provenance and licence above also apply to audit.csv. Validation is for error analysis. This run uses a frozen left-axis detector and counts its abstentions in recall. The measurement branch and manual ruler do not override detector decisions. Human corrections and ruler examples are excluded from automated scores.

Run python test_ui.py for cached development examples and node test_ruler.cjs for simulated ruler events and arithmetic. The JS test uses a mock canvas and does not verify native clipboard or browser download behavior.
