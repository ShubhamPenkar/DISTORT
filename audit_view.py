"""Flag evidence. Estimated scales can support a measurement, never a redraw."""

import io, json
from statistics import median
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import cv2
from geometry import numbers, groups, measure
from detector import axis_review
from printed import fit, printed
from evidence import font

LIMITS = json.loads((Path(__file__).parent / "pilot/noise-thresholds.json").read_text())


def unsafe_reference(values):
    """Scale-invariant display guard. Independent of detector thresholds."""
    lo, hi = min(values), max(values)
    if lo < 0 < hi:
        return "Mixed signs make the relative comparison ambiguous."
    if lo <= 0:
        return "A positive reference is required."
    if lo <= 0.01 * hi:
        return "Smallest value is at most 1% of the largest. Relative effects are unstable."
    return None


def factor(g):
    if not g:
        return dict(
            value=None,
            confidence="Unavailable",
            reason="No comparable pair of measured bars.",
        )
    v, l = g["values"], g["lengths"]
    reason = unsafe_reference(v)
    if reason:
        return dict(value=None, confidence="Unavailable", reason=reason)
    a, b = int(np.argmin(v)), int(np.argmax(v))
    if v[a] <= 0 or v[a] == v[b] or l[a] <= 0:
        return dict(
            value=None,
            confidence="Unavailable",
            reason="A positive reference and unequal data values are required.",
        )
    data = v[b] / v[a] - 1
    visual = l[b] / l[a] - 1
    return dict(
        pair=[a + 1, b + 1],
        data_pct=100 * data,
        visual_pct=100 * visual,
        value=abs(visual / data),
        reversed=visual < 0,
        confidence="Low",
    )


def gate(im, boxes, g, ticks, trace):
    if not g or g["source"] != "Printed labels":
        return "Missing direct OCR values for every bar."
    if g.get("ocr_retry"):
        return "Recovered OCR is provisional. Verify the values manually."
    if g.get("inferred_percent"):
        return "Only the first label shows %. The remaining units are inferred."
    v, l = g["values"], g["lengths"]
    bars = g["bars"]
    if len(v) != len(bars) or len(l) != len(bars) or len(set(v)) < 3:
        return "Need at least three distinct values and a complete bar group."
    f = fit(v, l, LIMITS)
    if not f or f["r2"] < 0.999:
        return "Printed values fail the clean linear fit (R² ≥ 0.999)."
    hor = g["direction"] == "horizontal"
    if trace:
        if (trace["step"] > 0) != hor:
            return "Tick direction conflicts with measured bars."
        for (x, y, w, h), val in zip(bars, v):
            if abs((x + w if hor else y) - trace["zero"] - val * trace["step"]) > max(
                4, 0.015 * max(l)
            ):
                return "Bar endpoints disagree with the tick calibration."
    if any(
        len(group) > len(v)
        for c in (False, True)
        for d, group in groups(im, c)
        if d == g["direction"]
    ):
        return "Another candidate group contains more bars."
    tokens = list(numbers(boxes))
    confident = set(numbers([row for row in boxes if row[2] >= 0.90]))
    used = set()
    for (x, y, w, h), val in zip(bars, v):
        hits = []
        for j, (X, Y, V, u) in enumerate(tokens):
            near = (
                (abs(Y - y - h / 2) < h * 0.55 and abs(X - x - w) < im.width * 0.08)
                if hor
                else (abs(X - x - w / 2) < w * 0.62 and abs(Y - y) < im.height * 0.085)
            )
            if near and u == g["unit"] and V == val:
                hits.append(j)
        if len(hits) != 1 or hits[0] in used:
            return "A bar has a missing, reused or ambiguous printed label."
        if tokens[hits[0]] not in confident:
            return "A matched value has OCR confidence below 90%."
        used.add(hits[0])
    for j, (X, Y, V, u) in enumerate(tokens):
        if j in used:
            continue
        if (
            trace
            and V in ticks
            and abs((X if hor else Y) - trace["zero"] - trace["step"] * V)
            < max(5, 0.015 * max(im.size))
        ):
            continue
        return "Unmatched numeric text may indicate omitted bars."
    return None


