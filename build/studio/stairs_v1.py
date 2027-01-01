"""805 Score Lab: the taxi staircase (studio-stairs-v1). Pillar F, infinity and scale.

Question: a taxi crosses a 1 km x 1 km district on the streets, right or up only: 2 km. Make the blocks smaller and
smaller: does the zigzag become the 1.41 km diagonal?
Act 1: frame 0, the taxi is already driving along the bottom edge with a gold light trail; the odometer counts to
2.00 km as it reaches the far corner. The dashed diagonal is labelled 1.41 km.
Signature: every corner of the trail turns over onto the inside (a rigid 180-degree turn of each corner piece, in a
wave from A to B) while new streets cut the blocks: 1, 2, 4 ... 256 steps. The HUD keeps "route 2 km" while the
farthest distance from the diagonal falls 707 m -> 2.8 m. The wrong guess is on screen ("it shrinks to 1.41 km?").
A lens glides along the now straight-looking trail: at x30 it is still streets and steps.
Second, bigger reveal in a new representation: every horizontal piece drops straight down and tiles the bottom edge
(a counter fills to 1 km), every vertical piece slides right onto the right edge (1 km): the taxi's first route
again. The L unfolds into a 2 km rod while the diagonal swings down into a 1.41 km rod beside it: the gap, 586 m,
never closes.

One authoritative model: build/studio/stairs_model.py. Verified in docs/studio/verification/studio-stairs-v1.md.
Environment: a night city seen from a drone: dark rooftops with lit windows and roof units, asphalt streets, warm
sodium lights at the crossings, a soft depth-of-field falloff outside the district. All procedural.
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
import stairs_model as SM  # noqa: E402

ID = "studio-stairs-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 200, 90), (206, 216, 230)
ROSE = (240, 150, 150)
CYAN = (150, 220, 255)
K0, OX0, OY0 = 720.0, 180.0, 1280.0           # initial map: world km -> screen px
K1, OX1, OY1 = 410.0, 335.0, 900.0            # finale map (district centred)
ROD_Y, DROD_Y = -0.36, -0.70                  # finale rods (world y)
ROD_X = -(335.0 - 120.0) / 410.0              # rods start at screen x 120
FLIPW = [1.0, .86, .74, .64, .56, .52, .5, .5]  # relative durations of the 8 refinements

beats = [R.Beat(say="A taxi crosses this square on the streets: two kilometers.",
                show="A taxi crosses this square on the *streets:* *2 kilometers.*"),
         R.Beat(say="Make the blocks smaller and smaller. Does it become the diagonal?",
                show="Make the blocks *smaller* and *smaller.* Does it become the *diagonal?*"),
         R.Beat(say="Under three meters away, and still two kilometers.",
                show="Under *3 meters* away, and still *2 kilometers.*"),
         R.Beat(say="Drop every piece: one kilometer across, one up.",
                show="Drop every piece: *1 kilometer* across, *1 up.*"),
         R.Beat(say="The diagonal is one point four one. The gap never closes.",
                show="The diagonal is *1.41.* The gap *never closes.*"),
         R.Beat(say="Send this to whoever says close enough.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["arrive"] = word_t(tl, 0, "2") - .05
    T["f0"] = T["arrive"] + .3
    T["under"] = word_t(tl, 2, "under") - .08
    span = T["under"] - .25 - T["f0"]
    unit = span / sum(FLIPW)
    T["flips"] = []
    t0 = T["f0"]
    for w in FLIPW:
        T["flips"].append((t0, w * unit))
        t0 += w * unit
    T["guess"] = word_t(tl, 1, "does") - .1
    T["still"] = word_t(tl, 2, "still") - .05
    T["drop"] = q[3] - .05
    T["across"] = word_t(tl, 3, "1") - .05
    T["up"] = word_t(tl, 3, "up") - .05
    T["h0"] = T["drop"] + .12                      # horizontal pieces fall: start of the wave
    T["h1"] = T["across"] - .02                    # last one lands
    T["v1"] = T["up"]                              # last vertical piece lands
    T["v0"] = T["h1"] - .15                       # the slide follows the drop without a pause
    T["unfold"] = q[4] - .05
    T["d141"] = word_t(tl, 4, "1.41") - .08
    T["gap"] = word_t(tl, 4, "gap") - .08
    T["never"] = word_t(tl, 4, "never") - .05
    T["cta"] = q[5]
    return T


def level_at(t, T):
    """(index of the completed level, progress of the refinement in flight or None)"""
    i = 0
    for j, (t0, d) in enumerate(T["flips"]):
        if t >= t0 + d:
            i = j + 1
        elif t > t0:
            return j, (t - t0) / d
    return i, None


def steps_shown(t, T):
    i, _ = level_at(t, T)
    return SM.LEVELS[i]


def odo(t, T):
    """taxi distance driven (km)"""
    return 2.0 * M.prog(t, -.3, T["arrive"] + .3, (.25, .05, .55, 1))


# ---------------------------------------------------------------- camera
def cam(t, T):
    k = M.prog(t, T["unfold"], .85, M.CONTROL)
    kd = M.prog(t, T["gap"] - .6, 5.0, (.3, 0, .6, 1))       # slow drift in the final picture
    kk = K0 + (K1 - K0) * k
    ox = OX0 + (OX1 - OX0) * k
    oy = OY0 + (OY1 - OY0) * k
    z = 1 + .045 * kd
    cx, cy = 540, 860
    return kk * z, cx + (ox - cx) * z, cy + (oy - cy) * z


def P(p, C):
    k, ox, oy = C
    return (ox + p[0] * k, oy - p[1] * k)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def city():
    """night city from above in the initial screen map: rooftops, windows, roof units; streets outside the district"""
    rng = np.random.default_rng(805)
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (20, 22, 30)                                         # asphalt
    img += (_noise((H, W), 3, 2.0) * 4)[..., None]
    # outside blocks on a 1/4 km grid (180 px), inside the district rooftops everywhere (streets come from the level)
    pitch = 180.0
    inner = (OX0, OY0 - K0, OX0 + K0, OY0)
    for gy in range(-8, 14):
        for gx in range(-3, 6):
            x0, y0 = OX0 + gx * pitch, OY0 - K0 + gy * pitch
            inside = inner[0] <= x0 < inner[2] and inner[1] <= y0 < inner[3]
            m = 0 if inside else 9                                  # inside: no streets at all (the level draws them)
            bx0, by0, bx1, by1 = x0 + m, y0 + m, x0 + pitch - m, y0 + pitch - m
            # buildings packed in the block
            yy = by0
            while yy < by1 - 4:
                hgt = rng.uniform(22, 56)
                xx = bx0
                while xx < bx1 - 4:
                    wd = rng.uniform(20, 64)
                    a0, b0 = int(xx), int(yy)
                    a1, b1 = int(min(bx1, xx + wd)) - 2, int(min(by1, yy + hgt)) - 2
                    if a1 > a0 + 2 and b1 > b0 + 2 and 0 <= a0 < W and 0 <= b0 < H:
                        tone = rng.uniform(.7, 1.25)
                        base = np.array(((46, 52, 66), (54, 52, 60), (40, 50, 58), (60, 58, 64))[rng.integers(0, 4)]) * tone
                        img[b0:b1, a0:a1] = base
                        img[b0:b0 + 2, a0:a1] = base * 1.35                      # lit parapet edge
                        img[b1 - 2:b1, a0:a1] = base * .55                       # shadow side
                        if rng.random() < .55:                                  # roof unit
                            ux, uy = rng.integers(a0 + 2, max(a0 + 3, a1 - 8)), rng.integers(b0 + 2, max(b0 + 3, b1 - 8))
                            img[uy:uy + 6, ux:ux + 7] = base * 1.5
                        for _ in range(rng.integers(0, 4)):                       # lit skylights / windows
                            ux, uy = rng.integers(a0, max(a0 + 1, a1 - 3)), rng.integers(b0, max(b0 + 1, b1 - 3))
                            img[uy:uy + 3, ux:ux + 3] = (255, 196, 120) if rng.random() < .8 else (170, 220, 255)
                    xx += wd
                yy += hgt
    # streetlights along the outside streets
    light = np.zeros_like(img)
    for gy in range(-8, 14):
        for gx in range(-3, 7):
            x0, y0 = OX0 + gx * pitch, OY0 - K0 + gy * pitch
            if inner[0] < x0 < inner[2] and inner[1] < y0 < inner[3]:
                continue
            cv2.circle(light, (int(x0), int(y0)), 9, (255, 170, 80), -1, cv2.LINE_AA)
    light = cv2.GaussianBlur(light, (0, 0), 10)
    img += light * .9
    img = np.clip(img, 0, 255).astype(np.uint8)
    # depth of field outside the district, darker
    blur = cv2.GaussianBlur(img, (0, 0), 3.2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = np.maximum(0, np.maximum(inner[0] - xx, xx - inner[2]))
    dy = np.maximum(0, np.maximum(inner[1] - yy, yy - inner[3]))
    d = np.hypot(dx, dy)
    a = np.clip(d / 60.0, 0, 1)[..., None]
    out = img * (1 - a) + blur * a
    out *= (1 - .45 * np.clip(d / 260.0, 0, 1))[..., None]
    v = np.clip(1.1 - .42 * np.hypot((xx - 540) / 780, (yy - 920) / 1050) ** 2, .5, 1.0)
    return np.clip(out * v[..., None], 0, 255).astype(np.uint8)


def city_at(C):
    k, ox, oy = C
    c = k / K0
    if abs(c - 1) < 1e-6 and abs(ox - OX0) < 1e-6 and abs(oy - OY0) < 1e-6:
        return city().copy()
    Mx = np.float32([[c, 0, ox - OX0 * c], [0, c, oy - OY0 * c]])
    return cv2.warpAffine(city(), Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def streets(img, light, C, t, T, alpha=1.0):
    """the district's streets for the current level; new streets cut in during each refinement"""
    i, u = level_at(t, T)
    k = C[0]

    def draw(n, grow, a):
        s = 1.0 / n
        w = float(np.clip(k * s * .16, 1.2, 16))
        fade = float(np.clip(1.25 - n / 110.0, .25, 1.0)) * a * alpha
        if fade <= 0:
            return
        lay = img.copy()
        for j in range(1, n):
            if grow is not None and j % 2 == 0:
                continue
            v = j * s
            g = 1.0 if grow is None else float(np.clip(grow * 1.6 - v * .6, 0, 1))
            if g <= 0:
                continue
            G.line(lay, P((0, v), C), P((g, v), C), (16, 17, 22), w)
            G.line(lay, P((v, 0), C), P((v, g), C), (16, 17, 22), w)
            if n <= 8 and w > 5:
                G.dashed(lay, P((0, v), C), P((g, v), C), (88, 84, 64), 1, 10, 12)
                G.dashed(lay, P((v, 0), C), P((v, g), C), (88, 84, 64), 1, 10, 12)
        img[:] = G.mix(img, lay, fade)
        if n <= 16:
            for a_ in range(n + 1):
                for b_ in range(n + 1):
                    if grow is not None and a_ % 2 == 0 and b_ % 2 == 0:
                        continue
                    if grow is not None and (a_ / n + b_ / n) / 2 > grow * 1.2:
                        continue
                    G.circle(light, P((a_ / n, b_ / n), C), max(2, 7 - n * .3), (150, 96, 40))
    n = SM.LEVELS[i]
    draw(n, None, 1.0)
    if u is not None:
        draw(2 * n, M.prog(u, 0, 1, M.NATURAL), 1.0)
    # district edge streets
    lay = img.copy()
    G.polyline(lay, [P(p, C) for p in ((0, 0), (1, 0), (1, 1), (0, 1))], (16, 17, 22), float(np.clip(k * .02, 6, 16)), closed=True)
    img[:] = G.mix(img, lay, alpha)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- the route
