"""Cache only the public Pew metadata and its simple bar images for duplicate screening."""

import csv
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import requests
from fetch_reference import ROOT
from PIL import Image

REV = "cf30579a466f79049e71a106bd7664b8a66dc6c8"
BASE = f"https://raw.githubusercontent.com/vis-nlp/Chart-to-text/{REV}/pew_dataset/dataset/"
CACHE = ROOT / "pew_screen"
local = threading.local()


def get(name):
    if not hasattr(local, "s"):
        local.s = requests.Session()
    f = CACHE / name
    if f.exists():
        return "cached"
    for n in range(3):
        try:
            r = local.s.get(BASE + name, timeout=20)
            if r.status_code == 404:
                return "404"
            if r.ok:
                if name.endswith(".png"):
                    Image.open(BytesIO(r.content)).verify()
                f.write_bytes(r.content)
                return "saved"
        except (OSError, requests.RequestException):
            pass
        time.sleep(2**n)
    return "failed"


def pool():
    return [
        r
        for r in csv.DictReader((CACHE / "metadata.csv").open(encoding="utf-8-sig"))
        if r["chartType"] == "bar" and r["complexity"] == "simple"
    ]


if __name__ == "__main__":
    (CACHE / "imgs").mkdir(exist_ok=True, parents=True)
    print(get("metadata.csv"), flush=True)
    paths = [r["imgPath"] for r in pool()]
    assert all(f"imgs/{int(r['id'])}.png" == r["imgPath"] for r in pool())
    with ThreadPoolExecutor(6) as executor:
        for j in range(0, len(paths), 100):
            print(j, Counter(executor.map(get, paths[j : j + 100])), flush=True)
