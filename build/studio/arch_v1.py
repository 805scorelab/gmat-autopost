"""805 Score Lab: The Light on the Tire (studio-arch-v1). Pillar B, geometry in motion.

Question: one turn of a bike wheel. Who goes farther: the bike, or a light on the edge of its tire?
Act 1: the wheel rolls one turn on a wet night street; a long-exposure light trail draws one arch (a cycloid) while
the wet tire print on the road marks the bike's travel. Diameter rods (the wheel's own diameter) drop onto the print:
3, then a 0.14 sliver: the bike went pi diameters.
Signature (the mathematics is the spectacle): the arch of light peels off the road and is pulled straight, its length
unchanged at every frame (tangent angles scaled down); four rods drop onto it and fit exactly: 4 diameters, 27% farther.
Second, bigger reveal in a new representation (area): the bar curls back into the arch, the wheel rolls back to the
middle and fits under it (1 wheel); two discs of light lift off the wheel and pour into the two side regions, filling
each exactly (area conserved every frame): the area under one arch is exactly 3 wheels.

One authoritative model: build/studio/cycloid_model.py. Verified in docs/studio/verification/studio-arch-v1.md.
Environment: a rain-wet city street at night; indigo sky, blurred amber and teal shop-light bokeh, falling rain, a
glossy asphalt road that mirrors the light trail, a steel bike wheel with a black tire. All procedural.
"""
import functools
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import cycloid_model as CM  # noqa: E402

ID = "studio-arch-v1"
W, H = G.W, G.H
SX, SCY = 512.0, 900.0
TAU, PI = CM.TAU, math.pi
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 204, 96), (214, 214, 226)
MINT = (110, 232, 200)
TRAIL = (255, 196, 110)
BRASS = (222, 178, 92)
YBAR = 3.6                                    # height of the straightened light path (world units)
PCT = int((4 / PI - 1) * 100)
assert PCT == 27 and abs(CM.arc_len(TAU) - 8) < 1e-12

beats = [R.Beat(say="One turn of the wheel. Who goes farther: the bike, or the light on its tire?",
                show="One turn of the wheel. Who goes *farther:* the bike, or the *light* on its tire?"),
         R.Beat(say="The bike moves three point one four wheel heights.", show="The bike moves *3.14* wheel heights."),
         R.Beat(say="Now pull the light path straight.", show="Now pull the *light* path straight."),
         R.Beat(say="Exactly four wheel heights. The light goes twenty-seven percent farther.",
                show="Exactly *4* wheel heights. The light goes *27* percent farther."),
         R.Beat(say="And the area under the arch? Exactly three wheels.",
                show="And the area under the arch? Exactly *3 wheels.*"),
         R.Beat(say="Send this to someone who bet on the bike.", show="Send this to someone who bet on the bike.")]

ROD_DT, BAR_DT, ROD_FALL, POUR = .3, .26, .32, .9
LATE = []


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["m0"] = .12
    T["m1"] = max(T["m0"] + 2.7, min(q[1] - .15, T["m0"] + 3.6))
    T["r0"] = max(word_t(tl, 1, "3.14") - 3 * ROD_DT - .1, T["m1"] + .05)       # rods land r0 + ROD_FALL + i * ROD_DT
    T["sliver"] = T["r0"] + 3 * ROD_DT
    T["st0"] = max(q[2] - .3, T["sliver"] + ROD_FALL + .25)
    T["st1"] = T["st0"] + 1.35
    T["b0"] = max(T["st1"] + .05, word_t(tl, 3, "4") - ROD_FALL - 3 * BAR_DT)
    T["b4"] = T["b0"] + ROD_FALL + 3 * BAR_DT                                     # the fourth rod lands
    T["pct"] = max(word_t(tl, 3, "27") - .1, T["b4"] + .35)
    T["pend"] = max(word_t(tl, 4, "3") + .05, T["pct"] + 3.0)                   # the third wheel lands on "three"
    T["pR"] = T["pend"] - POUR
    T["pL"] = T["pR"] - .45                                                       # the second lands 0.45 s earlier
    T["lift"] = T["pL"] - .55
    T["w1"] = T["lift"] + .25                                                     # wheel back in the middle
    T["a0"] = T["pct"] + .6
    T["sur1"] = T["pct"] - .1                                                     # overhang fully grown
    T["cta"] = max(q[5], T["pend"] + .3)
    return T


# ---------------------------------------------------------------- model over time
def roll_theta(t, T):
    """wheel rotation (rad); its centre is at (theta, 1)."""
    if t >= T["cta"]:
        return PI + (TAU + 1.6 - PI) * M.prog(t, T["cta"], 2.4, M.PRECISE)
    if t < T["st0"]:
        k = min(1.0, max(0.0, (t - T["m0"]) / (T["m1"] - T["m0"])))
        return TAU * (.55 * k + .45 * k * k * (3 - 2 * k))
    if t < T["a0"]:
        return TAU + 9.0 * M.prog(t, T["st0"], 1.1, M.NATURAL)                    # rolls on, out of frame
    k = M.prog(t, T["a0"], T["w1"] - T["a0"], M.NATURAL)
    return (TAU + 6.0) + (PI - TAU - 6.0) * k                                     # rolls back in to the middle


