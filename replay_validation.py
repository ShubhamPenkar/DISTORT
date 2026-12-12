"""Replay only the frozen validation cohort. Do not relabel the original study."""

import json
from hashlib import sha256
from pathlib import Path

from benchmark import ROOT, records
from detector import check_truncation, infer

OUT = Path(__file__).resolve().parent / "pilot"


def replay():
    cohort = json.loads((OUT / "cohort.json").read_text())
    scored = json.loads((OUT / "predictions.json").read_text())["validation"]
    val = dict(records("val"))
    assert set(cohort) == {str(r["row"]) for r in scored} and len(scored) == 112
    assert set(map(int, cohort)) <= val.keys()
    misses = []
    changes = []
    for r in scored:
        i = r["row"]
        d = json.loads((ROOT / f"{i}.json").read_text())
        assert (
            sha256((ROOT / f"{i}.img").read_bytes()).hexdigest()
            == d["sha256"]
            == cohort[str(i)]
        )
        assert int("truncated axis" in val[i]["misleader"]) == r["truth"]
        before, ticks = infer(d["size"], d["boxes"])
        after, new_ticks = check_truncation(d["size"], d["boxes"])
        assert before == r["ocr"]
        if after != before:
            changes.append(dict(row=i, old=before, new=after, ticks=new_ticks))
        if r["truth"] and before != "flag":
            misses.append(
                dict(
                    row=i,
                    image_id=Path(val[i]["image_path"])
                    .stem.split("_truncated")[0]
                    .split("_inverted")[0],
                    fit=ticks,
                    pilot_flag=bool(r["pilot"] >= 0),
                    scaled_flag=bool(r["scaled"] >= 0),
                )
            )
    assert len(misses) == 13
    fallback = {
        stage: [r["row"] for r in scored if r["ocr"] == "review" and r[stage] >= 0]
        for stage in ("pilot", "scaled")
    }
    (OUT / "replay.json").write_text(
        json.dumps(dict(misses=misses, changed=changes, fallback=fallback), indent=2)
    )
    print(changes, fallback)


if __name__ == "__main__":
    replay()
