"""805 Score Lab: The Board That Counts (studio-galton-v1). Pillar C, probability and chance.

Question: why do random marbles pile into a bell?
Signature mechanism (the mathematics is the spectacle, shown as motion of the counted objects): ten rows of chrome
pins, a marble goes left or right at each, so there are 2^10 = 1,024 different paths. A gold marble traces one path,
then the whole lattice of paths lights up. Then exactly 1,024 glass beads are sent, each down a DIFFERENT path, once:
the eleven bins fill to exactly 1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1 (live counters = landed beads).
Second, bigger reveal in a new representation: each pin turns into a number tile, row by row: the number of routes
that reach it, the sum of the two tiles above (Pascal's triangle); the bottom row is the bins' counts.
Third representation: all 1,024 beads fly out of the bins into a 32 x 32 square; the 252 middle beads (gold) fill a
quarter of the square (256 seats) but for four seats (ringed): 252 / 1,024 = 24.6%, the chance that a random marble lands in the
middle with fair 50/50 bounces.

One authoritative model: path p in 0..1023, bit r = (p >> r) & 1 is the direction at pin row r, bin = popcount(p).
Drawing, counters, HUD and sound read the same trajectories; display() checks every frame that each counter equals
the beads resting in its bin and that the HUD's paths-sent count equals the beads released.
Verified in docs/studio/verification/studio-galton-v1.md.
Environment: an aubergine lacquer cabinet with chrome pins, frosted glass bin walls, ice-glass beads and one gold set.
All art and sound procedural and original.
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

ID = "studio-galton-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT, ICE, CHROME = (246, 240, 226), (244, 198, 96), (214, 220, 236), (186, 226, 240), (214, 220, 230)
ROWS, NP = 10, 1024
CX, DX, Y0, DY = 540.0, 80.0, 452.0, 45.0      # pin (r, j) at (CX + (j - r / 2) DX, Y0 + r DY)
FLOOR = 1402.0                                 # top of the bin floors
BD, BPR = 12.0, 6                              # bead diameter in the bins, beads per row
GRAV = 2600.0                                  # px / s^2
TAU, TAU_TR = .062, .085                       # seconds per pin row: stream, tracer
GSP, GBD = 21.0, 18                            # final square: spacing, bead diameter
GX0, GY0 = CX - 31 * GSP / 2 - 28, 474.0
TRACER = 0b0101001101                          # five rights: lands in the middle bin
assert bin(TRACER).count("1") == 5
COUNTS = [math.comb(ROWS, k) for k in range(ROWS + 1)]
assert sum(COUNTS) == NP and COUNTS[5] == 252 and sorted(bin(p).count("1") for p in range(NP)) == sorted(
    k for k in range(11) for _ in range(COUNTS[k]))


def pin(r, j):
    return CX + (j - r / 2) * DX, Y0 + r * DY


def bin_x(k):
    return CX + (k - 5) * DX


def slot(k, m):
    return bin_x(k) + (m % BPR - (BPR - 1) / 2) * BD, FLOOR - BD / 2 - (m // BPR) * BD


def bits(p):
    return [(p >> r) & 1 for r in range(ROWS)]


class Marble:
    """one bead: path p, released at t0, tau s per row, resting slot m in its bin"""
    __slots__ = ("p", "t0", "tau", "k", "m", "keys", "t_land", "y_rest")

    def __init__(self, p, t0, tau, m):
        self.p, self.t0, self.tau, self.k, self.m = p, t0, tau, bin(p).count("1"), m
        b = bits(p)
        j, keys = 0, [(CX, Y0 - 34)]
        for r in range(ROWS):
            keys.append((pin(r, j)[0], pin(r, j)[1] - 13))
            j += b[r]
        keys.append((bin_x(self.k), Y0 + ROWS * DY - 13))
        self.keys = keys
        self.y_rest = slot(self.k, m)[1]
        fall = math.sqrt(2 * max(1.0, self.y_rest - keys[-1][1]) / GRAV)
        self.t_land = t0 + tau * (ROWS + 1) + fall

    def pos(self, t):
        """None before release; (x, y, landed)"""
        u = (t - self.t0) / self.tau
        if u < 0:
            return None
        n = len(self.keys) - 1
        if u < n:
            i = int(u)
            s = u - i
            (xa, ya), (xb, yb) = self.keys[i], self.keys[i + 1]
            hop = 0 if i == 0 else 9.0
            return xa + (xb - xa) * s, ya + (yb - ya) * s * s - hop * math.sin(math.pi * s), False
        tf = t - self.t0 - n * self.tau
        x0, y0 = self.keys[-1]
        sx = slot(self.k, self.m)[0]
        y = y0 + .5 * GRAV * tf * tf
        if y >= self.y_rest:
            return sx, self.y_rest, True
        kx = min(1.0, tf / max(1e-3, math.sqrt(2 * (self.y_rest - y0) / GRAV)))
        return x0 + (sx - x0) * kx, y, False


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Why does a random marble drop build a bell curve?",
                show="Why does a *random* marble drop build a *bell curve?*"),
         R.Beat(say="Ten rows of pins: one thousand and twenty-four paths.", show="Ten rows of pins: *1,024 paths.*"),
         R.Beat(say="Send each path once: the middle bin holds two hundred fifty-two.",
                show="Send each path *once:* the middle bin holds *252.*"),
         R.Beat(say="More paths reach the middle. Each pin adds up the two pins above it.",
                show="*More paths* reach the middle. Each pin *adds up* the two pins above it."),
         R.Beat(say="So a random marble lands there about one time in four.",
                show="So a random marble lands there about *1 time in 4.*"),
         R.Beat(say="Send this to someone who loves probability.", show="Send this to someone who loves probability.")]


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["open"] = q[1] - .05
    T["tracer"] = q[1] - .1
    T["fan"] = max(word_t(tl, 1, "1,0") - .15, T["tracer"] + TAU_TR * (ROWS + 1) + .1)
    T["stream0"] = q[2] + .05
    T["stream1"] = max(T["stream0"] + 1.6, q[3] - 1.25)
    T["rows"] = q[3] + .1
    T["pulse"] = T["rows"] + .14 * ROWS + .05
    T["fly"] = q[4] - .15
    T["flyd"] = 1.3
    T["cta"] = q[5]
    assert T["fan"] > T["tracer"] + TAU_TR * (ROWS + 1), (T["fan"], T["tracer"])
    return T


# ---------------------------------------------------------------- the marbles (authoritative, built once)
TT = [None]


@functools.lru_cache(2)
def marbles(key):
    T = TT[0]
    rng = np.random.default_rng(805)
    # act 1: random marbles (fair bounces) already falling at frame 0; all rest before the floors open
    rnd, fill = [], [0] * 11
    n1 = 400
    rel = np.sort(rng.uniform(-2.6, T["open"] - 1.05, n1))
    for t0 in rel:
        p = int(rng.integers(0, NP))
        k = bin(p).count("1")
        rnd.append(Marble(p, float(t0), TAU, fill[k]))
        fill[k] += 1
    # act 3: every path exactly once, in a shuffled order
    order = rng.permutation(NP)
    rel = np.linspace(T["stream0"], T["stream1"], NP)
    exact, fill = [], [0] * 11
    for p, t0 in zip(order, rel):
        k = bin(int(p)).count("1")
        exact.append(Marble(int(p), float(t0), TAU, fill[k]))
        fill[k] += 1
    assert fill == COUNTS
    tracer = Marble(TRACER, T["tracer"], TAU_TR, 0)
    # final square: gold = the middle bin's 252 (rows 0-7, row-major), then the others bin by bin
    gold = [m for m in exact if m.k == 5]
    rest = sorted((m for m in exact if m.k != 5), key=lambda m: (m.k, m.m))
    seat = {}
    for i, m in enumerate(sorted(gold, key=lambda m: m.m)):
        seat[id(m)] = i
    for i, m in enumerate(rest):
        seat[id(m)] = 252 + i
    assert len(seat) == NP and max(seat.values()) == NP - 1 and len(set(seat.values())) == NP
    comets = [Marble(int(rng.integers(0, NP)), float(t0), .075, 0)
              for t0 in np.linspace(T["fan"] + .45, T["stream0"] - .3, 48)]
    return dict(rnd=rnd, exact=exact, tracer=tracer, seat=seat, comets=comets)


FLYK = .5                                      # flight time of one bead into the square


def seat_delay(s):
    """gold seats 0..251 pour first (0..0.36 s), then the other 772 (0.42..0.72 s), in seat order"""
    return s / 251 * .36 if s < 252 else .42 + (s - 252) / 771 * .3


def gold_done(T):
    return T["fly"] + seat_delay(251) + FLYK


def seat_xy(s):
    return GX0 + (s % 32) * GSP, GY0 + (s // 32) * GSP


# ---------------------------------------------------------------- art
@functools.lru_cache(1)
def cabinet():
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-(((xx - 520) / 700) ** 2 + ((yy - 760) / 820) ** 2))
    base = np.array((38, 16, 40), np.float32)
    img = base * (.35 + 1.05 * lamp)[..., None]
    # lacquer: long soft streaks of sheen on a diagonal, plus a faint brushed grain
    d = (xx * .8 + yy * .6)
    streak = .5 + .5 * np.sin(d / 140 + 2.2 * np.sin(d / 520))
    img += np.array((40, 22, 46), np.float32) * (streak ** 6 * lamp)[..., None]
    raw = rng.standard_normal((H, W)).astype(np.float32)
    brush = cv2.GaussianBlur(raw, (0, 0), sigmaX=9, sigmaY=.7)
    img += (brush / (np.abs(brush).max() + 1e-6) * 9)[..., None]
    img += np.array((70, 40, 14), np.float32) * (lamp ** 4)[..., None]
    # an etched border line of the playfield
    out = np.clip(img, 0, 255).astype(np.uint8)
    G.rrect(out, (60, 418, 1020, 1446), 34, (30, 12, 32))
    inner = np.clip(img, 0, 255).astype(np.uint8)
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (70, 428), (1010, 1436), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 3)[..., None].astype(np.float32) / 255
    out = (out * (1 - m) + inner * m).astype(np.uint8)
    return out


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .40 * np.hypot((xx - 540) / 820, (yy - 900) / 1150) ** 2, .45, 1.0)
    return v.astype(np.float32)


@functools.lru_cache(8)
def bead(d, gold=False):
    r = max(2, int(round(d / 2)))
    if gold:
        return G.sphere(r, (226, 164, 52), spec=.6, shine=30, rim=.3, rim_col=(255, 226, 150), ambient=.3)
    return G.sphere(r, (120, 186, 214), spec=.7, shine=34, rim=.35, rim_col=(220, 246, 255), ambient=.28)


@functools.lru_cache(2)
def chrome_pin(r=8):
    return G.sphere(r, (196, 202, 216), spec=.9, shine=40, rim=.4, rim_col=(255, 250, 255), ambient=.45)


def draw_walls(img, light, a=1.0):
    if a <= .01:
        return
    lay = img.copy()
    for k in range(12):
        x = CX + (k - 5.5) * DX
        top = Y0 + ROWS * DY + 6
        G.rrect(lay, (x - 3, top, x + 3, FLOOR + 4), 3, (178, 196, 214))
        G.line(lay, (x - 1, top + 4), (x - 1, FLOOR), (240, 248, 255), 1)
    img[:] = G.mix(img, lay, .55 * a)


def draw_floor(img, open_k, a=1.0):
    """chrome bin floors; open_k in 0..1 slides each floor's two halves into the walls"""
    if a <= .01:
        return
    lay = img.copy()
    for k in range(11):
        x = bin_x(k)
        half = (DX / 2 - 4) * (1 - open_k)
        if half > 1:
            G.rrect(lay, (x - DX / 2 + 4, FLOOR, x - DX / 2 + 4 + half, FLOOR + 8), 3, (200, 206, 216))
            G.rrect(lay, (x + DX / 2 - 4 - half, FLOOR, x + DX / 2 - 4, FLOOR + 8), 3, (200, 206, 216))
    img[:] = G.mix(img, lay, a)