def morph_k(t, T):
    up = M.prog(t, T["st0"], T["st1"] - T["st0"], M.CONTROL)
    down = M.prog(t, T["a0"], .95, M.CONTROL)
    return up * (1 - down)


def trail_pts(t, T):
    """the light's path in world units (x, y arrays) as drawn now"""
    if t < T["st0"]:
        th = roll_theta(t, T)
        n = max(2, int(400 * th / TAU))
        a = np.linspace(0, th, n)
        return a - np.sin(a), 1 - np.cos(a)
    if t >= T["cta"]:
        th = max(TAU, roll_theta(t, T))
        a = np.linspace(0, th, int(400 * th / TAU))
        return a - np.sin(a), 1 - np.cos(a)
    k = morph_k(t, T)
    x, y = CM.morph_curve(k, 500)
    return x, y + YBAR * k


def rod_state(t, T):
    """track rods: list of (x0, length, k_fall); bar rods likewise"""
    sink = M.prog(t, T["a0"], .75, M.PRECISE)
    tr = []
    for i in range(3):
        k = M.prog(t, T["r0"] + i * ROD_DT, ROD_FALL, M.CONTROL)
        if k > 0:
            tr.append((2.0 * i, 2.0, k))
    ks = M.prog(t, T["sliver"], ROD_FALL, M.CONTROL)
    if ks > 0:
        tr.append((6.0, TAU - 6.0, ks))
    br = []
    for i in range(4):
        k = M.prog(t, T["b0"] + i * BAR_DT, ROD_FALL, M.CONTROL)
        if k > 0:
            br.append((2.0 * i, 2.0, k))
    return tr, br, sink


def landed(t, T):
    tr, br, _ = rod_state(t, T)
    n_tr = sum(L for _, L, k in tr if k >= 1)
    n_br = sum(1 for _, _, k in br if k >= 1)
    return n_tr / 2.0, n_br


def pour_state(t, T):
    """fraction poured into the left and right regions (0..1)"""
    return M.prog(t, T["pL"], POUR, M.CONTROL), M.prog(t, T["pR"], POUR, M.CONTROL)


# ---------------------------------------------------------------- camera
def _lerp_cam(a, b, k):
    s = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * k)
    return s, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k


def camera(t, T):
    c0 = (250.0, 1.0, 1.05)
    c1 = (132.0, PI + .45, .62)
    c2 = (112.0, 4.0, 1.8)
    c3 = (150.0, PI, 1.52)
    keys = [(T["m0"] + .4, 1.9, c0, c1),
            (T["st0"], 1.1, c1, c2),
            (T["a0"], 1.0, c2, c3),
            (T["pend"] + .2, 3.0, c3, (156.0, PI, 1.5))]
    cur = c0
    for t0, d, A, B in keys:
        if t < t0:
            return cur
        k = M.prog(t, t0, d, M.CONTROL)
        cur = _lerp_cam(A, B, k)
        if k < 1:
            return cur
    return cur


def to_screen(p, cam):
    s, wx, wy = cam
    return 540 + s * (p[0] - wx), SCY - s * (p[1] - wy)


def ground_y(cam):
    return to_screen((0, 0), cam)[1]


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def sky():
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    top = np.array((10, 12, 30), np.float32)
    mid = np.array((30, 26, 58), np.float32)
    img = top[None, None] * (1 - yy[..., None]) + mid[None, None] * yy[..., None]
    img = np.repeat(img, W, axis=1)
    # far buildings: soft dark blocks with a few lit windows
    rng = np.random.default_rng(805)
    x = 0
    while x < W:
        bw = rng.integers(90, 200)
        top_y = rng.integers(380, 700)
        img[top_y:, x:x + bw] *= .55
        for _ in range(rng.integers(3, 9)):
            wx, wy = x + rng.integers(10, max(11, bw - 20)), rng.integers(top_y + 20, 1100)
            col = (255, 190, 110) if rng.random() < .6 else (130, 220, 230)
            cv2.rectangle(img, (int(wx), int(wy)), (int(wx + 10), int(wy + 14)), tuple(c * .32 for c in col), -1)
        x += bw + rng.integers(0, 20)
    img = cv2.GaussianBlur(img, (0, 0), 6)
    img += (_noise((H, W), 3, 1.0) * 4)[..., None]
    return img


@functools.lru_cache(1)
def bokeh_set():
    rng = np.random.default_rng(31)
    n = 34
    return dict(x=rng.uniform(-40, 1120, n), y=rng.uniform(380, 1000, n), r=rng.uniform(18, 62, n),
                c=[(255, 178, 90) if rng.random() < .55 else ((90, 210, 220) if rng.random() < .6 else (255, 110, 150))
                   for _ in range(n)], ph=rng.uniform(0, 6.28, n), a=rng.uniform(.25, .7, n))