def route_segments(t, T):
    """list of polylines (world km) of the gold route, with a per-polyline lift (turning corners)"""
    i, u = level_at(t, T)
    n = SM.LEVELS[i]
    if u is None:
        return [(SM.route(n), 0.0)], n
    s = 1.0 / n
    t0, d = T["flips"][i]
    out = []
    fixed = [(0.0, 0.0)]
    for k in range(n):
        a = (k * s, k * s)
        m1 = (k * s + s / 2, k * s)
        c = ((k + 1) * s, k * s)
        m2 = ((k + 1) * s, k * s + s / 2)
        b = ((k + 1) * s, (k + 1) * s)
        stag = .38 * k / max(1, n - 1)
        uk = M.prog(u, stag, 1 - .38, M.CONTROL)
        th = math.pi * uk
        ctr = ((m1[0] + m2[0]) / 2, (m1[1] + m2[1]) / 2)
        lift = math.sin(th)
        cs, sn = math.cos(th), math.sin(th)

        def rot(p):
            x, y = p[0] - ctr[0], p[1] - ctr[1]
            return (ctr[0] + x * cs - y * sn, ctr[1] + x * sn + y * cs)
        if uk <= 0:
            fixed += [m1, c, m2]
        elif uk >= 1:
            fixed += [m1, rot(c), m2]
        else:
            fixed.append(m1)
            out.append(([rot(m1), rot(c), rot(m2)], lift))
            fixed.append(None)                                   # break
            fixed.append(m2)
        fixed.append(b)
    # split the fixed list at the breaks
    polys, cur = [], []
    for p in fixed:
        if p is None:
            if len(cur) > 1:
                polys.append((cur, 0.0))
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        polys.append((cur, 0.0))
    return polys + [o for o in out if len(o[0]) > 1], n


