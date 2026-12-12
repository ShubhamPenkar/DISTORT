"""C-only fallback for an otherwise aligned row of endpoint labels with one unreadable token."""

import re
from geometry import groups, numbers
from recovery import reliable
from printed import fit


def partial_endpoints(im, boxes, limits):
    choices = {}
    for direction, bars in groups(im):
        if direction != "horizontal" or len(bars) < 4:
            continue
        bars = sorted(bars, key=lambda b: b[1])
        key = tuple(map(tuple, bars))
        if key in choices:
            continue
        matched = []
        missing = []
        for index, (x, y, w, h) in enumerate(bars):
            options = []
            for p, t, c in boxes:
                left = min(z[0] for z in p)
                cy = sum(z[1] for z in p) / 4
                if (
                    abs(cy - y - h / 2) >= 0.5 * h
                    or abs(left - x - w) >= 0.08 * im.width
                ):
                    continue
                if re.fullmatch(r"[$£€₹]?[0-9][0-9.,]*[%kKmMbB]?", t.strip()):
                    options.append((p, t, c))
            if len(options) != 1:
                break
            row = options[0]
            numeric = list(numbers([row]))
            if not numeric:
                missing.append((index, row[1].strip()))
            else:
                matched.append((index, numeric[0][2], numeric[0][3], row[1].strip()))
        else:
            if len(missing) != 1 or len({m[2] for m in matched}) != 1:
                continue
            if re.sub(r"[0-9.,]", "", missing[0][1]) != matched[0][2]:
                continue
            choices[key] = (matched, missing[0][0])
    if len(choices) != 1:
        return None, None
    bars, (matched, gap) = next(iter(choices.items()))
    g = reliable(
        "horizontal",
        [list(bars[j]) for j, _, _, _ in matched],
        [v for _, v, _, _ in matched],
        matched[0][2],
    )
    if not g:
        return None, None
    f = fit(g["values"], g["lengths"], limits)
    if not f:
        return None, None
    g.update(
        partial=True,
        matching="partial tip labels",
        excluded_bar=list(bars[gap]),
        display_labels=[m[3] for m in matched],
    )
    return g, f
