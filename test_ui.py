import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="backslashreplace")

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
from streamlit.testing.v1 import AppTest

a = AppTest.from_file(str(folder / "app.py"), default_timeout=80).run()
for i in [259, 1623, 2507, 201]:
    if i == 1623:
        a.sidebar.checkbox[0].check().run()
    a.sidebar.selectbox[0].select(i).run()
    if i == 259:
        assert not a.sidebar.checkbox[0].value
        assert any("lie factor" in m.label for m in a.metric)
        assert any(b.label == "Save evidence PNG" for b in a.get("download_button"))
    if i == 201:
        assert "–" in a.metric[-1].value
        next(
            c for c in a.checkbox if c.label.startswith("Use a known baseline")
        ).check().run()
        for c, v in zip(a.number_input, [96.0, 98.0, 102.0]):
            c.set_value(v)
        a.run()
    next(c for c in a.checkbox if c.label.startswith("I checked")).check().run()
    print(
        i,
        [m.value for m in a.metric],
        len(a.get("download_button")),
        a.exception,
        flush=True,
    )
    assert not a.exception and any(
        b.label == "Save audit JSON" for b in a.get("download_button")
    )
    assert len(a.get("file_uploader")) == 1
    for metric in a.metric:
        if "factor" in metric.label:
            assert "–" in metric.value and "confidence" in metric.label
    expected = {259: "7.15", 1623: "1.88", 2507: "1.01", 201: "49.00"}[i]
    assert any("Nominal " + expected in c.value for c in a.caption)
a.sidebar.toggle[0].set_value(True).run()
assert not a.exception and len(a.get("iframe")) == 1
print("Embedded ruler loaded")

# Exercise B -> C -> B on a synthetic chart with no axis and an exact offset.
from unittest.mock import patch
from io import BytesIO
from PIL import Image, ImageDraw

im = Image.new("RGB", (600, 400), "white")
boxes = []
for x, v in zip([100, 240, 380], [95, 100, 105]):
    y = 340 - (v - 90) * 18
    ImageDraw.Draw(im).rectangle((x, y, x + 80, 340), fill="navy")
    boxes.append(([[x + 40, y - 10]] * 4, str(v), 0.99))
upload = BytesIO()
im.save(upload, "PNG")
with (
    patch("streamlit.file_uploader", return_value=upload),
    patch("extract.RapidOCR"),
    patch(
        "extract.extract",
        return_value=dict(size=[400, 600], boxes=boxes, sha256="mock-only"),
    ),
):
    ui = AppTest.from_file(str(folder / "app.py"), default_timeout=80).run()
    for enabled in [False, True, False]:
        ui.sidebar.checkbox[0].set_value(enabled).run()
        assert not ui.exception
        assert any("lie factor" in m.label for m in ui.metric) == enabled
        assert (
            any(b.label == "Save evidence PNG" for b in ui.get("download_button"))
            == enabled
        )
        assert any("printed values" in w.value for w in ui.warning) == enabled
        if not enabled:
            assert not ui.metric and not ui.get("download_button")
print("B/C isolation verified")
