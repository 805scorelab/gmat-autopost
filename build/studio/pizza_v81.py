"""V8.1 concept test (opening + signature): "One 18-inch pizza, or two 12-inch pizzas?"
World: overhead view of a deep green table, procedurally baked pizzas (crust, sauce, cheese, basil), drawn to scale
(33.3 px per inch). Mechanism: area flows. The two 12-inch pizzas shrink with their area conserved while their
topping pours into the 18-inch crust; it fills only 72/81 = 88.9 %, leaving a gap of 9 pi sq in = exactly two slices
of a 12-inch pizza cut in eight. Maths: concepts_v81.py #1. Not queued."""
import functools
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v81-test-pizza"
PPI = 100 / 3                                        # pixels per inch: 18 in = 600 px
R18, R12 = 9 * PPI, 6 * PPI
FILL = (2 * R12 ** 2) / R18 ** 2                     # 72/81
assert abs(FILL - 72 / 81) < 1e-12
BIG = (540, 1120)
SMALL = [(300, 540), (780, 540)]
IVORY, MINT, AMBER, INK = G.IVORY, G.MINT, G.AMBER, G.INK
CREAM = (252, 236, 196)

beats = [R.Beat(say="One eighteen inch pizza, or two twelve inch pizzas?",
                show="One 18 inch pizza, or two 12 inch pizzas?", think=0.25),
         R.Beat(say="The single pizza has more. Area grows with the square of the width.",
                show="The single pizza has *more.* Area grows with the *square* of the width.")]


