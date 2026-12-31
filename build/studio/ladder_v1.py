"""805 Score Lab: the sliding ladder and the wheel that draws straight lines (studio-ladder-v1). Pillar B, geometry
in motion.

Question: a library ladder slips down the wall on its brass rails. What path does its middle draw? (Most picture a
sagging curve.)
Act 1: a 4 m oak ladder slides from frame 0; a lantern hung at its middle rung leaves a gold light trail. A compass arc
swings out from the corner: the trail lies exactly on a quarter circle of radius 2 m (HUD: top and foot change, the
middle stays 2.00 m from the corner).
Signature: the reason acted out by the counted object. A copy of the ladder pivots about the lantern into the corner:
the mirror ladder, the other diagonal of the rectangle, same 4 m, same middle; its lower half (gold, 2 m) is the radius.
Second, bigger reveal in a new representation: the wall and floor slide away, a green leather book cover slides in, the
camera pulls back and the rails cross at the centre. The ladder slides on through the corner, a brass ring 8 m across
draws around it and the ladder becomes the diameter of a wheel 4 m across rolling inside the ring (Tusi couple).
Three more ladders fan out of the first; eight lanterns on the rim each draw a dead-straight gold line: eight lines,
22.5 degrees apart.

One authoritative model: build/studio/tusi_model.py. Verified in docs/studio/verification/studio-ladder-v1.md.
Environment: a private library at night: walnut shelves of cloth-bound books under a warm lamp, an oak ladder on brass
rails, parquet floor; act 2 on a tooled green leather book cover with a brass instrument ring. All procedural.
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
import tusi_model as TM  # noqa: E402

ID = "studio-ladder-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
WARM = (255, 214, 150)
BRASS = (196, 152, 82)
BRASS_HI = (240, 206, 140)
OAK, OAK_HI, OAK_LO = (150, 104, 60), (206, 160, 104), (92, 60, 34)
S1, S2 = 205.0, 107.5               # px per metre, act 1 and act 2
O1, O2 = (130.0, 1310.0), (540.0, 905.0)
DEPTH = (22.0, -17.0)                # half the oblique depth of the act 1 room (rails at +-DEPTH)
TH0 = 80.0

beats = [R.Beat(say="A ladder slips down a wall. What path does its middle draw?",
                show="A ladder slips down a wall. What path does its *middle* draw?"),
         R.Beat(say="Not a sag. An exact quarter circle.",
                show="Not a sag. An *exact quarter circle.*"),
         R.Beat(say="Why? Its mirror ladder from the corner shares the same middle.",
                show="Why? Its *mirror ladder* from the corner shares the *same middle.*", think=.1),
         R.Beat(say="Keep sliding, and the ladder turns into the wheel inside this brass ring.",
                show="Keep sliding, and the ladder turns into the *wheel* inside this *brass ring.*"),
         R.Beat(say="Every point on the rim moves in a straight line.",
                show="Every point on the *rim* moves in a *straight line.*", think=.35),
         R.Beat(say="Send this to someone who says circles can't make lines.",
                show="Send this to someone who says circles can't make lines.")]


# ---------------------------------------------------------------- timing and the one clock
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["arc"] = word_t(tl, 1, "quarter") - .05
    T["rect"] = q[2] + .2
    T["mir"] = word_t(tl, 2, "mirror") - .1
    T["half"] = word_t(tl, 2, "middle") - .15
    T["out"] = q[3] - .05
    T["cam0"] = T["out"] + .15
    T["ring"] = T["out"] + 1.35
    T["wheel"] = word_t(tl, 3, "wheel") - .12
    T["fan"] = q[4] - .15
    T["line"] = word_t(tl, 4, "straight") - .1
    T["cta"] = q[5]
    knots = [(0.0, -8.0), (q[1], -7.0), (q[2], -5.0), (T["out"] - .1, -4.5), (T["out"] + .4, -12.0),
             (T["out"] + 1.6, -85.0), (T["cta"], -80.0), (T["cta"] + 4.0, -50.0)]
    T["knots"] = knots
    return T


@functools.lru_cache(4)
def _theta_table(knots):
    ts = np.arange(0, 40, 1e-3)
    kt = np.array([k[0] for k in knots])
    kv = np.array([k[1] for k in knots])
    w = np.interp(ts, kt, kv)
    th = TH0 + np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * 1e-3)])
    return ts, th


def theta(t, T):
    ts, th = _theta_table(tuple(T["knots"]))
    return float(np.interp(t, ts, th))


def cam_k(t, T):
    return M.prog(t, T["cam0"], 1.3, M.CONTROL)


def view(t, T):
    """act 1 pushes in as the ladder sinks (205 -> 240 px/m), then one pull-back to the instrument"""
    c = cam_k(t, T)
    p = M.prog(t, .4, T["q"][2] - .4, M.NATURAL)
    s1, o1 = S1 + (240.0 - S1) * p, (O1[0] - 20 * p, O1[1] + 20 * p)
    s = s1 * (S2 / s1) ** c
    return s, (o1[0] + (O2[0] - o1[0]) * c, o1[1] + (O2[1] - o1[1]) * c)


def scr(p, v):
    s, o = v
    return (o[0] + s * p[0], o[1] - s * p[1])


def fan(t, T, j):
    return 45.0 * j * M.prog(t, T["fan"] + .16 * (j - 1), .5, M.PRECISE) if j else 0.0


def settle(T, j):
    return T["wheel"] if j == 0 else T["fan"] + .16 * (j - 1) + .5


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def library():
    """far wall: walnut shelves of cloth-bound books under a warm lamp (out of focus)"""
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-((xx - 820) / 640) ** 2 - ((yy - 420) / 760) ** 2)
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (34, 22, 15)
    cloth = [(112, 34, 38), (34, 72, 58), (36, 48, 92), (150, 112, 46), (84, 40, 76), (120, 70, 40), (60, 86, 96)]
    for r in range(8):
        y1 = 330 + r * 220                      # shelf top surface
        x = -rng.uniform(0, 30)
        while x < W:
            bw = rng.uniform(20, 44)
            bh = rng.uniform(150, 196)
            col = np.array(cloth[rng.integers(0, len(cloth))], np.float32) * rng.uniform(.7, 1.1)
            if rng.random() < .06:               # a gap or a leaning book
                x += bw * .6
                continue
            x0, x1, y0 = int(x), int(x + bw - 2), int(y1 - bh)
            img[y0:y1, max(0, x0):min(W, x1)] = col
            sh = np.linspace(.65, 1.15, max(1, min(W, x1) - max(0, x0)))[None, :, None]
            img[y0:y1, max(0, x0):min(W, x1)] *= sh
            for gy in (y0 + 18, y1 - 26):        # gilt bands on the spines
                img[gy:gy + 4, max(0, x0):min(W, x1)] = (200, 160, 80)
            x += bw
        img[y1:y1 + 22] = (78, 52, 32)
        img[y1:y1 + 3] = (130, 96, 60)
        img[y1 + 22:y1 + 30] = (20, 12, 8)
    img *= (.34 + .62 * lamp)[..., None]
    img += (_noise((H, W), 3, 1.0) * 4)[..., None]
    img = cv2.GaussianBlur(np.clip(img, 0, 255).astype(np.uint8), (0, 0), 4.5)
    return img


@functools.lru_cache(1)
def leather():
    """act 2: a tooled green leather book cover with gilt rules around the instrument"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((22, 58, 46), np.float32)
    lamp = np.exp(-((xx - 700) / 900) ** 2 - ((yy - 600) / 1000) ** 2)
    grain = _noise((H, W), 11, 1.2) * 7 + _noise((H, W), 12, 6) * 6 + _noise((H, W), 13, 40) * 8
    img = base[None, None] * (.6 + .7 * lamp[..., None]) + grain[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    gilt = (150, 120, 62)
    G.ring(img, O2, 476, gilt, 3)
    G.ring(img, O2, 492, gilt, 1.5)
    for k in range(120):                    # dotted gilt rule
        a = 2 * math.pi * k / 120
        G.circle(img, (O2[0] + 506 * math.cos(a), O2[1] + 506 * math.sin(a)), 2.2, gilt)
    G.rrect(img, (40, 120, W - 40, H - 120), 20, (16, 44, 35))
    inner = img.copy()
    G.rrect(inner, (54, 134, W - 54, H - 134), 16, (0, 0, 0))
    m = (inner.sum(2) == 0)
    keep = np.clip(base[None, None] * (.6 + .7 * lamp[..., None]) + grain[..., None], 0, 255).astype(np.uint8)
    img[m] = keep[m]
    G.ring(img, O2, 476, gilt, 3)
    G.ring(img, O2, 492, gilt, 1.5)
    for k in range(120):
        a = 2 * math.pi * k / 120
        G.circle(img, (O2[0] + 506 * math.cos(a), O2[1] + 506 * math.sin(a)), 2.2, gilt)
    for cx, cy in ((90, 170), (W - 90, 170), (90, H - 170), (W - 90, H - 170)):
        for rr in (14, 24):
            G.ring(img, (cx, cy), rr, gilt, 2)
    return img


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 930) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def room(img, t, T, v):
    """the act 1 wall (left) and parquet floor, sliding away when the act changes"""
    k = M.prog(t, T["cam0"] - .1, .6, M.PRECISE)
    if k >= 1:
        return
    dx, dy = -300 * k, 340 * k
    o = v[1] if t < T["cam0"] else view(T["cam0"], T)[1]
    fx, fy = o[0] - DEPTH[0], o[1] - DEPTH[1]         # front corner
    bx, by = o[0] + DEPTH[0], o[1] + DEPTH[1]         # back corner
    # floor: top surface band and front face
    top = [(fx + dx, fy + dy), (W + 40, fy + dy), (W + 40, by + dy), (bx + dx, by + dy)]
    G.poly(img, top, (112, 76, 46))
    for j in range(40):                               # parquet planks across the band
        x0 = fx + dx + 10 + j * 46
        G.line(img, (x0, fy + dy), (x0 + 2 * DEPTH[0], by + dy), (84, 56, 32), 2)
    G.line(img, (fx + dx, fy + dy), (W + 40, fy + dy), (196, 150, 98), 2)
    G.poly(img, [(-40 + dx, fy + dy), (W + 40, fy + dy), (W + 40, H + 40), (-40 + dx, H + 40)], (58, 38, 24))
    for j in range(8):
        G.line(img, (-40 + dx, fy + dy + 18 + j * 14), (W + 40, fy + dy + 18 + j * 14), (48, 31, 19), 2)
    # wall: front face (picture plane) and the side face the ladder leans on
    G.poly(img, [(-40 + dx, -40 + dy * 0), (fx + dx, -40), (fx + dx, fy + dy * 0), (-40 + dx, fy)], (52, 34, 22))
    for j in range(6):
        y0 = 120 + j * 220
        G.rrect(img, (10 + dx, y0, fx - 18 + dx, y0 + 190), 6, (62, 41, 27))
    side = [(fx + dx, -40), (bx + dx, -40), (bx + dx, by), (fx + dx, fy)]
    G.poly(img, side, (88, 60, 38))
    G.line(img, (fx + dx, -40), (fx + dx, fy), (150, 110, 72), 2)