def draw_base(img, a=1.0):
    """the lacquer counter strip under the bins (beads that fall through the open floors vanish behind it)"""
    if a <= .01:
        return
    lay = img.copy()
    G.rrect(lay, (78, FLOOR + 9, 1002, FLOOR + 46), 12, (26, 10, 28))
    img[:] = G.mix(img, lay, a)


def tile_alpha(t, T, r):
    return M.prog(t, T["rows"] + .14 * r, .22, M.CONTROL)


def draw_pins(img, light, t, T, a=1.0):
    sp = chrome_pin()
    for r in range(ROWS):
        kt = tile_alpha(t, T, r)
        for j in range(r + 1):
            x, y = pin(r, j)
            if kt < 1:
                G.shadow(img, x + 2, y + 4, 9, 6, .5 * a * (1 - kt), .6)
                G.over_center(img, sp, x, y, a * (1 - kt))
                G.circle(light, (x, y), 7, tuple(int(c * .18 * a * (1 - kt)) for c in CHROME))
            if kt > 0:
                v = math.comb(r, j)
                s = f"{v}"
                w = max(40, Ty.measure(s, 31, 900)[0] + 14) * (.6 + .4 * kt)
                lay = img.copy()
                G.rrect(lay, (x - w / 2, y - 19 * (.6 + .4 * kt), x + w / 2, y + 19 * (.6 + .4 * kt)), 9, (52, 24, 18))
                img[:] = G.mix(img, lay, .9 * kt * a)
                G.circle(light, (x, y), 8, tuple(int(c * .12 * kt * a) for c in GOLD))
                Ty.put(img, s, x, y + 1, 31 * (.7 + .3 * kt), 900, (252, 214, 120), "mm", kt * a)
    # the adding rule flashes as each row arrives: thin gold strokes from the two parents
    for r in range(1, ROWS):
        k = M.prog(t, T["rows"] + .14 * r - .05, .12) * (1 - M.prog(t, T["rows"] + .14 * r + .3, .25))
        if k <= .02 or a < .5:
            continue
        for j in range(r + 1):
            cx_, cy_ = pin(r, j)
            for pj in (j - 1, j):
                if 0 <= pj <= r - 1:
                    px_, py_ = pin(r - 1, pj)
                    G.line(light, (px_, py_ + 14), (cx_, cy_ - 14), tuple(int(c * .8 * k) for c in GOLD), 3)


