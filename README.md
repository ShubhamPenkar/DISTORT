# DISTORT

[Frozen B and C pre-registration](pilot/freeze.md) · [Positive miss audit and recall](pilot/misses.md) · [Lie-factor intervals](pilot/evidence.md)

[OCR recovery and eligible coverage](pilot/ocr.md)

**Pew 42 is a development set.** Matching was adjusted after inspecting its unresolved charts. The 0/27 fitted false-positive result is in-sample. Reserve all 50 pilot articles from independent evaluation.

[Previous extraction coverage and confidence audit](pilot/matching.md) · [Independent evaluation plan](pilot/final-plan.md)

## Roadmap

- Core truncation detection — pilot checks complete. [Noisy calibration and Pew diagnostics](pilot/noise.md).
- Visual evidence and guarded reconstruction — [implemented with coverage limits](pilot/evidence.md).
- Standalone chart checker — available locally. Independent evaluation remains pending.

[Extraction pilot](pilot/extraction.md) · [Operating points and synthetic calibration](pilot/operating.md)

[Single-reviewer Pew pilot and offline tool](pilot/pew50.md)

**[Review of the 13 OCR misses](pilot/errors.md)** · [Evaluation plan and overlap](pilot/evaluation-plan.md) · [Selection bias](pilot/selection.md)

The live truncation decision is rule-only. If the ordinary left-axis fit finds no sequence, the app checks for an inverted vertical scale using the same tick rule. Default B adds horizontal ticks. Opt-in C adds the [noise-calibrated printed-value fallback](pilot/noise.md). Inconclusive cases stay in manual review. Classifiers and hybrids are historical experiments only.

**[Scaling pilot](pilot/README.md)** · [Confusion matrices and 95% intervals](pilot/results.md) · [Source screening](pilot/screening.md) · [Recompute from predictions](bootstrap_pilot.py)

DISTORT is a local tool for checking whether the lengths of bars in a chart reflect the values they represent. Review a screenshot, inspect measured bars, compare a pair manually and export the evidence. A separate research pipeline investigates whether detectors trained on controlled chart renders transfer to published graphics.

## Quick start

For manual measurements, open [Ruler.html](Ruler.html) in a browser. Paste a screenshot, mark the shared baseline and two endpoints, then enter the published values. This works offline without Python.

For automated review, install Python 3.12 and Git. Run the following from a terminal.

    git clone https://github.com/ShubhamPenkar/DISTORT.git
    cd DISTORT
    python -m venv .venv

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash. Then run

    python -m pip install -r requirements.txt
    python studio.py

Open [DISTORT](http://127.0.0.1:8765/) in a browser. Try Satisfaction for an axis warning, Regional orders for manual review and Monthly sales for a visible zero. These generated examples use illustrative data. The app holds uploads in memory only. Use the currently displayed chart view when printing a PDF. Upload a trusted PNG, JPEG or WebP under 15 MB and 16 megapixels. No dataset, credentials, API key or pretrained research checkpoint is required for uploads. The OCR package supplies its own runtime assets. Windows users can also launch Start.cmd from an activated environment.

## Architecture

    Screenshot
      ├── Ruler.html                         Manual browser measurement
      └── studio.py + web/                   Local Flask app and browser interface
            ├── extract.py                   Local RapidOCR text boxes
            ├── detector.py                  Vertical and horizontal tick fitting
            ├── geometry.py                  Candidate bars and value estimates
            ├── printed.py                   Optional geometry fallback
            └── audit_view.py                Evidence overlay and guarded redraw

    Publisher tables → review_statista.py → generate.py → verify_render.py
                                                     ↓
    Misviz → benchmark.py → review_inputs.py → evaluate.py → transfer.py

The diagram shows the two research inputs. The transfer script reads the verified synthetic manifest and an audit CSV produced from local OCR results. It trains a separate HOG and linear SVM baseline. The app does not use that classifier.

### What a result means

The geometric factor compares relative change in displayed length with relative change in value, in the selected direction. For example, values of 98 and 102 drawn from a baseline of 96 have lengths 2 and 6. Their relative changes are about 4.08% and 200%, giving a factor of 49. This measures geometry only. It cannot establish deceptive intent or quantify a reader's reaction.

Use solid, unstacked bars on a common linear scale. B reads numeric ticks on the left or along the top or bottom. Bar fitting may skip categories, misread units or confuse grouped and stacked charts. Verify outlines, source values and units before exporting. A manual ruler export includes the original image. Keep the app on localhost.

## Research workflows

Run commands from the repository root. Dataset downloads require network access. Scripts use a sibling folder **../work/** for caches and generated files. Choose a dedicated project parent to avoid sharing caches with unrelated checkouts. CSV inventories and local reports are generated beside the scripts. Git excludes these files.

### 1. Review real tables and generate controlled pairs

    python review_statista.py

Inspect the local Pair-review.csv, publisher screenshots and source tables in ../work/pairs. The script checks the recorded file hashes and numeric sequence digests for the original sample. This is a 24-table sanity check. It does not validate the larger corpus. After review, run

    python generate.py
    python verify_render.py

The generator creates matched controls, truncated baselines, inversions, uneven scales and perspective projections in ../work/controlled. The manifest records the transformation, source group, tick positions and bar endpoints. All variants of a table share a split. Exact rendering parameters describe the transformation, not perceived severity.

### 2. Review Misviz before scoring

    python benchmark.py dev
    python benchmark.py val
    python review_inputs.py

Check input_review.csv and the images for mismatched labels, duplicate families, missing sources and unsupported layouts. Read the [input audit](Dataset-review.md). After reviewing the inputs, run

    python extract.py dev
    python detector.py dev
    python coverage_dev.py
    python extract.py val
    python evaluate.py
    python report.py

The dev commands enable cached examples in the app. Evaluation creates audit.csv and the report script builds Benchmark.html. The published pilot used 39 development and 112 validation images. Source availability varies. A different cohort changes the comparison. Keep test images sealed until eligibility criteria and methods are frozen.

### 3. Compare generated and real images

    python transfer.py

Complete both workflows first. The script checks local image hashes against the local audit before scoring. It replaces transfer.json and generates transfer.csv. Compare the image cohort with the original run before interpreting changes. The original pilot caught 39 of 45 synthetic truncations on held-out tables and 4 of 22 real validation positives. See the [experiment notes](Experiment.md), [table review](Dataset-selection.md) and [aggregate results](transfer.json).

## Tests

    python -m unittest discover -s tests -v
    node test_ruler.cjs

The first command uses illustrative values and tests startup without a CSV. The second uses Node.js with a mock canvas and no npm dependencies. After preparing development examples 259, 1623, 2507 and 201, run **python test_ui.py** for the data-dependent app checks.

## Data and reuse

- [Chart-to-Text](https://aclanthology.org/2022.acl-long.277/) supplies the Statista pilot tables. [Source hashes](Source-hashes.txt) identify the reviewed files.
- [Misviz](https://aclanthology.org/2026.acl-long.398/) supplies published chart examples. See the [pinned source](https://github.com/UKPLab/acl2026-misviz/tree/6a6612b4a3216ea4eaef157043347c0405d70f0a). Derived annotations follow [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The repository excludes source images, CSV files, rendered datasets, caches, environment files and model weights. Publisher images and tables retain their original rights. Check dataset terms before reuse, redistribution or commercialization.