def draw_bokeh(light, t, cam):
    b = bokeh_set()
    s, wx, _ = cam
    par = (wx - PI) * 18                                     # slow parallax with the camera
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    for i in range(len(b["x"])):
        a = b["a"][i] * (.8 + .2 * math.sin(.9 * t + b["ph"][i]))
        x = (b["x"][i] - par - 6 * t) % 1200 - 60
        G.circle(lay, (x / 2, b["y"][i] / 2), b["r"][i] / 2, tuple(int(c * a) for c in b["c"][i]))
    lay = cv2.GaussianBlur(lay, (0, 0), 3)
    big = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR)
    cv2.add(light, (big * .45).astype(np.uint8), dst=light)


@functools.lru_cache(1)
def asphalt():
    n1 = _noise((H, W), 7, 1.0)
    n2 = _noise((H, W), 8, 6.0)
    base = 26 + 10 * n1 + 8 * n2
    img = np.stack([base * .92, base * .95, base * 1.12], -1)
    return img.astype(np.float32)


@functools.lru_cache(1)
def rain_set():
    rng = np.random.default_rng(77)
    n = 150
    return rng.uniform(0, W, n), rng.uniform(0, H, n), rng.uniform(900, 1500, n), rng.uniform(22, 48, n), rng.uniform(.25, .7, n)


def draw_rain(img, light, t):
    xs, ys, vs, ls, a = rain_set()
    for i in range(len(xs)):
        y = (ys[i] + vs[i] * t) % (H + 100) - 50
        x = (xs[i] - .18 * vs[i] * t) % W
        dx, dy = -.18 * ls[i], ls[i]
        col = tuple(int(c * a[i] * .5) for c in (190, 205, 235))
        G.line(light, (x, y), (x + dx, y + dy), col, 1.4)


# ---------------------------------------------------------------- the wheel
def draw_wheel(img, light, cam, th, glow=0.0, bike=True):
    s = cam[0]
    c = to_screen((th, 1.0), cam)
    R_ = s
    if c[0] < -R_ - 300 or c[0] > W + R_ + 300:
        return c
    # contact shadow
    gy = ground_y(cam)
    G.shadow(img, c[0], gy + 4, R_ * .7, R_ * .08, .55)
    # bike frame stub: fork up and to the right, a top tube heading out of frame
    if bike:
        hub = c
        top = (c[0] - .32 * R_, c[1] - 1.25 * R_)                     # head tube top (the fork rakes forward)
        dark, hi = (36, 44, 62), (120, 136, 170)
        for a_, b_, w_ in ((hub, top, .07), (top, (top[0] - 1.9 * R_, top[1] + .08 * R_), .085),
                           ((top[0] + .06 * R_, top[1] + .3 * R_), (top[0] - 1.7 * R_, c[1] + .05 * R_), .1)):
            G.line(img, a_, b_, dark, max(6, R_ * w_))
            G.line(img, (a_[0], a_[1] - 2), (b_[0], b_[1] - 2), hi, max(2, R_ * .018))
        stem = (top[0] - .05 * R_, top[1] - .28 * R_)
        G.line(img, top, stem, dark, max(5, R_ * .06))
        G.line(img, stem, (stem[0] - .42 * R_, stem[1] + .06 * R_), (24, 24, 30), max(6, R_ * .07))
        G.circle(img, (stem[0] - .42 * R_, stem[1] + .06 * R_), max(4, R_ * .05), (24, 24, 30))
    # spokes
    for i in range(18):
        a = -th + i * TAU / 18
        p = (c[0] + .86 * R_ * math.cos(a), c[1] - .86 * R_ * math.sin(a))
        h = (c[0] + .08 * R_ * math.cos(a + .3), c[1] - .08 * R_ * math.sin(a + .3))
        G.line(img, h, p, (150, 158, 176), max(1.2, R_ * .008))
    # rim and tire
    cv2.circle(img, (int(c[0] * 4), int(c[1] * 4)), int(R_ * .89 * 4), (178, 186, 204), max(2, int(R_ * .045)), cv2.LINE_AA, 2)
    cv2.circle(img, (int(c[0] * 4), int(c[1] * 4)), int(R_ * .945 * 4), (18, 18, 22), max(3, int(R_ * .1)), cv2.LINE_AA, 2)
    cv2.circle(img, (int(c[0] * 4), int(c[1] * 4)), int(R_ * .99 * 4), (52, 54, 64), max(1, int(R_ * .012)), cv2.LINE_AA, 2)
    # tread marks (rotate with the wheel)
    for i in range(36):
        a = -th + i * TAU / 36
        p0 = (c[0] + .925 * R_ * math.cos(a), c[1] - .925 * R_ * math.sin(a))
        p1 = (c[0] + .975 * R_ * math.cos(a), c[1] - .975 * R_ * math.sin(a))
        G.line(img, p0, p1, (40, 40, 48), max(1, R_ * .01))
    G.circle(img, c, R_ * .07, (190, 196, 210))
    G.circle(img, c, R_ * .035, (60, 64, 76))
    if glow > 0:
        G.ring(light, c, R_ * .95, tuple(int(v * glow * .7) for v in MINT), max(3, R_ * .05))
    # the light on the tire: at the bottom when th = 0
    lp = (c[0] - R_ * math.sin(th), c[1] + R_ * math.cos(th))
    lp = (c[0] + (lp[0] - c[0]) * .985, c[1] + (lp[1] - c[1]) * .985)
    G.circle(light, lp, max(10, R_ * .1), (255, 220, 150))
    G.circle(img, lp, max(5, R_ * .045), (255, 248, 226))
    return c


