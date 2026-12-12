import unittest, sys, json
from pathlib import Path
from PIL import Image, ImageDraw
from io import BytesIO

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from audit_view import factor, audit, annotated, corrected, gate


class Evidence(unittest.TestCase):
    def setUp(self):
        self.im = Image.new("RGB", (600, 400), "white")
        self.boxes = []
        for x, v in zip([100, 240, 380], [95, 100, 105]):
            y = 340 - (v - 90) * 18
            ImageDraw.Draw(self.im).rectangle([x, y, x + 80, 340], fill="navy")
            self.boxes.append(([[x + 40, y - 10]] * 4, str(v), 0.99))
        self.d = {"size": [400, 600], "boxes": self.boxes}

    def test_factor(self):
        self.assertAlmostEqual(
            factor(dict(values=[95, 100], lengths=[5, 10]))["value"], 19
        )
        self.assertTrue(factor(dict(values=[95, 100], lengths=[10, 5]))["reversed"])
        self.assertIsNone(factor(dict(values=[3, 3], lengths=[1, 2]))["value"])

    def test_reference_guard(self):
        for v in ([-1, 5], [0, 10], [1, 100], [0.001, 1]):
            self.assertIsNone(factor(dict(values=v, lengths=[10, 30]))["value"])
        self.assertIsNotNone(factor(dict(values=[0.02, 1], lengths=[10, 30]))["value"])

    def test_confirm(self):
        a = audit(self.im, self.d)
        self.assertEqual(a["status"], "review")
        self.assertIsNone(a["group"])
        self.assertIsNone(a["lie_factor"]["value"])
        self.assertIsNone(a["zero"])
        self.assertFalse(a["measured_bars"])
        a = audit(self.im, self.d, True)
        self.assertEqual(a["status"], "geometry flag")
        self.assertIsNone(a["blocked"])
        self.assertIsNone(corrected(a, False))
        Image.open(BytesIO(corrected(a, True))).verify()
        Image.open(BytesIO(annotated(self.im, a))).verify()
        g = a["group"]
        for tokens in [
            self.boxes[:-1],
            self.boxes + self.boxes[:1],
            self.boxes + [([[580, 40]] * 4, "77", 0.98)],
        ]:
            self.assertTrue(gate(self.im, tokens, g, [], {}))
        self.assertTrue(
            gate(self.im, self.boxes, dict(g, source="Axis estimate"), [], {})
        )
        self.assertTrue(
            gate(self.im, self.boxes, dict(g, lengths=[90, 100, 270]), [], {})
        )

    def test_coverage(self):
        data = json.loads((root / "pilot/flag-evidence.json").read_text())
        replay = json.loads((root / "pilot/noise-replay.json").read_text())
        self.assertEqual(
            {r["row"] for r in data}, {r["id"] for r in replay["validation"] if r["C"]}
        )
        for r in data:
            self.assertIn(
                r["lie_factor"]["confidence"], ("Low", "Moderate", "Unavailable")
            )
            if r["blocked"]:
                self.assertIsNone(corrected(r, True))
            else:
                self.assertEqual(r["group"]["source"], "Printed labels")
