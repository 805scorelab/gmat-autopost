"""805 Score Lab: The Last Candle (studio-candles-v1). Pillar A, counterintuitive mathematics.

Question: 41 candles in a ring. Going round and round, skip one, put out the next. Which candle burns last?
(Intuitive guesses: 1, 41, the middle 21. The answer is 19.)
Act 1: a brass snuffer walks the ring: 1 stays, 2 goes out, 3 stays, 4 goes out ... nine candles are out.
Signature: at 32 lit the ring glides into an even ring of 32 with candle 19 at the front, next in line. Every lap
now puts out exactly every second candle and comes back to 19: the ring halves 32, 16, 8, 4, 2, 1 while the room
darkens with each lap. Candle 19 burns alone.
Second, bigger reveal in a new representation: a row of 64 tapers, one per ring size, each as tall as that ring's last
candle. The heights climb by 2 and drop to 1 at every power of two: a sawtooth. Candle 19 flies to its place on column
41. A gold light climbs from column 32 (height 1) nine steps of 2 to 19: 41 = 32 + 9, 2 x 9 + 1 = 19.

One authoritative model: build/studio/candles_model.py. Verified in docs/studio/verification/studio-candles-v1.md.
Environment: a round black-granite table at night in a dark stone room; ivory wax pillar candles, a brass snuffer,
smoke; the room light falls as candles go out. All procedural.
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
import candles_model as C  # noqa: E402

ID = "studio-candles-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (214, 206, 196)
EMBER, DIM = (255, 96, 40), (120, 110, 104)
CX, CY, RX, RY = 540.0, 990.0, 372.0, 318.0        # ring of candle bases
FRONT = math.pi / 2
BASE_Y = 1338.0                                     # chart base rail
X0C, DXC, UNIT = 118.0, 13.0, 10.6                   # chart column 1 x, pitch, px per candle number
NCOL = 64
BIG = (540.0, 1130.0, 3.3)                           # the survivor's final place (base x, base y, scale)

beats = [R.Beat(say="Forty-one candles. Every second one goes out. Which burns last?",
                show="41 candles. Every *second* one goes out. Which burns *last?*"),
         R.Beat(say="Thirty-two left, and nineteen starts the lap. Each lap halves the ring.",
                show="*32* left, and *19* starts the lap. Each lap *halves* the ring.", think=.6),
         R.Beat(say="Nineteen burns last.", show="*19* burns last."),
         R.Beat(say="Try every ring size: it falls to one at each power of two.",
                show="Try every *ring size:* it falls to *1* at each *power of 2.*"),
         R.Beat(say="Forty-one is thirty-two plus nine. Two nines plus one: nineteen.",
                show="*41* is *32* plus *9.* 2 nines plus 1: *19.*"),
         R.Beat(say="Send this to someone who guessed forty-one.",
                show="Send this to someone who guessed 41.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    # act 1: nine candles out, slow first so the rule is seen, then faster
    e0, e9 = .42, tl[0]["end"] - .05
    gaps = [1.0, .92, .8, .68, .58, .5, .44, .4]
    s = sum(gaps)
    ev = [e0]
    for g in gaps:
        ev.append(ev[-1] + (e9 - e0) * g / s)
    T["c32"] = max(word_t(tl, 1, "32") - .2, ev[-1] + .3)            # glide to an even ring of 32
    T["g19"] = word_t(tl, 1, "19")
    t = max(T["g19"] + .75, T["c32"] + 1.1)
    laps = [(16, .82, .3), (8, .54, .27), (4, .42, .25), (2, .34, .24), (1, .3, 0.0)]
    for n, d, c in laps:
        step = d / n
        for j in range(n):
            ev.append(t + step * (j + .75))
        t += d
        if c:
            T[f"c{n}"] = t + .02
            t += c
    T["ev"] = ev
    T["last"] = ev[-1]
    T["big"] = max(T["last"] + .25, q[2] - .1)                       # the survivor moves to the centre
    T["chart"] = q[3] - .15                                          # rail and tapers
    T["sw0"] = word_t(tl, 3, "every") - .05
    T["sw1"] = tl[3]["end"] - .2
    T["fly"] = col_t(T, 41) - .65
    T["k32"] = word_t(tl, 4, "32")
    T["hop0"] = word_t(tl, 4, "9") + .1                               # after "plus 9"
    T["hop1"] = word_t(tl, 4, "19") - .05
    T["eq"] = T["hop1"] + .05
    T["cta"] = max(q[5], T["eq"] + .9)
    return T


def col_t(T, n):
    return T["sw0"] + (T["sw1"] - T["sw0"]) * (n - 1) / (NCOL - 1)


def n_out(t, T):
    return sum(1 for e in T["ev"] if e <= t)


def skipped_time(T, k):
    """time the snuffer passes over the candle it skips before the k-th one goes out (k counted from 0)"""
    e = T["ev"]
    prev = e[k - 1] if k > 0 else e[0] - .3
    return prev + (e[k] - prev) * .5


# ---------------------------------------------------------------- layout
def base_angle(c):
    return -math.pi / 2 + (c - 1) * 2 * math.pi / C.N


def ring_angle(c, m):
    """even ring of m lit candles with 19 at the front, clockwise in number order"""
    lit = sorted(C.lit_after(C.N - m))
    i0 = lit.index(19)
    j = (lit.index(c) - i0) % m
    return FRONT + j * 2 * math.pi / m


def _wrap(d):
    return (d + math.pi) % (2 * math.pi) - math.pi


def angle(c, t, T):
    a = base_angle(c)
    for m in (32, 16, 8, 4, 2):
        key = f"c{m}"
        if t < T[key]:
            break
        if c not in C.lit_after(C.N - m):
            break
        b = ring_angle(c, m)
        k = M.prog(t, T[key], .34 if m == 32 else .26, M.CONTROL)
        a = a + _wrap(b - a) * k
    return a


def out_time(c, T):
    if c == C.SURVIVOR:
        return None
    return T["ev"][C.ORDER.index(c)]


def sink_k(c, t, T):
    """candles that are out sink into the table at the next glide"""
    te = out_time(c, T)
    if te is None:
        return 0.0
    nxt = [T[f"c{m}"] for m in (32, 16, 8, 4, 2)] + [T["big"]]
    ts = [x for x in nxt if x > te + .05]
    t0 = ts[0] if ts else T["big"]
    return M.prog(t, t0 - .16, .2, M.CONTROL)


def pos(c, t, T):
    a = angle(c, t, T)
    x, y = CX + RX * math.cos(a), CY + RY * math.sin(a)
    s = .82 + .34 * (y - (CY - RY)) / (2 * RY)
    if c == C.SURVIVOR:
        kb = M.prog(t, T["big"], .7, M.CONTROL)
        if kb > 0:
            bx, by, bs = BIG
            x, y = M.arc((x, y), (bx, by), kb, 60)
            s = s + (bs - s) * kb
        kf = M.prog(t, T["fly"], .65, M.CONTROL)
        if kf > 0:
            tx, ty = col_x(41), BASE_Y
            bx, by, bs = BIG
            x, y = M.arc((bx, by), (tx, ty), kf, 120)
            s = bs + (col_scale(41) - bs) * kf
    return x, y, s


def col_x(n):
    return X0C + (n - 1) * DXC


def col_scale(n):
    return .36


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def backdrop():
    """dark stone room and a round black-granite table (float, before room light)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # ashlar wall: large blocks, faint joints
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (46, 36, 38)
    row = np.floor(yy / 150)
    bx = (xx + (row % 2) * 170) / 340
    fy, fx = yy / 150 - row, bx - np.floor(bx)
    joint = np.clip(np.minimum(np.minimum(fy, 1 - fy) * 150, np.minimum(fx, 1 - fx) * 340) / 4, 0, 1)
    img *= (.7 + .3 * joint)[..., None]
    img *= (1 + .12 * _noise((H, W), 5, 20))[..., None]
    img += (_noise((H, W), 6, 1.2) * 3)[..., None]
    # table: ellipse, granite speckle, a bevelled rim catching the light
    tcx, tcy, trx, try_ = 540, 1010, 560, 420
    d = ((xx - tcx) / trx) ** 2 + ((yy - tcy) / try_) ** 2
    inside = np.clip((1 - d) * 60, 0, 1)
    gran = np.zeros((H, W, 3), np.float32)
    gran[:] = (30, 30, 34)
    rng = np.random.default_rng(41)
    sp = np.zeros((H, W), np.float32)
    for _ in range(9000):
        x, y = int(rng.uniform(0, W)), int(rng.uniform(560, H))
        cv2.circle(sp, (x, y), int(rng.uniform(1, 3)), float(rng.uniform(.3, 1)), -1, cv2.LINE_AA)
    gran += (sp * 26)[..., None] * np.array((1.0, .96, .92), np.float32)
    gran *= (1 + .18 * _noise((H, W), 7, 30))[..., None]
    rim = np.exp(-((np.sqrt(d) - 1) / .012) ** 2) * (yy < tcy)
    gran += (rim * 60)[..., None] * np.array((1.0, .8, .6), np.float32)
    img = img * (1 - inside[..., None]) + gran * inside[..., None]
    # table edge (front apron) below the ellipse
    apron = np.clip((d - 1) * 40, 0, 1) * (yy > tcy) * (np.abs(xx - tcx) < trx)
    apron *= np.clip((tcy + try_ * np.sqrt(np.clip(1 - ((xx - tcx) / trx) ** 2, 0, 1)) + 40 - yy) / 3, 0, 1)
    img = img * (1 - apron[..., None]) + np.array((16, 14, 16), np.float32) * apron[..., None]
    return img