def draw_route(img, light, C, polys, n, alpha=1.0, width=None):
    k = C[0]
    s_px = k / n
    w = width if width is not None else float(np.clip(s_px * .11 + 2.2, 2.4, 9))
    for pts, lift in polys:
        sp = [P(p, C) for p in pts]
        if lift > 0:
            sh = [(x + 10 * lift * min(1, s_px / 200 + .2), y + 12 * lift * min(1, s_px / 200 + .2)) for x, y in sp]
            G.polyline(img, sh, (6, 6, 8), w + 2)
        lay = img if alpha >= 1 else img.copy()
        G.polyline(lay, sp, (120, 76, 20), w + 3)
        G.polyline(lay, sp, GOLD if lift <= 0 else (255, 226, 150), w)
        G.polyline(lay, sp, (255, 246, 214), max(1, w * .3))
        if alpha < 1:
            img[:] = G.mix(img, lay, alpha)
        G.polyline(light, sp, tuple(int(c * (.55 + .45 * lift) * alpha) for c in (255, 170, 60)), w * 3)


# ---------------------------------------------------------------- taxi
def taxi_pose(t, T):
    d = odo(t, T)
    if d <= 1:
        p, ang = (d, 0.0), 0.0
    else:
        p, ang = (1.0, d - 1), 90.0
    kt = M.prog(d, .94, .12, M.CONTROL)                     # turn smoothly at the corner
    ang = 90.0 * kt
    return p, ang


