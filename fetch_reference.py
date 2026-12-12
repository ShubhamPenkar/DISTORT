"""Read only the training annotation/table entries of a pinned ChartQA archive by range."""

import io
import struct
import zipfile
import zlib
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent / "work"
URL = "https://huggingface.co/datasets/ahmed-masry/ChartQA/resolve/af8b6f5c08c95085271561c2a3f9d15f2b5a9031/ChartQA%20Dataset.zip"
SIZE = 875370872
TAIL = 8100000


def read_range(start, end):
    with requests.get(
        URL, headers={"Range": f"bytes={start}-{end}"}, stream=True, timeout=120
    ) as response:
        if (
            response.status_code != 206
            or response.headers.get("Content-Range") != f"bytes {start}-{end}/{SIZE}"
        ):
            raise IOError("Archive revision or range support changed")
        return response.content


def download():
    ROOT.mkdir(exist_ok=True)
    index = zipfile.ZipFile(io.BytesIO(read_range(SIZE - TAIL, SIZE - 1)))
    for kind in ("annotations", "tables"):
        files = [
            i
            for i in index.infolist()
            if "/train/" + kind + "/" in i.filename and not i.is_dir()
        ]
        assert len(files) == 18318
        start = files[0].header_offset + SIZE - TAIL
        end = files[-1].header_offset + SIZE - TAIL + files[-1].compress_size + 400
        data = read_range(start, end)
        with zipfile.ZipFile(
            ROOT / (kind + ".zip"), "w", compression=zipfile.ZIP_DEFLATED
        ) as dest:
            for f in files:
                pos = f.header_offset + SIZE - TAIL - start
                namelen, extra = struct.unpack_from("<HH", data, pos + 26)
                pos += 30 + namelen + extra
                b = data[pos : pos + f.compress_size]
                if f.compress_type == 8:
                    b = zlib.decompress(b, -15)
                if zlib.crc32(b) != f.CRC:
                    raise IOError(f.filename)
                dest.writestr(f.filename.split("/")[-1], b)


if __name__ == "__main__":
    download()
