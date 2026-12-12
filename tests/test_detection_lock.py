"""Shared rc.2 and rc.3 detection snapshot. Works without Git or datasets."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DetectionLock(unittest.TestCase):
    def test_frozen_modules(self):
        expected = json.loads((ROOT / "pilot/detection-sha256.json").read_bytes())
        self.assertEqual(len(expected), 14)
        for name, digest in expected.items():
            with self.subTest(file=name):
                data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest,
                                 f"{name} differs from rc.2/rc.3")