def draw_taxi(img, light, c, ang, s=1.0):
    r = math.radians(ang)
    cs, sn = math.cos(r), math.sin(r)

    def T_(x, y):
        return (c[0] + (x * cs + y * sn) * s, c[1] + (-x * sn + y * cs) * s)
    body = [T_(x, y) for x, y in ((-26, -13), (26, -13), (28, -10), (28, 10), (26, 13), (-26, 13), (-28, 10), (-28, -10))]
    G.shadow(img, c[0] + 5, c[1] + 6, 34 * s, 22 * s, .5)
    G.poly(img, body, (236, 178, 24))
    G.poly(img, [T_(x, y) for x, y in ((-10, -10), (12, -10), (12, 10), (-10, 10))], (40, 44, 52))   # roof glass
    G.poly(img, [T_(x, y) for x, y in ((-6, -8), (8, -8), (8, 8), (-6, 8))], (226, 170, 30))        # roof
    G.poly(img, [T_(x, y) for x, y in ((-2, -4), (4, -4), (4, 4), (-2, 4))], (255, 244, 210))        # sign
    G.polyline(img, body, (255, 222, 120), 1.5, closed=True)
    for yy in (-8, 8):                                                                             # headlights
        G.circle(img, T_(27, yy), 2.5, (255, 255, 230))
        cone = [T_(28, yy), T_(120, yy - 34 if yy < 0 else yy + 34), T_(120, yy)]
        G.poly(light, cone, (120, 110, 70))
    G.circle(light, T_(-27, 0), 8, (140, 20, 20))


# ---------------------------------------------------------------- the lens
def lens(img, light, t, T, C):
    k0 = M.prog(t, T["under"] - .05, .35, M.OUT_BACK)
    k1 = M.prog(t, T["drop"] - .3, .3, M.CONTROL)
    ks = k0 * (1 - k1)
    if ks <= 0.01:
        return
    u = .22 + .52 * M.prog(t, T["under"], T["drop"] - T["under"] - .25, (.4, 0, .6, 1))
    n = 256
    s = 1.0 / n
    j = int(u * n)
    p = (u, u)                                                     # the lens slides along the diagonal
    sp = P(p, C)
    R_ = 150 * ks
    cen = (sp[0] + 200, sp[1] + 170)
    mag = 30.0
    box = (int(cen[0] - R_ - 4), int(cen[1] - R_ - 4), int(cen[0] + R_ + 5), int(cen[1] + R_ + 5))
    x0, y0, x1, y1 = max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3])
    if x1 <= x0 or y1 <= y0:
        return
    sub = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    sub[:] = (26, 28, 36)
    kk = C[0] * mag
    Cl = (kk, cen[0] - x0 - p[0] * kk, cen[1] - y0 + p[1] * kk)
    rng = range(max(0, j - 4), min(n, j + 5))
    for a in rng:                                                  # rooftops between the streets
        for b in range(max(0, j - 4), min(n, j + 5)):
            q0 = P((a * s, (b + 1) * s), Cl)
            q1 = P(((a + 1) * s, b * s), Cl)
            tone = .8 + .35 * ((a * 7 + b * 13) % 5) / 4
            cv2.rectangle(sub, (int(q0[0] + 9), int(q0[1] + 9)), (int(q1[0] - 9), int(q1[1] - 9)),
                          tuple(int(c * tone) for c in (50, 56, 70)), -1, cv2.LINE_AA)
            cv2.rectangle(sub, (int(q0[0] + 9), int(q0[1] + 9)), (int(q1[0] - 9), int(q0[1] + 12)),
                          tuple(int(c * tone * 1.35) for c in (50, 56, 70)), -1)
            if (a + b) % 3 == 0:
                cv2.rectangle(sub, (int(q0[0] + 24), int(q0[1] + 26)), (int(q0[0] + 30), int(q0[1] + 32)), (255, 196, 120), -1)
    pts = [P(q, Cl) for q in SM.route(n)[max(0, 2 * j - 8):2 * j + 10]]
    G.polyline(sub, pts, (120, 76, 20), 14)
    G.polyline(sub, pts, GOLD, 9)
    G.polyline(sub, pts, (255, 246, 214), 3)
    G.dashed(sub, P((max(0, j - 4) * s, max(0, j - 4) * s), Cl), P((min(n, j + 5) * s, min(n, j + 5) * s), Cl), IVORY, 2, 12, 9)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = np.clip(R_ - np.hypot(xx - cen[0], yy - cen[1]) + .5, 0, 1)[..., None]
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (roi * (1 - m) + sub.astype(np.float32) * m).astype(np.uint8)
    G.circle(img, cen, R_, (210, 220, 228), 4)
    G.circle(light, cen, R_, (60, 70, 80), 6)
    G.circle(img, sp, 14 * ks, IVORY, 2)
    d = np.array(cen) - np.array(sp)
    dn = d / (np.linalg.norm(d) + 1e-6)
    G.line(img, tuple(np.array(sp) + dn * 14 * ks), tuple(np.array(cen) - dn * R_), (210, 220, 228), 2)
    Ty.put(img, "x30", cen[0] + R_ * .62, cen[1] + R_ * .86, 34, 900, IVORY, "mm", ks, tag="x30")