# ---------------------------------------------------------------- objects
def rails(img, light, t, T, v):
    """brass rails: up the wall and along the floor; when the room leaves they cross at the centre"""
    kr = cam_k(t, T) ** 1.6                           # the rails grow through the corner with the pull-back
    pos = TM.L * (1.12 - .12 * kr)
    neg = -TM.L * kr
    k6 = M.prog(t, T["fan"] + .55, .5)
    if k6 > 0:                                        # the grooves of the six new lines, faint
        lay = img.copy()
        for j in range(1, 4):
            for a in (TM.line_dir(45 * j), TM.line_dir(45 * j + 180)):
                u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
                G.line(lay, scr((-TM.L * u[0], -TM.L * u[1]), v), scr((TM.L * u[0], TM.L * u[1]), v), (120, 96, 52), 3)
        img[:] = G.mix(img, lay, .7 * k6)
    for p0, p1 in (((0, neg), (0, pos)), ((neg, 0), (pos, 0))):
        a, b = scr(p0, v), scr(p1, v)
        G.line(img, a, b, (70, 52, 28), 9)
        G.line(img, a, b, BRASS, 6)
        G.line(img, (a[0] - 1, a[1] - 1), (b[0] - 1, b[1] - 1), BRASS_HI, 2)


def ring(img, light, t, T, v):
    k = M.prog(t, T["ring"], .7, M.PRECISE)
    if k <= 0:
        return
    s, o = v
    r = TM.R_RING * s
    n = max(2, int(360 * k))
    for sgn in (1, -1):                               # grows from the rail ends both ways
        for a0 in (0.0, 180.0):
            angs = np.radians(a0 + sgn * np.linspace(0, 90 * k, max(2, n // 4)))
            pts = np.stack([o[0] + r * np.cos(angs), o[1] - r * np.sin(angs)], 1)
            G.polyline(img, pts, (60, 44, 22), 18)
            G.polyline(img, pts, BRASS, 13)
            pts2 = np.stack([o[0] + (r - 4) * np.cos(angs), o[1] - (r - 4) * np.sin(angs)], 1)
            G.polyline(img, pts2, BRASS_HI, 2)
    for d in range(0, 360, 10):                       # engraved degree ticks
        dd = min(abs(d % 180), 180 - abs(d % 180))
        if dd > 90 * k:
            continue
        a = math.radians(d)
        ln = 9 if d % 30 else 14
        G.line(img, (o[0] + (r - 6) * math.cos(a), o[1] - (r - 6) * math.sin(a)),
               (o[0] + (r - 6 - ln) * math.cos(a), o[1] - (r - 6 - ln) * math.sin(a)), (110, 80, 40), 2)


def draw_ladder(img, p0, p1, off, s, alpha=1.0, shoes=True, w=7.0):
    """an oak ladder from p0 to p1 (screen, mid-depth); rails at +-off; rungs every 0.32 m"""
    lay = img if alpha >= 1 else img.copy()
    q0b, q1b = (p0[0] + off[0], p0[1] + off[1]), (p1[0] + off[0], p1[1] + off[1])
    q0f, q1f = (p0[0] - off[0], p0[1] - off[1]), (p1[0] - off[0], p1[1] - off[1])
    G.line(lay, q0b, q1b, OAK_LO, w + 2)
    G.line(lay, q0b, q1b, (118, 80, 46), w)
    Lpx = math.dist(p0, p1)
    n = max(2, int(Lpx / (0.32 * s)))
    for i in range(1, n):
        u = i / n
        a = (q0b[0] + (q1b[0] - q0b[0]) * u, q0b[1] + (q1b[1] - q0b[1]) * u)
        b = (q0f[0] + (q1f[0] - q0f[0]) * u, q0f[1] + (q1f[1] - q0f[1]) * u)
        G.line(lay, a, b, OAK_LO, 6)
        G.line(lay, a, b, (170, 122, 74), 3)
    G.line(lay, q0f, q1f, OAK_LO, w + 3)
    G.line(lay, q0f, q1f, OAK, w + 1)
    G.line(lay, (q0f[0] - 1, q0f[1] - 1), (q1f[0] - 1, q1f[1] - 1), OAK_HI, 2)
    if shoes:
        for p in (p0, p1):
            G.circle(lay, p, 7, (70, 52, 28))
            G.circle(lay, p, 5, BRASS)
    if lay is not img:
        img[:] = G.mix(img, lay, alpha)


def lantern(img, light, p, r=15, k=1.0, hot=1.0):
    if k <= 0:
        return
    r = r * (.4 + .6 * k)
    G.circle(img, p, r + 4, (60, 42, 20))
    G.circle(img, p, r + 2, BRASS)
    G.circle(img, p, r, (255, 196, 110))
    G.circle(img, (p[0] - r * .25, p[1] - r * .25), r * .55, (255, 238, 196))
    G.circle(light, p, r * 2.4, tuple(int(c * .55 * k * hot) for c in WARM))


def trail(img, light, pts, w=4, col=GOLD):
    if len(pts) < 2:
        return
    G.polyline(light, pts, tuple(int(c * .7) for c in col), w + 6)
    G.polyline(img, pts, col, w)


def ladder_off(t, T, p0, p1):
    c = cam_k(t, T)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy) or 1
    perp = (-dy / n * 12, dx / n * 12)
    return (DEPTH[0] + (perp[0] - DEPTH[0]) * c, DEPTH[1] + (perp[1] - DEPTH[1]) * c)


def mid_trail(t, T, v):
    """the lantern's trail, with a short pre-roll so the light is already drawing on frame 0"""
    pre = [scr(TM.ends(a)[2], v) for a in np.linspace(88.0, TH0, 12)]
    ts = np.linspace(0, t, max(2, int(t * 40)))
    return pre + [scr(TM.ends(theta(u, T))[2], v) for u in ts]


def rim_trail(t, T, v, j, end):
    a = 45.0 * j + (180.0 if end else 0.0)
    t0 = settle(T, j)
    if t <= t0:
        return []
    ts = np.linspace(t0, t, max(2, int((t - t0) * 60)))
    return [scr(TM.rim(a, theta(u, T)), v) for u in ts]


# ---------------------------------------------------------------- act 1 overlays
def sag(img, light, t, T, v):
    """the wrong guess: a faint dashed sagging curve from the top start to the floor end, labelled 'a sag?';
    the gold trail visibly leaves it; it folds away when the compass arc lands"""
    k = M.prog(t, 1.2, .5)
    ko = 1 - M.prog(t, T["arc"] + .3, .35)
    if k <= 0 or ko <= 0:
        return
    s, o = v
    r = TM.R_WHEEL
    p0, p1 = (r * math.cos(math.radians(88)), r * math.sin(math.radians(88))), (r, 0.0)
    pts = []
    for u in np.linspace(0, 1, 40):                    # a curve that sags toward the corner (not the circle)
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        d = .42 * r * math.sin(math.pi * u)
        pts.append(scr((x - d * .707, y - d * .707), v))
    lay = img.copy()
    for i in range(0, len(pts) - 1, 2):
        G.line(lay, pts[i], pts[i + 1], (226, 150, 140), 3)
    img[:] = G.mix(img, lay, .75 * k * ko)
    mid = pts[20]
    Ty.put(img, "a sag?", mid[0] + 95, mid[1] - 20, 34, 800, (236, 170, 160), "mm", k * ko, tag="lblsag")


def compass(img, light, t, T, v):
    """dashed arc of radius 2 m from the corner, swinging out on 'quarter circle'"""
    k = M.prog(t, T["arc"], .45, M.PRECISE)
    ko = 1 - M.prog(t, T["out"], .35)
    if k <= 0 or ko <= 0:
        return
    s, o = v
    r = TM.R_WHEEL * s
    lay = img.copy()
    n = 30
    for i in range(n):
        if i % 2:
            continue
        a0, a1 = 90 * k * i / n, 90 * k * (i + .7) / n
        G.line(lay, (o[0] + r * math.cos(math.radians(a0)), o[1] - r * math.sin(math.radians(a0))),
               (o[0] + r * math.cos(math.radians(a1)), o[1] - r * math.sin(math.radians(a1))), IVORY, 3)
    a = math.radians(90 * k)
    G.line(lay, o, (o[0] + r * math.cos(a), o[1] - r * math.sin(a)), (230, 226, 214), 2)
    G.circle(lay, o, 6, IVORY)
    img[:] = G.mix(img, lay, min(1.0, k * 1.5) * ko)


def proof(img, light, t, T, v, A, B, Mw, th):
    """rectangle, the mirror ladder pivoting about the lantern into the corner, and its gold lower half"""
    kr = M.prog(t, T["rect"], .4)
    kout = M.prog(t, T["out"] - .05, .35, M.PRECISE)
    if kr <= 0 or kout >= 1:
        return None
    C = TM.mirror_top(th)
    a, b, c, o, m = scr(A, v), scr(B, v), scr(C, v), scr((0, 0), v), scr(Mw, v)
    lay = img.copy()
    G.dashed(lay, a, c, IVORY, 4, 16, 9, kr)
    G.dashed(lay, b, c, IVORY, 4, 16, 9, kr)
    img[:] = G.mix(img, lay, 1 - kout)
    kp = M.prog(t, T["mir"], .6, M.PRECISE) * (1 - kout)
    if kp <= 0:
        return None
    ang_ab = math.atan2(-(a[1] - b[1]), a[0] - b[0])          # screen y down, angle of B -> A
    ang_oc = math.atan2(-(c[1] - o[1]), c[0] - o[0])
    d = (ang_oc - ang_ab + math.pi) % (2 * math.pi) - math.pi
    ang = ang_ab + d * kp
    half = math.dist(a, b) / 2
    e0 = (m[0] - half * math.cos(ang), m[1] + half * math.sin(ang))
    e1 = (m[0] + half * math.cos(ang), m[1] - half * math.sin(ang))
    draw_ladder(img, e0, e1, (DEPTH[0] * .6, DEPTH[1] * .6), v[0], alpha=.9, shoes=False, w=6)
    kh = M.prog(t, T["half"], .35) * (1 - kout)
    if kh > 0 and kp > .98:
        lay = img.copy()
        fl = 1 + .6 * max(0.0, 1 - (t - T["half"]) / .5)      # the equal half-diagonals flash together
        for q_ in (a, b, c):
            G.line(lay, m, q_, (255, 226, 150), 3)
        G.line(lay, o, m, GOLD, 7)
        G.line(light, o, m, tuple(min(255, int(c_ * .6 * kh * fl)) for c_ in GOLD), 10)
        for q_ in (a, b, c):
            G.line(light, m, q_, tuple(min(255, int(c_ * .35 * kh * fl)) for c_ in GOLD), 6)
        img[:] = G.mix(img, lay, kh)
        mx, my = (o[0] + m[0]) / 2, (o[1] + m[1]) / 2
        nx, ny = (m[1] - o[1]), -(m[0] - o[0])
        nn = math.hypot(nx, ny) or 1
        Ty.put(img, "2 m", mx + nx / nn * 40, my + ny / nn * 40, 40, 900, GOLD, "mm", kh, tag="lbl2")
    return kp


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def live(t, T):
    A, B, _ = TM.ends(theta(t, T))
    return f"top {A[1]:.2f} m, foot {B[0]:.2f} m"


def hud_rows(t, T):
    if t >= T["line"]:
        return [("EVERY RIM POINT: A STRAIGHT LINE", 56, GOLD), ("8 lanterns, 8 straight lines", 40, IVORY)], "lines"
    if t >= T["wheel"]:
        return [("A WHEEL INSIDE A RING", 60, IVORY), ("wheel 4 m across, ring 8 m across", 40, GOLD)], "wheel"
    if t >= T["out"]:
        return [("LET IT SLIDE ON", 60, IVORY), ("its ends ride two crossed brass rails", 38, GOLD)], "slide"
    if t >= T["mir"]:
        return [("A MIRROR LADDER, SAME MIDDLE", 58, IVORY), ("both 4 m long, so middle to corner = 2 m", 38, GOLD)], "mirror"
    if t >= T["arc"]:
        return [("AN EXACT QUARTER CIRCLE", 60, GOLD), ("middle to corner: always 2.00 m", 40, IVORY)], "arc"
    return [("WHAT PATH DOES THE MIDDLE DRAW?", 56, IVORY), ("a 4 m ladder slipping down the wall", 38, GOLD)], "q"


def rule(t, T):
    if t >= T["out"]:
        return ""
    return live(t, T)


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474 if rule(t, T) else 412), 28, (10, 12, 14))
    img[:] = G.mix(img, lay, .8)
    y = 306
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 30
    r = rule(t, T)
    if not r:
        hud.state = (rows, key)
        return
    Ty.put(img, r, SX, 440, _fit(r, 34, 700, 860), 700, (176, 186, 196), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = library().copy()
    kl = M.prog(t, T["cam0"] - .05, .8, M.PRECISE)          # the book cover slides in from below
    if kl > 0:
        y0 = int(round(H * (1 - kl)))
        img[y0:] = leather()[y0:]
        if 0 < y0 < H:
            sh = img[max(0, y0 - 30):y0].astype(np.float32)
            g = np.linspace(1, .55, len(sh))[:, None, None] if len(sh) else 1
            img[max(0, y0 - 30):y0] = (sh * g).astype(np.uint8)
            G.line(img, (0, y0 + 3), (W, y0 + 3), (170, 136, 70), 3)
    light = np.zeros_like(img)
    v = view(t, T)
    room(img, t, T, v)
    rails(img, light, t, T, v)
    ring(img, light, t, T, v)
    th = theta(t, T)
    A, B, Mw = TM.ends(th)
    # the middle's light trail (act 1 quarter circle, then the hub's circle, fainter)
    mt = mid_trail(t, T, v)
    if t < T["out"] + .6:
        trail(img, light, mt)
    else:
        lay = img.copy()
        trail(lay, light, mt[-int(1.6 * 40):], 3, (230, 226, 214))
        img[:] = G.mix(img, lay, .5)
    sag(img, light, t, T, v)
    compass(img, light, t, T, v)
    proof(img, light, t, T, v, A, B, Mw, th)
    # the wheel rim
    kw = M.prog(t, T["wheel"], .45, M.PRECISE)
    s, o = v
    if kw > 0:
        m = scr(Mw, v)
        rr = TM.R_WHEEL * s
        a0 = math.radians(180 - th)
        angs = a0 + np.linspace(0, 2 * math.pi * kw, max(3, int(120 * kw)))
        pts = np.stack([m[0] + rr * np.cos(angs), m[1] - rr * np.sin(angs)], 1)
        G.polyline(img, pts, (60, 44, 22), 11)
        G.polyline(img, pts, BRASS, 7)
        G.polyline(img, pts, BRASS_HI, 2)
    # trails of the rim lanterns
    for j in range(4):
        if t < T["wheel"] or (j and t < settle(T, j)):
            continue
        for end_ in (0, 1):
            trail(img, light, rim_trail(t, T, v, j, end_), 4)
    # ladders (the extra three fan out of the first)
    for j in (3, 2, 1, 0):
        if j and t < T["fan"] + .16 * (j - 1):
            continue
        d = fan(t, T, j)
        p0, p1 = scr(TM.rim(d, th), v), scr(TM.rim(180 + d, th), v)
        draw_ladder(img, p0, p1, ladder_off(t, T, p0, p1), s, shoes=True, w=7 - 2 * cam_k(t, T))
    # lanterns: the middle (act 1, then the hub) and the rim lanterns
    lantern(img, light, scr(Mw, v), 15 - 4 * cam_k(t, T), 1.0, 1.0 - .5 * kw)
    for j in range(4):
        if t < T["wheel"] or (j and t < T["fan"] + .16 * (j - 1)):
            continue
        d = fan(t, T, j)
        kj = M.prog(t, T["wheel"] if j == 0 else T["fan"] + .16 * (j - 1), .3)
        for a in (d, 180 + d):
            lantern(img, light, scr(TM.rim(a, th), v), 11, kj)
    if t < T["out"]:                                   # the ladder's length, early
        kl4 = 1 - M.prog(t, T["arc"] - .3, .3)
        if kl4 > 0:
            a, b = scr(A, v), scr(B, v)
            p = (a[0] + (b[0] - a[0]) * .3, a[1] + (b[1] - a[1]) * .3)
            Ty.put(img, "4 m", p[0] + 62, p[1] - 6, 40, 900, IVORY, "mm", kl4, tag="lbl4")
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 12))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who says", "circles can't make lines."), 1462, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    th = theta(t, T)
    A, B, Mw = TM.ends(th)
    if t < T["out"]:
        out.append(("live top/foot = model", live(t, T), f"top {4 * math.sin(math.radians(th)):.2f} m, "
                                                          f"foot {4 * math.cos(math.radians(th)):.2f} m"))
    if key in ("arc", "mirror", "q"):
        v = view(t, T)
        o, m = scr((0, 0), v), scr(Mw, v)
        out.append(("middle to corner (drawn) = 2.00 m", f"{math.dist(o, m) / v[0]:.2f}", "2.00"))
    if key == "lines":
        for j in range(4):
            for a in (45 * j, 45 * j + 180):
                P = TM.rim(a, th)
                u = math.radians(TM.line_dir(a))
                off = abs(-P[0] * math.sin(u) + P[1] * math.cos(u))
                out.append((f"lantern {a} on its line", round(off, 9), 0.0))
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


