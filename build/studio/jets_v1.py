"""805 Score Lab: Which Jet Lands Farthest? (studio-jets-v1). Pillar E, mathematics of the physical world.

Question: five holes in a water tank. Which jet lands farthest? (The obvious answer, the bottom one with the most
pressure, is wrong.)
Act 1: the corks pop from the bottom up in slow motion. The bottom jet is the fastest but lands first (0.75 water
depths); the middle jet lands farthest (1.00); the top jet lands on the bottom jet's spot (and 4 on 2's).
Signature (the mathematics is the spectacle): each reach is lifted off the floor as a glowing rod, folds in half and
rises to its own hole; the five tips sit on a curve. A sixth hole slides up the wall: its jet's landing point runs out
and back while its half reach traces the full semicircle whose diameter is the water column.
Second, bigger reveal in a new representation: the water column's own depth gauge tips over around the tank's foot
and lands exactly on the middle jet's splash: the best jet lands exactly as far as the water is deep.

One authoritative model: build/studio/jets_model.py. Verified in docs/studio/verification/studio-jets-v1.md.
Environment: a Victorian conservatory at blue hour; wrought-iron glazing bars against a deep blue dusk, hanging ferns,
a brass lantern, a tall glass water column with brass bands, cork stoppers and a brass tap that keeps the level
steady, wet terracotta floor tiles mirroring the jets. All procedural.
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
import jets_model as J  # noqa: E402

ID = "studio-jets-v1"
W, H = G.W, G.H
SX = 512.0
OX, GY = 300.0, 1330.0                     # screen position of the tank's foot (wall x = 0, floor y = 0)
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
CORAL, AQUA = (255, 132, 112), (112, 222, 232)
WATER = (168, 222, 238)
BRASS = (214, 170, 92)
HOLE_COL = [CORAL, AQUA, GOLD, AQUA, CORAL]
TANK_L, TANK_TOP = -0.28, 1.12
FLY = 1.0                                   # slow-motion flight time of a jet from height y: FLY * sqrt(y)

beats = [R.Beat(say="Five holes in a tank. Which jet lands farthest?",
                show="Five holes in a tank. Which jet lands *farthest?*"),
         R.Beat(say="The bottom one is fastest, but it lands first.",
                show="The bottom one is *fastest,* but it lands *first.*"),
         R.Beat(say="The middle one wins. Top and bottom land on the same spot.",
                show="The *middle* one wins. Top and bottom land on the *same spot.*"),
         R.Beat(say="Halve each reach, lift it to its hole: a semicircle.",
                show="Halve each reach, lift it to its hole: a *semicircle.*"),
         R.Beat(say="So the best jet lands as far as the water is deep.",
                show="So the best jet lands as far as the water is *deep.*"),
         R.Beat(say="Send this to someone who picked the bottom hole.",
                show="Send this to someone who picked the bottom hole.")]

ROD_DT, ROD_UP, ROD_FOLD, ROD_LIFT = .26, .14, .3, .38
SWEEP = 1.7
TIP = .75


def fly(i):
    return FLY * math.sqrt(J.HOLES[i])


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    pop = [0.0] * 5
    pop[0] = .6
    land3 = max(pop[0] + fly(0) + fly(1) + fly(2) + .7, word_t(tl, 2, "middle") - .1)
    gap = (land3 - fly(2) - pop[0] - fly(0) - fly(1)) / 2          # even rhythm: land, pause, pop
    pop[1] = pop[0] + fly(0) + gap
    pop[2] = land3 - fly(2)
    pop[3] = pop[2] + fly(2) + .3
    land5 = max(pop[3] + fly(3) + .4, word_t(tl, 2, "same") - .05)
    pop[4] = land5 - fly(4)
    T["pop"] = pop
    T["land"] = [pop[i] + fly(i) for i in range(5)]
    T["f0"] = max(q[3] - .1, T["land"][4] + .55)
    T["rod"] = [T["f0"] + i * ROD_DT for i in range(5)]
    T["rod_end"] = T["rod"][4] + ROD_UP + ROD_FOLD + ROD_LIFT
    T["sw0"] = max(T["rod_end"] + .05, word_t(tl, 3, "semi") - SWEEP + .15)
    T["sw1"] = T["sw0"] + SWEEP
    T["g0"] = max(q[4] - .05, T["sw1"] + .3)                  # depth gauge appears on the wall
    T["tipL"] = max(word_t(tl, 4, "deep") - .02, T["g0"] + .6 + TIP)
    T["tip0"] = T["tipL"] - TIP
    T["dbl"] = T["tipL"] + .15                                  # the middle half reach doubles onto the floor
    T["cta"] = max(q[5], T["tipL"] + 1.35)
    return T


# ---------------------------------------------------------------- camera (zoom about the tank's foot)
def scale(t, T):
    return (590.0 + 50.0 * M.prog(t, 0.0, 6.0, M.CONTROL) + 18.0 * min(1.0, t / max(1.0, T.get("end", 19.0)))
            - 34.0 * M.prog(t, T.get("cta", 99.0), 2.2, M.NATURAL))


def scr(p, s):
    return OX + s * p[0], GY - s * p[1]


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


def _fern(img, root, ang, length, col, seed, w=3.0):
    rng = np.random.default_rng(seed)
    pts = []
    for k in range(40):
        u = k / 39
        a = ang + .9 * u * u
        pts.append((root[0] + length * u * math.cos(a) + 0.0, root[1] + length * u * math.sin(a)))
    G.polyline(img, pts, col, w)
    for k in range(2, 39, 2):
        u = k / 39
        a = ang + .9 * u * u
        L = length * .2 * math.sin(math.pi * u) * (.8 + .4 * rng.random())
        p = pts[k]
        for sgn in (-1, 1):
            b = a + sgn * 1.05
            G.line(img, p, (p[0] + L * math.cos(b), p[1] + L * math.sin(b)), col, max(1.5, w * .7))


@functools.lru_cache(1)
def backdrop():
    """conservatory glazing at blue hour (static)"""
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array((12, 20, 46), np.float32)
    bot = np.array((40, 62, 96), np.float32)
    img = np.repeat(top * (1 - yy) + bot * yy, W, axis=1)
    # dusk glow low behind the glass
    xx = np.arange(W, dtype=np.float32)[None, :]
    yv = np.arange(H, dtype=np.float32)[:, None]
    gl = np.exp(-((xx - 760) / 520) ** 2 - ((yv - 1180) / 330) ** 2)
    img += gl[..., None] * np.array((60, 44, 40), np.float32)[None, None]
    # foliage silhouettes outside, blurred
    lay = np.zeros((H, W), np.float32)
    rng = np.random.default_rng(12)
    for _ in range(70):
        cx, cy, r = rng.uniform(-50, W + 50), rng.uniform(1000, 1330), rng.uniform(40, 120)
        cv2.circle(lay, (int(cx), int(cy)), int(r), 1.0, -1)
    lay = cv2.GaussianBlur(lay, (0, 0), 14)
    img = img * (1 - .55 * lay[..., None]) + lay[..., None] * np.array((14, 34, 30), np.float32)[None, None] * .55
    # distant warm lights through the glass
    for _ in range(16):
        cx, cy = rng.uniform(0, W), rng.uniform(820, 1200)
        r = rng.uniform(10, 26)
        l2 = np.zeros((H, W), np.float32)
        cv2.circle(l2, (int(cx), int(cy)), int(r), 1.0, -1)
        l2 = cv2.GaussianBlur(l2, (0, 0), 7)
        col = (255, 196, 120) if rng.random() < .7 else (150, 220, 255)
        img += l2[..., None] * np.array(col, np.float32)[None, None] * .35
    img = np.clip(img, 0, 255).astype(np.uint8)
    # wrought-iron glazing bars: verticals, two transoms and an arched head
    iron, hi = (18, 22, 30), (70, 78, 96)
    for x in range(-20, W + 60, 150):
        G.line(img, (x, 120), (x, GY), iron, 9)
        G.line(img, (x - 3, 120), (x - 3, GY), hi, 1.4)
    for y in (700, 1040):
        G.line(img, (0, y), (W, y), iron, 11)
        G.line(img, (0, y - 4), (W, y - 4), hi, 1.4)
    for x in range(-20, W + 60, 150):
        G.ellipse_arc(img, (x + 75, 700), (75, 70), 0, 180, 360, iron, 6)
    # sill
    G.line(img, (0, GY - 8), (W, GY - 8), (44, 40, 44), 14)
    img = cv2.GaussianBlur(img, (0, 0), .7)
    # hanging ferns, top corners (dark, slightly lit)
    fl = img.copy()
    for k in range(9):
        _fern(fl, (70 + 12 * k, 150), 1.25 + .17 * k - .7, 210 + 25 * (k % 3), (16, 36, 26), 40 + k, 4)
        _fern(fl, (1010 - 12 * k, 150), 1.9 - .17 * k + .7, 210 + 25 * (k % 3), (16, 36, 26), 80 + k, 4)
    img = G.mix(img, fl, .9)
    img = np.clip(img.astype(np.float32) + _noise((H, W), 3, 1.0)[..., None] * 3, 0, 255).astype(np.uint8)
    return img


@functools.lru_cache(1)
def floor():
    """wet terracotta tiles in perspective below the floor line (static)"""
    hgt = H - int(GY)
    yy, xx = np.mgrid[0:hgt, 0:W].astype(np.float32)
    d = yy + 60.0
    u = (xx - 540) / d * 1.6
    v = 2600.0 / d
    fu, fv = u - np.floor(u), v - np.floor(v)
    grout = np.minimum(np.minimum(fu, 1 - fu) * d / 1.6, np.minimum(fv, 1 - fv) * d * d / 2600 * .9)
    gm = np.clip(grout / 2.2, 0, 1)
    tid = (np.floor(u) * 37 + np.floor(v) * 91).astype(np.int64)
    var = ((tid * 2654435761) % 1000 / 1000.0).astype(np.float32)
    base = np.stack([128 + 40 * var, 62 + 18 * var, 42 + 10 * var], -1)
    base *= (.85 + .3 * _noise((hgt, W), 21, 2.0))[..., None] * .5 + .5
    img = base * gm[..., None] + np.array((40, 30, 28), np.float32)[None, None] * (1 - gm[..., None])
    depth = np.clip(1 - yy / hgt, 0, 1)
    img *= (.55 + .45 * (1 - depth))[..., None] * .9
    return img.astype(np.float32)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 960) / 1050) ** 2, .4, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def lantern(light, t):
    a = .8 + .1 * math.sin(3.1 * t) + .05 * math.sin(7.3 * t)
    G.circle(light, (880, 560), 70, tuple(int(c * a * .55) for c in (255, 180, 90)))


def draw_lantern(img):
    G.line(img, (880, 120), (880, 500), (30, 28, 30), 3)
    G.poly(img, [(850, 505), (910, 505), (925, 530), (835, 530)], (90, 66, 34))
    G.rrect(img, (842, 530, 918, 612), 8, (255, 214, 140))
    for x in (842, 880, 918):
        G.line(img, (x, 530), (x, 612), (110, 80, 40), 4)
    G.poly(img, [(835, 612), (925, 612), (905, 630), (855, 630)], (90, 66, 34))


# ---------------------------------------------------------------- the tank
def level(t):
    """the tap fills the tank in the opening second, then holds the level at exactly 1"""
    return 1.0


def draw_tank(img, light, t, T, s):
    x0, y0 = scr((TANK_L, 0), s)
    x1, y1 = scr((0, TANK_TOP), s)
    xs, ys = scr((0, level(t)), s)
    # back glass and water
    lay = img.copy()
    G.rrect(lay, (x0, y1, x1, y0), 14, (40, 70, 90))
    img[:] = G.mix(img, lay, .35)
    wt = int(ys)
    X0, X1 = int(x0 + 5), int(x1 - 4)
    hgt = int(y0) - wt
    if hgt > 0:
        yy, xx = np.mgrid[0:hgt, X0:X1].astype(np.float32)
        caust = (np.sin(xx * .09 + 1.7 * t + np.sin(yy * .05 - t)) * np.sin(yy * .07 - 2.1 * t + xx * .02))
        depth = yy / hgt
        col = np.stack([40 + 30 * (1 - depth), 120 + 40 * (1 - depth), 150 + 30 * (1 - depth)], -1)
        col += (np.clip(caust, 0, 1) ** 3 * 46)[..., None]
        edge = np.clip(np.minimum(xx - X0, X1 - xx) / 18, 0, 1)
        col *= (.7 + .3 * edge)[..., None]
        roi = img[wt:wt + hgt, X0:X1].astype(np.float32)
        img[wt:wt + hgt, X0:X1] = np.clip(roi * .25 + col * .75, 0, 255).astype(np.uint8)
    # surface with ripples from the tap stream
    pts = [(x, ys + 2.5 * math.sin(x * .08 - 6 * t)) for x in np.linspace(x0 + 5, x1 - 4, 40)]
    G.polyline(img, pts, (190, 236, 246), 3)
    G.polyline(light, pts, (40, 90, 110), 8)
    # bubbles rising from the tap stream
    rng = np.random.default_rng(5)
    for k in range(14):
        ph = rng.random()
        u = (t * (.35 + .2 * rng.random()) + ph) % 1
        bx = x0 + (x1 - x0) * (.3 + .4 * rng.random()) + 6 * math.sin(6 * u + k)
        by = y0 - 20 - (y0 - ys - 40) * u
        G.ring(img, (bx, by), 2 + 3 * rng.random(), (200, 240, 250), 1.2)
    # glass walls with highlights
    G.line(img, (x1 - 2, y1), (x1 - 2, y0), (170, 210, 225), 5)
    G.line(img, (x0 + 2, y1), (x0 + 2, y0), (110, 150, 170), 4)
    G.line(light, (x0 + 18, y1 + 30), (x0 + 18, y0 - 30), (50, 70, 80), 6)
    G.line(img, (x0 + 18, y1 + 30), (x0 + 18, y0 - 30), (190, 225, 238), 2)
    # brass bands top and bottom
    for yb, hb in ((y1, 26), (y0 - 30, 30)):
        G.rrect(img, (x0 - 8, yb - 4, x1 + 8, yb + hb), 6, (120, 88, 40))
        G.line(img, (x0 - 6, yb + 2), (x1 + 6, yb + 2), (240, 206, 130), 3)
    G.shadow(img, (x0 + x1) / 2, y0 + 6, (x1 - x0) * .75, 12, .55)


def draw_tap(img, light, t, s):
    """brass tap above the tank that keeps the level steady"""
    xm = scr((TANK_L * .5, 0), s)[0]
    yt = scr((0, TANK_TOP), s)[1]
    py = yt - 70
    G.line(img, (-10, py), (xm, py), (96, 70, 34), 22)
    G.line(img, (-10, py - 6), (xm, py - 6), (236, 196, 120), 4)
    G.circle(img, (xm, py), 18, (130, 96, 46))
    G.line(img, (xm, py), (xm, py + 40), (110, 80, 38), 18)
    G.line(img, (xm - 5, py), (xm - 5, py + 40), (240, 204, 130), 3)
    G.circle(img, (xm, py - 26), 10, (180, 140, 70))
    G.line(img, (xm - 22, py - 26), (xm + 22, py - 26), (180, 140, 70), 6)
    ys = scr((0, level(t)), s)[1]
    gush = 1 + 1.6 * (1 - M.prog(t, 1.2, .5))
    wob = [(xm + 1.5 * math.sin(.06 * y - 9 * t), y) for y in np.linspace(py + 42, ys, 20)]
    G.polyline(light, wob, (60, 120, 140), 12 * gush)
    G.polyline(img, wob, (196, 236, 248), 6 * gush)
    G.polyline(img, wob, (240, 252, 255), 2)


def cork_state(i, t, T):
    """None before the pop; else (x, y, angle) in world units of the flying cork, resting on the floor after"""
    p = T["pop"][i]
    if t < p:
        return None
    k = min(1.0, (t - p) / .55)
    y0 = J.HOLES[i]
    xe = .05 + .045 * i
    x = .02 + (xe - .02) * k
    y = y0 + .1 * 4 * k * (1 - k) - (y0 - .015) * k * k
    return x, max(.015, y), 9 * k + i


def draw_holes(img, light, t, T, s):
    for i, y in enumerate(J.HOLES):
        c = scr((0, y), s)
        G.circle(img, c, 13, (120, 88, 40))
        G.ring(img, c, 13, (240, 206, 130), 2.5)
        G.circle(img, c, 6, (20, 30, 36))
        Ty.put(img, str(i + 1), c[0] - 44, c[1], 30, 900, IVORY, "mm", .9, tag=f"hn{i}")
        cs = cork_state(i, t, T)
        wig = 0.0 if cs else 1.5 * math.sin(14 * t + i) * M.pulse(t, .35 + .22 * i, .5)
        if cs is None:
            pass
        if cs is None:
            G.rrect(img, (c[0] - 2, c[1] - 8 + wig, c[0] + 18, c[1] + 8 + wig), 4, (186, 140, 92))
            G.line(img, (c[0] + 16, c[1] - 6 + wig), (c[0] + 16, c[1] + 6 + wig), (140, 100, 60), 2)
        else:
            p = scr(cs[:2], s)
            ang = cs[2]
            d = (10 * math.cos(ang), 10 * math.sin(ang))
            G.line(img, (p[0] - d[0], p[1] - d[1]), (p[0] + d[0], p[1] + d[1]), (120, 86, 52), 17)
            G.line(img, (p[0] - d[0], p[1] - d[1]), (p[0] + d[0], p[1] + d[1]), (196, 152, 100), 13)
            G.line(img, (p[0] - d[0] - 2, p[1] - d[1] - 3), (p[0] + d[0] - 2, p[1] + d[1] - 3), (232, 200, 150), 3)
            for q_ in (-.5, 0, .5):
                G.circle(img, (p[0] + d[0] * q_ + 1, p[1] + d[1] * q_ + 1), 1.6, (110, 76, 44))


# ---------------------------------------------------------------- jets
def jet_front(i, t, T):
    return min(1.0, max(0.0, (t - T["pop"][i]) / fly(i)))


def draw_jet(img, light, t, s, y, uf, dim=1.0, col=WATER, tint=None, seed=0):
    if uf <= 0:
        return
    n = max(3, int(46 * uf))
    us = np.linspace(0, uf, n)
    pts = [scr(J.point(y, u), s) for u in us]
    glo = tuple(int(c * .32 * dim) for c in (70, 170, 210))
    G.polyline(light, pts, glo, 30)
    lay = img.copy()
    body = col if tint is None else tint
    for j in range(len(pts) - 1):                 # tapered stream: thick at the hole, thinning as it falls
        u = us[j] / max(uf, 1e-6) * uf
        w = 17 - 9 * u
        G.line(lay, pts[j], pts[j + 1], tuple(int(c * .82) for c in body), w)
        G.line(lay, (pts[j][0] - 1, pts[j][1] - w * .28), (pts[j + 1][0] - 1, pts[j + 1][1] - w * .28), (232, 248, 253), max(1.5, w * .22))
    # moving glints along the stream (water texture)
    for k in range(5):
        u0 = ((t * 1.3 + k / 5 + seed * .21) % 1) * uf
        a, b = scr(J.point(y, u0), s), scr(J.point(y, min(uf, u0 + .05)), s)
        G.line(lay, a, b, (255, 255, 255), 3)
    img[:] = G.mix(img, lay, .85 * dim)
    # droplets riding the stream (their speed shows the jet speed)
    rate = .9 / max(.3, FLY * math.sqrt(y))
    for k in range(9):
        u = ((t * rate + k / 9 + seed * .13) % 1) * uf
        p = scr(J.point(y, u), s)
        G.circle(img, (p[0], p[1] + 3 * math.sin(k + 7 * t)), 3.2, tuple(int(255 * dim) for _ in range(3)))
    if uf >= 1:
        lp = scr((J.reach(y), 0), s)
        # splash crown and ripples
        for j in range(12):
            ph = (t * 2.6 + j / 12 + seed * .3) % 1
            a = math.pi * (.15 + .7 * (j / 11))
            r = 46 * ph
            px = lp[0] - r * math.cos(a)
            py = lp[1] - 60 * ph * (1 - ph) * 4 * math.sin(a) * .6
            G.circle(img, (px, py), 2.6 * (1 - ph) + .8, tuple(int(230 * dim) for _ in range(3)))
        for j in range(2):
            ph = (t * 1.4 + j * .5 + seed * .2) % 1
            G.ellipse_arc(light, lp, (14 + 46 * ph, 4 + 9 * ph), 0, 0, 360,
                          tuple(int(c * (1 - ph) * .7 * dim) for c in (120, 200, 230)), 2)


def draw_jets(img, light, t, T, s):
    dim = 1 - .5 * M.prog(t, T["f0"], .45) - .25 * M.prog(t, T["tipL"], .4)
    for i, y in enumerate(J.HOLES):
        kg = M.prog(t, T["tipL"], .3) if i == 2 else 0.0
        draw_jet(img, light, t, s, y, jet_front(i, t, T), dim + (1 - dim) * kg, seed=i,
                 tint=None if kg <= 0 else tuple(int(WATER[c] + (GOLD[c] - WATER[c]) * kg) for c in range(3)))
    return dim


def badges(img, light, t, T, s):
    """numbered markers where each jet lands; a second jet on the same spot stacks below the first"""
    order = {}
    for i in range(5):
        if t < T["land"][i]:
            continue
        key = J.label(J.reach(J.HOLES[i]))
        slot = order.setdefault(key, [])
        slot.append(i)
    for key, lst in order.items():
        x = scr((J.reach(J.HOLES[lst[0]]), 0), s)[0]
        for j, i in enumerate(lst):
            k = M.prog(t, T["land"][i], .22, M.OUT_BACK)
            y = GY + 34 + 40 * j
            pz = 1 + .5 * M.pulse(t, T["land"][i], .4)
            G.circle(light, (x, y), 26 * pz, tuple(int(c * .5) for c in HOLE_COL[i]))
            G.circle(img, (x, y), 17 * k, HOLE_COL[i])
            Ty.put(img, str(i + 1), x, y, 22, 900, (20, 24, 34), "mm", k, tag=f"bd{i}")
        if len(lst) == 2:
            G.line(img, (x, GY + 4), (x, GY + 14), IVORY, 2)


def speed_arrows(img, light, t, T, s):
    """at each pop, an arrow at the hole shows the exit speed (length proportional to sqrt(2 g x depth above))"""
    for i, y in enumerate(J.HOLES):
        k = M.prog(t, T["pop"][i], .2) * (1 - M.prog(t, T["pop"][i] + .9, .3))
        if k <= 0:
            continue
        c = scr((0, y), s)
        L = 105 * J.speed(y) * M.prog(t, T["pop"][i], .25, M.CONTROL)
        a, b = (c[0] + 4, c[1] - 26), (c[0] + 4 + L, c[1] - 26)
        lay = img.copy()
        G.line(lay, a, b, HOLE_COL[i], 6)
        G.poly(lay, [(b[0] + 14, b[1]), (b[0], b[1] - 10), (b[0], b[1] + 10)], HOLE_COL[i])
        img[:] = G.mix(img, lay, k)
        if i == 0:
            Ty.put(img, "fastest", b[0] + 24, b[1], 32, 900, CORAL, "lm", k, tag="fast")


def win_gap(img, light, t, T, s):
    """when the middle jet lands: a gold bar from jet 2's spot to jet 3's spot, flashing, with the margin"""
    k = M.prog(t, T["land"][2], .25) * (1 - M.prog(t, T["f0"], .3))
    if k <= 0:
        return
    a, b = scr((J.reach(J.HOLES[1]), 0), s), scr((1.0, 0), s)
    pz = M.pulse(t, T["land"][2], .5)
    y = GY - 30
    G.line(light, (a[0], y), (b[0], y), tuple(int(c * (.5 + pz)) for c in (255, 190, 80)), 16)
    lay = img.copy()
    G.line(lay, (a[0], y), (b[0], y), GOLD, 5)
    for x in (a[0], b[0]):
        G.line(lay, (x, y - 10), (x, y + 10), GOLD, 4)
    img[:] = G.mix(img, lay, k)
    Ty.put(img, "+0.06 farther", a[0] - 14, y - 4, 34, 900, GOLD, "rm", k, tag="gap")


# ---------------------------------------------------------------- act 2: half reaches on the wall
def rod_state(i, t, T):
    """(phase, k): 'up' rod on the floor, 'fold' far half folding back, 'lift' half rod rising, 'done'"""
    t0 = T["rod"][i]
    if t < t0:
        return None, 0.0
    if t < t0 + ROD_UP:
        return "up", (t - t0) / ROD_UP
    if t < t0 + ROD_UP + ROD_FOLD:
        return "fold", M.prog(t, t0 + ROD_UP, ROD_FOLD, M.CONTROL)
    if t < t0 + ROD_UP + ROD_FOLD + ROD_LIFT:
        return "lift", M.prog(t, t0 + ROD_UP + ROD_FOLD, ROD_LIFT, M.CONTROL)
    return "done", 1.0


def _rod(img, light, a, b, col, w=9, glow=1.0):
    G.line(light, a, b, tuple(int(c * .55 * glow) for c in col), w + 14)
    G.line(img, a, b, (40, 30, 20), w + 4)
    G.line(img, a, b, col, w)
    G.line(img, (a[0], a[1] - w * .25), (b[0], b[1] - w * .25), (255, 248, 226), max(2, w * .25))


def draw_rods(img, light, t, T, s, only=None):
    out = {}
    fade = 1.0
    for i, y in enumerate(J.HOLES):
        if only is not None and i != only:
            continue
        ph, k = rod_state(i, t, T)
        if ph is None:
            continue
        R_ = J.reach(y)
        col = HOLE_COL[i]
        if ph == "up":
            yy = .012 + .02 * k
            _rod(img, light, scr((0, yy), s), scr((R_ * k + R_ * (1 - k), yy), s), col)
            out[i] = (R_, yy)
        elif ph == "fold":
            yy = .032
            mid = R_ / 2
            ang = math.pi * k
            a, b = scr((0, yy), s), scr((mid, yy), s)
            _rod(img, light, a, b, col)
            tip = (mid + mid * math.cos(ang), yy + mid * .55 * math.sin(ang))
            _rod(img, light, scr((mid, yy), s), scr(tip, s), tuple(int(c * .85) for c in col), 8)
            G.circle(img, scr((mid, yy), s), 6, IVORY)
            out[i] = (R_ * (1 - k) + R_ / 2 * k, yy)
        else:
            yy = .032 + (y - .032) * k
            _rod(img, light, scr((0, yy), s), scr((R_ / 2, yy), s), col, glow=fade)
            out[i] = (R_ / 2, yy)
            if ph == "done":
                G.circle(light, scr((R_ / 2, y), s), 22, tuple(int(c * .6) for c in col))
                G.circle(img, scr((R_ / 2, y), s), 9, IVORY)
                G.circle(img, scr((R_ / 2, y), s), 6, col)
    return out


def sweep_y(t, T):
    k = M.prog(t, T["sw0"], SWEEP, M.CONTROL)
    return .004 + .992 * k, k


def draw_sweep(img, light, t, T, s, dim):
    """the sliding hole: its jet, its half reach, and the semicircle its tip has traced"""
    if t < T["sw0"] - .05:
        return None
    y, k = sweep_y(t, T)
    # traced arc (persists)
    ys = np.linspace(.004, y, max(2, int(120 * k) + 2))
    pts = [scr((J.reach(v) / 2, v), s) for v in ys]
    G.polyline(light, pts, (130, 100, 40), 16)
    G.polyline(img, pts, GOLD, 5)
    G.polyline(img, pts, (255, 246, 214), 1.6)
    live = T["sw0"] <= t < T["sw1"] + .25
    t2 = T["tipL"] + .35
    if t >= t2:                                   # under the CTA the sliding hole rides the circle again
        live = False
    if live:
        kk = (1 - M.prog(t, T["sw1"], .25)) if t < t2 else M.prog(t, t2, .3)
        draw_jet(img, light, t, s, y, 1.0, kk, col=(255, 226, 150), tint=(255, 222, 150), seed=7)
        c = scr((0, y), s)
        G.ring(light, c, 22, tuple(int(v * kk) for v in (200, 160, 60)), 6)
        G.ring(img, c, 15, tuple(int(v * kk) for v in GOLD), 4)
        a, b = scr((0, y), s), scr((J.reach(y) / 2, y), s)
        _rod(img, light, a, b, GOLD, 7, kk)
        G.circle(img, b, 10, (255, 250, 236))
        lp = scr((J.reach(y), 0), s)
        G.line(img, (lp[0], lp[1] - 10), (lp[0], lp[1] + 10), (255, 226, 150), 4)
    return (J.reach(y) / 2, y)


def draw_column(img, light, t, T, s):
    """the water column's diameter (floor to surface) marked on the wall, the radius at mid height"""
    k = M.prog(t, T["sw1"] - .1, .35)
    if k <= 0:
        return
    kt = M.prog(t, T["tip0"], .2)
    a, b = scr((0, 0), s), scr((0, 1), s)
    c = scr((0, .5), s)
    e = scr((.5, .5), s)
    lay = img.copy()
    G.dashed(lay, c, e, IVORY, 3, 12, 9, k)
    img[:] = G.mix(img, lay, k * (1 - .6 * kt))
    if t < T["tipL"] + .3:
        Ty.put(img, "radius = 1/2 depth", (c[0] + e[0]) / 2 + 10, c[1] - 52, 32, 800, IVORY, "mm", k * (1 - kt),
               tag="rad")
    del a, b