# ---------------------------------------------------------------- act 3: drop, unfold
_ORD = np.random.default_rng(31).random((2, 256))


def _order(k, which, n=256):
    """landing order: a rain, loosely from A towards B, random within"""
    return float(np.clip(.55 * k / (n - 1) + .45 * _ORD[which, k], 0, 1))


def piece_drop(t, T, k, n=256):
    """horizontal piece k: fraction of its fall (0..1)"""
    st = T["h0"] + (T["h1"] - .42 - T["h0"]) * _order(k, 0)
    return M.prog(t, st, .42, (.5, 0, .9, .6))


def piece_slide(t, T, k, n=256):
    st = T["v0"] + (T["v1"] - .38 - T["v0"]) * _order(n - 1 - k, 1)
    return M.prog(t, st, .38, (.5, 0, .9, .6))


def landed(t, T, n=256):
    h = sum(1 for k in range(n) if piece_drop(t, T, k) >= 1)
    v = sum(1 for k in range(n) if piece_slide(t, T, k) >= 1)
    return h, v


def act3_polys(t, T):
    """the route during the drop (world), as polylines"""
    n = 256
    s = 1.0 / n
    polys = []
    hs, vs = [], []
    for k in range(n):
        f = piece_drop(t, T, k)
        y = k * s * (1 - f)
        hs.append(((k * s, y), ((k + 1) * s, y), f))
        g = piece_slide(t, T, k)
        x = (k + 1) * s + (1 - (k + 1) * s) * g
        vs.append(((x, k * s), (x, (k + 1) * s), g))
    return hs, vs


def unfold_state(t, T):
    ku = M.prog(t, T["unfold"] + .1, .8, M.CONTROL)             # L -> rod
    kd = M.prog(t, T["unfold"] + .35, .8, M.CONTROL)            # diagonal -> rod
    return ku, kd


def rod_L(ku):
    """the L (bottom + right edge) moving down to ROD_Y and unfolding about its corner"""
    dy, dx = ROD_Y * ku, ROD_X * ku
    a = -math.pi / 2 * ku                                        # vertical arm turns clockwise onto the line
    c = (1.0 + dx, dy)
    tip = (c[0] + math.cos(math.pi / 2 + a), c[1] + math.sin(math.pi / 2 + a))
    return [(dx, dy), c, tip]


def rod_D(kd):
    ang = math.pi / 4 * (1 - kd)
    base = (ROD_X * kd, DROD_Y * kd)
    return [base, (base[0] + SM.DIAG * math.cos(ang), base[1] + SM.DIAG * math.sin(ang))]


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    n = steps_shown(t, T)
    if t >= T["gap"]:
        return [("THE GAP NEVER CLOSES", 60, GOLD), (f"{SM.GAP_M:.0f} m shorter, at every block size", 38, IVORY)], "gap", ""
    if t >= T["d141"]:
        return [("ANY BLOCK SIZE: 2 KM", 60, GOLD), (f"the diagonal: {SM.DIAG:.2f} km", 40, IVORY)], "d141", ""
    if t >= T["unfold"]:
        return [("ANY BLOCK SIZE: 2 KM", 60, GOLD), ("straighten both out", 40, IVORY)], "unfold", ""
    if t >= T["up"]:
        return [("1 KM + 1 KM = 2 KM", 62, GOLD), ("the same pieces, only moved", 38, IVORY)], "sum", ""
    if t >= T["drop"]:
        h, v = landed(t, T)
        return [("DROP EVERY PIECE", 62, IVORY), (f"across {h / 256:.2f} km + up {v / 256:.2f} km", 40, GOLD)], "drop", ""
    rule = f"farthest from the diagonal: {SM.off_label(n)}"
    if t >= T["under"]:
        return [("UNDER 3 M AWAY. STILL 2 KM.", 58, GOLD), (f"{n} steps: route 2 km", 40, IVORY)], "under", rule
    if t >= T["guess"]:
        return [("DOES IT BECOME 1.41 KM?", 58, IVORY), (f"{n} steps: route 2 km", 40, GOLD)], "guess", rule
    if t >= T["f0"]:
        return [("SMALLER BLOCKS", 62, IVORY), (f"{n} steps: route 2 km" if n > 1 else "1 step: route 2 km", 40, GOLD)], "small", rule
    d = odo(t, T)
    if t >= T["arrive"]:
        return [("STREETS ONLY: 2 KM", 62, GOLD), ("taxi odometer: 2.00 km", 40, IVORY)], "arr", "1 km x 1 km district, right or up only"
    return [("STREETS ONLY: HOW FAR?", 60, IVORY), (f"taxi odometer: {d:.2f} km", 40, GOLD)], "q", "1 km x 1 km district, right or up only"


