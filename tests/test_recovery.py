import unittest
from PIL import Image, ImageDraw
from recovery import aligned, recover


class Recovery(unittest.TestCase):
    def test_strip(self):
        bars = [[x, 100, 20, 200] for x in (10, 50, 90)]
        row = [(20, 40, 5, ""), (60, 41, 7, ""), (100, 40, 8, "")]
        self.assertEqual(aligned(bars, row + [(60, 90, 27, "")], 400), row)
        self.assertIsNone(
            aligned(bars, row + [(x, y + 20, v, u) for x, y, v, u in row], 400)
        )
        self.assertIsNone(aligned(bars, row[:-1], 400))

    def test_colored_background(self):
        im = Image.new("RGB", (500, 300), "purple")
        draw = ImageDraw.Draw(im)
        tokens = []
        for i, v in enumerate((30, 20, 10)):
            y = 40 + 70 * i
            draw.rectangle((40, y, 40 + 10 * v, y + 32), fill="cyan")
            tokens.append((55 + 10 * v, y + 16, v, "%"))
        result = recover(im, tokens, [])
        self.assertEqual(result["values"], [30, 20, 10])
        self.assertIsNone(recover(im, tokens + [(350, 56, 90, "%")], []))