@functools.lru_cache(1)
def pool():
    """warm light falloff centred on the ring (multiplier map)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-((xx - CX) / 620) ** 2 - ((yy - CY + 60) / 560) ** 2)[..., None]


def room(lit):
    """the room grows darker as candles go out"""
    k = .28 + .72 * (lit / C.N) ** .6
    m = .25 + 1.05 * k * pool()
    warm = np.array((1.08, .96, .84), np.float32)
    return np.clip(backdrop() * m * warm, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.15 - .55 * np.hypot((xx - 540) / 760, (yy - 960) / 1000) ** 2, .4, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- candle
def flame_pts(x, top, s, t, seed, k):
    fl = 1 + .09 * math.sin(t * 11.3 + seed * 1.7) + .05 * math.sin(t * 23.1 + seed * 3.1)
    sway = 1.6 * s * math.sin(t * 7.7 + seed)
    h = 26 * s * fl * k
    r = 5.2 * s * (.55 + .45 * k)
    by = top - 7 * s
    pts = []
    for i in range(25):
        u = i / 24 * 2 * math.pi
        # teardrop: round bottom, pointed tip
        px = math.sin(u) * r * (1 - .0 * math.cos(u))
        py = -math.cos(u)
        yv = by + (r * py if py > 0 else py * h)
        xv = x + px * (1 if py > 0 else (1 + py) ** .6 * 1.0 + .0) + sway * max(0.0, -py)
        pts.append((xv, yv))
    return pts, (x + sway * .3, by - h * .25), h


@functools.lru_cache(2048)
def body_sprite(s, var, shade, body_h=58):
    """ivory wax pillar: cylindrical shading, a soft specular band, a melted cup at the top and a few drips"""
    w, h = max(6, int(round(22 * s))), max(10, int(round(body_h * s)))
    pad = 3
    H_, W_ = h + 2 * pad, w + 2 * pad
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    u = (xx - pad - w / 2 + .5) / (w / 2)                          # -1 .. 1 across the cylinder
    inside = (np.abs(u) <= 1) & (yy >= pad) & (yy <= pad + h)
    nz = np.sqrt(np.clip(1 - u * u, 0, 1))
    lam = np.clip(.35 + .75 * (nz * .8 - u * .45), .25, 1.15)         # key light from the left
    spec = np.exp(-((u + .45) / .14) ** 2) * .35
    vert = 1 - .22 * (yy - pad) / h                                 # darker towards the table
    col = np.array((226, 210, 182), np.float32)[None, None] * (lam * vert)[..., None]
    col += (spec * 255)[..., None] * np.array((1, .97, .9), np.float32)
    rng = np.random.default_rng(var * 17 + 3)
    col *= (1 + .04 * cv2.GaussianBlur(rng.standard_normal((H_, W_)).astype(np.float32), (0, 0), 1.2))[..., None]
    # drips: brighter streaks running down from the lip
    for _ in range(2 + var % 2):
        dx = rng.uniform(-.75, .75)
        ln = rng.uniform(.18, .5) * h
        cx_ = pad + w / 2 + dx * w / 2
        dm = np.exp(-((xx - cx_) / max(1.0, 1.3 * s)) ** 2) * (yy - pad < ln) * (yy >= pad)
        tip = np.exp(-((xx - cx_) ** 2 + (yy - pad - ln) ** 2) / max(1.0, (2 * s) ** 2))
        col += ((dm * .12 + tip * .2) * 255)[..., None] * np.array((1, .96, .88), np.float32)
    # cup rim: a dark recess ellipse at the top
    cup = (((xx - pad - w / 2) / (w / 2 * .82)) ** 2 + ((yy - pad - 1.5 * s) / max(1.0, 2.6 * s)) ** 2) < 1
    col[cup] *= .62
    a = inside.astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), .6)
    out = np.zeros((H_, W_, 4), np.uint8)
    out[..., :3] = np.clip(col * shade, 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return out


def draw_candle(img, light, x, y, s, t, seed, lit_k=1.0, ember=0.0, gold=0.0, body_h=58, wax_k=1.0, num=None):
    w, h = 22 * s, body_h * s
    top = y - h
    G.shadow(img, x + 4 * s, y + 2 * s, 17 * s, 6 * s, .55, .6)
    shade = .55 + .45 * wax_k
    spr = body_sprite(round(s * 20) / 20, seed % 6, round(shade * 10) / 10, int(body_h))
    G.over(img, spr, x - spr.shape[1] / 2, y - spr.shape[0] + 2)
    if gold > 0:
        G.rrect(light, (x - w / 2 - 3, top - 3, x + w / 2 + 3, y + 3), 5, tuple(int(c * .5 * gold) for c in GOLD))
    # wick
    G.line(img, (x, top + 1 * s), (x, top - 6 * s), (40, 30, 26), max(1.0, 1.6 * s))
    if ember > 0:
        G.circle(img, (x, top - 6 * s), max(1.5, 2.2 * s), tuple(int(c * ember + 40 * (1 - ember)) for c in EMBER))
        G.circle(light, (x, top - 6 * s), 6 * s, tuple(int(c * .6 * ember) for c in EMBER))
    if lit_k > 0:
        pts, core, fh = flame_pts(x, top, s, t, seed, lit_k)
        G.poly(img, pts, (255, 176, 70))
        inner = [(core[0] + (px - core[0]) * .55, core[1] + (py - core[1]) * .62 + 2 * s) for px, py in pts]
        G.poly(img, inner, (255, 244, 214))
        gl = lit_k * (1 + .08 * math.sin(t * 9 + seed))
        G.circle(light, core, 46 * s, tuple(int(c * .55 * gl) for c in (150, 80, 24)))
        G.circle(light, core, 16 * s, tuple(int(c * .9 * gl) for c in (200, 140, 60)))
        # wax glows near the flame
        G.rrect(light, (x - w / 2, top, x + w / 2, top + h * .35), 3 * s, tuple(int(c * .35 * lit_k) for c in (180, 110, 50)))


def smoke(layer, x, top, s, age, seed):
    """a thin wisp rising from a wick that just went out"""
    if not (0 <= age < 1.3):
        return
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6)
    for i in range(9):
        a = age - i * .06
        if a <= 0:
            continue
        yy = top - 8 * s - 95 * s * a
        xx = x + 9 * s * math.sin(ph + a * 5 + i * .3) * a
        r = 2.5 * s + 9 * s * a
        v = int(150 * (1 - age / 1.3) * (1 - i / 10))
        cv2.circle(layer, (int(xx), int(yy)), max(1, int(r)), v, -1, cv2.LINE_AA)


def snuffer(img, light, x, top, s, dip):
    """brass snuffer bell on a long handle; dip 0 (hovering) .. 1 (over the flame)"""
    yb = top - 44 * s + 30 * s * dip
    bw = 15 * s
    bell = [(x - bw, yb), (x - bw * .55, yb - 22 * s), (x + bw * .55, yb - 22 * s), (x + bw, yb)]
    G.line(img, (x + 4 * s, yb - 20 * s), (x + 120 * s, yb - 120 * s), (120, 90, 50), max(2.0, 4 * s))
    G.line(img, (x + 4 * s, yb - 21 * s), (x + 120 * s, yb - 121 * s), (210, 170, 100), max(1.0, 1.5 * s))
    G.poly(img, bell, (150, 110, 56))
    G.poly(img, [(x - bw * .9, yb - 2 * s), (x - bw * .5, yb - 20 * s), (x - bw * .15, yb - 20 * s), (x - bw * .4, yb - 2 * s)],
           (228, 190, 118))
    G.circle(img, (x, yb - 24 * s), 3 * s, (200, 160, 90))
    G.circle(light, (x - bw * .4, yb - 10 * s), 12 * s, (40, 30, 14))


# ---------------------------------------------------------------- the ring
def lit_state(c, t, T):
    """(flame 0..1, ember 0..1, smoke age or None)"""
    te = out_time(c, T)
    if te is None or t < te:
        return 1.0, 0.0, None
    dt = t - te
    fk = max(0.0, 1 - dt / .12)
    em = max(0.0, 1 - dt / .7) if dt > .04 else 0.0
    return fk, em, dt


def snuffer_track(t, T):
    """snuffer position on the ring: angle and dip. It rests over the skipped candle, then dips over the next."""
    e = T["ev"]
    k = n_out(t, T)
    if t < e[0] - .45 or t >= T["last"] + .25:
        return None
    if k >= len(e):
        return None
    # target candle = C.ORDER[k] (next to go out); previous = C.ORDER[k-1] or candle 1's neighbour
    tgt = C.ORDER[k]
    prev_t = e[k - 1] if k else e[0] - .45
    a1 = angle(tgt, t, T)
    if k:
        a0 = angle(C.ORDER[k - 1], t, T)
    else:
        a0 = base_angle(1) - 2 * math.pi / C.N
    span = e[k] - prev_t
    u = min(1.0, max(0.0, (t - prev_t) / max(span, 1e-3)))
    d = _wrap(a1 - a0)
    if d < 0:
        d += 2 * math.pi
    if span > .6:
        # a long wait: glide onto the skipped candle, rest over it, then on to the target and dip
        am = angle(C.next_to_skip(k), t, T)
        dm = _wrap(am - a0)
        if dm < 0:
            dm += 2 * math.pi
        m1 = M.prog(t, prev_t, .28, M.CONTROL)
        m2 = M.prog(t, e[k] - .3, .2, M.CONTROL)
        a = a0 + dm * m1 + (d - dm) * m2
        u = 1.0 if t >= e[k] else (.62 + .38 * max(0.0, (t - (e[k] - .1)) / .1) if t > e[k] - .1 else 0.0)
    else:
        mv = M.prog(u, 0, .72, M.CONTROL)
        a = a0 + d * mv
    dip = max(0.0, (u - .62) / .38) if u < 1 else 1.0
    dip = math.sin(min(1.0, dip) * math.pi / 2)
    return a, dip


def draw_ring(img, light, smoke_layer, t, T):
    items = []
    for c in range(1, C.N + 1):
        if c == C.SURVIVOR and t >= T["fly"] + .65:
            continue
        x, y, s = pos(c, t, T)
        sk = sink_k(c, t, T)
        if sk >= 1:
            continue
        items.append((y, c, x, s, sk))
    items.sort()
    sn = snuffer_track(t, T)
    labels = []
    for y, c, x, s, sk in items:
        fk, em, age = lit_state(c, t, T)
        gold = 0.0
        if c == C.SURVIVOR and t >= T["g19"]:
            gold = M.prog(t, T["g19"], .25) * (.7 + .3 * math.sin(t * 4))
        yy = y + 26 * sk
        ss = s * (1 - .35 * sk)
        draw_candle(img, light, x, yy, ss, t, c, fk, em, gold, wax_k=1 - .6 * sk)
        if age is not None:
            smoke(smoke_layer, x, yy - 58 * ss, ss, age, c)
        labels.append((c, x, y, s, sk, fk))
    if sn is not None:
        a, dip = sn
        x, y = CX + RX * math.cos(a), CY + RY * math.sin(a)
        s = .82 + .34 * (y - (CY - RY)) / (2 * RY)
        snuffer(img, light, x, y - 58 * s, s, dip)
    return labels


def ring_labels(img, light, labels, t, T):
    """numbers on the table inside the ring; 19 gold and large once it is next in line"""
    if t >= T["big"]:
        return
    for c, x, y, s, sk, fk in labels:
        if sk > 0:
            continue
        a = math.atan2((y - CY) / RY, (x - CX) / RX)
        lx, ly = CX + RX * .78 * math.cos(a), CY + RY * .64 * math.sin(a) + 4
        on = fk > 0 or c == C.SURVIVOR
        if c == C.SURVIVOR and t >= T["g19"]:
            k = M.prog(t, T["g19"], .25, M.OUT_BACK)
            G.circle(light, (lx, ly), 40, tuple(int(cc * .4) for cc in GOLD))
            rr = 34 * min(1.0, .6 + .4 * k)
            G.circle(img, (lx, ly - 2), rr, (22, 16, 14))
            G.ring(img, (lx, ly - 2), rr, GOLD, 3)
            Ty.put(img, "19", lx, ly, 30 + 8 * min(1.0, k), 900, GOLD, "mm", 1.0, tag="n19")
            continue
        col = IVORY if on else DIM
        Ty.put(img, str(c), lx, ly, 17, 800, col, "mm", (.9 if on else .55) * (1 - sk * 2), tag=f"n{c}")


# ---------------------------------------------------------------- chart
def col_k(n, t, T):
    return M.prog(t, col_t(T, n), .28, M.CONTROL)


def chart(img, light, t, T):
    if t < T["chart"]:
        return None
    kr = M.prog(t, T["chart"], .45, M.CONTROL)
    # brass rail grows out from the centre
    hw = 430 * kr
    G.rrect(img, (540 - hw, BASE_Y, 540 + hw, BASE_Y + 8), 3, (150, 112, 60))
    G.line(img, (540 - hw, BASE_Y + 1), (540 + hw, BASE_Y + 1), (226, 188, 120), 1.5)
    shown = 0
    for n in range(1, NCOL + 1):
        k = col_k(n, t, T)
        if k <= 0:
            continue
        shown = n
        x = col_x(n)
        j = C.J(n)
        hh = UNIT * j * k
        pow2 = (n & (n - 1)) == 0
        gold = 0.0
        if T["k32"] <= t and n == 32:
            gold = M.prog(t, T["k32"], .2)
        body = (226, 210, 180) if not pow2 else (236, 214, 160)
        if n == 41:
            body = (255, 214, 120)
        G.rrect(img, (x - 4, BASE_Y - hh, x + 4, BASE_Y), 2, body)
        G.line(img, (x - 2.5, BASE_Y - hh + 2), (x - 2.5, BASE_Y - 1), (250, 244, 228), 1.2)
        G.line(img, (x + 2.5, BASE_Y - hh + 2), (x + 2.5, BASE_Y - 1), tuple(int(c * .7) for c in body), 1.2)
        if hh > 4:
            G.line(img, (x, BASE_Y - hh), (x, BASE_Y - hh - 4), (40, 30, 26), 1.2)
        if n == 41:
            continue                                   # its flame is the flying candle 19
        lk = M.prog(t, col_t(T, n) + .2, .12)
        if lk > 0:
            pts, core, fh = flame_pts(x, BASE_Y - hh, .45, t, n, lk)
            G.poly(img, pts, (255, 180, 76) if not pow2 else (255, 226, 130))
            G.circle(light, core, 14, tuple(int(c * .5 * lk) for c in (170, 96, 30)))
        if gold > 0:
            G.circle(light, (x, BASE_Y - hh - 6), 30, tuple(int(c * .6 * gold) for c in GOLD))
    # axis labels under the rail
    ka = M.prog(t, T["chart"] + .3, .3)
    for n in (1, 16, 64):
        if col_k(n, t, T) > 0:
            Ty.put(img, str(n), col_x(n), BASE_Y + 36, 28, 800, LIGHT, "mm", ka * col_k(n, t, T), tag=f"ax{n}")
    if col_k(32, t, T) > 0:
        Ty.put(img, "32", col_x(32), BASE_Y + 36, 28 if t < T["k32"] else 32, 900, GOLD if t >= T["k32"] else LIGHT,
               "mm", col_k(32, t, T), tag="ax32")
    if col_k(41, t, T) > 0:
        Ty.put(img, "41", col_x(41), BASE_Y + 36, 32, 900, GOLD, "mm", col_k(41, t, T), tag="ax41")
    if ka > 0 and t < T["cta"] - .05:
        Ty.put(img, "ring size", 540, BASE_Y + 100, 30, 700, (190, 180, 170), "mm", ka, tag="axname")
    # y label: which candle lasts (height)
    if t >= T["sw0"] + .3:
        kl = M.prog(t, T["sw0"] + .3, .3)
        Ty.put(img, "height = last candle", 300, 700, 32, 800, (214, 200, 180), "mm", kl, tag="ylab")
    return shown


def flares(img, light, t, T):
    """motion between the beats: a gold flare hops along the powers of two (the resets), and under the CTA a warm
    wave runs along the flame tops while a gold light climbs 32 -> 41 again"""
    if T["sw1"] + .2 <= t < T["hop0"]:
        p2 = [1, 2, 4, 8, 16, 32, 64]
        ph = (t - (T["sw1"] + .2)) / .16
        for i, n in enumerate(p2):
            k = max(0.0, 1 - abs(ph % (len(p2) + 2) - i) / 1.2)
            if k > 0:
                x, y = col_x(n), BASE_Y - UNIT * C.J(n) - 8
                G.circle(light, (x, y), 34, tuple(int(c * .8 * k) for c in GOLD))
                G.circle(img, (x, y), 6 * k + 1, GOLD)
    if t >= T["cta"] - .3:
        pos_ = 1 + ((t - T["cta"]) / 1.6 % 1) * 70
        for n in range(1, NCOL + 1):
            k = math.exp(-((n - pos_) / 3.5) ** 2)
            if k > .05:
                x, y = col_x(n), BASE_Y - UNIT * C.J(n) - 8
                G.circle(light, (x, y), 22, tuple(int(c * .7 * k) for c in (230, 150, 60)))
        u = ((t - T["cta"]) / 1.4) % 1
        f = u * 9
        i = min(8, int(f))
        x, y = M.arc((col_x(32 + i), BASE_Y - UNIT * C.J(32 + i) - 10), (col_x(33 + i), BASE_Y - UNIT * C.J(33 + i) - 10),
                     f - i, 20)
        G.circle(light, (x, y), 30, (120, 90, 30))
        G.circle(img, (x, y), 7, GOLD)


def hop_state(t, T):
    """gold light climbing column 32 -> 41: returns (x, y, steps done) or None"""
    if t < T["hop0"]:
        return None
    dur = (T["hop1"] - T["hop0"]) / 9
    u = (t - T["hop0"]) / dur
    i = min(9, int(u))
    f = min(1.0, u - i) if i < 9 else 1.0
    def top(n):
        return col_x(n), BASE_Y - UNIT * C.J(n) - 10
    if i >= 9:
        x, y = top(41)
    else:
        x, y = M.arc(top(32 + i), top(33 + i), M.prog(f, 0, 1, M.CONTROL), 26)
    return x, y, min(9, int(u) if u < 9 else 9)


def hop(img, light, t, T):
    hs = hop_state(t, T)
    if hs is None:
        return 0
    x, y, k = hs
    G.circle(light, (x, y), 30, (120, 90, 30))
    G.circle(img, (x, y), 7, GOLD)
    # trail: the steps already climbed
    for j in range(k):
        x0, y0 = col_x(32 + j), BASE_Y - UNIT * C.J(32 + j) - 10
        x1, y1 = col_x(33 + j), BASE_Y - UNIT * C.J(33 + j) - 10
        G.line(img, (x0, y0), (x1, y1), GOLD, 3)
    if k < 9:
        Ty.put(img, str(C.J(32 + k)), x - 26, y - 30, 30, 900, GOLD, "mm", 1.0, tag="p2")
    # bracket under the rail: 32 .. 41 = +9
    kb = M.prog(t, T["hop0"], .3)
    xa, xb = col_x(32), col_x(41)
    yb = BASE_Y + 62
    G.line(img, (xa, yb - 10), (xa, yb), GOLD, 2)
    G.line(img, (xb, yb - 10), (xb, yb), GOLD, 2)
    G.line(img, (xa, yb), (xa + (xb - xa) * kb, yb), GOLD, 2)
    return k


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T, st):
    if t >= T["eq"]:
        return [("41 = 32 + 9", 62, GOLD), ("2 \u00d7 9 + 1 = 19", 44, IVORY)], "eq"
    if t >= T["hop0"]:
        k = st["hop"]
        return [("41 = 32 + 9", 62, GOLD), (f"1 + 2 \u00d7 {k} = {1 + 2 * k}", 44, IVORY)], "hop"
    if t >= T["k32"]:
        return [("41 = 32 + 9", 62, GOLD), ("ring of 32: candle 1 lasts", 38, LIGHT)], "k32"
    if t >= T["sw1"] + .3:
        return [("EVERY RING SIZE", 60, IVORY), ("+2 each time, back to 1 at 2, 4, 8, 16, 32, 64", 32, LIGHT)], "saw"
    if t >= T["sw0"]:
        n = st["col"]
        return [("EVERY RING SIZE", 60, IVORY), (f"ring of {n}: candle {C.J(n)} lasts", 40, GOLD)], "sweep"
    if t >= T["big"]:
        return [("CANDLE 19 BURNS LAST", 60, GOLD), ("not 1, not 21, not 41", 40, LIGHT)], "win"
    lit = st["lit"]
    if t >= T["c32"]:
        row1 = ("a power of 2, and 19 starts the lap", 38, GOLD) if lit == 32 else ("each lap halves the ring and ends back at 19", 32, LIGHT)
        if lit == 1:
            row1 = ("only 19 is left", 40, GOLD)
        return [(f"{lit} LIT", 64, GOLD if lit in (32, 16, 8, 4, 2, 1) and st["settled"] else IVORY), row1], "laps"
    if t < T["ev"][0] - .05:
        return [("WHICH ONE BURNS LAST?", 60, GOLD), ("your guess: 1? 21? 41?", 40, LIGHT)], "q"
    return [(f"{lit} LIT", 64, IVORY), ("skip one, put out the next", 38, LIGHT)], "act1"


def hud(img, t, T, st):
    rows, key = hud_rows(t, T, st)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "act1", "laps", "sweep", "hop") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (12, 10, 14))
    img[:] = G.mix(img, lay, .78)
    y = 312
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = "lit" if (key in ("act1", "laps") and i == 0) else f"h{i}"
        if key == "sweep" and i == 1:
            tag = "sweep"
        if key == "hop" and i == 1:
            tag = "hopeq"
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .7 + 34
    rule = ("candle 1 stays, 2 goes out, 3 stays, 4 goes out ..." if t < T["chart"]
            else "each taper is as tall as the last candle's number")
    Ty.put(img, rule, SX, 452, 28, 700, (176, 166, 158), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- scene
def settled(t, T):
    """the lit count has just reached a power of two and the ring has glided into its even form"""
    lit = C.N - n_out(t, T)
    if lit == 32:
        return t >= T["c32"]
    return lit in (16, 8, 4, 2, 1)


def camera(img, t, T):
    s = (1.0 + .05 * M.prog(t, 0, 3.0, M.NATURAL) + .06 * M.prog(t, T["c32"], 2.4, M.NATURAL)
         - .11 * M.prog(t, T["chart"] - .3, .8, M.CONTROL) + .025 * M.prog(t, T["sw1"], T["end"] - T["sw1"], M.LINEAR))
    if abs(s - 1) < 1e-4:
        return img
    cx, cy = 540.0, 1000.0
    A = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    lit = C.N - n_out(t, T)
    room_lit = lit if t < T["chart"] else lit + 20 * M.prog(t, T["chart"], 1.5)
    img = room(room_lit)
    light = np.zeros_like(img)
    smk = np.zeros((H, W), np.uint8)
    labels = []
    if t < T["fly"] + .7:
        labels = draw_ring(img, light, smk, t, T)
    shown = chart(img, light, t, T)
    if t >= T["big"]:
        x, y, s = pos(C.SURVIVOR, t, T)
        if t < T["fly"] + .65:
            pass
        else:
            # candle 19 now stands as column 41's taper top flame
            x, y, s = col_x(41), BASE_Y - UNIT * 19 * col_k(41, t, T), .45
            pts, core, fh = flame_pts(x, y, s, t, 19, 1.0)
            G.poly(img, pts, (255, 226, 130))
            G.circle(light, core, 26, tuple(int(c * .7) for c in GOLD))
            kl = M.prog(t, T["fly"] + .65, .25, M.OUT_BACK)
            if T["hop0"] <= t < T["eq"]:
                kl = 0.0                               # the climbing light carries the running number
            Ty.put(img, "19", x - 4, y - 66, 40, 900, GOLD, "mm", min(1.0, kl), tag="c41")
    # the survivor label travels with it
    if T["big"] <= t < T["fly"] + .65:
        x, y, s = pos(C.SURVIVOR, t, T)
        kl = M.prog(t, T["big"] + .3, .3) * (1 - M.prog(t, T["fly"], .25))
        Ty.put(img, "19", x, y + 62, 72, 900, GOLD, "mm", kl, tag="big19")
    k = hop(img, light, t, T)
    if t >= T["chart"]:
        flares(img, light, t, T)
    if smk.any():
        sm = cv2.GaussianBlur(smk, (0, 0), 2.5).astype(np.float32)[..., None] / 255 * .55
        img[:] = np.clip(img * (1 - sm) + np.array((190, 184, 180), np.float32) * sm, 0, 255).astype(np.uint8)
    ring_labels(img, light, labels, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 26, 1.0)
    cv2.add(img, (light * .4).astype(np.uint8), dst=img)
    img = camera(img, t, T)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 8, 12))
    img[:] = G.mix(img, lay, .62)
    st = dict(lit=lit, settled=settled(t, T), col=shown or 1, hop=k)
    hud(img, t, T, st)
    frame.state = dict(st=st, labels=[c for c, *_ in labels])
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed 41."), 1450, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=50)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 188, 200), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    st = fs.get("st")
    rows, key = getattr(hud, "state", ([], ""))
    if st is None:
        return out
    k = n_out(t, T)
    if key in ("act1", "laps"):
        out.append(("HUD lit = model", int(rows[0][0].split()[0]), len(C.lit_after(k))))
        lit_drawn = sum(1 for c in range(1, C.N + 1) if lit_state(c, t, T)[0] > .5)
        out.append(("flames drawn = lit (flame half gone)", lit_drawn, len(C.lit_after(n_out(t - .06, T)))))
    if key == "sweep":
        n = st["col"]
        out.append(("sweep label = J(n)", int(rows[1][0].split()[-2]), C.elimination_order(n)[1]))
    if key in ("hop", "eq"):
        kk = 9 if key == "eq" else st["hop"]
        out.append(("hop = J(32 + k)", 1 + 2 * kk, C.J(32 + kk)))
    if key == "win":
        out.append(("survivor", C.SURVIVOR, 19))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _puff(seed, g=.5):
    """a flame going out: a soft breath of air and a tiny brass tap"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.28 * S.SR)) / S.SR
    air = S._bp(rng.standard_normal(len(t)), 500, 2600) * np.exp(-t * 18) * np.clip(t / .01, 0, 1)
    f = rng.uniform(1700, 2100)
    tap = (np.sin(2 * np.pi * f * t) * .5 + np.sin(2 * np.pi * f * 2.76 * t) * .25) * np.exp(-t * 60)
    return S._norm(air * .9 + tap * .5, g).astype(np.float32)