def horizontal_strips(im, trace, ticks):
    """Measure a partial series of thin horizontal bars, for evidence only."""
    rgb = np.asarray(im.convert("RGB"))
    h, w = rgb.shape[:2]
    expected = trace["zero"] + trace["step"] * min(ticks)
    if not 0 <= expected < w:
        return []
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    sat = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 1]
    options = []
    for mask in (sat > 85, gray < 125):
        m = cv2.morphologyEx(
            mask.astype("uint8"),
            cv2.MORPH_OPEN,
            np.ones((max(3, h // 180), max(3, w // 100)), "uint8"),
        )
        rects = [
            r[:4]
            for r in cv2.connectedComponentsWithStats(m)[2][1:].tolist()
            if abs(r[0] - expected) < 0.03 * w
            and r[2] > 0.04 * w
            and 0.01 * h < r[3] < 0.25 * h
            and r[4] > 0.65 * r[2] * r[3]
        ]
        for x, y, b, l in rects:
            group = [
                r for r in rects if abs(x - r[0]) < 0.01 * w and abs(l - r[3]) < 0.3 * l
            ]
            if len(group) >= 3 and max(r[2] for r in group) > 0.15 * w:
                options.append(sorted(group, key=lambda r: r[1]))
    return max(options, key=len, default=[])


def vertical_panel(im, trace, ticks, boxes):
    """Limit estimates to the panel immediately right of the fitted ticks."""
    rgb = np.asarray(im.convert("RGB"))
    h, w = rgb.shape[:2]
    expected = trace["zero"] + trace["step"] * min(ticks)
    if trace["step"] >= 0 or not 0 <= expected < h:
        return []
    tokens = list(numbers(boxes))
    axis = [
        x
        for x, y, v, u in tokens
        if v in ticks and abs(y - trace["zero"] - v * trace["step"]) < 0.02 * h
    ]
    if len(axis) < 3:
        return []
    left = median(axis)
    right = min(
        (
            x
            for x, y, v, u in tokens
            if x > left + 0.1 * w
            and sum(abs(X - x) < 0.025 * w for X, Y, V, U in tokens) >= 3
        ),
        default=w,
    )
    mask = (cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY) < 180) | (
        cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[:, :, 1] > 110
    )
    m = cv2.morphologyEx(
        mask.astype("uint8"),
        cv2.MORPH_OPEN,
        np.ones((max(3, h // 45), max(3, w // 50)), "uint8"),
    )
    bars = sorted(
        [x, y, b, l]
        for x, y, b, l, area in cv2.connectedComponentsWithStats(m)[2][1:].tolist()
        if left < x
        and x + b < right
        and b < 0.33 * w
        and l > 0.04 * h
        and area > 0.8 * b * l
        and abs(y + l - expected) < 0.04 * h
    )
    if bars and max(r[2] for r in bars) <= 1.25 * min(r[2] for r in bars):
        return bars
    return []


def axis_bars(im, trace, hor, ticks, boxes):
    # Only estimate values along a fitted tick axis. Never feed these back into detection.
    direction = "horizontal" if hor else "vertical"
    bars = max(
        (b for c in (False, True) for d, b in groups(im, c) if d == direction),
        key=len,
        default=[],
    )
    if not bars and hor:
        bars = horizontal_strips(im, trace, ticks)
    if not bars and not hor:
        bars = vertical_panel(im, trace, ticks, boxes)
    if not bars:
        return None
    values = [
        ((x + w if hor else y) - trace["zero"]) / trace["step"] for x, y, w, h in bars
    ]
    if min(values) <= 0:
        return None
    base = (
        median([x if hor else y + h for x, y, w, h in bars]) - trace["zero"]
    ) / trace["step"]
    return dict(
        direction=direction,
        values=values,
        bars=bars,
        lengths=[b[2 if hor else 3] for b in bars],
        base=base,
        unit="",
        source="Axis estimate",
    )


def audit(im, d, experimental=False, engine=None):
    boxes = d["boxes"]
    trace = {}
    status, ticks = axis_review(d["size"], boxes, trace)
    # Default B exposes chart evidence only for an axis warning.
    if not experimental and not status.endswith("flag"):
        return dict(
            status=status,
            ticks=ticks,
            fit=None,
            group=None,
            measured_bars=[],
            baseline=None,
            zero=None,
            horizontal=False,
            lie_factor=factor(None),
            blocked="No axis warning in B.",
        )
    g = measure(im, boxes)
    strip = {}
    f = (
        printed(im, boxes, g, limits=LIMITS, evidence=strip)
        if experimental and status == "review"
        else None
    )
    if experimental and engine is not None:
        from ocr_retry import recover_fit

        prior = f if status == "review" else printed(im, boxes, g, limits=LIMITS)
        g, recovered, _ = recover_fit(im, boxes, g, prior, engine, LIMITS)
        if status == "review" and not prior:
            f = recovered
            strip = {}
    if f and f["flag"]:
        status = "geometry flag"
        if strip:
            g = strip
    hor = status == "horizontal flag"
    if trace and (
        not g or status == "inverted flag" or hor != (g["direction"] == "horizontal")
    ):
        g = axis_bars(im, trace, hor, ticks, boxes)
    if g:
        hor = g["direction"] == "horizontal"
    baseline = None
    zero = trace.get("zero")
    if g:
        baseline = median([x if hor else y + h for x, y, w, h in g["bars"]])
        if zero is None and g["source"] in ("Printed labels", "Strip estimate"):
            gf = fit(g["values"], g["lengths"], LIMITS)
            if gf and gf["r2"] >= LIMITS[0]:
                zero = baseline + (-1 if hor else 1) * gf["zero_offset_px"]
    measured = g
    if g and len(g["bars"]) < 2:
        g = None
    reason = gate(im, boxes, g, ticks, trace)
    lf = factor(g)
    if lf["value"] is not None and not reason and lf["data_pct"] >= 1:
        lf["confidence"] = "Moderate"
    return dict(
        status=status,
        ticks=ticks,
        fit=f,
        group=g,
        measured_bars=measured["bars"] if measured else [],
        baseline=baseline,
        zero=zero,
        horizontal=hor,
        lie_factor=lf,
        blocked=reason,
    )


def png(pic):
    buf = io.BytesIO()
    pic.save(buf, "PNG")
    return buf.getvalue()


def annotated(im, a):
    scale = min(2, 1400 / im.width, 1400 / im.height)
    w, h = [max(1, round(v * scale)) for v in im.size]
    page = Image.new("RGB", (max(720, w + 64), h + 128), "#102c39")
    ox, oy = (page.width - w) // 2, 56
    page.paste(im.convert("RGB").resize((w, h)), (ox, oy))
    pen = ImageDraw.Draw(page)
    hor = a["horizontal"]

    def label(x, y, text, color="white", size=16):
        pen.text(
            (x, y),
            text,
            fill=color,
            font=font(size),
            anchor="mm",
            stroke_width=2,
            stroke_fill="#102c39",
        )

    label(page.width // 2, 24, "MEASURED LENGTHS    /    original pixels", size=19)
    if a["measured_bars"]:
        for i, (x, y, b, l) in enumerate(a["measured_bars"], 1):
            X, Y = ox + round(scale * (x + b / 2)), oy + round(scale * (y + l / 2))
            ends = (
                (ox + x * scale, Y, ox + (x + b) * scale, Y)
                if hor
                else (X, oy + y * scale, X, oy + (y + l) * scale)
            )
            pen.line(ends, fill="#102c39", width=5)
            pen.line(ends, fill="#ffcb68", width=2)
            label(X, Y, f"{i} · {b if hor else l}px", size=17)
    else:
        label(page.width // 2, oy + h + 15, "No reliable bar lengths")
    for j, (key, color) in enumerate([("baseline", "#41e4bb"), ("zero", "#ff8da1")]):
        v = a[key]
        title = "Bar base" if not j else "Implied zero"
        note = "unavailable"
        if v is not None:
            extent = im.width if hor else im.height
            note = f"{'x' if hor else 'y'} = {v:.1f} px"
            outside = v < 0 or v >= extent
            if outside:
                side = (
                    ("left" if hor else "above")
                    if v < 0
                    else ("right" if hor else "below")
                )
                note += f" ({side}, off image)"
            p = (ox if hor else oy) + int(scale * min(extent, max(0, v)))
            if outside:
                p += -14 if v < 0 else 14
            for u in range(0, h if hor else w, 12):
                segment = (
                    (p, oy + u, p, oy + u + 8) if hor else (ox + u, p, ox + u + 8, p)
                )
                pen.line(segment, fill="#102c39", width=5)
                pen.line(segment, fill=color, width=3)
        label(
            page.width * (0.25 + 0.5 * j),
            page.height - 27,
            title + "  " + note,
            color,
            18,
        )
    # The reference strip keeps the true spacing even when zero is far off image.
    if a["zero"] is not None and a["baseline"] is not None:
        z, b = a["zero"], a["baseline"]
        extent = im.width if hor else im.height
        lo, hi = min(0, z), max(extent, z)

        def at(v):
            return 34 + (page.width - 68) * (v - lo) / (hi - lo)

        y = page.height - 54
        pen.line((34, y, page.width - 34, y), fill="#68808a", width=2)
        pen.line((at(0), y, at(extent), y), fill="#d8e7ec", width=5)
        for v, color in [(z, "#ff8da1"), (b, "#41e4bb")]:
            pen.line((at(v), y - 7, at(v), y + 7), fill=color, width=4)
    return png(page)


def corrected(a, confirmed):
    if (
        a["blocked"]
        or not confirmed
        or not a["group"]
        or a["group"]["source"] != "Printed labels"
    ):
        return None
    g = a["group"]
    values = g["values"]
    page = Image.new("RGB", (1040, 142 + len(values) * 48), "#f5f6f1")
    pen = ImageDraw.Draw(page)
    pen.text(
        (32, 20),
        "From zero   /   OCR values in source order",
        font=font(26),
        fill="#102c39",
    )
    pen.text(
        (32, 61),
        "Numbers correspond to the original overlay. Verify units against the source.",
        font=font(17),
        fill="#415b68",
    )
    pen.line((118, 96, 118, page.height - 29), fill="#102c39", width=2)
    pen.text((118, page.height - 18), "0", anchor="mm", font=font(15), fill="#102c39")
    for i, v in enumerate(values):
        y = 104 + 48 * i
        x = 118 + round(655 * v / max(values))
        pen.text((30, y + 4), f"Bar {i + 1}", font=font(18), fill="#102c39")
        pen.rectangle((119, y, x, y + 28), fill="#08796d")
        unit = g["unit"]
        text = unit[0] if unit and unit[0] in "$₹£€" else ""
        pen.text(
            (x + 10, y + 4),
            text
            + (f"{int(v):,}" if float(v).is_integer() else str(v))
            + unit[len(text) :],
            font=font(17),
            fill="#102c39",
        )
    return png(page)
