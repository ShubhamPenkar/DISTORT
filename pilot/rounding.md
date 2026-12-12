# Lie factor under rounding

Use a fixed pair. The automatic comparison runs from the smallest measured value to the largest, with first occurrence breaking ties. A selected pair retains the chosen order. Keep lengths fixed. For each printed label use ± half the final displayed place in its own units. For example, 4 permits 3.5–4.5, 4.00 permits 3.995–4.005 and 70.73% permits 70.725–70.735%. Preserve OCR trailing zeros and scale half-steps when converting units.

Let the reference and comparison intervals be [x₋, x₊] and [y₋, y₊]. The data change interval is [y₋/x₊ − 1, y₊/x₋ − 1]. Divide the absolute visual change |L₂/L₁ − 1| by the greatest absolute data change for the lower bound and by the least absolute change for the upper bound. If the change interval touches zero and the visual change is nonzero, the upper bound is unbounded (null in JSON with a finite lower bound). Equal nominal values, nonpositive ranges, mixed signs or missing precision withhold the factor. Reversal is shown separately. Display endpoints round outward.

**Low confidence** applies if the interval includes 1, is unbounded, or its full width exceeds 25% of the nominal factor. The width rule is a reporting convention, not calibrated. Only otherwise clean, complete matches can be moderate. Axis-derived, partial, recovered and manual measurements stay low. This replaces the previous 1% suppression and does not change the detector's separate 1% relative pixel offset.

For axis-derived values, propagate tick rounding with the absolute weights of the fitted linear calibration. Ordinary least squares uses its prediction weights. Two-tick calibration uses interpolation or extrapolation weights. Treating the two predictions as independently variable gives a conservative envelope. Streamlit manual edits use the parsed numbers and may lose trailing zeros. The standalone ruler uses typed precision.

These are rounding bounds, not statistical confidence intervals. They exclude OCR mistakes, uncertain bar boundaries, perspective and the risk that a selected subset misrepresents the full chart. See the [per-warning results](evidence.md) and [implementation](../uncertainty.py).
