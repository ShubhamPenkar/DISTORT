"""OCR retry limited to gaps in an established numeric label layout."""

import re
from decimal import Decimal
import cv2
import numpy as np
from geometry import groups, numbers, measure
from printed import printed


def normalized(boxes):
    commas = re.compile(r"([$£€]?\d+),(\d{1,2})(%?)")
    if sum(bool(commas.fullmatch(t.strip())) for _, t, c in boxes if c > 0.75) < 3:
        return boxes
    return [
        (p, commas.sub(r"\1.\2\3", t.strip()) if commas.fullmatch(t.strip()) else t, c)
        for p, t, c in boxes
    ]


def main_group(im):
    return max(
        (z for c in [False, True] for z in groups(im, c)),
        key=lambda z: (len(z[1]), sum(b * l for x, y, b, l in z[1])),
        default=("", []),
    )


def currency(boxes):
    pattern = re.compile(r"([$£€])(\d+(?:\.\d+)?)([mMbB])")
    matches = [pattern.fullmatch(t.strip()) for _, t, c in boxes]
    units = {(m[1], m[3].lower()) for m in matches if m}
    if len({u[0] for u in units}) != 1 or len(units) != 2:
        return boxes
    return [
        (
            p,
            m[1]
            + format(Decimal(m[2]) * (1000 if m[3].lower() == "b" else 1), "f")
            + "m",
            c,
        )
        if m
        else row
        for row, m in zip(boxes, matches)
        for p, t, c in [row]
    ]


def proposals(im, boxes, direction, bars):
    if len(bars) < 3:
        return []
    hor = direction == "horizontal"
    anchors = []
    missing = []
    for x, y, w, h in bars:
        found = []
        for p, t, c in boxes:
            numeric = list(numbers([(p, t, c)]))
            if not numeric:
                continue
            X, Y, _, _ = numeric[0]
            if (
                (abs(Y - y - h / 2) < 0.55 * h and abs(X - x - w) < 0.08 * im.width)
                if hor
                else (abs(X - x - w / 2) < 0.55 * w and abs(Y - y) < 0.085 * im.height)
            ):
                found.append(
                    (
                        X - x - w if hor else Y - y,
                        np.ptp(p, axis=0)[1],
                        np.ptp(p, axis=0)[0],
                    )
                )
        if len(found) == 1:
            anchors.append(found[0])
        elif not found:
            missing.append((x, y, w, h))
    if len(anchors) < 2 or not missing or len(missing) > len(anchors):
        return []
    offset, th, tw = map(float, np.median(anchors, axis=0))
    if th < 4:
        return []
    result = []
    for x, y, w, h in missing:
        if hor:
            cy = y + h / 2
            cx = x + w + offset
            if offset < 0:
                cx = max(x + w / 2, cx)
            half = min(tw * 0.8, 0.49 * w) if offset < 0 else tw * 0.65
        else:
            cx = x + w / 2
            cy = y + offset
            half = min(w * 0.56, tw * 0.85)
        left, top = max(0, round(cx - half)), max(0, round(cy - th * 0.52))
        right, bottom = (
            min(im.width, round(cx + half)),
            min(im.height, round(cy + th * 0.52)),
        )
        if right - left < 5 or bottom - top < 5:
            continue
        if hor and offset < 0:
            right = min(right, x + w)
        if not hor and offset > 0:
            bottom = min(bottom, y + h)
        if right - left < 5 or bottom - top < 5:
            continue
        p = [[left, top], [right, top], [right, bottom], [left, bottom]]
        gray = np.asarray(im.crop((left, top, right, bottom)).convert("L"))
        if np.ptp(gray) < 35:
            continue
        if np.median(gray) < 155:
            gray = 255 - gray
        large = cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        binary = cv2.threshold(large, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        # Grid lines entering from the crop boundary are not trailing minus signs.
        for x0, y0, b, l, area in cv2.connectedComponentsWithStats(
            (binary == 0).astype("uint8")
        )[2][1:]:
            if (
                (x0 == 0 or x0 + b == binary.shape[1])
                and b > 4 * l
                and l < 0.15 * binary.shape[0]
            ):
                for img in [large, binary]:
                    img[y0 : y0 + l, x0 : x0 + b] = 255
        result.append(
            (p, [cv2.cvtColor(k, cv2.COLOR_GRAY2BGR) for k in [large, binary]])
        )
    return result


def retry_boxes(im, boxes, engine):
    decimal = normalized(boxes)
    fixed = currency(decimal)
    direction, bars = main_group(im)
    merged = []
    if direction == "vertical" and len(bars) >= 3:
        for row in fixed:
            p, t, _ = row
            xs, ys = zip(*p)
            if not t.isdigit():
                continue
            covered = [
                x + w / 2
                for x, y, w, h in bars
                if min(xs) < x + w / 2 < max(xs)
                and abs(sum(ys) / 4 - y) < 0.085 * im.height
            ]
            if len(covered) >= 2:
                merged.append(row)
    retained = [r for r in fixed if r not in merged]
    crops = proposals(im, retained, direction, bars)
    added = []
    if crops:
        readings, _ = engine().text_rec(
            [variant for _, images in crops for variant in images]
        )
        for j, (p, _) in enumerate(crops):
            first, second = readings[2 * j : 2 * j + 2]
            label = first[0].strip()
            if label != second[0].strip():
                continue
            token = (p, label, float(max(first[1], second[1])))
            if list(numbers([token])):
                added.append(token)
    for p, t, c in merged:
        xs, ys = zip(*p)
        parts = sorted(
            (sum(x) / 4, v)
            for q, v, s in added
            for x, y in [list(zip(*q))]
            if min(xs) < sum(x) / 4 < max(xs)
            and abs(sum(y) / 4 - sum(ys) / 4) < 0.085 * im.height
        )
        if len(parts) < 2 or "".join(v for _, v in parts) != t:
            return boxes, dict(merged_rejected=True, attempts=len(crops), accepted=0)
    return retained + added, dict(
        decimal_comma=decimal != boxes,
        currency_millions=fixed != decimal,
        merged=len(merged),
        attempts=len(crops),
        accepted=len(added),
    )


def recover_fit(im, boxes, g, prior, engine, limits):
    if prior:
        return g, prior, None
    candidate, info = retry_boxes(im, boxes, engine)
    if candidate == boxes:
        return g, None, info
    updated = measure(im, candidate)
    if not updated or updated["source"] != "Printed labels":
        return g, None, info
    result = printed(im, candidate, updated, limits=limits)
    if not result:
        return g, None, info
    from uncertainty import attach_precision

    attach_precision(updated, candidate, {})
    if info["currency_millions"] and "rounding" in updated:
        # Preserve original precision when billions are expressed in millions.
        from uncertainty import radius

        for j, v in enumerate(updated["values"]):
            matches = [
                radius(t) * 1000
                for p, t, c in boxes
                for X, Y, n, u in numbers([(p, t, c)])
                if u.lower().endswith("b") and abs(n * 1000 - v) < 1e-8
            ]
            if matches:
                updated["rounding"][j] = max(matches)
    return dict(updated, ocr_retry=info), result, info