def lattice(img, light, t, T):
    """the 1,024 paths as a lit lattice: each pin-to-pin link as bright as the share of paths that use it"""
    k = M.prog(t, T["fan"], .7, M.CONTROL)
    if k <= 0:
        return
    dim = 1 - .7 * M.prog(t, T["stream0"], .5)
    dim *= 1 - M.prog(t, T["rows"], .4)
    if dim <= .01:
        return
    grow = k * (ROWS + .999)
    for r in range(ROWS):
        if r > grow:
            break
        part = min(1.0, grow - r)
        for j in range(r + 1):
            x0, y0 = pin(r, j)
            share = math.comb(r, j) / 2 ** r                      # share of all paths through pin (r, j)
            for dj in (0, 1):
                x1, y1 = pin(r + 1, j + dj) if r + 1 < ROWS else (bin_x(j + dj), Y0 + ROWS * DY + 20)
                xe, ye = x0 + (x1 - x0) * part, y0 + (y1 - y0) * part
                b = (.25 + .75 * math.sqrt(share)) * dim
                col = tuple(int(c * b) for c in (150, 220, 255))
                G.line(img, (x0, y0), (xe, ye), col, 2)
                G.line(light, (x0, y0), (xe, ye), tuple(int(c * .35) for c in col), 4)