def gauge(img, light, t, T, s):
    """the depth gauge (floor to the water surface) tips over around the tank's foot onto the floor"""
    kin = M.prog(t, T["g0"], .4, M.CONTROL)
    if kin <= 0:
        return None
    ang = math.pi / 2 * (1 - M.prog(t, T["tip0"], TIP, (0.5, 0, 0.9, 0.6)))   # accelerating fall
    if t >= T["tipL"]:
        ang = 0.0
    L = 1.0 * kin if t < T["tip0"] else 1.0
    end = (L * math.cos(ang), L * math.sin(ang))
    a, b = scr((0, 0), s), scr(end, s)
    off = (-math.sin(ang) * -0.0, 0)
    del off
    _rod(img, light, a, b, (120, 236, 210), 11, 1.0)
    # ticks every 0.1 depth
    for j in range(1, 10):
        p = scr((j / 10 * L * math.cos(ang), j / 10 * L * math.sin(ang)), s)
        n = (-math.sin(ang), -math.cos(ang))
        G.line(img, (p[0] - 8 * n[0], p[1] - 8 * n[1]), (p[0] + 8 * n[0], p[1] + 8 * n[1]), (20, 60, 54), 2)
    G.circle(img, b, 9, IVORY)
    if t < T["tip0"]:
        mid = scr((.0, .5 * L), s)
        Ty.put(img, "water depth", mid[0] + 34, mid[1] + 70, 32, 850, (150, 240, 220), "lm", kin, tag="gd")
    if t >= T["tipL"]:
        kl = M.prog(t, T["tipL"], .25)
        pz = M.pulse(t, T["tipL"], .5)
        G.circle(light, b, 30 * (1 + pz), tuple(int(c * (.35 + .5 * pz)) for c in (255, 210, 110)))
        kl *= 1 - M.prog(t, T["dbl"] + .5, .25)
        Ty.put(img, "1 depth", (a[0] + b[0]) / 2, GY + 108, 36, 900, (150, 240, 220), "mm", kl, tag="gl")
    return L, ang


