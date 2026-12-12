"""Conditional lie-factor bounds for rounded values and uncertain endpoints and a fixed pair."""

import math, re
import numpy as np
from decimal import Decimal
from geometry import numbers


def radius(label):
    """Half of the last displayed place in the label's own unit."""
    s = str(label).strip().replace(",", "")
    token = re.search(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", s)
    if not token:
        raise ValueError("No numeric precision")
    return float(Decimal("0.5").scaleb(Decimal(token[0]).as_tuple().exponent))


def manual_radius(v):
    return radius(str(int(v)) if float(v).is_integer() else str(v))


def attach_precision(g, boxes, trace):
    if not g:
        return
    if "rounding" in g:
        return
    if g.get("source") == "Axis estimate":
        anchors = trace.get("anchors")
        if not anchors:
            return
        (v1, r1), (v2, r2) = anchors
        weights = [(v - v1) / (v2 - v1) for v in g["values"]]
        g["rounding"] = [abs(1 - t) * r1 + abs(t) * r2 for t in weights]
        g["precision_source"] = "tick envelope"
        return
    if "display_labels" in g:
        g["rounding"] = [radius(s) for s in g["display_labels"]]
    else:
        tokens = [
            (x, y, v, u, t) for p, t, c in boxes for x, y, v, u in numbers([(p, t, c)])
        ]
        labels = []
        for (x, y, w, h), value in zip(g["bars"], g["values"]):
            hor = g["direction"] == "horizontal"
            candidates = [
                (abs(X - x - w) if hor else abs(Y - y), t)
                for X, Y, v, u, t in tokens
                if v == value
                and (u == g["unit"] or (g.get("inferred_percent") and u == ""))
                and (
                    abs(Y - y - h / 2) < 0.6 * h
                    if hor
                    else abs(X - x - w / 2) < 0.8 * w
                )
            ]
            if not candidates:
                return
            labels.append(min(candidates)[1])
        g["display_labels"] = labels
        g["rounding"] = [radius(t) for t in labels]
    g["precision_source"] = "printed"


def unsafe_reference(values):
    if min(values) < 0 < max(values):
        return "Mixed signs make the relative comparison ambiguous."
    if min(values) <= 0:
        return "A positive reference is required."
    return None


def factor(g, pair=None, *, endpoint_px=2):
    def unavailable(reason):
        return dict(value=None, confidence="Unavailable", reason=reason)

    if not g:
        return unavailable("No comparable pair of measured bars.")
    v, l = g["values"], g["lengths"]
    a, b = pair if pair is not None else (int(np.argmin(v)), int(np.argmax(v)))
    reason = unsafe_reference(v)
    if reason:
        return unavailable(reason)
    if v[a] == v[b] or l[a] <= 0:
        return unavailable(
            "Unequal values and a positive reference length are required."
        )
    radii = g.get("rounding")
    if radii is None:
        if g.get("source"):
            return unavailable("Displayed precision could not be established.")
        radii = [manual_radius(x) for x in v]
    x, y = v[a], v[b]
    dx, dy = radii[a], radii[b]
    if min(x - dx, y - dy) <= 0:
        return unavailable("The rounding interval reaches a nonpositive value.")
    data = y / x - 1
    visual = l[b] / l[a] - 1
    low = (y - dy) / (x + dx) - 1
    high = (y + dy) / (x - dx) - 1
    point = abs(visual / data)
    if endpoint_px < 0 or not math.isfinite(endpoint_px):
        raise ValueError("Invalid endpoint uncertainty")
    delta = 2 * endpoint_px
    left = max(0, l[b] - delta) / (l[a] + delta) - 1
    right = (l[b] + delta) / (l[a] - delta) - 1 if l[a] > delta else math.inf
    smallest = max(0, left, -right)
    largest = max(abs(left), abs(right))
    lower = smallest / max(abs(low), abs(high))
    upper = None if low <= 0 <= high or not math.isfinite(largest) else largest / min(abs(low), abs(high))
    if largest == 0:
        upper = 0.0
    wide = upper is None or upper - lower > 0.25 * point
    includes_one = lower <= 1 and (upper is None or upper >= 1)
    return dict(
        pair=[a + 1, b + 1],
        data_pct=100 * data,
        visual_pct=100 * visual,
        value=point,
        reversed=visual * data < 0,
        confidence="Low",
        lower=lower,
        upper=upper,
        wide=wide,
        includes_one=includes_one,
        endpoint_px=endpoint_px,
        visual_bounds_pct=[100 * left, None if math.isinf(right) else 100 * right],
        half_steps=[dx, dy],
        data_bounds_pct=[100 * low, 100 * high],
    )


def interval_text(f):
    if f["value"] is None:
        return "Unavailable"
    lo = math.floor(f["lower"] * 100) / 100
    if f["upper"] is None:
        return f"{lo:.2f}–∞×"
    hi = math.ceil(f["upper"] * 100) / 100
    return f"{lo:.2f}–{hi:.2f}×"
