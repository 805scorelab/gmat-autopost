"""805 Score Lab: How many squares on a chessboard? (studio-chess-v1). Pillar D, patterns and proofs without words.

Question: how many squares are on a chessboard? (The obvious answer, 64, is wrong: 204.)
Act 1: a marble chessboard on a wet granite park table at night; the question.
Signature (the mathematics is the spectacle): every square is found on the board itself. The 64 cells light in a
ripple; then a gold k x k frame glides over every place a k x k square fits, and each place it stops drops a gold
token on that square's centre, one level up per size. The tokens of each size form a (9 - k) x (9 - k) lattice, so
the counts 64, 49, 36, ... are visible as shrinking lattices. The last size is the whole board: 204.
Second, bigger reveal in a new representation: the camera swings from above to a three-quarter view and every token
grows into a block: the eight lattices, one level per size, are a stepped pyramid of 204 blocks (1 + 4 + ... + 64).

One authoritative model: build/studio/chess_model.py. Verified in docs/studio/verification/studio-chess-v1.md.
Environment: a stone chess table in a city park at night: inlaid cream and green marble, a brass-lined walnut border,
speckled wet granite, warm lamp bokeh behind dark foliage. All procedural.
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
import chess_model as C  # noqa: E402

ID = "studio-chess-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
PX = 80                                  # texture pixels per cell
TH = 12                                  # table half size in cells (texture covers -12..12)

beats = [R.Beat(say="How many squares are on a chessboard?",
                show="How many *squares* are on a chessboard?"),
         R.Beat(say="Not sixty four. Two by two fits forty nine ways, three by three, thirty six, then twenty five, sixteen, then nine, and four.",
                show="Not *64.* 2 by 2 fits *49* ways, 3 by 3, *36,* then *25,* *16,* then *9,* and *4.*", think=.15),
         R.Beat(say="Two hundred and four squares.",
                show="*204* squares."),
         R.Beat(say="Now stack a block on the center of each one, one level per size. A pyramid of two hundred and four.",
                show="Now stack a block on the *center* of each one, one level per size. A *pyramid* of *204.*"),
         R.Beat(say="Send this to someone who said sixty four.",
                show="Send this to someone who said 64.")]


def level_col(k):
    """one colour per size (and per pyramid level): deep amber (1 x 1) to pale gold (8 x 8)"""
    u = (k - 1) / 7
    a, b = np.array((196, 84, 40), float), np.array((255, 236, 170), float)
    return tuple(int(v) for v in a + (b - a) * u)


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    t0, dur = {}, {}
    t0[1] = word_t(tl, 1, "not") - .05
    dur[1] = max(.7, word_t(tl, 1, "64") + .3 - t0[1])
    t0[2] = max(word_t(tl, 1, "2"), t0[1] + dur[1] + .1)
    dur[2] = max(.9, word_t(tl, 1, "49") + .15 - t0[2])
    t0[3] = max(word_t(tl, 1, "3"), t0[2] + dur[2] + .12)
    dur[3] = max(.75, word_t(tl, 1, "36") + .15 - t0[3])
    t = t0[3] + dur[3] + .14
    for k, wd, nth in ((4, "25", 0), (5, "16", 0), (6, "9", 0), (7, "4", 1)):
        t0[k] = t
        dur[k] = max(.24, word_t(tl, 1, wd, nth) + .1 - t)       # each size completes on its spoken count
        t += dur[k] + .05
    t0[8] = word_t(tl, 2, "204") - .02
    dur[8] = .3
    assert t0[8] >= t0[7] + dur[7] + .1, (t0, dur)
    T["t0"], T["dur"] = t0, dur
    T["slam"] = t0[8]
    T["swing"] = q[3] - .15                               # camera swings to the three-quarter view
    T["grow0"] = T["swing"] + .55                         # level 1 blocks grow
    T["grow1"] = word_t(tl, 3, "pyramid") - .1            # level 8 block grows
    T["tag"] = word_t(tl, 3, "204")
    T["cta"] = max(q[4], T["tag"] + .8)
    return T


@functools.lru_cache(4)
def _count(key):
    T = _TC[key]
    return C.Count(T["t0"], T["dur"])


_TC = {}


def CT(T):
    key = round(T["t0"][1], 6)
    _TC[key] = T
    return _count(key)


def grow_t(T, k):
    return T["grow0"] + (T["grow1"] - T["grow0"]) * (k - 1) / 7


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def park():
    """the park at night behind the table: deep blue-green dark, foliage masses, warm lamp bokeh"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top, bot = np.array((10, 16, 26), np.float32), np.array((22, 34, 34), np.float32)
    k = np.clip(yy / 1300, 0, 1)[..., None]
    img = top * (1 - k) + bot * k
    fol = _noise((H // 4, W // 4), 21, 9)
    fol = cv2.resize(fol, (W, H))
    img = img * (.75 + .35 * np.clip(fol, -1, 1)[..., None])
    bok = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(5)
    for _ in range(46):
        x, y = rng.uniform(-40, W + 40), rng.uniform(120, 1150)
        r = rng.uniform(14, 56)
        warm = rng.random() < .72
        c = (255, 190, 110) if warm else (140, 190, 255)
        a = rng.uniform(.12, .38)
        cv2.circle(bok, (int(x), int(y)), int(r), tuple(v * a for v in c), -1, cv2.LINE_AA)
        cv2.circle(bok, (int(x), int(y)), int(r), tuple(v * a * 1.5 for v in c), 2, cv2.LINE_AA)
    bok = cv2.GaussianBlur(bok, (0, 0), 2.2)
    img = img + bok
    # two lamp heads high up
    for lx, ly in ((180, 230), (900, 300)):
        g = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (2 * 90 ** 2))
        img += g[..., None] * np.array((120, 90, 50), np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


def _marble(shape, seed, base, vein, amt):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n1 = _noise(shape, seed, 18) * 6 + _noise(shape, seed + 1, 5) * 1.5
    v = np.abs(np.sin((xx * .9 + yy * .45) / 38.0 + n1))
    v = np.clip(1 - v * 6, 0, 1) ** 1.5
    cl = _noise(shape, seed + 2, 30)
    out = np.array(base, np.float32)[None, None] * (1 + .06 * cl[..., None])
    out = out * (1 - amt * v[..., None]) + np.array(vein, np.float32) * amt * v[..., None]
    return out


@functools.lru_cache(1)
def table_tex():
    """top view of the whole table, PX per cell, board centre at the texture centre"""
    n = 2 * TH * PX
    rng = np.random.default_rng(9)
    gran = np.empty((n, n, 3), np.float32)
    gran[:] = (58, 60, 64)
    sp = _noise((n, n), 31, 1.0) * 26 + _noise((n, n), 32, 7) * 10
    gran += sp[..., None]
    pts = rng.integers(0, n, (9000, 2))
    for (x, y) in pts:
        c = (150, 146, 140) if rng.random() < .5 else (24, 24, 28)
        gran[y, x] = c
    gran = cv2.GaussianBlur(gran, (0, 0), .6)
    c0 = TH * PX
    b = 4 * PX
    fr = int(.42 * PX)
    # walnut border with a brass inlay
    x0, x1 = c0 - b - fr, c0 + b + fr
    wal = np.empty((x1 - x0, x1 - x0, 3), np.float32)
    yy, xx = np.mgrid[0:x1 - x0, 0:x1 - x0].astype(np.float32)
    grain = np.sin(xx / 5.0 + _noise((x1 - x0, x1 - x0), 41, 12) * 9)
    wal[:] = (78, 46, 28)
    wal += (grain * 9)[..., None]
    gran[x0:x1, x0:x1] = wal
    ib = int(.12 * PX)
    cv2.rectangle(gran, (c0 - b - ib, c0 - b - ib), (c0 + b + ib - 1, c0 + b + ib - 1), (196, 156, 84), 3, cv2.LINE_AA)
    light = _marble((b * 2, b * 2), 51, (226, 218, 198), (150, 150, 146), .55)
    dark = _marble((b * 2, b * 2), 61, (40, 86, 70), (120, 170, 150), .45)
    rr, cc = np.mgrid[0:2 * b, 0:2 * b]
    chk = (((rr // PX) + (cc // PX)) % 2 == 1)[..., None]
    board = np.where(chk, dark, light)
    # fine joints between cells
    jt = ((rr % PX) < 1) | ((cc % PX) < 1)
    board[jt] *= .7
    gran[c0 - b:c0 + b, c0 - b:c0 + b] = board
    return np.clip(gran, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def table_alpha():
    n = 2 * TH * PX
    a = np.ones((n, n), np.float32)
    e = 3
    a[:e], a[-e:], a[:, :e], a[:, -e:] = 0, 0, 0, 0
    return a


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 950) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- camera / projection
class View:
    def __init__(self, s, a, tilt, hz, cx, cy):
        self.s, self.a, self.tilt, self.hz, self.cx, self.cy = s, a, tilt, hz, cx, cy
        self.ca, self.sa = math.cos(a), math.sin(a)

    def p(self, X, Y, Z=0.0):
        xr = X * self.ca - Y * self.sa
        yr = X * self.sa + Y * self.ca
        return (self.cx + self.s * xr, self.cy + self.s * (yr * self.tilt - Z * self.hz))

    def depth(self, X, Y):
        return X * self.sa + Y * self.ca


TOP = dict(s=88.0, a=0.0, tilt=1.0, hz=.15, cx=540.0, cy=890.0)
ISO = dict(s=64.0, a=math.radians(45), tilt=.56, hz=.84, cx=540.0, cy=1112.0)


def view(t, T):
    k = M.prog(t, T["swing"], 1.25, M.CONTROL)
    v = {key: TOP[key] + (ISO[key] - TOP[key]) * k for key in TOP}
    # slow life: a push during the count, a gentle orbit under the CTA
    push = M.prog(t, T["t0"][2], T["swing"] - T["t0"][2], M.NATURAL) * (1 - k)
    v["s"] *= 1 + .05 * push - .03 * (1 - M.prog(t, 0, 1.4, M.NATURAL))
    v["a"] += math.radians(24) * M.prog(t, T["tag"], T.get("end", T["tag"] + 4) - T["tag"], M.NATURAL)
    v["a"] += math.radians(-3) * (1 - M.prog(t, 0, 1.4, M.NATURAL))
    return View(**v), k


def draw_table(img, V):
    tex = table_tex()
    s = V.s / PX
    c0 = TH * PX
    Mx = np.float32([[s * V.ca, -s * V.sa, 0], [s * V.tilt * V.sa, s * V.tilt * V.ca, 0]])
    Mx[0, 2] = V.cx - (Mx[0, 0] * c0 + Mx[0, 1] * c0)
    Mx[1, 2] = V.cy - (Mx[1, 0] * c0 + Mx[1, 1] * c0)
    # table slab sides (front faces) below the top
    th = .55
    corners = [(-TH, -TH), (TH, -TH), (TH, TH), (-TH, TH)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        nx, ny = (b[1] - a[1]), -(b[0] - a[0])
        if V.depth(nx, ny) > 0:
            q = [V.p(*a), V.p(*b), V.p(b[0], b[1], -th), V.p(a[0], a[1], -th)]
            G.poly(img, q, (30, 31, 34))
    warped = cv2.warpAffine(tex, Mx, (W, H), flags=cv2.INTER_AREA if s < .9 else cv2.INTER_LINEAR)
    al = cv2.warpAffine(table_alpha(), Mx, (W, H), flags=cv2.INTER_LINEAR)
    al = al[..., None]
    img[:] = (img.astype(np.float32) * (1 - al) + warped.astype(np.float32) * al).astype(np.uint8)
    return Mx


@functools.lru_cache(1)
def sheen():
    """wet gloss: a soft warm lamp reflection across the table (screen space)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-((xx - 330) / 360) ** 2 - ((yy - 760) / 240) ** 2) * 34
    g2 = np.exp(-((xx - 860) / 220) ** 2 - ((yy - 1250) / 160) ** 2) * 16
    return (g + g2)[..., None] * np.array((1.0, .85, .6), np.float32)[None, None]


# ---------------------------------------------------------------- blocks (tokens grow into pyramid blocks)
def block_faces(V, X, Y, z0, hs, ht):
    """visible faces of a box centred (X, Y), half size hs, from z0 to z0 + ht: [(pts, shade)]"""
    out = []
    z1 = z0 + ht
    xs = (X - hs, X + hs)
    ys = (Y - hs, Y + hs)
    # side faces whose outward normal faces the viewer
    sides = [((xs[1], ys[0]), (xs[1], ys[1]), (1, 0)), ((xs[0], ys[1]), (xs[0], ys[0]), (-1, 0)),
             ((xs[1], ys[1]), (xs[0], ys[1]), (0, 1)), ((xs[0], ys[0]), (xs[1], ys[0]), (0, -1))]
    for a, b, n in sides:
        d = V.depth(*n)
        if d > 1e-3:
            sh = .5 + .28 * (n[0] * V.ca - n[1] * V.sa > 0)
            out.append(([V.p(a[0], a[1], z0), V.p(b[0], b[1], z0), V.p(b[0], b[1], z1), V.p(a[0], a[1], z1)], sh))
    out.append(([V.p(xs[0], ys[0], z1), V.p(xs[1], ys[0], z1), V.p(xs[1], ys[1], z1), V.p(xs[0], ys[1], z1)], 1.0))
    return out


def draw_block(img, light, V, X, Y, k, g, flash=0.0, alpha=1.0):
    """token (g = 0) or full block (g = 1) for a k x k square centred (X, Y) at level k"""
    hs = .17 + (.5 - .17) * g
    ht = .16 + (1 - .16) * g
    z0 = (k - 1) * (1.0 if g > 0 else 1.0)
    col = np.array(level_col(k), float)
    for pts, sh in block_faces(V, X, Y, z0, hs, ht):
        c = col * sh * (1.18 if sh == 1.0 else 1.0)
        c = c + (255 - c) * .55 * flash
        G.poly(img, pts, tuple(int(min(255, v)) for v in c))
        if g > .3:
            G.polyline(img, pts, tuple(int(min(255, v * 1.25 + 30)) for v in col * sh), 1.2, closed=True)
    if flash > 0:
        cx, cy = V.p(X, Y, z0 + ht)
        G.circle(light, (cx, cy), 26 + 18 * flash, tuple(int(c * .8 * flash) for c in GOLD))


def blocks(img, light, t, T, V, ct, gk):
    """every found square's token; during the swing they grow into blocks level by level"""
    items = []
    for te, k, r, c in ct.events:
        if te > t:
            continue
        X, Y = C.centre(k, r, c)
        g = M.prog(t, grow_t(T, k), .42, M.OUT_BACK) if gk > 0 else 0.0
        g = min(1.05, g)
        pop = M.prog(t, te, .16, M.OUT_BACK)
        fl = max(0.0, 1 - (t - te) / .3) if k < 8 else max(0.0, 1 - (t - te) / .6)
        items.append((k, V.depth(X, Y), X, Y, g, pop, fl))
    items.sort(key=lambda it: (it[0], it[1]))
    dim_k = ct.size_now(t) if (gk <= 0 and t < T["slam"]) else 0
    for k, d, X, Y, g, pop, fl in items:
        if pop < 1 and g == 0:
            # the token drops in: drawn smaller while it pops
            hs = max(.05, .17 * pop)
            col = level_col(k)
            for pts, sh in block_faces(V, X, Y, (k - 1) + .4 * (1 - min(1, pop)), hs, .16):
                G.poly(img, pts, tuple(int(min(255, v * sh + (255 - v * sh) * .6 * fl)) for v in col))
            continue
        if dim_k and k < dim_k:
            # earlier sizes step back so the lattice being counted reads on its own
            col = level_col(k)
            for pts, sh in block_faces(V, X, Y, k - 1, .1, .12):
                G.poly(img, pts, tuple(int(v * sh * .55 + 30) for v in col))
            continue
        if g >= 1 and t >= T["grow1"] + .45:
            ph = ((t - T["grow1"] - .45) * .8 - (k - 1) / 10) % 1          # a gold glint climbs the levels, 1 x 1 up to 8 x 8
            fl = max(fl, .45 * max(0.0, 1 - ph / .14))
            draw_block(img, light, V, X, Y, k, 1.0, fl)
            continue
        draw_block(img, light, V, X, Y, k, min(1.0, g), fl * (1 - g))
    return len(items)


# ---------------------------------------------------------------- the counting frame
def sq_quad(V, k, r, c, pad=.04, z=0.0):
    X0, Y0 = c - 4 + pad, r - 4 + pad
    X1, Y1 = c + k - 4 - pad, r + k - 4 - pad
    return [V.p(X0, Y0, z), V.p(X1, Y0, z), V.p(X1, Y1, z), V.p(X0, Y1, z)]


def counting(img, light, t, T, V, ct):
    cur = ct.size_now(t)
    if cur == 0:
        return
    ga, gb = T["t0"][1] + T["dur"][1] + .22, T["t0"][2]
    if ga < t < gb:
        # "count every size": an outline grows from one cell to the whole board, then settles on 2 x 2
        u = M.prog(t, ga, gb - ga, M.CONTROL)
        sz = 1 + 7 * M.prog(u, 0, .6, M.CONTROL) - 6 * M.prog(u, .6, .4, M.CONTROL)
        q = [V.p(-4 + .03, -4 + .03), V.p(-4 + sz - .03, -4 + .03), V.p(-4 + sz - .03, -4 + sz - .03),
             V.p(-4 + .03, -4 + sz - .03)]
        kf = M.prog(t, ga, .12)
        G.polyline(img, q, tuple(int(v * kf + 40 * (1 - kf)) for v in (255, 236, 180)), 5, closed=True)
        G.polyline(light, q, tuple(int(v * .7 * kf) for v in GOLD), 9, closed=True)
    if cur == 1:
        for te, k, r, c in ct.events:
            if k != 1:
                continue
            dt = t - te
            if 0 <= dt < .35:
                f = 1 - dt / .35
                q = sq_quad(V, 1, r, c, .06)
                G.polyline(img, q, tuple(int(255 * f + v * (1 - f)) for v in GOLD), 3, closed=True)
                G.poly(light, q, tuple(int(v * .5 * f) for v in GOLD))
        return
    k = cur
    end = T["t0"][k] + T["dur"][k]
    fade = 1 - M.prog(t, end + .02, .12) if k < 8 else 1 - M.prog(t, T["slam"] + .9, .35)
    if fade <= 0:
        return
    r, c = ct.frame_pos(k, t)
    q = sq_quad(V, k, r, c, .03)
    col = level_col(k)
    lay = img.copy()
    G.poly(lay, q, col)
    img[:] = G.mix(img, lay, .16 * fade)
    G.polyline(img, q, tuple(int(v * fade + 30 * (1 - fade)) for v in (255, 236, 180)), 5, closed=True)
    G.polyline(light, q, tuple(int(v * .9 * fade) for v in col), 9, closed=True)
    if k == 8:
        pz = M.pulse(t, T["slam"], .6)
        G.poly(light, q, tuple(int(v * .35 * pz) for v in GOLD))


def ripple(light, t, T, V):
    """under the 204 hold a gold wave runs out from the centre over the tokens"""
    k = M.prog(t, T["slam"] + .25, .2) * (1 - M.prog(t, T["swing"] + .3, .3))
    if k <= 0:
        return
    rad = ((t - T["slam"] - .25) * 6.0) % 8
    pts = []
    for i in range(48):
        ang = 2 * math.pi * i / 48
        pts.append(V.p(rad * math.cos(ang) * .75, rad * math.sin(ang) * .75))
    G.polyline(light, pts, tuple(int(v * .55 * k) for v in GOLD), 10, closed=True)


RIB_Y = 1374.0


def sum_ribbon(img, light, t, T):
    """under the board the sum builds as each size completes: 64 + 49 + ... + 1 = 204 (each term in its level colour)"""
    kout = M.prog(t, T["swing"] - .05, .35, M.CONTROL)
    if kout >= 1 or t < T["t0"][1]:
        return []
    px = 42
    toks = []
    for k in C.SIZES:
        toks.append(((" + " if k > 1 else "") + str(C.count(k)), k))
    toks.append((" = 204", 9))
    wd = [Ty.measure(s_, px, 900)[0] for s_, _ in toks]
    x = SX - sum(wd) / 2
    out = []
    kin = M.prog(t, T["t0"][1] + T["dur"][1] - .1, .25)
    lay = img.copy()
    G.rrect(lay, (x - 24, RIB_Y - 34 + 30 * kout, x + sum(wd) + 24, RIB_Y + 34 + 30 * kout), 24, (10, 14, 22))
    img[:] = G.mix(img, lay, .72 * kin * (1 - kout))
    for (s_, k), w in zip(toks, wd):
        if k <= 8:
            tk = T["t0"][k] + T["dur"][k] + .05 if k < 8 else T["slam"]
        else:
            tk = T["slam"] + .12
        kk = M.prog(t, tk, .22, M.OUT_BACK)
        if kk > 0:
            col = GOLD if k == 9 else tuple(int(c + (255 - c) * .3) for c in level_col(k))
            y = RIB_Y + 30 * kout - 18 * (1 - min(1.0, kk))
            a = min(1.0, kk) * (1 - kout)
            Ty.put(img, s_, x, y, px, 900, col, "lm", a, tag=f"rb{k}")
            pz = M.pulse(t, tk, .4)
            if pz > 0:
                G.circle(light, (x + w / 2, RIB_Y), 40, tuple(int(c * .5 * pz) for c in col))
            if k <= 8:
                out.append(C.count(k))
        x += w
    boxes = [bx for tg, bx in Ty.REG if tg.startswith("rb")]
    if boxes:                                         # the ribbon is one line of text: register it once
        Ty.REG[:] = [(tg, bx) for tg, bx in Ty.REG if not tg.startswith("rb")]
        Ty.REG.append(("rb", (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes),
                              max(b[3] for b in boxes))))
    return out


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T, ct):
    if t >= T["tag"]:
        return [("204 BLOCKS = 204 SQUARES", 56, GOLD), ("1 + 4 + 9 + 16 + 25 + 36 + 49 + 64", 36, LIGHT)], "end"
    if t >= T["swing"]:
        return [("ONE BLOCK PER SQUARE", 56, IVORY), ("level k: every k \u00d7 k square", 36, LIGHT)], "pyr"
    if t >= T["slam"] + .15:
        return [("204 SQUARES", 66, GOLD), ("every size, 1 \u00d7 1 up to 8 \u00d7 8", 36, LIGHT)], "204"
    k = ct.size_now(t)
    if k == 0:
        return [("HOW MANY SQUARES?", 64, GOLD), ("an 8 \u00d7 8 chessboard: guess first", 38, LIGHT)], "q"
    m = C.N + 1 - k
    return [(f"SQUARES FOUND: {ct.found(t)}", 58, IVORY),
            (f"{k} \u00d7 {k}: {ct.found_k(k, t)} of {m} \u00d7 {m} = {m * m}", 40, level_col(max(k, 4)))], "count"


def hud(img, t, T, ct):
    rows, key = hud_rows(t, T, ct)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "count") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (10, 14, 22))
    img[:] = G.mix(img, lay, .78)
    y = 304
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = f"h{i}"
        if key == "count":
            tag = ("found", "sizek")[i]
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .7 + 28
    rule = ("squares made of whole cells, any size" if t < T["t0"][2] else
            "a k \u00d7 k square fits (9 \u2212 k) \u00d7 (9 \u2212 k) ways") if t < T["swing"] else "1 + 4 + 9 + ... + 64 = 8 \u00d7 9 \u00d7 17 / 6"
    if t >= T["tag"]:
        rule = "a square pyramid: 8 levels, 204 blocks"
    Ty.put(img, rule, SX, 440, 30, 700, (170, 184, 204), "mm", .95, tag="rule")
    hud.state = (rows, key)


def layer_tags(img, light, t, T, V):
    """during the growth each level's count appears beside its left edge"""
    out = []
    for k in C.SIZES:
        kk = M.prog(t, grow_t(T, k) + .15, .25, M.OUT_BACK)
        if kk <= 0:
            continue
        m = C.N + 1 - k
        # leftmost screen point of level k's top edge
        pts = [V.p(sx * m / 2, sy * m / 2, k - .5) for sx in (-1, 1) for sy in (-1, 1)]
        x, y = min(pts, key=lambda p: p[0])
        Ty.put(img, str(m * m), x - 16, y, 34, 900, level_col(k), "rm", min(1.0, kk), tag=f"lv{k}")
        out.append(m * m)
    return out


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    ct = CT(T)
    V, gk = view(t, T)
    img = park().copy()
    light = np.zeros_like(img)
    draw_table(img, V)
    f = np.clip(img.astype(np.float32) + sheen() * (1 - .5 * gk), 0, 255)
    img = f.astype(np.uint8)
    counting(img, light, t, T, V, ct)
    n = blocks(img, light, t, T, V, ct, gk)
    ripple(light, t, T, V)
    tags = layer_tags(img, light, t, T, V) if gk > 0 else []
    terms = sum_ribbon(img, light, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 20, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T, ct)
    frame.state = dict(n=n, found=ct.found(t), tags=tags, gk=gk, terms=terms)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who said 64."), 1462, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=36, px2=46, gap=48)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    rows, key = getattr(hud, "state", ([], ""))
    if not fs:
        return out
    ct = CT(T)
    out.append(("tokens drawn = squares found", fs["n"], ct.found(t)))
    if key == "count":
        out.append(("HUD found = model", int(rows[0][0].split()[-1]), ct.found(t)))
        k = ct.size_now(t)
        out.append(("HUD size count = model", int(rows[1][0].split(":")[1].split()[0]), ct.found_k(k, t)))
    if key in ("204", "pyr", "end"):
        out.append(("all 204 found", ct.found(t), 204))
    if fs.get("terms"):
        out.append(("ribbon terms = completed sizes", fs["terms"],
                    [C.count(k) for k in C.SIZES if ct.found_k(k, t) == C.count(k)][:len(fs["terms"])]))
    if fs["tags"]:
        out.append(("level tags = (9-k)^2", fs["tags"], [C.count(k) for k in C.SIZES][:len(fs["tags"])]))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _tap(seed, f, g=.5):
    """a marble token set down: a short stone click with a pitched body"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.18 * S.SR)) / S.SR
    body = np.sin(2 * np.pi * f * t) * np.exp(-t * 40) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 70)
    click = S._bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 320)
    return S._norm(body + .8 * click, g).astype(np.float32)


def _cluster(offs, f, gain, seed):
    n = int((max(offs) + .25) * S.SR)
    out = np.zeros(n, np.float32)
    for j, off in enumerate(offs):
        c = _tap(seed * 97 + j, f * (1 + .01 * ((j * 7) % 5)), 1.0)
        a = int(off * S.SR)
        seg = c[:n - a] * gain
        out[a:a + len(seg)] += seg
    return out


def _whoosh(dur=.6, g=.2, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    ct = CT(T)
    scale = [392.0, 440.0, 493.9, 523.3, 587.3, 659.3, 784.0, 880.0]
    by = {}
    for te, k, r, c in ct.events:
        by.setdefault(k, []).append(te)
    for k, ts in by.items():
        if k == 8:
            continue
        t0 = min(ts)
        offs = [x - t0 for x in ts]
        g = .75 / math.sqrt(len(ts)) + .05
        reg(f"ch_c{k}", lambda offs=offs, g=g, k=k: _cluster(offs, scale[k - 1] * 2, g, k))
        ev.append((f"ch_c{k}", t0))
    reg("ch_thud", lambda: (S.thud() * .8).astype(np.float32))
    reg("ch_shim", lambda: (S.glass(1760.0, 1.6) * .3).astype(np.float32))
    reg("ch_rise", lambda: (S.riser(1.0) * .15).astype(np.float32))
    reg("ch_sw", lambda: _whoosh(.9, .2))
    ev += [("ch_rise", T["slam"] - 1.0), ("ch_thud", T["slam"]), ("ch_shim", T["slam"] + .02), ("ch_sw", T["swing"])]
    for k in C.SIZES:
        reg(f"ch_b{k}", lambda k=k: (S.wood(260.0 + 30 * k) * .45).astype(np.float32))
        ev.append((f"ch_b{k}", grow_t(T, k) + .05))
    ev += [("ch_shim", T["tag"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .2, T["cta"] + 1.7)


def stills(T, end):
    t0, d = T["t0"], T["dur"]
    return [0, .5, 1.2, t0[1] + .3, t0[1] + d[1], t0[2] + .4, t0[2] + d[2], t0[3] + .4, t0[4] + .3, t0[6] + .2,
            t0[7] + .2, T["slam"] + .1, T["slam"] + .6, T["swing"] + .3, T["swing"] + .7, T["grow0"] + .5,
            (T["grow0"] + T["grow1"]) / 2, T["grow1"] + .5, T["tag"] + .3, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q",)},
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
                              dips=lambda T: [(T["slam"] - .1, T["slam"] + .7, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8131,
                              stills=stills, allow=("found", "sizek"))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