def _cluster(offsets, gain, seed):
    n = int((max(offsets) + .35) * S.SR)
    out = np.zeros(n, np.float32)
    for j, off in enumerate(offsets):
        c = _puff(seed * 97 + j, 1.0)
        a = int(off * S.SR)
        seg = c[: n - a] * gain
        out[a:a + len(seg)] += seg
    return out


def _tick(f, g, dur=.35):
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + .5 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 22)
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.4, g=.22, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    e = T["ev"]
    for k in range(9):                                 # act 1: one puff each
        reg(f"cd_p{k}", lambda k=k: _puff(k + 1, .55))
        ev.append((f"cd_p{k}", e[k]))
        if k < 5:
            reg("cd_skip", lambda: _tick(2637.0, .06, .2))
            ev.append(("cd_skip", skipped_time(T, k)))
    # laps: one cluster each
    i = 9
    for lap, n in enumerate((16, 8, 4, 2, 1)):
        ts = e[i:i + n]
        offs = [x - ts[0] for x in ts]
        g = .6 / math.sqrt(n) + .1
        reg(f"cd_lap{lap}", lambda offs=offs, g=g, lap=lap: _cluster(offs, g, lap + 20))
        ev.append((f"cd_lap{lap}", ts[0]))
        i += n
    reg("cd_sw", lambda: _whoosh(.45, .16))
    notes = {32: 523.3, 16: 659.3, 8: 784.0, 4: 1046.5, 2: 1318.5}
    for m, f in notes.items():
        reg(f"cd_n{m}", lambda f=f: (S.glass(f, 1.4) * .22).astype(np.float32))
        ev.append((f"cd_n{m}", T[f"c{m}"]))
        ev.append(("cd_sw", T[f"c{m}"] - .05))
    reg("cd_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("cd_shim", lambda: (S.glass(2093.0, 1.8) * .28).astype(np.float32))
    ev += [("cd_thud", T["last"] + .02), ("cd_shim", T["big"] + .1), ("cd_sw", T["chart"])]
    # sweep: a soft tick per taper, a chime on each power of two
    for n in range(1, NCOL + 1):
        tn = col_t(T, n) + .2
        if (n & (n - 1)) == 0:
            reg(f"cd_pw{n}", lambda n=n: (S.glass(880.0 * (1 + math.log2(n) / 6), 1.0) * .2).astype(np.float32))
            ev.append((f"cd_pw{n}", tn))
        elif n % 2 == 0:
            reg("cd_tk", lambda: _tick(1760.0, .05, .18))
            ev.append(("cd_tk", tn))
    ev.append(("cd_sw", T["fly"]))
    ev.append(("cd_shim", T["fly"] + .65))
    scale = [523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5, 1174.7]
    dur = (T["hop1"] - T["hop0"]) / 9
    for j in range(9):
        reg(f"cd_h{j}", lambda j=j: _tick(scale[j], .2))
        ev.append((f"cd_h{j}", T["hop0"] + dur * (j + 1)))
    ev += [("cd_thud", T["eq"]), ("cd_shim", T["eq"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .4, T["cta"] + 1.9)


def stills(T, end):
    e = T["ev"]
    return [0, .3, e[0] + .05, e[1] + .2, e[4] + .1, e[8] + .1, T["c32"] + .2, T["g19"] + .3, e[12], T["c16"] + .2,
            T["c8"] + .2, T["c4"] + .1, T["c2"] + .1, T["last"] + .1, T["big"] + .5, T["chart"] + .4,
            (T["sw0"] + T["sw1"]) / 2, T["fly"] + .4, T["sw1"] + .4, T["k32"] + .2, (T["hop0"] + T["hop1"]) / 2,
            T["eq"] + .4, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        import json
        (out / "timeline.json").write_text(json.dumps(dict(tl=[{k: v for k, v in b.items()} for b in tl]), default=float))
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "ev")},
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
                              dips=lambda T: [(T["last"] - .1, T["last"] + .6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=4119,
                              stills=stills, allow=("sweep",))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