# ---------------------------------------------------------------- frame
def counts_at(t, T):
    ex = marbles(id(T))["exact"]
    c = [0] * 11
    for m in ex:
        if m.t_land <= t:
            c[m.k] += 1
    return c


def released_at(t, T):
    return int(sum(1 for m in marbles(id(T))["exact"] if m.t0 <= t))


def hud_rows(t, T):
    q = T["q"]
    if t < q[1]:
        return [("WHY A BELL?", 62, GOLD, 900), ("random marbles, ten rows of pins", 40, LIGHT, 800)], "q"
    if t < T["fan"]:
        return [("LEFT OR RIGHT, 10 TIMES", 54, IVORY, 900), ("one path, traced", 40, LIGHT, 800)], "a"
    if t < T["stream0"]:
        return [("2^10 = 1,024 PATHS", 58, GOLD, 900), ("2 choices at each of 10 rows", 40, LIGHT, 800)], "b"
    if t < T["rows"]:
        n = released_at(t, T)
        return [(f"PATHS SENT: {n:,} / 1,024", 52, IVORY, 900), ("each path exactly once", 40, GOLD, 800)], "s"
    if t < T["fly"]:
        if t < T["pulse"]:
            return [("ROUTES TO EACH PIN", 56, GOLD, 900), ("add the two above: Pascal's triangle", 38, LIGHT, 800)], "p"
        return [("MORE ROUTES TO THE MIDDLE", 52, GOLD, 900), ("252 routes to the middle, 1 to each edge", 36, IVORY, 800)], "p2"
    return [("MIDDLE: 252 OF 1,024", 56, GOLD, 900), ("24.6%: just under 1 in 4", 42, IVORY, 900)], "f"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 404), 28, (14, 6, 16))
    img[:] = G.mix(img, lay, .86)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


