import concurrent.futures as cf
import csv
import random
import threading
import time
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent
DIR = BASE.parent / "work" / "pairs"


def sample():
    meta = {
        int(x["id"]): x
        for x in csv.DictReader((DIR / "metadata.csv").open(encoding="utf-8-sig"))
    }
    ids = {
        int(x[8:-4])
        for x in (DIR / "train_index_mapping.csv").read_text().splitlines()
        if x.startswith("two_col-")
    }
    old = {int(x["id"]) for x in csv.DictReader((BASE / "Pair-review.csv").open())}
    rng = random.Random(20261213)
    a, b = [
        rng.sample(sorted(i for i in ids - old if meta[i]["chartType"] == k), 1800)
        for k in ["column", "bar"]
    ]
    for bucket, typ in [(a, "column"), (b, "bar")]:
        more = sorted(i for i in ids - old - set(bucket) if meta[i]["chartType"] == typ)
        bucket.extend(rng.sample(more, 1200))
    return [(i, meta[i]["chartType"]) for pair in zip(a, b) for i in pair]


local = threading.local()


def get(f):
    if not hasattr(local, "s"):
        local.s = requests.Session()
    p = DIR / f
    if p.exists():
        return "cached"
    url = (
        "https://raw.githubusercontent.com/vis-nlp/Chart-to-text/main/statista_dataset/dataset/"
        + ("imgs/" if f.endswith("png") else "data/")
        + f
    )
    for n in range(3):
        try:
            r = local.s.get(url, timeout=25)
            if r.ok and r.content:
                p.write_bytes(r.content)
                return "ok"
            if r.status_code == 404:
                return "404"
            time.sleep(4 * (n + 1))
        except requests.RequestException:
            time.sleep(2)
    return "failed"


if __name__ == "__main__":
    import sys
    from collections import Counter

    ext = "png" if "--images" in sys.argv[2:] else "csv"
    ids = sample()[: int(sys.argv[1])]
    with cf.ThreadPoolExecutor(8) as pool:
        for j in range(0, len(ids), 100):
            print(
                j,
                Counter(pool.map(get, [f"{i}.{ext}" for i, k in ids[j : j + 100]])),
                flush=True,
            )
