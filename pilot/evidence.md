# Evidence on Misviz validation warnings

B is the default. C adds geometry when axes are unresolved. This table covers every C warning, including all B warnings. These are exploratory measurements on validation. See [decision metrics](misses.md) and [raw measurements](flag-evidence.json).

For a reproducible pair, take the smallest measured data value as reference and the largest as comparison. Break ties by first occurrence. The lie factor is |(L2/L1 − 1) / (V2/V1 − 1)|. Each displayed value is varied by half its last printed unit. Combined bounds add ±2 px per endpoint. See [interval method](rounding.md) for tick estimates and edge cases. The app reports reversed direction separately. A factor of 1 means proportional change. This describes the chosen pair and does not measure perceived harm or intent. Selecting a different pair can change the result.

See the [case-by-case confidence audit](matching.md). Moderate confidence requires the redraw checks and a finite interval excluding 1 with width at most 25% of the point estimate. Low includes partial groups, estimates based on the axis itself, and uncertain matches. These are evidence labels, not probabilities. The fallback for thin bars or a panel uses the detected tick scale and is restricted to measurement. Chart 42 covers a subset, 1461 covers the left panel, and 1697 covers a subset of grouped bars. Verify these manually. Chart 1694 reverses direction.

| Row | Rule | Bars | Visual change | Data change | Rounding only | Combined | Confidence | Reconstruction |
|---|---|---|---:|---:|---:|---:|---|---|
| 1 | B + C | 2 to 1 | +986.67% | +49.88% | 14.67–28.64× | 10.95–41.17× | Low | Missing direct OCR values for every bar. |
| 42 | B + C | 4 to 1 | +418.10% | +28.35% | 14.73–14.77× | 14.00–15.55× | Low | Missing direct OCR values for every bar. |
| 48 | C only | 3 to 1 | +155.71% | +7.22% | 20.08–23.30× | 17.60–26.53× | Low | Requires complete-series confirmation |
| 158 | C only | 5 to 1 | +763.64% | +7.63% | 99.83–100.22× | 80.44–128.32× | Low | Partial extraction. One unreadable label was omitted. |
| 299 | B + C | 1 to 4 | +198.48% | +7.50% | 8.17–∞× | 7.69–∞× | Low | Unmatched numeric text may indicate omitted bars. |
| 341 | B + C | 1 to 3 | +372.22% | +16.37% | 22.73–22.74× | 16.37–32.73× | Low | Bar endpoints disagree with the tick calibration. |
| 375 | C only | 1 to 3 | +184.38% | +98.74% | 1.86–1.87× | 1.43–2.43× | Low | Unmatched numeric text may indicate omitted bars. |
| 465 | B + C | — | — | — | — | — | Unavailable | Missing direct OCR values for every bar. |
| 1003 | B + C | 2 to 5 | +99.57% | +15.66% | 5.86–6.93× | 5.57–7.29× | Low | A matched value has OCR confidence below 90%. |
| 1373 | B + C | 6 to 1 | +152.27% | +17.52% | 8.69–8.70× | 7.01–10.71× | Low | Missing direct OCR values for every bar. |
| 1461 | B + C | 1 to 2 | +131.70% | +9.29% | 14.10–14.26× | 13.78–14.60× | Low | Missing direct OCR values for every bar. |
| 1471 | B + C | 8 to 1 | +134.48% | +42.00% | 2.68–3.87× | 2.51–4.15× | Low | Bar endpoints disagree with the tick calibration. |
| 1482 | B + C | 4 to 2 | +137.93% | +14.24% | 6.11–21.22× | 5.46–23.72× | Low | Missing direct OCR values for every bar. |
| 1535 | C only | 3 to 1 | +100.55% | +31.97% | 3.14–3.15× | 3.04–3.26× | Low | Unmatched numeric text may indicate omitted bars. |
| 1652 | B + C | 4 to 1 | +68.42% | +16.11% | 4.17–4.33× | 4.07–4.43× | Moderate | Requires complete-series confirmation |
| 1694 | B + C | 2 to 1 | -84.40% | +6.13% | 12.23–15.70× | 11.74–16.29× | Low | Missing direct OCR values for every bar. |
| 1697 | B + C | 9 to 6 | +166.14% | +15.33% | 10.65–11.02× | 10.17–11.55× | Low | Missing direct OCR values for every bar. |
| 2325 | B + C | — | — | — | — | — | Unavailable | Missing direct OCR values for every bar. |

Chart 158 compares 22 and 190 px. Allowing 18–26 and 186–194 px widens the interval from 99.83–100.22× to 80.44–128.32×. Its partial match already warranted low confidence. Only 48 changes confidence, from moderate to low because the combined width exceeds 25%. Of 18 warnings, 15 are low, 1652 is moderate and two lack a factor.

465 is a single stacked column. 2325 is a paired dot plot. Neither has two comparable bars. The overlay shows only measurable evidence. No numerical factor is assigned.

## Reading an overlay

Gold lines measure bar lengths. Green shows the median bar base, pink shows fitted zero. Coordinates use source pixels from the top left. When zero lies beyond the image, the dashed edge marker gives direction and the lower scale strip shows true relative spacing against the white image span. The image itself is never stretched to bring zero into view.

## Reconstruction gate

The [app](../app.py) requires a single series with a distinct OCR token for each bar, matching units, at least three distinct values, OCR scores ≥0.90, positive slope and R² ≥0.999. Unexplained numeric tokens, a larger competing group or inconsistent tick calibration block redraw. This stricter display gate does not change the detector. Users must confirm every bar exactly once because OCR can miss a bar and its label together. Manual, edited, axis-derived and partial measurements remain evidence only. Zero-based bars use source order and OCR units where read. Category names are not inferred.

Reproduce with **python flag_evidence.py** after the [candidate replay](misses.md). Publisher images stay local.