def finale_flow(img, light, t, T, s):
    """under the CTA the winning jet keeps pouring: gold droplets race down it and ring out at the gauge's end"""
    k = M.prog(t, T["dbl"] + .8, .4)
    if k <= 0:
        return
    y = .5
    del y
    e = scr((1.0, 0), s)
    for j in range(3):
        ph = ((t - T["dbl"]) * .9 + j / 3) % 1
        G.ellipse_arc(light, e, (30 + 150 * ph, 8 + 40 * ph), 0, 0, 360, tuple(int(c * (1 - ph) * k) for c in (255, 210, 120)), 4)


def doubled(img, light, t, T, s):
    """the middle half reach (the radius) drops to the floor and doubles: 2 x 1/2 = 1, onto the gauge"""
    k = M.prog(t, T["dbl"], .75, M.CONTROL)
    if k <= 0:
        return None
    yy = .5 + (0.0 - .5) * k
    L = .5 + .5 * M.prog(t, T["dbl"] + .3, .45, M.CONTROL)
    _rod(img, light, scr((0, yy), s), scr((L, yy), s), GOLD, 10)
    G.circle(img, scr((L, yy), s), 8, IVORY)
    kl = M.prog(t, T["dbl"] + .75, .25)
    if kl > 0:
        m = scr((.5, 0), s)
        Ty.put(img, "2 x radius = 1 depth", m[0], GY + 108, 36, 900, GOLD, "mm", kl, tag="dbl")
    return L, yy