def hud(img, t, T):
    rows, key, rule = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474 if rule else 420), 28, (8, 10, 16))
    img[:] = G.mix(img, lay, .82)
    y = 306
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 30
    if rule:
        Ty.put(img, rule, SX, 442, 32, 700, (186, 196, 206), "mm", .95, tag="rule")
    hud.state = (rows, key, rule)


# ---------------------------------------------------------------- frame
def label_box(img, s, x, y, px, col, anchor, alpha, tag, weight=900):
    if alpha <= 0:
        return None
    w_, h_ = Ty.measure(s, px, weight)[:2]
    bx = {"l": x, "m": x - w_ / 2, "r": x - w_}[anchor[0]]
    lay = img.copy()
    G.rrect(lay, (bx - 14, y - px * .62, bx + w_ + 14, y + px * .62), 14, (8, 10, 16))
    img[:] = G.mix(img, lay, .72 * alpha)
    return Ty.put(img, s, x, y, px, weight, col, anchor, alpha, tag=tag)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    C = cam(t, T)
    img = city_at(C)
    light = np.zeros_like(img)
    streets(img, light, C, t, T)
    # the diagonal (dashed) until it becomes a rod
    ku, kd = unfold_state(t, T)
    if kd <= 0:
        lay = img.copy()
        G.dashed(lay, P((0, 0), C), P((1, 1), C), IVORY, 3, 16, 11)
        img[:] = G.mix(img, lay, .8)
        kdl = 1 - M.prog(t, T["unfold"], .25)
        label_box(img, f"diagonal: {SM.DIAG:.2f} km", 200, 760, 36, IVORY, "lm", kdl, "ldiag")
    # guess
    kg = M.prog(t, T["guess"], .3) * (1 - M.prog(t, T["drop"] - .1, .3))
    if kg > 0:
        b = label_box(img, "your guess: 1.41 km?", 200, 824, 32, ROSE, "lm", kg, "lguess", 800)
        ks = M.prog(t, T["still"], .3)
        if ks > 0 and b is not None:
            G.line(img, (b[0], (b[1] + b[3]) / 2), (b[0] + (b[2] - b[0]) * ks, (b[1] + b[3]) / 2), ROSE, 4)
            label_box(img, "no: still 2 km", 200, 886, 32, GOLD, "lm", ks, "lstill", 900)
    # corner letters
    ka = 1 - M.prog(t, T["unfold"], .3)
    if ka > 0:
        a_ = P((0, 0), C)
        b_ = P((1, 1), C)
        Ty.put(img, "A", a_[0] - 30, a_[1] + 34, 34, 900, IVORY, "mm", ka, tag="cA")
        Ty.put(img, "B", b_[0] + 30, b_[1] - 30, 34, 900, IVORY, "mm", ka, tag="cB")
    # the route
    if t < T["drop"]:
        if t < T["f0"]:
            d = odo(t, T)
            pts = [(0.0, 0.0), (min(d, 1.0), 0.0)] + ([(1.0, d - 1)] if d > 1 else [])
            draw_route(img, light, C, [(pts, 0.0)], 1)
            p, ang = taxi_pose(t, T)
            draw_taxi(img, light, P(p, C), ang)
        else:
            polys, n = route_segments(t, T)
            draw_route(img, light, C, polys, n)
            kt = 1 - M.prog(t, T["f0"], .4)
            if kt > 0:
                p, ang = taxi_pose(t, T)
                draw_taxi(img, light, P(p, C), ang, s=.4 + .6 * kt)
        lens(img, light, t, T, C)
    elif t < T["unfold"] + .1:
        hs, vs = act3_polys(t, T)
        w = 3.2
        for (a, b, f) in hs:
            col = GOLD if f < 1 else (255, 226, 150)
            G.line(img, P(a, C), P(b, C), col, w)
            G.line(light, P(a, C), P(b, C), (200, 130, 40), w * 3)
        for (a, b, g) in vs:
            col = GOLD if g < 1 else (255, 226, 150)
            G.line(img, P(a, C), P(b, C), col, w)
            G.line(light, P(a, C), P(b, C), (200, 130, 40), w * 3)
        h, v = landed(t, T)
        for (a, b, f) in hs + vs:
            if f >= 1:
                G.line(img, P(a, C), P(b, C), GOLD, 7)
        kl1 = M.prog(t, T["h1"] - .05, .25)
        label_box(img, "1 km", 540, 1334, 40, GOLD, "mm", kl1, "l1a")
        kl2 = M.prog(t, T["v1"] - .05, .25)
        label_box(img, "1 km", 870, 920, 40, GOLD, "rm", kl2, "l1b")
        kp = M.pulse(t, T["v1"], .5)
        if kp > 0:
            G.polyline(light, [P(p, C) for p in ((0, 0), (1, 0), (1, 1))], tuple(int(c * kp) for c in (255, 220, 140)), 26)
    if t >= T["unfold"] + .1 or (T["unfold"] <= t):
        if t >= T["unfold"]:
            # ghost of the fine route stays in the district
            kgh = M.prog(t, T["unfold"], .6) * .45
            if kgh > 0:
                draw_route(img, light, C, [(SM.route(256), 0.0)], 256, alpha=kgh, width=2)
            if t >= T["unfold"] + .1:
                L = rod_L(ku)
                G.polyline(img, [P(p, C) for p in L], (120, 76, 20), 11)
                G.polyline(img, [P(p, C) for p in L], GOLD, 8)
                G.polyline(light, [P(p, C) for p in L], (255, 170, 60), 22)
            Dr = rod_D(kd)
            G.line(img, P(Dr[0], C), P(Dr[1], C), (60, 90, 110), 11)
            G.line(img, P(Dr[0], C), P(Dr[1], C), CYAN if kd > 0 else IVORY, 7)
            G.line(light, P(Dr[0], C), P(Dr[1], C), (60, 120, 160), 18)
            for p in (Dr[0], Dr[1]):
                G.circle(img, P(p, C), 6, CYAN)
            kr = M.prog(t, T["unfold"] + .85, .3)
            if kr > 0:
                y1 = P((0, ROD_Y), C)[1]
                y2 = P((0, DROD_Y), C)[1]
                x0 = P((ROD_X, 0), C)[0]
                Ty.put(img, "zigzag, any block size: 2 km", x0, y1 - 40, 36, 900, GOLD, "lm", kr, tag="rz")
            kr2 = M.prog(t, T["d141"], .3)
            if kr2 > 0:
                y2 = P((0, DROD_Y), C)[1]
                x0 = P((ROD_X, 0), C)[0]
                Ty.put(img, f"diagonal: {SM.DIAG:.2f} km", x0, y2 + 46, 36, 900, CYAN, "lm", kr2, tag="rd")
            kgp = M.prog(t, T["gap"], .35, M.OUT_BACK)
            if kgp > 0:
                xa = P((SM.DIAG + ROD_X, 0), C)[0]
                xb = P((2.0 + ROD_X, 0), C)[0]
                y1 = P((0, ROD_Y), C)[1]
                y2 = P((0, DROD_Y), C)[1]
                xm = xa + (xb - xa) * min(1, kgp)
                lay = img.copy()
                G.rrect(lay, (xa, y1 + 12, xm, y2 - 14), 8, (255, 200, 90))
                img[:] = G.mix(img, lay, .28)
                G.dashed(img, (xa, y1 - 18), (xa, y2 + 6), IVORY, 2, 8, 6)
                pl = .6 + .4 * math.cos(2 * math.pi * max(0, t - T["never"]) * .8)
                G.line(light, (xa, (y1 + y2) / 2), (xm, (y1 + y2) / 2), tuple(int(c * pl) for c in (255, 190, 80)), 20)
                label_box(img, f"{SM.GAP_M:.0f} m", (xa + xb) / 2, (y1 + y2) / 2 + 4, 46, GOLD, "mm", min(1, kgp), "rgap")
    f_ = img.astype(np.float32) * vignette()
    img = np.clip(f_, 0, 255).astype(np.uint8)
    glow_only(img, light, 20, 1.0)
    cv2.add(img, (light * .35).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (8, 10, 14))
    img[:] = G.mix(img, lay, .64)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to whoever", "says close enough."), 1454, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key, rule = getattr(hud, "state", ([], "", ""))
    n = steps_shown(t, T)
    if key in ("small", "guess", "under"):
        want = f"{n} steps: route 2 km" if n > 1 else "1 step: route 2 km"
        out.append(("HUD steps = level", rows[1][0], want))
        out.append(("route length = model", f"{SM.length(n):.3f}", "2.000"))
        out.append(("off-diagonal = model", rule, f"farthest from the diagonal: {SM.off_label(n)}"))
    if key == "q":
        out.append(("odometer = taxi", rows[1][0], f"taxi odometer: {odo(t, T):.2f} km"))
    if key == "drop":
        h, v = landed(t, T)
        out.append(("landed counters", rows[1][0], f"across {h / 256:.2f} km + up {v / 256:.2f} km"))
    if key == "under":
        out.append(("under 3 m at 256 steps", str(SM.off_m(256) < 3 and n == 256), "True"))
    if key in ("d141", "gap"):
        out.append(("diagonal", f"{math.hypot(1, 1):.2f}", "1.41"))
    if key == "gap":
        out.append(("gap", f"{1000 * (2 - math.hypot(1, 1)):.0f}", "586"))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _tick(f, g, dur=.35, d=12):
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * d) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * d * 1.6)
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g).astype(np.float32)


