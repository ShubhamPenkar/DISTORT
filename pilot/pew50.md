# Pew prevalence pilot

**Pew 42 is a development set.** Matching was adjusted after inspecting its unresolved charts. The 0/27 fitted false-positive result is in-sample. Reserve all 50 pilot articles from independent evaluation.

One reviewer, 50 candidates, no model suggestions. Open **Pew50.html** locally. Click the image to zoom. Choose an answer, add a short evidence note, then use Next. Check all 50 before exporting CSV. Export periodically and before closing because local draft storage depends on the browser. Pew50-blank.csv is a matching backup sheet.

Judge the shared numeric bar origin, left or bottom as appropriate. Use **yes** for zero and **no** for a clearly nonzero origin. Require a visible origin label or a reliable scale calibrated from at least two ticks. Use **unclear** for inadequate evidence, unreadable scales or ambiguous breaks. Missing labels alone cannot establish truncation. Use **exclude** for non-bars, floating bars or incompatible scales. Record reasons and keep every row, including exclusions. Do not replace cases or consult predictions.

Report all four counts and blanks separately. After completion report assessable coverage (yes + no)/50 and estimated nonzero prevalence no/(yes + no) with a 95% Wilson interval. If no cases are assessable, leave prevalence undefined. This estimates prevalence among readable candidates only. A single review cannot measure agreement. Reserve these articles from the later independent [annotation study](evaluation-plan.md).

## Reproduction for the coordinator

Run **python fetch_pew.py** then **python pew50.py** from the repository root using the committed [overlap inventory](overlap.json). The [sampler](../pew50.py) sorts 732 candidates with no flagged overlap by Pew ID and draws 50 without replacement using seed 20261216. All 50 have different article IDs. Absence of overlap signals cannot guarantee independence. The [draw manifest](pew50.json) records source IDs and hashes. The [template](../review_template.html) becomes a self-contained local file after generation. Keep embedded images and review exports local.