# ---------------------------------------------------------------- reflection
def reflection(img, light):
    gy = int(GY)
    hgt = H - gy
    src = img[gy - hgt:gy][::-1].astype(np.float32)
    lsrc = light[gy - hgt:gy][::-1].astype(np.float32)
    rows = np.arange(hgt, dtype=np.float32)
    fade = np.clip(1 - rows / 300, 0, 1) ** 1.6
    src = cv2.GaussianBlur(src, (0, 0), 3)
    out = floor() + src * (.38 * fade)[:, None, None]
    img[gy:] = np.clip(out, 0, 255).astype(np.uint8)
    light[gy:] = np.clip(light[gy:].astype(np.float32) + lsrc * (.4 * fade)[:, None, None], 0, 255).astype(np.uint8)
    G.line(img, (0, gy), (W, gy), (120, 80, 60), 2)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    L = T["land"]
    lab = [J.label(J.reach(y)) for y in J.HOLES]
    if t < L[0]:
        return [("WHICH JET LANDS FARTHEST?", 58, GOLD), ("5 holes, one tank of water", 38, LIGHT)], "q"
    if t < L[1]:
        return [(f"JET 1: {lab[0]} DEPTHS", 58, CORAL), ("fastest, but it lands first", 38, LIGHT)], "j1"
    if t < L[2]:
        return [(f"JET 2: {lab[1]} DEPTHS", 58, AQUA), ("slower, but it falls longer", 38, LIGHT)], "j2"
    if t < L[3]:
        return [(f"JET 3: {lab[2]} DEPTH", 58, GOLD), ("the middle hole: farthest", 38, LIGHT)], "j3"
    if t < L[4]:
        return [(f"JET 4: {lab[3]} DEPTHS", 58, AQUA), ("lands on jet 2's spot", 38, LIGHT)], "j4"
    if t < T["f0"]:
        return [(f"JET 5: {lab[4]} DEPTHS", 58, CORAL), ("lands on jet 1's spot", 38, LIGHT)], "j5"
    if t < T["sw0"]:
        return [("HALVE EACH REACH", 58, IVORY), ("and lift it to its hole", 38, LIGHT)], "h"
    if t < T["sw1"]:
        return [("ANY HOLE, HALF ITS REACH", 56, GOLD), ("the tip traces a curve", 38, LIGHT)], "sw"
    if t < T["tipL"]:
        return [("A PERFECT SEMICIRCLE", 58, GOLD), ("its diameter: the water depth", 38, LIGHT)], "sc"
    return [("BEST REACH = WATER DEPTH", 54, GOLD), ("the middle hole, in any tank", 38, LIGHT)], "end"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (10, 14, 28))
    img[:] = G.mix(img, lay, .8)
    y = 306
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=f"h{key}{i}")
        y += px * .7 + 30
    Ty.put(img, "ideal jets: level held steady, no air drag", SX, 440, 34, 700, (170, 184, 204), "mm", .95, tag="assume")
    hud.state = rows


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1530, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    s = scale(t, T)
    img = backdrop().copy()
    draw_lantern(img)
    light = np.zeros((H, W, 3), np.uint8)
    lantern(light, t)
    st = {}
    draw_tap(img, light, t, s)
    draw_tank(img, light, t, T, s)
    dim = draw_jets(img, light, t, T, s)
    draw_holes(img, light, t, T, s)
    reflection(img, light)
    badges(img, light, t, T, s)
    speed_arrows(img, light, t, T, s)
    win_gap(img, light, t, T, s)
    lay = img.copy()
    st["rods"] = draw_rods(lay, light, t, T, s)
    img[:] = G.mix(img, lay, 1 - .72 * M.prog(t, T["tipL"], .4))
    if t >= T["tipL"]:
        draw_rods(img, light, t, T, s, only=2)
    draw_column(img, light, t, T, s)
    st["sweep"] = draw_sweep(img, light, t, T, s, dim)
    st["gauge"] = gauge(img, light, t, T, s)
    st["double"] = doubled(img, light, t, T, s)
    finale_flow(img, light, t, T, s)
    # "most pressure?" guess tag on the bottom hole during the question
    kq = 0.0
    if kq > 0:
        c = scr((0, J.HOLES[0]), s)
        c = (c[0], c[1] - 44)
        G.line(img, (c[0] + 30, c[1]), (c[0] + 80, c[1]), tuple(int(v * kq) for v in CORAL), 4)
        G.poly(img, [(c[0] + 26, c[1]), (c[0] + 42, c[1] - 9), (c[0] + 42, c[1] + 9)], tuple(int(v * kq) for v in CORAL))
        Ty.put(img, "most pressure?", c[0] + 92, c[1], 36, 850, CORAL, "lm", kq, tag="guess")
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.1)
    cv2.add(img, (light * .4).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1470, 964, 1640), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .6)
    hud(img, t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who picked the bottom hole."), 1490, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=48, gap=54)
    Ty.put(img, "@805scorelab", SX, 1612, 26, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = getattr(hud, "state", [])
    if rows and rows[0][0].startswith("JET "):
        i = int(rows[0][0].split()[1].rstrip(":")) - 1
        out.append(("HUD reach = model", rows[0][0].split()[2], J.label(J.reach(J.HOLES[i]))))
        out.append(("HUD jet has landed", t >= T["land"][i], True))
    st = getattr(frame, "state", {})
    for i, (L, yy) in (st.get("rods") or {}).items():
        ph, _ = rod_state(i, t, T)
        if ph in ("lift", "done"):
            out.append(("lifted rod = half reach", round(L, 9), round(J.reach(J.HOLES[i]) / 2, 9)))
        if ph == "done":
            out.append(("tip on the semicircle", round(L ** 2 + (J.HOLES[i] - .5) ** 2, 9), .25))
    sw = st.get("sweep")
    if sw is not None:
        out.append(("sweep tip on the semicircle", round(sw[0] ** 2 + (sw[1] - .5) ** 2, 9), .25))
    g = st.get("gauge")
    if g is not None and t >= T["tipL"]:
        out.append(("gauge end = best reach", round(g[0] * math.cos(g[1]), 9), round(J.reach(.5), 9)))
    d = st.get("double")
    if d is not None and t >= T["dbl"] + .75:
        out.append(("doubled radius = best reach", round(d[0], 9), round(J.reach(.5), 9)))
    if rows and rows[0][0].startswith("BEST REACH"):
        out.append(("best reach = 1 depth", J.label(J.reach(.5)), "1.00"))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _pop(g=.5):
    t = np.arange(int(.18 * S.SR)) / S.SR
    rng = np.random.default_rng(3)
    x = S._bp(rng.standard_normal(len(t)), 300, 3000) * np.exp(-t * 60) + .8 * np.sin(2 * np.pi * (520 - 900 * t) * t) * np.exp(-t * 30)
    return S._norm(x, g).astype(np.float32)


def _hiss(dur, g=.12):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 100))
    x = S._bp(rng.standard_normal(len(t)), 1500, 7000)
    env = np.clip(t / .08, 0, 1) * np.clip((dur - t) / .4, 0, 1)
    return S._norm(x * env, g).astype(np.float32)


