"""Exploratory geometry check for printed labels. Never uses inferred axis values."""

from geometry import groups, numbers
import numpy as np
import json
from pathlib import Path
from functools import lru_cache


@lru_cache
def thresholds():
    return json.loads(
        (Path(__file__).resolve().parent / "pilot/thresholds.json").read_text()
    )


def fit(values, lengths, limits=None):
    v = np.asarray(values, float)
    l = np.asarray(lengths, float)
    if len(set(v)) < 3 or min(v) <= 0 or np.ptp(l) < 20 or np.ptp(v) < 0.05 * max(v):
        return None
    slope, intercept = np.polyfit(v, l, 1)
    if slope <= 0:
        return None
    r2 = 1 - sum((l - slope * v - intercept) ** 2) / sum((l - l.mean()) ** 2)
    zero = -intercept
    r_min, px_min, rel_min = limits if limits is not None else thresholds()
    return dict(
        n=len(l),
        within=bool(0 < zero / slope < min(v)),
        r2=float(r2),
        zero_offset_px=float(zero),
        baseline=float(zero / slope),
        fraction=float(zero / max(l)),
        flag=bool(
            r2 >= r_min
            and zero >= px_min
            and zero / max(l) >= rel_min
            and 0 < zero / slope < min(v)
        ),
    )


def printed(im, boxes, g, limits=None, evidence=None):
    if g and g["source"] == "Printed labels":
        return fit(g["values"], g["lengths"], limits)
    w, h = im.size
    nums = list(numbers(boxes))
    # Allow labels aligned in a strip above a set of vertical columns.
    for contrast in (False, True):
        d, bars = max(groups(im, contrast), key=lambda p: len(p[1]), default=("", []))
        if d != "vertical" or len(bars) < 3:
            continue
        matches = []
        for x, y, b, l in bars:
            opts = [
                (abs(Y - y), v, u)
                for X, Y, v, u in nums
                if abs(X - x - b / 2) < b * 0.65 and 0 < y - Y < 0.25 * h
            ]
            if not opts:
                break
            matches.append(min(opts))
        if len(matches) == len(bars) and len({u for _, v, u in matches}) == 1:
            values = [v for _, v, u in matches]
            lengths = [r[3] for r in bars]
            if evidence is not None:
                evidence.update(
                    direction=d,
                    bars=bars,
                    lengths=lengths,
                    values=values,
                    unit=matches[0][2],
                    source="Strip estimate",
                    base=None,
                )
            return fit(values, lengths, limits)
    return None
