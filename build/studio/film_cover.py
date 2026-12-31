"""The film cover standard (owner, 31 Dec 2026: "better, cleaner covers"). Every film cover is made with make().

One title, one object, one flat ground, the handle. Nothing else: no plates, no subtitle, no caption, no numbers left
over from the film's HUD, no film background behind the text.

    from film_cover import make
    make("build/out/sl-ladder-v1/sl-ladder-v1-cover.jpg", "Can a circle draw *straight* lines?", ground="forest",
         film="build/out/studio-ladder-v1/studio-ladder-v1.mp4", t=17.2, circle=(540, 900, 432))

title   2 to 6 words, the question or claim the film answers, understood without seeing the film. *stars* put one word
        in the accent, <br> forces a line break. It is one sentence or two short ones; the answer is never on the cover.
ground  forest, navy or black, flat. Not the ground of the film cover before it.
object  either a cut-out of the finished film, circle=(cx, cy, r) or box=(x0, y0, x1, y1, corner) in film pixels,
        framed so that no film text is inside it; or art=<svg or html>, one drawn object, for a film whose best frame
        has text on it. hub=(r, "1") covers a circle in the middle of a cut-out (r in film pixels) and writes at most
        3 characters there.
A sidecar <cover>.json records the cover's hash; build/schedule.py refuses a film whose cover was not made here.
"""
import asyncio
import base64
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import brand  # noqa: E402

W, H = 1080, 1920
SAFE = (80, 240, 1000, 1680)                       # x0, y0, x1, y1: the 3:4 area the profile grid shows
GROUNDS = {"forest": "#013923", "navy": "#06142B", "black": "#000000"}
INK, ACCENT = "#FFFFFF", "#BFFBD1"
STANDARD = "clean-1"


def words(title):
    return len(re.findall(r"[^\s*]+", title.replace("<br>", " ")))


def cutout(film, t, circle, box):
    """data URI of the object: the film frame cropped to its bounding square or box"""
    x0, y0, x1, y1 = ((circle[0] - circle[2], circle[1] - circle[2], circle[0] + circle[2], circle[1] + circle[2])
                      if circle else box[:4])
    assert 0 <= x0 < x1 <= W and 0 <= y0 < y1 <= H, f"cut-out leaves the frame: {(x0, y0, x1, y1)}"
    with tempfile.TemporaryDirectory() as d:
        png = pathlib.Path(d) / "f.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(film), "-frames:v", "1",
                        "-vf", f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}", str(png)], check=True)
        return "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode(), x1 - x0, y1 - y0


def page(title, ground, obj):
    head = re.sub(r"\*(.+?)\*", rf'<span style="color:{ACCENT}">\1</span>', title)
    return f"""<style>{brand.font_css()}
*{{margin:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:{GROUNDS[ground]};color:{INK};position:relative;overflow:hidden}}
#t{{position:absolute;left:88px;top:290px;width:904px;font:800 128px/1.03 Montserrat;letter-spacing:-.03em;text-wrap:balance}}
#o{{position:absolute;left:88px;width:904px;display:flex;align-items:center;justify-content:center}}
#h{{position:absolute;left:88px;bottom:260px;font:700 32px Inter}}
</style><div id=t>{head}</div><div id=o>{obj}</div><div id=h>{brand.HANDLE}</div>"""


async def _shot(html, out):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.set_content(html)
        await pg.evaluate("document.fonts.ready")
        assert await pg.evaluate(brand.FONTS_OK), "a brand font did not load"
        # largest title size that keeps to 3 lines without clipping a word, then the object takes the space left
        m = await pg.evaluate("""() => {
          const t = document.getElementById('t'), o = document.getElementById('o'), h = document.getElementById('h');
          const lines = () => Math.round(t.offsetHeight / (parseFloat(getComputedStyle(t).fontSize) * 1.03));
          let s = 148; t.style.fontSize = s + 'px';
          while (s > 80 && (lines() > 3 || t.scrollWidth > t.clientWidth)) { s -= 2; t.style.fontSize = s + 'px'; }
          const top = t.offsetTop + t.offsetHeight + 56, bottom = h.offsetTop - 48;
          o.style.top = top + 'px'; o.style.height = (bottom - top) + 'px';
          const c = o.firstElementChild, k = Math.min(904 / c.offsetWidth, (bottom - top) / c.offsetHeight);
          c.style.zoom = k;
          const r = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
          return {size: s, lines: lines(), title: r(t), object: r(c), handle: r(h)}; }""")
        await pg.wait_for_timeout(150)
        png = str(out) + ".png"
        await pg.screenshot(path=png)
        await b.close()
    from PIL import Image
    Image.open(png).convert("RGB").save(out, "JPEG", quality=94, optimize=True)
    pathlib.Path(png).unlink()
    return m


def make(out, title, ground="forest", film=None, t=None, circle=None, box=None, hub=None, art=None):
    out = pathlib.Path(out)
    assert ground in GROUNDS, f"ground must be one of {list(GROUNDS)}"
    assert 2 <= words(title) <= 6, f"the title has {words(title)} words; 2 to 6 allowed"
    assert not re.search("[\u2013\u2014]", title + (art or "")), "no em or en dash"
    assert bool(art) != bool(film), "one object: a film cut-out or drawn art"
    if film:
        assert bool(circle) != bool(box), "give circle or box"
        uri, w, h = cutout(film, t, circle, box)
        rad = "50%" if circle else f"{box[4] if len(box) > 4 else 28}px"
        mid = ""
        if hub:
            assert len(hub[1]) <= 3, "at most 3 characters in the middle"
            mid = (f'<div style="position:absolute;left:{w / 2 - hub[0]}px;top:{h / 2 - hub[0]}px;width:{2 * hub[0]}px;'
                   f'height:{2 * hub[0]}px;border-radius:50%;background:{GROUNDS[ground]};display:flex;align-items:center;'
                   f'justify-content:center;font:800 {hub[0] * 1.25:.0f}px Montserrat;color:{INK}">{hub[1]}</div>')
        obj = (f'<div style="position:relative;width:{w}px;height:{h}px;flex:none"><img src="{uri}" style="display:block;'
               f'border-radius:{rad}">{mid}</div>')
    else:
        obj = f'<div style="flex:none">{art}</div>'
    out.parent.mkdir(parents=True, exist_ok=True)
    m = asyncio.run(_shot(page(title, ground, obj), out))
    for k in ("title", "object", "handle"):
        x0, y0, x1, y1 = m[k]
        assert x0 >= SAFE[0] - 1 and y0 >= SAFE[1] and x1 <= SAFE[2] + 1 and y1 <= SAFE[3], f"{k} leaves the grid crop: {m[k]}"
    assert m["lines"] <= 3 and m["size"] >= 100, f"the title is too long to read in the grid ({m['size']} px): shorten it"
    assert m["object"][3] - m["object"][1] >= 480, "the object is too small: shorten the title or crop tighter"
    pathlib.Path(str(out) + ".json").write_text(json.dumps(
        {"standard": STANDARD, "title": title.replace("*", "").replace("<br>", " "), "ground": ground, "title_px": m["size"],
         "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}, indent=1) + "\n")
    print(f"cover PASS: {out} ({m['size']} px title, {ground})")
    return m


def is_standard(cover):
    """True when this exact file was made by make()"""
    side = pathlib.Path(str(cover) + ".json")
    return (side.exists() and json.loads(side.read_text()).get("sha256")
            == hashlib.sha256(pathlib.Path(cover).read_bytes()).hexdigest())