def _slide(dur, g=.16):
    """oak shoes sliding on brass: a soft rumble with a faint squeak"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(5)
    x = S._lp(rng.standard_normal(len(t)), 320) * (1 + .25 * np.sin(2 * np.pi * 2.3 * t))
    sq = np.sin(2 * np.pi * (900 + 60 * np.sin(2 * np.pi * .7 * t)) * t) * .06
    env = np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .3)
    return S._norm((x + sq) * env, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _hum(dur, g=.12):
    """the brass instrument turning: a low rolling hum"""
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * 98 * t) * .5 + np.sin(2 * np.pi * 147 * t) * .25
    rng = np.random.default_rng(8)
    x += S._lp(rng.standard_normal(len(t)), 200) * .4
    env = np.minimum(1, t / .3) * np.minimum(1, (dur - t) / .6)
    return S._norm(x * env, g).astype(np.float32)


def events(T):
    ev = []
    reg("ld_slide", lambda: _slide(T["out"] + .3))
    ev.append(("ld_slide", 0.0))
    reg("ld_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("ld_glass", lambda: (S.glass(1568.0, 1.4) * .3).astype(np.float32))
    ev += [("ld_thud", T["arc"] + .42), ("ld_glass", T["arc"] + .44)]
    reg("ld_sw", lambda: _whoosh(.55, .2))
    reg("ld_sw2", lambda: _whoosh(.6, .22, 250, 2200))
    ev += [("ld_sw", T["mir"]), ("ld_sw2", T["cam0"] - .1)]
    reg("ld_wood", lambda: (S.wood(300.0) * .5).astype(np.float32))
    ev += [("ld_wood", T["mir"] + .58), ("ld_wood", T["cam0"] + .45)]
    reg("ld_tk", lambda: _tick(1046.5, .2))
    ev.append(("ld_tk", T["half"]))
    reg("ld_riser", lambda: (S.riser(.9) * .35).astype(np.float32))
    ev.append(("ld_riser", T["ring"]))
    reg("ld_ring", lambda: (S.glass(784.0, 1.8) * .35).astype(np.float32))
    ev.append(("ld_ring", T["ring"] + .9))
    reg("ld_hum", lambda: _hum(T["end"] - T["ring"] + .2))
    ev.append(("ld_hum", T["ring"]))
    reg("ld_wh", lambda: _tick(523.3, .22, .5, 8))
    ev.append(("ld_wh", T["wheel"] + .45))
    scale = [587.3, 659.3, 784.0]
    for j in range(1, 4):
        reg(f"ld_p{j}", lambda j=j: (S.pluck(scale[j - 1], .9) * .35).astype(np.float32))
        ev.append((f"ld_p{j}", settle(T, j)))
    reg("ld_shim", lambda: (S.glass(2093.0, 1.6) * .22).astype(np.float32))
    ev += [("ld_shim", T["line"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.4)


def stills(T, end):
    q = T["q"]
    return [0, .5, 1.6, q[1] - .3, T["arc"] + .2, T["arc"] + .6, T["rect"] + .3, T["mir"] + .3, T["mir"] + .7,
            T["half"] + .4, T["out"] + .2, T["cam0"] + .5, T["ring"] + .5, T["wheel"] + .2, T["wheel"] + .6,
            T["fan"] + .3, T["fan"] + .8, T["line"] + .3, T["cta"] + .3, T["cta"] + 1.2, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "knots")},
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
                              dips=lambda T: [(T["arc"] + .3, T["arc"] + 1.0, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8213,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