@functools.lru_cache(4)
def pizza(r, seed=1):
    """a baked pizza sprite (RGBA): crust with browning, sauce, melted cheese with blisters, basil"""
    r = int(r)
    n = 2 * r + 8
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / r
    noise = cv2.resize(rng.random((24, 24)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    fine = cv2.resize(rng.random((90, 90)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    col = np.zeros((n, n, 3), np.float32)
    crust = np.array((214, 152, 78), np.float32)
    col[:] = crust * (0.8 + 0.35 * noise[..., None])
    ring = np.clip((d - 0.86) / 0.14, 0, 1)
    col *= (1.12 - 0.35 * ring[..., None] ** 2)[..., None][..., 0] if False else (1.12 - 0.35 * ring ** 2)[..., None]
    inner = d < 0.88
    sauce = np.array((176, 46, 30), np.float32) * (0.85 + 0.25 * fine[..., None])
    col[inner] = sauce[inner]
    cheese_m = (noise * .7 + fine * .3) > 0.3
    cheese = np.array((248, 222, 150), np.float32) * (0.9 + 0.15 * fine[..., None])
    cm = inner & cheese_m & (d < 0.84)
    col[cm] = cheese[cm]
    blist = (fine > 0.8) & cm
    col[blist] = col[blist] * 0.78 + np.array((150, 90, 40), np.float32) * 0.22
    for _ in range(int(r / 26)):                     # basil leaves
        a, rr = rng.uniform(0, 6.28), rng.uniform(.15, .7) * r
        cx, cy = n / 2 + rr * math.cos(a), n / 2 + rr * math.sin(a)
        img = np.zeros((n, n), np.uint8)
        cv2.ellipse(img, (int(cx), int(cy)), (int(r * .07), int(r * .035)), rng.uniform(0, 180), 0, 360, 255, -1, cv2.LINE_AA)
        m = img > 0
        col[m] = np.array((22, 104, 58), np.float32) * (0.8 + 0.4 * fine[m][..., None])
    light = 1.06 - 0.12 * ((xx + yy) / (2 * n))
    col *= light[..., None]
    alpha = np.clip((1 - d) * r + .5, 0, 1) * 255
    return np.dstack([np.clip(col, 0, 255), alpha]).astype(np.uint8)


def seg_height(f, r):
    """height of a circular segment (from the bottom) whose area is fraction f of the disc"""
    lo, hi = 0.0, 2 * r
    target = f * math.pi * r * r
    for _ in range(50):
        h = (lo + hi) / 2
        a = r * r * math.acos((r - h) / r) - (r - h) * math.sqrt(max(0, 2 * r * h - h * h))
        lo, hi = (h, hi) if a < target else (lo, h)
    return (lo + hi) / 2


def times(tl):
    T = dict(two=word_t(tl, 0, "two"), b1=tl[1]["start"], more=word_t(tl, 1, "more"), area=word_t(tl, 1, "area"),
             square=word_t(tl, 1, "square"))
    T["guess"] = tl[0]["end"] - .2
    T["pour"] = T["b1"] - .05
    T["pour_end"] = T["area"] + .2
    return T


def frame(t, T, tl, end):
    img = G.frame_from("radial", (14, 78, 52), (4, 30, 20), cy=.55, grain=5, vignette=.45)
    k = M.prog(t, T["pour"], T["pour_end"] - T["pour"], M.NATURAL)
    # opening: pizzas slide onto the table (already moving at frame 0)
    sl = M.prog(t, -0.35, .9, M.PRECISE)
    big = (BIG[0] + (1 - sl) * 700, BIG[1])
    smalls = [(x - (1 - sl) * 700, y) for x, y in SMALL]
    # the 18-inch: crust and empty base; topping revealed up to the poured level
    spr = pizza(R18, 3)
    n = spr.shape[0]
    base = spr.copy()
    base_rgb = base[..., :3].astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2) / R18
    dough = np.array((236, 206, 150), np.float32)
    empty = d < 0.88
    filled_to = n / 2 + R18 * .88 - seg_height(FILL * k, R18 * .88) if k > 0 else n
    m = empty & (yy < filled_to)
    base_rgb[m] = dough * (0.93 + 0.1 * cv2.resize(np.random.default_rng(9).random((40, 40)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)[m])[..., None]
    if k >= .999:                                # the missing part: two slices of a 12-inch, lit amber
        base_rgb[m] = base_rgb[m] * .35 + np.array(AMBER, np.float32) * .65
    base[..., :3] = base_rgb.astype(np.uint8)
    G.shadow(img, big[0] + 14, big[1] + 22, R18 * 1.0, R18 * .96, .45)
    G.over(img, base, big[0] - n / 2, big[1] - n / 2)
    if k > 0:                                   # the surface of the poured topping
        ys = big[1] - (n / 2 - filled_to)
        half = math.sqrt(max(0, (R18 * .88) ** 2 - (ys - big[1]) ** 2))
        G.line(img, (big[0] - half, ys), (big[0] + half, ys), (255, 240, 190), 3)
    # the two 12-inch pizzas shrink, conserving area: what leaves them arrives in the big crust
    rs = R12 * math.sqrt(max(0.0, 1 - k))
    for i, (x, y) in enumerate(smalls):
        if rs > 3:
            s_ = pizza(R12, 5 + i)
            sc = rs / R12
            G.shadow(img, x + 10, y + 16, rs, rs * .96, .4)
            G.over_center(img, s_, x, y, scale=sc)
        if 0 < k < 1:                            # streams of topping
            for j in range(14):
                u = ((t * 1.6 + j / 14) % 1.0)
                p = M.arc((x, y), (big[0] + (i - .5) * 120, big[1] - 40), u, lift=60)
                G.circle(img, p, 9 - 4 * u, (248, 222, 150))
        if sl > .3 and k < .2:
            Ty.put(img, "12 in", x, y + R12 + 44, 46, 850, IVORY, "mm", tag=f"l12{i}")
    Ty.put(img, "18 in", big[0], big[1] + R18 + 50, 46, 850, IVORY, "mm", tag="l18")
    # result: 88.9 % full; the gap is two slices of a 12-inch
    rk = M.prog(t, T["pour_end"] - .1, .4)
    if rk > 0:
        gap_y = big[1] - R18 - 130
        Ty.put(img, "Two 12s fill only 88.9%", 540, gap_y, 54, 900, AMBER, "mm", rk, tag="r1")
        Ty.put(img, "the gap = 2 slices of a 12-inch", 540, gap_y + 62, 40, 800, IVORY, "mm", rk, tag="r2")
    sk = M.prog(t, T["square"] - .1, .4)
    if sk > 0:
        Ty.put(img, "18\u00b2 = 324   vs   12\u00b2 + 12\u00b2 = 288", 540, 1530, 46, 900, MINT, "mm", sk, tag="sq")
    # headline (complete at frame 0) and the guess
    Ty.put(img, "One 18-inch pizza", 540, 150, 66, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "or two 12-inch pizzas?", 540, 228, 56, 800, MINT, "mm", tag="h2")
    gk = M.prog(t, T["guess"], .25) * (1 - M.prog(t, T["pour"] - .2, .2))
    if gk > 0:
        for i, s in enumerate(("Two 12s", "Same", "One 18")):
            x = 250 + 290 * i
            kk = M.prog(t, T["guess"] + .07 * i, .2, M.OUT_BACK) * gk
            G.rrect(img, (x - 120, 1500, x + 120, 1576), 38, tuple(int(c * kk) for c in (10, 50, 34)))
            Ty.put(img, s, x, 1538, 44, 850, MINT, "mm", kk, tag=f"chip{i}")
    Ty.put(img, "drawn to scale", 540, 300, 30, 700, (160, 205, 178), "mm", .9, tag="scale")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1700, ink=IVORY, accent=AMBER, px=50)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1850, 30, 700, (150, 200, 170), "mm")
    frame.k = k
    return img


S.register("k_slide", lambda: S.stretch(.5, 200, 120) * .5)
S.register("k_tick", lambda: S.wood(520) * .6)
S.register("k_pour", lambda: (S.stretch(1.8, 180, 260) * .35).astype(np.float32))
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    return [("k_slide", 0.0)] + [("k_tick", T["guess"] + .07 * i) for i in range(3)] + \
           [("k_pour", T["pour"]), ("k_glass", T["pour_end"] - .05), ("pen", T["square"] - .1)]


def display(t, T):
    if t >= T["pour_end"] + .1:
        return [("fill", round(FILL * frame.k, 6), round(72 / 81, 6))]
    return []


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, lead=0.0, gap=.15, tail=1.0, display=display,
                              stills=lambda T, e: [0, .3, .8, T["guess"] + .3, T["pour"] + .6, T["pour"] + 1.4,
                                                   T["pour_end"], T["pour_end"] + .4, T["square"] + .4, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
