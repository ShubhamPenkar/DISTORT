"""Conservative printed-label recovery after ordinary measurement fails."""

import cv2
import numpy as np


def aligned(bars, tokens, height):
    """Require one unambiguous, complete row of distinct OCR positions."""
    rows = set()
    for _, center, _, unit in tokens:
        row = []
        for x, y, width, length in bars:
            options = [
                (X, Y, v, u)
                for X, Y, v, u in tokens
                if u == unit
                and abs(Y - center) <= max(3, 0.009 * height)
                and abs(X - x - width / 2) < 0.65 * width
                and 0 < y - Y < 0.25 * height
            ]
            if len(options) != 1:
                break
            row.append(options[0])
        if len(row) == len(bars) and len(set(row)) == len(row):
            rows.add(tuple(row))
    if len(rows) == 1:
        return list(rows.pop())


def reliable(direction, bars, values, unit):
    lengths = [b[2 if direction == "horizontal" else 3] for b in bars]
    if len(set(values)) < 3 or min(values) <= 0 or max(values) / min(values) >= 100:
        return
    if all(1900 <= v <= 2100 for v in values) or np.ptp(lengths) < 20:
        return
    if np.corrcoef(lengths, values)[0, 1] > 0.94:
        return dict(
            direction=direction,
            bars=bars,
            values=values,
            lengths=lengths,
            unit=unit,
            source="Printed labels",
            base=None,
        )


def recover(im, tokens, vertical_groups):
    if len(tokens) < 3:
        return
    w, h = im.size
    for bars in vertical_groups:
        if len(bars) < 3:
            continue
        row = aligned(bars, tokens, h)
        if row:
            unit = row[0][3]
            result = reliable("vertical", bars, [t[2] for t in row], unit)
            if result:
                return dict(result, matching="aligned row")
    # Saturated backgrounds can merge the bars into one component.
    # Check individual color planes for a common origin and labels at the ends.
    k = min(1, 1200 / max(w, h))
    a = np.asarray(im.resize((round(w * k), round(h * k))).convert("RGB"))
    H, W = a.shape[:2]
    kernel = np.ones((max(3, int(0.017 * H)), max(3, int(0.02 * W))), np.uint8)
    solutions = {}
    for plane in cv2.split(a):
        mask = cv2.morphologyEx((plane > 127).astype("uint8"), cv2.MORPH_OPEN, kernel)
        stats = cv2.connectedComponentsWithStats(mask)[2][1:].tolist()
        rects = [
            r[:4]
            for r in stats
            if 0.04 * W < r[2] < 0.93 * W
            and 0.03 * H < r[3] < 0.3 * H
            and r[4] > 0.8 * r[2] * r[3]
        ]
        for left, _, _, height in rects:
            bars = sorted(
                (
                    [round(v / k) for v in r]
                    for r in rects
                    if abs(r[0] - left) < 0.01 * W and abs(r[3] - height) < 0.2 * height
                ),
                key=lambda r: r[1],
            )
            if len(bars) < 3:
                continue
            matches = []
            for x, y, b, l in bars:
                opts = [
                    t
                    for t in tokens
                    if abs(t[1] - y - l / 2) < 0.45 * l and 0 < t[0] - x - b < 0.08 * w
                ]
                if len(opts) != 1:
                    break
                matches.append(opts[0])
            if len(set(matches)) != len(bars) or len({t[3] for t in matches}) != 1:
                continue
            result = reliable(
                "horizontal", bars, [t[2] for t in matches], matches[0][3]
            )
            if result:
                solutions[tuple(matches)] = dict(result, matching="color channel")
    if len(solutions) == 1:
        return next(iter(solutions.values()))


def horizontal_labels(width, tokens, candidates):
    """Match full rows when horizontal bar labels are inset or share a percent unit.

    Do not select a subset by fit quality. Ambiguous rows or competing
    assignments stay unresolved. Only the first label may declare a shared %.
    """
    solutions = {}
    seen = set()
    for direction, bars in candidates:
        if direction != "horizontal" or len(bars) < 3:
            continue
        bars = sorted(bars, key=lambda b: b[1])
        key = tuple(map(tuple, bars))
        if key in seen:
            continue
        seen.add(key)
        matches = []
        for x, y, w, h in bars:
            opts = [
                t
                for t in tokens
                if x < t[0] < x + w + 0.08 * width and abs(t[1] - y - h / 2) < 0.5 * h
            ]
            if len(opts) != 1:
                break
            matches.append(opts[0])
        if len(matches) != len(bars) or len(set(matches)) != len(matches):
            continue
        units = [t[3] for t in matches]
        shared = units == ["%"] + [""] * (len(matches) - 1)
        if not shared and len(set(units)) != 1:
            continue
        # Keep aligned labels anchored at one end, centred, or at the tip.
        anchors = [set() for _ in bars]
        for marks, (x, y, w, h), (X, Y, v, u) in zip(anchors, bars, matches):
            if abs(X - x - w) < 0.08 * width:
                marks.add("end")
            if X - x < 0.08 * width:
                marks.add("start")
            if abs((X - x) / w - 0.5) < 0.15:
                marks.add("middle")
        if not set.intersection(*anchors):
            continue
        solutions[key] = (bars, matches, shared)
    if len(solutions) != 1:
        return None
    bars, matches, shared = next(iter(solutions.values()))
    result = reliable("horizontal", bars, [t[2] for t in matches], matches[0][3])
    if result:
        return dict(result, matching="horizontal row", inferred_percent=shared)