def _engine(dur, g=.16):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(11)
    f = 70 + 40 * np.clip(t / dur, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / S.SR
    x = np.sin(ph) + .5 * np.sin(2 * ph) + .3 * S._lp(rng.standard_normal(len(t)), 900)
    env = np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .25)
    return S._norm(x * env, g).astype(np.float32)


def _patter(times_, t0, g=.22, f=3200):
    """many tiny landing clicks, one per piece"""
    dur = max(times_) - t0 + .2
    out = np.zeros(int(dur * S.SR), np.float32)
    rng = np.random.default_rng(7)
    for tt in times_:
        i = int((tt - t0) * S.SR)
        L = int(.03 * S.SR)
        tk = np.arange(L) / S.SR
        c = np.sin(2 * np.pi * (f * rng.uniform(.8, 1.25)) * tk) * np.exp(-tk * 140)
        out[i:i + L] += c[:len(out) - i] * .5
    return S._norm(out, g).astype(np.float32)


def events(T):
    ev = []
    reg("st_eng", lambda: _engine(T["arrive"] + .2))
    ev.append(("st_eng", 0.0))
    reg("st_ding", lambda: (S.glass(1318.5, 1.3) * .3).astype(np.float32))
    ev.append(("st_ding", T["arrive"]))
    scale = [392.0, 440.0, 493.9, 523.3, 587.3, 659.3, 740.0, 784.0]
    for j, (t0, d) in enumerate(T["flips"]):
        reg(f"st_fl{j}", lambda j=j, d=d: _whoosh(max(.25, d * .9), .12, 500 + 200 * j, 3000 + 500 * j))
        ev.append((f"st_fl{j}", t0))
        reg(f"st_pl{j}", lambda j=j: (S.pluck(scale[j], .7) * .3).astype(np.float32))
        ev.append((f"st_pl{j}", t0 + d * .8))
    reg("st_thud", lambda: (S.thud() * .5).astype(np.float32))
    ev.append(("st_thud", T["under"]))
    reg("st_lens", lambda: _whoosh(.5, .14, 800, 5000))
    ev.append(("st_lens", T["under"]))
    hl = [T["h0"] + (T["h1"] - .42 - T["h0"]) * _order(k, 0) + .42 for k in range(256)]
    reg("st_rainh", lambda: _patter(hl, T["h0"] + .42, .2, 3000))
    ev.append(("st_rainh", T["h0"] + .42))
    vl = [T["v0"] + (T["v1"] - .38 - T["v0"]) * _order(255 - k, 1) + .38 for k in range(256)]
    reg("st_rainv", lambda: _patter(vl, min(vl), .2, 3800))
    ev.append(("st_rainv", min(vl)))
    reg("st_sum", lambda: (S.glass(1046.5, 1.6) * .34).astype(np.float32))
    ev.append(("st_sum", T["v1"]))
    reg("st_unf", lambda: (S.stretch(.7, 200, 420) * .3).astype(np.float32))
    ev.append(("st_unf", T["unfold"] + .1))
    reg("st_d", lambda: _tick(880.0, .2, .5, 7))
    ev.append(("st_d", T["d141"]))
    reg("st_gap", lambda: (S.thud() * .6).astype(np.float32))
    reg("st_gapg", lambda: (S.glass(659.3, 2.0) * .3).astype(np.float32))
    ev += [("st_gap", T["gap"]), ("st_gapg", T["gap"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.4)


def stills(T, end):
    f = T["flips"]
    return [0, .8, 1.6, T["arrive"] + .1, f[0][0] + f[0][1] * .5, f[1][0] + f[1][1] * .5, f[3][0] + .1,
            f[5][0] + .1, T["guess"] + .2, T["under"] + .4, T["still"] + .3, T["drop"] + .4, T["h1"] - .2,
            T["v1"] - .4, T["v1"] + .2, T["unfold"] + .5, T["d141"] + .3, T["gap"] + .3, T["cta"] + .4, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "flips")},
              [round(b["start"], 2) for b in tl], [b["heard"] for b in tl], round(end, 2))
        import time
        sel = [float(a) for a in sys.argv[2:] if a.replace(".", "").isdigit()]
        for t in (sel or stills(T, end)):
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), [d for d in display(t, T) if d[1] != d[2]])
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["under"], T["under"] + .7, .6), (T["gap"], T["gap"] + .8, .6),
                                              (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8411,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