# ---------------------------------------------------------------- overlays
def draw_trail(img, light, t, T, cam):
    x, y = trail_pts(t, T)
    pts = [to_screen((a, b), cam) for a, b in zip(x, y)]
    if len(pts) < 2:
        return 0.0
    k_on = 1.0
    G.polyline(light, pts, tuple(int(v * .85 * k_on) for v in TRAIL), 14)
    G.polyline(light, pts, tuple(int(v * k_on) for v in (255, 236, 200)), 5)
    G.polyline(img, pts, (255, 250, 236), 2.2)
    return CM.polyline_length(x, y) if T["st0"] <= t < T["cta"] else None


def draw_print(img, light, t, T, cam):
    """wet tire print on the road: the bike's travel, one circumference"""
    th = min(roll_theta(t, T), TAU) if t < T["st0"] else TAU
    k_out = 1 - M.prog(t, T["a0"], .6)
    if k_out <= 0:
        return
    a, b = to_screen((0, 0), cam), to_screen((th, 0), cam)
    gy = a[1]
    lay = img.copy()
    G.line(lay, (a[0], gy + 5), (b[0], gy + 5), (14, 16, 22), 10)
    G.line(lay, (a[0], gy + 1), (b[0], gy + 1), tuple(int(v * .8) for v in MINT), 2)
    if th >= TAU - 1e-6:
        for x in (a[0], b[0]):
            G.line(lay, (x, gy - 16), (x, gy + 24), MINT, 3)
    img[:] = G.mix(img, lay, k_out)
    G.line(light, (a[0], gy + 2), (b[0], gy + 2), tuple(int(v * .9 * k_out) for v in MINT), 6)


def draw_rod(img, light, cam, x0, L, y, k, col=BRASS, fall_from=None):
    """a rod (the wheel's diameter) falling onto [x0, x0 + L] at height y"""
    if k <= 0:
        return
    yy = y + (1 - k) * 2.2 if fall_from is None else fall_from + (y - fall_from) * k
    a, b = to_screen((x0 + .04, yy), cam), to_screen((x0 + L - .04, yy), cam)
    th = max(10, cam[0] * .11)
    G.line(img, a, b, (70, 52, 24), th + 4)
    G.line(img, a, b, col, th)
    G.line(img, (a[0], a[1] - th * .25), (b[0], b[1] - th * .25), (255, 236, 180), max(2, th * .22))
    for p in (a, b):
        G.circle(img, p, th * .55, (250, 226, 160))
    if k >= 1:
        G.line(light, a, b, (120, 90, 30), th + 6)


def draw_rods(img, light, t, T, cam):
    tr, br, sink = rod_state(t, T)
    s = cam[0]
    ko = 1 - sink
    if ko <= 0:
        return
    dx = -11.0 * sink
    for i, (x0, L, k) in enumerate(tr):
        draw_rod(img, light, cam, x0 + dx, L, -.24, k)
        if k >= 1 and sink <= 0:
            p = to_screen((x0 + L / 2, -.24), cam)
            Ty.put(img, str(i + 1) if L > 1.9 else "0.14", p[0], p[1] + 46, 30 if L > 1.9 else 26, 900, IVORY, "mm",
                   ko, tag=f"tr{i}")
    for i, (x0, L, k) in enumerate(br):
        draw_rod(img, light, cam, x0 + dx * 1.15, L, YBAR - .22, k, fall_from=YBAR + 2.6)
        if k >= 1 and sink <= 0:
            p = to_screen((x0 + L / 2, YBAR), cam)
            Ty.put(img, str(i + 1), p[0], p[1] - 40, 32, 900, IVORY, "mm", ko, tag=f"br{i}")
    del s