def frame(t, T, tl, end):
    TT[0] = T
    mb = marbles(id(T))
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = cabinet().copy()
    light = np.zeros((H, W, 3), np.uint8)
    st = {}
    kf = M.prog(t, T["fly"], .5)                    # board fades while the beads fly to the square
    board = 1 - kf
    open_k = M.prog(t, T["open"], .16) * (1 - M.prog(t, T["open"] + .75, .2))
    kb = 1 - M.prog(t, T["cta"] - .3, .3)               # the playfield's etched border, gone before the CTA
    if kb > .01:
        G.polyline(img, [(72, 430), (1008, 430), (1008, 1434), (72, 1434)],
                   tuple(int(c * kb) for c in (120, 92, 130)), 2, closed=True)
    draw_walls(img, light, board)
    lattice(img, light, t, T)
    draw_pins(img, light, t, T, board)
    # funnel lip above the first pin
    if board > .01:
        G.polyline(img, [(CX - 40, Y0 - 44), (CX - 12, Y0 - 24)], tuple(int(c * board) for c in CHROME), 4)
        G.polyline(img, [(CX + 40, Y0 - 44), (CX + 12, Y0 - 24)], tuple(int(c * board) for c in CHROME), 4)
    small = bead(int(BD))
    # act 1 random beads; they drop through the open floors at T['open']
    for m in mb["rnd"]:
        p = m.pos(t)
        if p is None:
            continue
        x, y, landed = p
        if t >= T["open"] and m.t_land <= T["open"]:
            y = m.y_rest + .5 * GRAV * max(0.0, t - T["open"] - .04) ** 2
        elif t >= T["open"] and landed:                  # landed after the floors opened: it falls straight through
            y = m.y_rest + .5 * GRAV * (t - m.t_land) ** 2
        if y > FLOOR + 8:
            continue
        G.over_center(img, small, x, y)
    # the tracer and its trail
    tr = mb["tracer"]
    if T["tracer"] <= t < T["stream0"] + .3:
        a_tr = 1 - M.prog(t, T["stream0"], .3)
        pts = [tr.pos(tt) for tt in np.arange(T["tracer"], min(t, tr.t_land) + 1e-6, 1 / 120)]
        pts = [(x, y) for x, y, _ in [p for p in pts if p]]
        if len(pts) > 1:
            G.polyline(img, pts, tuple(int(c * a_tr) for c in GOLD), 4)
            G.polyline(light, pts, tuple(int(c * .5 * a_tr) for c in GOLD), 8)
        p = tr.pos(t)
        if p:
            G.over_center(img, bead(16, True), p[0], p[1], a_tr)
            G.circle(light, (p[0], p[1]), 12, tuple(int(c * .5 * a_tr) for c in GOLD))
    # light runs down sampled paths of the lattice while it waits for the stream (every run is one of the 1,024)
    for c in mb["comets"]:
        if not (c.t0 <= t <= c.t0 + c.tau * (ROWS + 1)):
            continue
        tail = [c.pos(tt) for tt in np.linspace(max(c.t0, t - .14), t, 6)]
        tail = [(x, y) for x, y, _ in [q for q in tail if q]]
        if len(tail) > 1:
            G.polyline(light, tail, (90, 150, 190), 5)
            G.polyline(img, tail, (170, 230, 255), 2)
        q_ = c.pos(t)
        if q_:
            G.circle(light, (q_[0], q_[1]), 9, (120, 190, 230))
            G.circle(img, (q_[0], q_[1]), 4, (235, 250, 255))
    # act 3 onward: the 1,024 beads, every path once; act 5: they fly into the square
    resting = [0] * 11
    if t >= T["stream0"]:
        seat = mb["seat"]
        for m in mb["exact"]:
            p = m.pos(t)
            if p is None:
                continue
            x, y, landed = p
            gold_ = m.k == 5 and t >= T["pulse"]
            if t < T["fly"]:
                if landed:
                    resting[m.k] += 1
                G.over_center(img, bead(int(BD), gold_), x, y)
                continue
            s = seat[id(m)]
            delay = seat_delay(s)
            k = M.prog(t, T["fly"] + delay, FLYK, M.CONTROL)
            gx, gy = seat_xy(s)
            px_, py_ = M.arc((x, y), (gx, gy), k, lift=24)
            d = int(round(BD + (GBD - BD) * k))
            G.over_center(img, bead(d, m.k == 5), px_, py_)
            if k >= 1:
                w = math.sin((gx * .7 + gy - 900 * (t - T["fly"])) / 70)
                wk = M.prog(t, T["fly"] + T["flyd"] - .2, .4)
                if w > .55 and wk > 0:
                    b = (w - .55) / .45 * wk
                    col = GOLD if m.k == 5 else ICE
                    G.circle(light, (gx, gy), 7, tuple(int(c * .26 * b) for c in col))
    draw_floor(img, open_k, board)
    draw_base(img, board)
    st["resting"] = resting
    # counters on the base strip: beads resting in each bin
    if T["stream0"] <= t < T["fly"]:
        ca = 1 - M.prog(t, T["fly"] - .3, .3)
        pk = M.pulse(t, T["pulse"], .5)
        for k in range(11):
            v = resting[k]
            col = GOLD if (k == 5 or pk > 0) and t >= T["pulse"] else IVORY
            Ty.put(img, f"{v}", bin_x(k), FLOOR + 28, 27 * (1 + .18 * pk), 900, col, "mm", ca, tag=f"cnt{k}")
        st["shown"] = resting
    # the final square: quarter line, four empty seats, labels
    kq = M.prog(t, gold_done(T), .3, M.CONTROL)
    if kq > 0:
        y8 = GY0 + 8 * GSP - GSP / 2
        G.dashed(img, (GX0 - 14, y8), (GX0 + 31 * GSP + 14, y8), GOLD, 4, k=kq)
        G.line(light, (GX0 - 14, y8), (GX0 - 14 + (31 * GSP + 28) * kq, y8), (90, 70, 30), 8)
        Ty.put(img, "1/4", GX0 - 26, GY0 + 3.5 * GSP, 36, 900, GOLD, "rm", kq, tag="q14")
        pz = .5 + .5 * math.sin(2 * math.pi * (t - gold_done(T)) / .9)
        for s in range(252, 256):
            gx, gy = seat_xy(s)
            G.ring(img, (gx, gy), GBD / 2 + 1 + 2 * pz, tuple(int(c * kq) for c in GOLD), 2)
            G.circle(light, (gx, gy), 12, tuple(int(c * .35 * kq * pz) for c in GOLD))
    kl = M.prog(t, T["fly"] + T["flyd"] - .1, .35)
    if kl > 0:
        ylab = GY0 + 32 * GSP + 34
        Ty.put(img, "gold: the 252 middle marbles", SX, ylab + 10, 38, 900, GOLD, "mm", kl, tag="f1")
        Ty.put(img, "the top quarter: 256 seats, 252 gold", SX, ylab + 64, 34, 800, IVORY, "mm", kl, tag="f2")
        Ty.put(img, "assumes a fair 50/50 bounce at every pin", SX, ylab + 114, 34, 800, LIGHT, "mm", kl, tag="f3")
    G.glow(img, light, sigma=20, gain=1.0)
    img[:] = (img.astype(np.float32) * vignette()[..., None]).astype(np.uint8)
    hud(img, t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who loves probability."), 1440, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=40, px2=54, gap=60)
    Ty.put(img, "@805scorelab", SX, 1590, 26, 700, (190, 176, 196), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    st = frame.state
    if "shown" in st:
        truth = counts_at(t, T)
        out.append(("bin counters = beads resting in each bin", st["shown"] == truth, True))
        if t >= T["stream1"] + 1.3:
            out.append(("final counts = row 10 of Pascal's triangle", truth == COUNTS, True))
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    if "PATHS SENT" in rows:
        out.append(("paths sent = beads released", f"{released_at(t, T):,} / 1,024" in rows, True))
    return out


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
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


def _tick(f, g):
    t = np.arange(int(.09 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 110)
    return S._norm(x, g).astype(np.float32)


def _rattle(dur, g):
    """many beads on glass: dense random ticks (seeded)"""
    rng = np.random.default_rng(int(dur * 997))
    n = int(dur * S.SR)
    x = np.zeros(n, np.float32)
    for _ in range(int(dur * 160)):
        i = int(rng.integers(0, max(1, n - 5000)))
        tk = _tick(float(rng.uniform(2600, 4200)), float(rng.uniform(.2, .6)))
        x[i:i + len(tk)] += tk[:n - i]
    env = np.minimum(1, np.arange(n) / (.05 * S.SR)) * np.minimum(1, (n - np.arange(n)) / (.15 * S.SR))
    return S._norm(x * env, g).astype(np.float32)


def events(T):
    TT[0] = T
    mb = marbles(id(T))
    ev = []
    for i in range(6):
        reg(f"gb_t{i}", lambda i=i: _tick(2800 + 260 * i, .22))
    reg("gb_drop", lambda: _whoosh(.6, .3, 200, 1600))
    reg("gb_fan", lambda: (S.riser(.8) * .3).astype(np.float32))
    reg("gb_rattle", lambda: _rattle(max(.5, T["stream1"] - T["stream0"] + .9), .45))
    reg("gb_sw", lambda: _whoosh(.9, .3))
    reg("gb_bell", lambda: (S.glass(1568.0, 1.8) * .55).astype(np.float32))
    for i, m in enumerate(mb["rnd"]):
        if 0 <= m.t_land < T["open"] and i % 3 == 0:
            ev.append((f"gb_t{i % 6}", m.t_land))
    ev.append(("gb_drop", T["open"]))
    tr = mb["tracer"]
    for r in range(ROWS):                              # the tracer ticks at each pin, pitch by row
        f = 1046.5 * 2 ** (r / 12 * 2)
        reg(f"gb_p{r}", lambda f=f: (S.glass(f, .5) * .32).astype(np.float32))
        ev.append((f"gb_p{r}", tr.t0 + tr.tau * (r + 1)))
    ev.append(("gb_fan", T["fan"] - .2))
    ev.append(("gb_rattle", T["stream0"] + TAU * (ROWS + 1)))
    for r in range(ROWS):                              # each row of number tiles: a rising glass note
        f = (1046.5, 1174.7, 1318.5, 1568.0, 1760.0, 2093.0, 2349.3, 2637.0, 3136.0, 3520.0)[r]
        reg(f"gb_r{r}", lambda f=f: (S.glass(f, .8) * .3).astype(np.float32))
        ev.append((f"gb_r{r}", T["rows"] + .14 * r))
    ev.append(("gb_sw", T["fly"]))
    reg("gb_slam", lambda: (S.thud() * .8).astype(np.float32))
    ev.append(("gb_slam", gold_done(T)))
    ev.append(("gb_bell", gold_done(T) + .02))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .55


def stills(T, end):
    q = T["q"]
    return [0, .7, q[1] - .1, T["open"] + .3, T["tracer"] + .8, T["fan"] + .4, T["fan"] + .9, T["stream0"] + .8,
            (T["stream0"] + T["stream1"]) / 2, T["stream1"] + 1.1, T["rows"] + .6, T["pulse"] + .2, T["fly"] + .4,
            T["fly"] + .8, T["fly"] + T["flyd"] + .4, T["cta"] - .2, T["cta"] + .6, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["fly"], T["fly"] + 1.6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7811,
                              tests=lambda T: [(0, 3.0), (T["stream0"], T["fly"] + 1.6)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
