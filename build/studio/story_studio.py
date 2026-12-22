"""Premium static Story for @805scorelab (owner, 22 Dec 2026: a Story every day on GMAT and master's applications,
static, at the same quality level as the films). 1080x1920 JPEG.

    from story_studio import make_story
    make_story("2026-12-23-s1", yesterday=("B", "Dividing by one half doubles: 48 x 2 = 96."),
               kicker="GMAT QUANT  |  PERCENTS", question=["What is 15% of 60?"],
               choices={"A": "6", "B": "7.5", "C": "9", "D": "12", "E": "15"}, graphic=coin_grid(60, "15% of these?"),
               out_dir="build/out/2026-12-23-s1")

Design (shared with the benchmark film): navy security paper, emerald guilloche (kit/engrave), copper and gold accents,
the film's type system. Layout respects the Story interface: nothing essential above y 250 (progress bar, handle) or
below y 1640 (reply bar); x margins 80. One original graphic per Story (a callable that draws into a 920x440 panel)
that sets up the question without giving the answer away. Checks: size, safe-area text boxes, no em dash.
"""
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import typo as Ty, gfx as G, engrave as EN  # noqa: E402
import penny_v97 as V97  # noqa: E402
import penny_art_v91 as A1  # noqa: E402

W, H = 1080, 1920
IVORY, GOLD, COPPER = (244, 238, 224), (240, 200, 120), (214, 138, 80)
MINT, INK = (176, 226, 200), (14, 22, 40)
SAFE = (80, 250, 1000, 1640)


def background():
    img = V97.table().copy() if hasattr(V97, "table") else np.full((H, W, 3), (12, 20, 38), np.uint8)
    l1, l2, lobe = EN.zoom_field(H, W, 540, 1180, 3.0)
    lit = EN.light_map(H, W, 300.0, 520.0, 760.0)
    a = (.10 * l1 + .06 * l2)[..., None]
    img = img.astype(np.float32) * lit[..., None]
    img = img * (1 - a) + np.array((60, 120, 96), np.float32) * a
    return np.clip(img, 0, 255).astype(np.uint8)


def _rr_mask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1)
    cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255


def panel(img, x0, y0, x1, y1, fill=(18, 30, 52), edge=(84, 128, 110), alpha=.86, r=26):
    """a rounded engraved card: translucent fill, hairline rim, soft drop shadow"""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    w, h = x1 - x0, y1 - y0
    m = _rr_mask(w, h, r)
    sh = cv2.GaussianBlur(np.pad(m, 24), (0, 0), 12)
    ys, xs = slice(y0 - 24 + 10, y1 + 24 + 10), slice(x0 - 24, x1 + 24)
    roi = img[ys, xs].astype(np.float32)
    img[ys, xs] = (roi * (1 - .35 * sh[..., None])).astype(np.uint8)
    roi = img[y0:y1, x0:x1].astype(np.float32)
    a = (m * alpha)[..., None]
    img[y0:y1, x0:x1] = (roi * (1 - a) + np.array(fill, np.float32) * a).astype(np.uint8)
    rim = cv2.Canny((m * 255).astype(np.uint8), 50, 150).astype(np.float32)[..., None] / 255 * .8
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (roi * (1 - rim) + np.array(edge, np.float32) * rim).astype(np.uint8)


def coin_grid(n, label, cols=10):
    """n copper cents in a grid with a bracket asking about part of them (no answer shown)"""
    def draw(img, x0, y0, w, h):
        rows = int(np.ceil(n / cols))
        cell = min((w - 120) / cols, (h - 150) / rows)
        gx = x0 + (w - cell * cols) / 2
        gy = y0 + 56
        face = A1.cent_face()
        px = int(cell * .86)
        c = cv2.resize(face, (px, px), interpolation=cv2.INTER_AREA)
        for i in range(n):
            cx_, cy_ = gx + (i % cols + .5) * cell, gy + (i // cols + .5) * cell
            G.over_center(img, c, cx_, cy_)
        yb = gy + rows * cell + 22
        cv2.line(img, (int(gx), int(yb)), (int(gx + cell * cols), int(yb)), GOLD, 3, cv2.LINE_AA)
        for xx in (gx, gx + cell * cols):
            cv2.line(img, (int(xx), int(yb - 12)), (int(xx), int(yb)), GOLD, 3, cv2.LINE_AA)
        Ty.put(img, f"{n} cents", x0 + w / 2, yb + 34, 30, 800, (226, 232, 238), "mm")
        Ty.put(img, label, x0 + w - 40, y0 + 30, 30, 900, GOLD, "rm")
    return draw


def make_story(story_id, yesterday, kicker, question, choices, graphic, out_dir, footer="Answer in tomorrow's Story."):
    img = background()
    x0, x1 = SAFE[0], SAFE[2]
    Ty.put(img, "805 SCORE LAB", 540, 300, 26, 800, (176, 190, 200), "mm", tag="s_brand")
    y = 420
    if yesterday:
        letter, reason = yesterday
        panel(img, x0, y - 44, x1, y + 70, fill=(16, 44, 40), alpha=.9)
        Ty.put(img, f"Yesterday: {letter}", x0 + 34, y - 6, 40, 900, MINT, "lm", tag="s_y1")
        Ty.put(img, reason, x0 + 34, y + 40, 28, 700, (214, 226, 218), "lm", tag="s_y2")
        y += 150
    Ty.put(img, kicker, x0, y, 28, 800, COPPER, "lm", tag="s_k")
    y += 66
    for i, line in enumerate(question):
        Ty.put(img, line, x0, y + i * 74, 62, 900, IVORY, "lm", tag=f"s_q{i}")
    y += 74 * len(question) + 10
    if graphic:
        gh = 500
        panel(img, x0, y, x1, y + gh, fill=(14, 24, 44), alpha=.72)
        graphic(img, x0, y, x1 - x0, gh)
        y += gh + 40
    keys = list(choices)
    bw = (x1 - x0 - 16 * (len(keys) - 1)) / len(keys) if len(keys) > 3 and all(len(str(v)) <= 5 for v in choices.values()) else None
    if bw:                                                       # short answers: one row of engraved tiles
        for i, k in enumerate(keys):
            bx = x0 + i * (bw + 16)
            panel(img, int(bx), y, int(bx + bw), y + 150, fill=(22, 36, 60), alpha=.92)
            Ty.put(img, k, bx + bw / 2, y + 40, 30, 900, GOLD, "mm", tag=f"s_c{k}")
            Ty.put(img, str(choices[k]), bx + bw / 2, y + 100, 46, 900, IVORY, "mm", tag=f"s_v{k}")
        y += 190
    else:                                                        # longer answers: stacked rows
        for k in keys:
            panel(img, x0, y, x1, y + 92, fill=(22, 36, 60), alpha=.92)
            Ty.put(img, k, x0 + 46, y + 46, 34, 900, GOLD, "mm", tag=f"s_c{k}")
            Ty.put(img, str(choices[k]), x0 + 92, y + 46, 34, 800, IVORY, "lm", tag=f"s_v{k}")
            y += 108
    Ty.put(img, footer, 540, 1580, 34, 900, GOLD, "mm", tag="s_f")
    img = np.clip(img.astype(np.int16) + V97.fine_grain(), 0, 255).astype(np.uint8)
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{story_id}.jpg"
    assert y < 1540, f"{story_id}: content runs to y {y}, past the reply-bar safe area"
    text = " ".join([kicker, *question, footer, *(map(str, choices.values())), *(yesterday or ())])
    assert "\u2014" not in text and "\u2013" not in text, "no em or en dashes"
    cv2.imwrite(str(path), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
    return str(path)