def side_labels(img, light, t, T, cam):
    """result labels beside the two lengths"""
    n_tr, n_br = landed(t, T)
    ko = 1 - M.prog(t, T["a0"], .35)
    if ko <= 0:
        return
    if n_tr >= TAU / 2 - 1e-9 and t >= T["sliver"] + ROD_FALL:
        k = M.prog(t, T["sliver"] + ROD_FALL, .25) * ko
        p = to_screen((PI, 0), cam)
        Ty.put(img, "BIKE: 3.14 wheel heights", min(max(p[0], 300), 700), p[1] + 132, 40, 900, MINT, "mm", k, tag="lb")
    if n_br >= 4:
        k = M.prog(t, T["b4"], .25) * ko
        p = to_screen((PI, YBAR), cam)
        Ty.put(img, "LIGHT: 4 wheel heights", 512, p[1] - 104, 40, 900, GOLD, "mm", k, tag="ll")
    if T["b4"] + .05 <= t < T["pct"]:
        kg = M.prog(t, T["b4"] + .05, T["sur1"] - T["b4"] - .05, M.LINEAR)
        v = int((TAU + (8 - TAU) * kg) / TAU * 100 + 1e-9)
        p = to_screen((PI, YBAR / 2), cam)
        Ty.put(img, f"+{v - 100}%", 512, p[1] - 10, 96, 900, GOLD if v > 100 else IVORY, "mm", M.prog(t, T["b4"] + .05, .2), tag="ctr")
        Ty.put(img, "beyond the bike", 512, p[1] + 62, 34, 800, IVORY, "mm", M.prog(t, T["b4"] + .05, .2), tag="ctr2")
        side_labels.v = v
    if t >= T["pct"]:
        k = M.prog(t, T["pct"], .3) * ko
        p = to_screen((PI, YBAR / 2), cam)
        sc = 1 + .25 * (1 - M.prog(t, T["pct"], .35, M.CONTROL))
        Ty.put(img, f"+{PCT}%", 512, p[1] - 10, 96, 900, GOLD, "mm", k, scale=sc, tag="pct")
        Ty.put(img, "farther", 512, p[1] + 62, 36, 800, IVORY, "mm", k, tag="pct2")


@functools.lru_cache(1)
def _arch_tab():
    xs = np.linspace(0, TAU, 4001)
    return xs, CM.arch_height(xs)


def draw_area(img, light, t, T, cam):
    """act 3: wheel glow (1), two discs lift off the wheel and pour into the side regions (2, 3)"""
    if t < T["w1"] - .1:
        return None
    s = cam[0]
    fl, fr = pour_state(t, T)
    kl = M.prog(t, T["lift"], .5, M.CONTROL)
    # region fill, per pixel in the arch's bounding box
    x0s, y0s = to_screen((0, 2.05), cam)
    x1s, y1s = to_screen((TAU, 0), cam)
    X0, Y0, X1, Y1 = int(max(0, x0s)), int(max(0, y0s)), int(min(W, x1s + 1)), int(min(H, y1s + 2))
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    X = cam[1] + (xx - 540) / s
    Y = cam[2] - (yy - SCY) / s
    xs, hs = _arch_tab()
    hgt = np.interp(np.clip(X, 0, TAU), xs, hs)
    inside = (X >= 0) & (X <= TAU) & (Y >= 0) & (Y <= hgt)
    outw = (X - PI) ** 2 + (Y - 1) ** 2 >= 1
    filled = {}
    roi = img[Y0:Y1, X0:X1].astype(np.float32)
    lroi = light[Y0:Y1, X0:X1].astype(np.float32)
    for side, f, col in ((-1, fl, (255, 186, 90)), (1, fr, (255, 186, 90))):
        if f <= 0:
            continue
        lev = CM.level_for_area(f * PI)
        half = (X <= PI) if side < 0 else (X >= PI)
        m = (inside & outw & half & (Y <= lev)).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), .8)
        ripple = .72 + .2 * np.clip(1 - Y / 2, 0, 1) + .08 * np.sin(9 * X + 4 * Y - 5 * t)
        ripple = ripple * (1 + .35 * M.pulse(t, T["pend"] + (.45 if side < 0 else .8), .4))
        roi = roi * (1 - .75 * m[..., None]) + (np.array(col, np.float32) * .8)[None, None] * (m * ripple)[..., None] * .75
        lroi += (m * .35)[..., None] * np.array(col, np.float32)[None, None]
        filled[side] = CM.lobe_area_below(lev)
    img[Y0:Y1, X0:X1] = np.clip(roi, 0, 255).astype(np.uint8)
    light[Y0:Y1, X0:X1] = np.clip(lroi, 0, 255).astype(np.uint8)
    # when the wheel rolls on, its own area stays behind as a disc of light (wheel 1)
    kg = M.prog(t, T["cta"] + .15, .4)
    pg = 1 + .4 * M.pulse(t, T["pend"] + .1, .4)
    c1 = to_screen((PI, 1.0), cam)
    if kg > 0:
        G.circle(light, c1, s * 1.04, tuple(int(v * .12 * kg) for v in MINT))
        lay = img.copy()
        G.circle(lay, c1, s, (34, 92, 84))
        G.circle(lay, c1, s * .8, (42, 108, 98))
        G.ring(lay, c1, s * .98, (110, 220, 196), 4)
        img[:] = G.mix(img, lay, kg)
    if pg > 1.01:
        G.ring(light, c1, s * .95, tuple(int(v * (pg - 1) * 2) for v in MINT), 10)
    # the two discs of light: lift off the wheel, then shrink as they pour (radius from the area left)
    for side, f, t0 in ((-1, fl, T["pL"]), (1, fr, T["pR"])):
        if kl <= 0 or f >= 1:
            continue
        home = (PI, 1.0)
        dest = (PI + side * 1.95, 3.35)
        cx, cy = M.arc(home, dest, kl, lift=-.6)
        rr = math.sqrt(max(0.0, 1 - f))
        c = to_screen((cx, cy), cam)
        G.circle(light, c, s * rr * 1.06, (70, 48, 20))
        for j in range(6):
            fj = 1 - j / 6
            G.circle(img, c, s * rr * fj, tuple(int(a_ * (.5 + .3 * (j / 5))) for a_ in (255, 200, 120)))
        G.ring(img, c, s * rr, (255, 240, 200), 3)
        # each disc is a copy of the wheel: its rim and spokes are etched faintly into the light
        G.ring(img, c, s * rr * .89, (214, 160, 84), max(2, s * rr * .03))
        for j in range(18):
            ang = j * TAU / 18 + side * .6 * t
            G.line(img, c, (c[0] + .86 * s * rr * math.cos(ang), c[1] + .86 * s * rr * math.sin(ang)), (226, 172, 96), 1.4)
        if rr > .5 and kl > .7:
            LATE.append(("1 wheel", c[0], c[1], 36, (70, 40, 8), min(1.0, (kl - .7) * 5) * min(1.0, (rr - .5) * 4), f"dl{side}", None))
        if 0 < f < 1:                           # the stream falls into the region below
            lev = CM.level_for_area(f * PI)
            xw = PI + side * 1.95
            top = to_screen((xw, cy - rr), cam)
            bot = to_screen((min(max(xw, .2), TAU - .2), lev), cam)
            G.line(light, top, bot, (200, 150, 70), max(6, s * .07 * (1 - f) + 4))
            G.line(img, top, bot, (255, 226, 160), max(3, s * .035 * (1 - f) + 2))
    # labels 1, 2, 3
    k1 = M.prog(t, T["w1"], .25)
    if k1 > 0:
        LATE.append(("1", c1[0], c1[1] - s * .42, 54, IVORY, k1, "w1", (20, 30, 34)))
    for side, f, num in ((-1, fl, "2"), (1, fr, "3")):
        if f >= 1:
            p = to_screen((PI + side * 2.25, .55), cam)
            LATE.append((num, p[0], p[1], 60, (60, 30, 4), M.prog(t, (T["pL"] if side < 0 else T["pR"]) + .8, .2), f"w{num}", None))
    return filled


