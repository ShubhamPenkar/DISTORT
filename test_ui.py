import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
from streamlit.testing.v1 import AppTest

a = AppTest.from_file(str(folder / "app.py"), default_timeout=80).run()
for i in [259, 1623, 2507, 201]:
    a.sidebar.selectbox[0].select(i).run()
    if i == 201:
        assert a.metric[-1].value.startswith("12.62") or a.metric[-1].value.startswith(
            "12.63"
        )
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
    assert a.metric[-1].value.startswith(
        {259: "7.15", 1623: "1.88", 2507: "1.01", 201: "49.00"}[i]
    )


a.sidebar.toggle[0].set_value(True).run()
assert not a.exception and len(a.get("iframe")) == 1
print("Embedded ruler loaded")
