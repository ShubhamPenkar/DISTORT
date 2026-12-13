"""Loopback-only chart checker. No uploads are persisted."""

import base64
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import Lock

from flask import Flask, abort, request, send_file
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError
from extract import RapidOCR, extract
from audit_view import audit, annotated, corrected
from uncertainty import interval_text

app = Flask(__name__, static_folder="web", static_url_path="/web")
app.config.update(MAX_CONTENT_LENGTH=15_000_000)
lock = Lock()


@app.before_request
def local_only():
    if request.host.split(":")[0] not in ("localhost", "127.0.0.1"):
        abort(403)
    if request.method == "POST" and request.headers.get("X-Distort") != "1":
        abort(403)


@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    if request.method == "POST":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/ruler")
def ruler():
    return send_file(Path(__file__).with_name("Ruler.html"))


@lru_cache
def engine():
    return RapidOCR(intra_op_num_threads=3, inter_op_num_threads=1)


def font(size):
    for face in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(face, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


@app.get("/sample/<int:i>")
def sample(i):
    if i > 2:
        abort(404)
    title, color, base, step, values = [
        ("Customer satisfaction (%)", "#ec673b", 80, 5, [84, 89, 87, 96]),
        ("Orders by region", "#4776cd", 0, 20, [64, 39, 71, 52]),
        ("Monthly sales ($k)", "#228778", 0, 20, [51, 69, 60, 73, 78]),
    ][i]
    pic = Image.new("RGB", (880, 520), "white")
    draw = ImageDraw.Draw(pic)
    ink = "#232729"
    draw.text((42, 24), title, ink, font(30))
    for j in range(5):
        v = str(base + j * step)
        p = 440 - 80 * j
        if i == 1:
            x = 160 + 160 * j
            draw.line((x, 90, x, 435), "#d3d8df", 2)
            draw.text((x, 468), v, ink, font(24), anchor="mm")
        else:
            draw.line((112, p, 830, p), "#d3d8df", 2)
            draw.text((90, p), v, ink, font(24), anchor="rm")
    for j, v in enumerate(values):
        if i == 1:
            y = 130 + 86 * j
            draw.rectangle((160, y - 24, 160 + 8 * v, y + 24), color)
            draw.text(
                (135, y),
                ["North", "East", "South", "West"][j],
                ink,
                font(24),
                anchor="rm",
            )
        else:
            x = round(112 + 718 * (j + 0.5) / len(values))
            y = round(440 - 80 * (v - base) / step)
            draw.rectangle((x - 45, y, x + 45, 440), color)
            draw.text((x, y - 22), str(v), ink, font(24), anchor="mm")
            draw.text(
                (x, 471),
                ["Jan", "Feb", "Mar", "Apr", "May"][j],
                ink,
                font(24),
                anchor="mm",
            )
    out = BytesIO()
    pic.save(out, "PNG")
    out.seek(0)
    return send_file(out, mimetype="image/png")


@app.post("/analyze")
def analyze():
    raw = request.get_data()
    try:
        pic = Image.open(BytesIO(raw))
        if (
            pic.format not in ("PNG", "JPEG", "WEBP")
            or pic.width * pic.height > 16_000_000
            or getattr(pic, "is_animated", False)
        ):
            raise ValueError()
        pic.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return {"error": "Choose a still PNG, JPEG or WebP up to 16 megapixels."}, 400
    mode = request.args.get("mode", "B")
    if mode not in ("B", "C"):
        abort(400)
    with lock:
        ocr = extract(engine(), raw)
        a = audit(pic, ocr, mode == "C", engine=engine)
    if request.args.get("confirm") == "yes":
        png = corrected(a, True)
        if not png:
            abort(409)
        return send_file(BytesIO(png), mimetype="image/png")
    overlay = None
    if a["status"].endswith("flag") or a["group"]:
        overlay = base64.b64encode(annotated(pic, a)).decode()
    return dict(
        report=dict(
            a,
            configuration=mode,
            version="0.9.0-rc.3",
            image_sha256=ocr["sha256"],
            image_size=list(pic.size),
        ),
        interval=interval_text(a["lie_factor"]),
        overlay=overlay,
    )


if __name__ == "__main__":
    import sys
    import webbrowser
    from werkzeug.serving import make_server

    with make_server("127.0.0.1", 8765, app, threaded=True) as server:
        url = "http://127.0.0.1:8765/"
        print(f"Open {url} in your browser. Press Ctrl+C to stop.")
        if "--open" in sys.argv:
            webbrowser.open(url)
        server.serve_forever()