def comet(img, light, t, T, cam):
    """a pulse of light runs the whole arch once before it is straightened (its length is the question)"""
    t0, t1 = T["sliver"] + ROD_FALL, T["st0"]
    if not (t0 <= t < t1):
        return
    u = (t - t0) / (t1 - t0)
    for j in range(18):
        th = TAU * max(0.0, min(1.0, u - j * .012))
        p = to_screen(CM.light(th), cam)
        G.circle(light, p, 22 - j, tuple(int(v * (1 - j / 18)) for v in (255, 230, 170)))
    G.circle(img, to_screen(CM.light(TAU * u), cam), 7, (255, 250, 236))


def surplus(img, light, t, T, cam):
    """the part of the light's path the bike never covers: from pi heights to 4 heights, marked and pulsing"""
    k = M.prog(t, T["b4"] + .05, .35, M.CONTROL) * (1 - M.prog(t, T["a0"], .3))
    if k <= 0:
        return
    top, bot = to_screen((TAU, YBAR - .22), cam), to_screen((TAU, -.24), cam)
    G.dashed(img, bot, top, tuple(int(v * k) for v in MINT), 3, 14, 10, M.prog(t, T["b4"] + .05, .35))
    kg = M.prog(t, T["b4"] + .05, T["sur1"] - T["b4"] - .05, M.LINEAR) * (1 - M.prog(t, T["a0"], .3))
    a, b = to_screen((TAU, YBAR - .22), cam), to_screen((TAU + (8 - TAU) * kg, YBAR - .22), cam)
    pz = .75 + .25 * math.sin(2 * math.pi * (t - T["b4"]) / .6)
    G.line(light, a, b, tuple(int(v * pz) for v in (255, 150, 60)), 26)
    G.line(img, (a[0], a[1] + 30), (b[0], b[1] + 30), tuple(int(v * k) for v in GOLD), 4)
    for x in (a[0], b[0]):
        G.line(img, (x, a[1] + 20), (x, a[1] + 40), tuple(int(v * k) for v in GOLD), 4)
    LATE.append(("extra 0.86", a[0] - 96, a[1] + 66, 30, GOLD, M.prog(t, T["b4"] + .3, .25) * (1 - M.prog(t, T["a0"], .3)),
                 "sx", None))