def _splash(g=.3, seed=1):
    t = np.arange(int(.5 * S.SR)) / S.SR
    rng = np.random.default_rng(seed)
    x = S._bp(rng.standard_normal(len(t)), 400, 5000) * np.exp(-t * 9)
    x += .5 * np.sin(2 * np.pi * (900 + 400 * t) * t) * np.exp(-t * 25)
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.4, g=.22, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _clink(f, g):
    t = np.arange(int(.5 * S.SR)) / S.SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16))
    return S._norm(x, g).astype(np.float32)


def events(T):
    ev = []
    notes = (784.0, 880.0, 1046.5, 1174.7, 1318.5)
    for i, f in enumerate(notes):
        reg(f"jt_k{i}", lambda f=f: _clink(f, .3))
        reg(f"jt_sp{i}", lambda i=i: _splash(.26, i + 1))
    reg("jt_pop", lambda: _pop())
    reg("jt_hiss", lambda: _hiss(T["end"] - T["pop"][0]))
    reg("jt_tap", lambda: _hiss(T["end"] + .2, .05))
    reg("jt_sw", lambda: _whoosh(.35, .18))
    reg("jt_rise", lambda: (S.riser(SWEEP) * .22).astype(np.float32))
    reg("jt_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("jt_shim", lambda: (S.glass(2093.0, 1.6) * .34).astype(np.float32))
    reg("jt_ping", lambda: (S.glass(1318.5, 1.2) * .4).astype(np.float32))
    ev += [("jt_tap", 0.0), ("jt_ping", .05)]
    for i in range(5):
        ev += [("jt_pop", T["pop"][i]), (f"jt_sp{i}", T["land"][i])]
    ev += [("jt_hiss", T["pop"][0]), ("jt_shim", T["land"][2]), ("jt_thud", T["land"][2]), ("jt_ping", T["land"][4])]
    for i in range(5):
        ev += [("jt_sw", T["rod"][i] + ROD_UP), (f"jt_k{i}", T["rod"][i] + ROD_UP + ROD_FOLD + ROD_LIFT)]
    ev += [("jt_rise", T["sw0"]), ("jt_shim", T["sw1"]), ("jt_sw", T["tip0"]), ("jt_thud", T["tipL"]),
           ("jt_shim", T["tipL"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.0)


def stills(T, end):
    L = T["land"]
    return [0, .5, 1.2, 2.0, T["pop"][0] + .15, L[0] + .1, L[1] + .1, L[2] + .05, L[3] + .1, L[4] + .1,
            T["rod"][0] + .3, T["rod"][2] + .4, T["rod_end"] + .05, T["sw0"] + .5, T["sw0"] + 1.0, T["sw1"] + .1,
            T["g0"] + .5, T["tip0"] + .4, T["tipL"] + .1, T["dbl"] + .4, T["dbl"] + 1.0, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k != "q"},
              [round(b["start"], 2) for b in tl], [b["heard"] for b in tl])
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
                              dips=lambda T: [(T["land"][2] - .2, T["land"][4] + .4, .7), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8107,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