def reflection(img, light, cam):
    """the wet road mirrors everything above the road edge"""
    gy = int(ground_y(cam))
    if gy >= H - 2:
        return
    hgt = min(gy, H - gy)
    src = img[gy - hgt:gy][::-1].astype(np.float32)
    lsrc = light[gy - hgt:gy][::-1].astype(np.float32)
    rows = np.arange(hgt, dtype=np.float32)
    fade = np.clip(1 - rows / 380, 0, 1) ** 1.5
    road = asphalt()[gy:gy + hgt]
    ripple = (np.sin(rows[:, None] * .45 + np.arange(W)[None] * .01) * 2).astype(np.float32)
    mx = (np.arange(W)[None].repeat(hgt, 0) + ripple).astype(np.float32)
    my = np.arange(hgt, dtype=np.float32)[:, None].repeat(W, 1)
    src = cv2.remap(src, mx, my, cv2.INTER_LINEAR)
    lsrc = cv2.remap(lsrc, mx, my, cv2.INTER_LINEAR)
    src = cv2.GaussianBlur(src, (0, 0), 2.5)
    out = road + src * (.42 * fade)[:, None, None]
    img[gy:gy + hgt] = np.clip(out, 0, 255).astype(np.uint8)
    light[gy:gy + hgt] = np.clip(lsrc * (.5 * fade)[:, None, None], 0, 255).astype(np.uint8)
    if gy + hgt < H:
        img[gy + hgt:] = np.clip(asphalt()[gy + hgt:], 0, 255).astype(np.uint8)
    # road edge highlight
    G.line(img, (0, gy), (W, gy), (70, 74, 96), 2)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .35, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- HUD
def hud_rows(t, T):
    n_tr, n_br = landed(t, T)
    fl, fr = pour_state(t, T)
    if t < T["r0"] + ROD_FALL:
        return [("WHO GOES FARTHER?", 64, GOLD, 900), ("one turn: the bike or the light", 38, LIGHT, 800)], "q"
    if t < T["sliver"] + ROD_FALL:
        return [(f"BIKE: {int(n_tr)} HEIGHT" + ("S" if int(n_tr) != 1 else ""), 58, MINT, 900), ("1 rod = the wheel's height", 38, LIGHT, 800)], "b"
    if t < T["st0"]:
        return [("BIKE: 3.14 HEIGHTS", 58, MINT, 900), ("one circumference = pi x height", 38, LIGHT, 800)], "b2"
    if t < T["b0"] + ROD_FALL:
        return [("STRAIGHTEN THE LIGHT", 58, GOLD, 900), ("its length never changes", 38, LIGHT, 800)], "s"
    if t < T["b4"]:
        return [(f"LIGHT: {n_br} HEIGHT" + ("S" if n_br != 1 else ""), 58, GOLD, 900), ("the same rods", 38, LIGHT, 800)], "l"
    if t < T["pct"]:
        return [("LIGHT: 4 HEIGHTS", 58, GOLD, 900), ("exactly, not 3.14", 38, LIGHT, 800)], "l4"
    if t < T["a0"] + .2:
        return [(f"THE LIGHT WINS BY {PCT}%", 56, GOLD, 900), ("4 heights vs 3.14", 38, LIGHT, 800)], "p"
    n = 1 + int(fl >= 1) + int(fr >= 1)
    if t < T["w1"]:
        return [("AREA UNDER THE ARCH?", 58, IVORY, 900), ("measured in wheels", 38, LIGHT, 800)], "a"
    if n < 3:
        return [(f"AREA: {n} WHEEL" + ("S" if n > 1 else ""), 60, IVORY, 900), ("poured, nothing added", 38, LIGHT, 800)], f"a{n}"
    return [("AREA = 3 WHEELS", 66, GOLD, 900), ("exactly, for every wheel", 38, LIGHT, 800)], "a3"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 258, 954, 420), 28, (12, 12, 24))
    img[:] = G.mix(img, lay, .8)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    cam = camera(t, T)
    img = sky().copy()
    img = np.clip(img, 0, 255).astype(np.uint8)
    light = np.zeros((H, W, 3), np.uint8)
    draw_bokeh(light, t, cam)
    th = roll_theta(t, T)
    st = {}
    LATE.clear()
    area = draw_area(img, light, t, T, cam)
    st["filled"] = area
    draw_wheel(img, light, cam, th, glow=M.prog(t, T["w1"], .3) * (1 - M.prog(t, T["cta"], .4)) * .8)
    st["len"] = draw_trail(img, light, t, T, cam)
    reflection(img, light, cam)
    draw_print(img, light, t, T, cam)
    draw_rods(img, light, t, T, cam)
    comet(img, light, t, T, cam)
    surplus(img, light, t, T, cam)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    draw_rain(img, light, t)
    glow_only(img, light, 24, 1.15)
    cv2.add(img, (light * .45).astype(np.uint8), dst=img)
    side_labels(img, light, t, T, cam)
    for txt, x, y, px, col, a, tag, pill in LATE:
        if a <= 0:
            continue
        if pill:
            G.circle(img, (x, y), px * .62, pill)
        Ty.put(img, txt, x, y, px, 900, col, "mm", a, tag=tag)
    lay = img.copy()
    G.rrect(lay, (60, 1452, 964, 1626), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    st["landed"] = landed(t, T)
    st["pour"] = pour_state(t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who bet on the bike."), 1466, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=54)
    Ty.put(img, "@805scorelab", SX, 1600, 26, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    st = getattr(frame, "state", {})
    n_tr, n_br = st.get("landed", (0, 0))
    if rows.startswith("BIKE: ") and "3.14" not in rows:
        out.append(("bike counter = rods landed", rows.split()[1], str(int(n_tr))))
    if rows.startswith("BIKE: 3.14"):
        out.append(("print = pi diameters", round(n_tr, 2), round(PI, 2)))
    if rows.startswith("LIGHT: ") and not rows.startswith("LIGHT: 4 HEIGHTS exactly"):
        out.append(("light counter = rods landed", rows.split()[1], str(n_br)))
    if st.get("len") is not None:
        out.append(("light path length stays 8", round(st["len"], 6), 8.0))
    if "WINS BY" in rows:
        out.append(("percent = 4/pi - 1", PCT, int((8 / TAU - 1) * 100)))
    fl, fr = st.get("pour", (0, 0))
    for side, f in ((-1, fl), (1, fr)):
        a = (st.get("filled") or {}).get(side)
        if a is not None:
            out.append(("poured area = filled area", round(a, 3), round(f * PI, 3)))
    if rows.startswith("AREA = 3"):
        out.append(("area = 3 wheels", fl >= 1 and fr >= 1, True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _whoosh(dur=.5, g=.3, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _roll(dur, g=.22):
    """tire on wet asphalt: low swish with a slow rhythm"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(9)
    x = S._bp(rng.standard_normal(len(t)), 120, 1400)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .7 * (.75 + .25 * np.sin(2 * np.pi * 2.2 * t))
    return S._norm(x * env, g).astype(np.float32)


def _clink(f, g):
    t = np.arange(int(.5 * S.SR)) / S.SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16)
         + .3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30))
    return S._norm(x, g).astype(np.float32)


def _pour(dur=.8, g=.2):
    t = np.arange(int(dur * S.SR)) / S.SR
    f = 500 + 900 * t / dur
    x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * (.5 + .5 * np.sin(2 * np.pi * 23 * t))
    rng = np.random.default_rng(4)
    x = x * .4 + S._bp(rng.standard_normal(len(t)), 800, 3000) * .6
    return S._norm(x * np.sin(np.pi * t / dur), g).astype(np.float32)


def events(T):
    ev = []
    for i, f in enumerate((1046.5, 1174.7, 1318.5, 1568.0)):
        reg(f"ar_k{i}", lambda f=f: _clink(f, .34))
    reg("ar_roll", lambda: _roll(T["m1"] - T["m0"]))
    reg("ar_roll2", lambda: _roll(1.0, .16))
    reg("ar_sw", lambda: _whoosh(.7, .26))
    reg("ar_sw2", lambda: _whoosh(.45, .2, 500, 4000))
    reg("ar_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("ar_rise", lambda: (S.riser(.9) * .26).astype(np.float32))
    reg("ar_shim", lambda: (S.glass(2093.0, 1.6) * .36).astype(np.float32))
    reg("ar_ping", lambda: (S.glass(1318.5, 1.2) * .45).astype(np.float32))
    reg("ar_pour", lambda: _pour())
    reg("ar_stretch", lambda: (S.stretch(1.2, 220, 520) * .3).astype(np.float32))
    ev += [("ar_shim", .05), ("ar_roll", T["m0"]), ("ar_ping", T["m1"])]
    for i in range(3):
        ev.append((f"ar_k{i}", T["r0"] + i * ROD_DT + ROD_FALL))
    ev.append(("ar_k3", T["sliver"] + ROD_FALL))
    ev += [("ar_stretch", T["st0"]), ("ar_roll2", T["st0"])]
    for i in range(4):
        ev.append((f"ar_k{i}", T["b0"] + i * BAR_DT + ROD_FALL))
    ev += [("ar_thud", T["b4"]), ("ar_shim", T["pct"]), ("ar_sw", T["a0"]), ("ar_roll2", T["a0"]),
           ("ar_ping", T["w1"]), ("ar_sw2", T["lift"]), ("ar_pour", T["pL"]), ("ar_pour", T["pR"]),
           ("ar_k3", T["pL"] + .8), ("ar_thud", T["pend"]), ("ar_shim", T["pend"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .6, T["pend"] + 1.6)


def stills(T, end):
    return [0, .5, 1.4, 2.4, T["m1"] + .05, T["r0"] + .5, T["sliver"] + .45, T["st0"] + .4, T["st0"] + .9, T["st1"] + .05,
            T["b0"] + .5, T["b4"] + .1, T["pct"] + .3, T["a0"] + .4, T["a0"] + .8, T["w1"] + .1, T["lift"] + .4,
            T["pL"] + .4, T["pR"] + .6, T["pend"] + .1, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: round(v, 2) for k, v in T.items() if isinstance(v, float)}, [round(b["start"], 2) for b in tl],
              [b["heard"] for b in tl])
        import time
        for t in stills(T, end):
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), [d for d in display(t, T) if d[1] != d[2]])
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["st0"], T["pct"] + .5, .65), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8106,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
