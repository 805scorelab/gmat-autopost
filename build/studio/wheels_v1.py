"""805 Score Lab: The Square Wheel (studio-wheels-v1). Pillar B, geometry in motion.

Question: can a square wheel roll smoothly?
Signature mechanism (the mathematics is the spectacle, shown as motion of the objects): a lacquered square wheel with
four enamel edges rolls on a road of brass arches, each arch an upside-down hanging-chain curve y = -cosh x. The
contact point is always straight below the axle, so the axle lamp draws a dead-level line and a glass of tea on the
fork never tilts. Every edge paints the arch it lays down on in its own colour, exactly from end to end: one arch is
exactly one side long.
Second, bigger reveal in a new representation: the wheel shrinks into a road atlas of four lanes (4, 5, 6 and 8 sides,
each on its own road, all axles level); then the octagon lane grows to full size and the road ahead changes: every
zone has more sides and flatter bumps (16, 32, 64), the wheel doubles its sides at each zone boundary, and the last
zone is flat: the circle's road. Bump height = sec(pi / n) - 1 of the radius, shown live.

One authoritative model (inradius r = 1 per world): road_n(x) = -cosh(u), u the offset from the nearest arch top,
half-width L_n = asinh(tan(pi / n)); rotation theta(x) = -2 pi j / n - atan(sinh u); contact point at x straight below
the axle. Drawing, HUD and sound read it; display() checks every frame that the drawn wheel touches its road and never
goes through it. Verified in docs/studio/verification/studio-wheels-v1.md.
Environment: a toymaker's bench at night, teal pegboard wall, walnut, brass, ebony and enamel. All art and sound
procedural and original.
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

ID = "studio-wheels-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT, BRASS = (246, 240, 226), (242, 200, 112), (206, 226, 222), (196, 156, 84)
AY, S1 = 880.0, 200.0            # hero axle height on screen, hero scale (px per unit radius)
AY3, S3 = 860.0, 290.0           # finale wheel
LS = 70.0                        # lane scale
LANE_Y = [590.0, 830.0, 1060.0, 1280.0]
LANE_N = [4, 5, 6, 8]
W1, WL = 2.07, 2.6               # rolling speed (radii per second): hero, lanes
CIRCLE = 0                       # n = 0 means the circle (flat road)


# ---------------------------------------------------------------- the model (inradius 1)
def half_w(n):
    return math.asinh(math.tan(math.pi / n))


def period(n):
    return 2 * half_w(n)


def bump(n):
    return 0.0 if n == CIRCLE else 1 / math.cos(math.pi / n) - 1


class Road:
    """zones [(x0, n, theta0)]: zone k starts at x0 with an arch top (or the flat road) and holds n sides"""

    def __init__(self, n, theta0=0.0):
        self.zones = [(-1e9, n, theta0, 0.0)]          # (start, n, theta at anchor, anchor x = an arch top)

    def add(self, x0, n):
        th = self.theta(x0)
        self.zones.append((x0, n, th, x0))

    def zone(self, x):
        z = self.zones[0]
        for zz in self.zones:
            if x >= zz[0]:
                z = zz
        return z

    def local(self, x):
        _, n, th0, a = self.zone(x)
        if n == CIRCLE:
            return n, None, x - a, th0
        P, L = period(n), half_w(n)
        j = math.floor((x - a + L) / P)
        return n, j, x - a - j * P, th0

    def y(self, x):
        n, j, u, _ = self.local(x)
        return -1.0 if n == CIRCLE else -math.cosh(u)

    def theta(self, x):
        n, j, u, th0 = self.local(x)
        if n == CIRCLE:
            return th0 - u
        return th0 - j * 2 * math.pi / n - math.atan(math.sinh(u))


def rho(phi, n):
    """polygon of inradius 1 with a flat side at the bottom (body frame, y up)"""
    if n == CIRCLE:
        return np.ones_like(phi)
    s = 2 * math.pi / n
    a = np.mod(phi + math.pi / 2 + s / 2, s) - s / 2
    return 1 / np.cos(a)


def mid_angle(phi, n):
    """body angle of the middle of the side that holds body angle phi"""
    if n == CIRCLE:
        return phi
    s = 2 * math.pi / n
    return np.round((phi + math.pi / 2) / s) * s - math.pi / 2


PHI = np.linspace(-math.pi, math.pi, 1441)[:-1]


def outline(n0, n1, k, theta):
    """world points (y up, axle at origin) of a wheel morphing n0 -> n1 by k, rotated by theta"""
    r = rho(PHI, n0) * (1 - k) + rho(PHI, n1) * k
    return np.stack([r * np.cos(PHI + theta), r * np.sin(PHI + theta)], 1)


def min_gap(road, d, n0, n1, k, theta):
    p = outline(n0, n1, k, theta)
    low = p[:, 1] < -0.6
    xs = p[low, 0] + d
    ry = np.array([road.y(x) for x in xs])
    return float((p[low, 1] - ry).min())


# model self-checks (the verification record repeats these by independent methods)
for _n in (4, 5, 6, 8, 16, 32, 64):
    _r = Road(_n)
    for _x in np.linspace(-3, 3, 37):
        _g = min_gap(_r, _x, _n, _n, 0, _r.theta(_x))
        assert -2e-4 < _g < 2e-4, (_n, _x, _g)
_r3 = Road(3)
assert min(min_gap(_r3, x, 3, 3, 0, _r3.theta(x)) for x in np.linspace(-1.3, 1.3, 27)) < -0.05   # triangles crash


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Can a square wheel roll smoothly?", show="Can a *square* wheel roll *smoothly?*"),
         R.Beat(say="On this road, yes. The axle never rises or falls.",
                show="On this road, *yes.* The axle never *rises* or *falls.*"),
         R.Beat(say="Each bump is a hanging chain curve, exactly one side long.",
                show="Each bump is a *hanging chain* curve, exactly *one side* long."),
         R.Beat(say="Five sides, six, or eight: each one has its own road.",
                show="*Five* sides, *six,* or *eight:* each one has its own road."),
         R.Beat(say="More sides, flatter bumps.", show="More sides, *flatter* bumps."),
         R.Beat(say="A circle needs a road that is perfectly flat.", show="A *circle* needs a road that is *perfectly flat.*"),
         R.Beat(say="Send this to an engineer.", show="Send this to an engineer.")]

SEQ = [8, 16, 32, 64, CIRCLE]
PAUSE = .26


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["paint"] = word_t(tl, 2, "one") - .1
    T["unroll0"] = q[2] + .25
    T["lanes"] = q[3] - .25
    T["lanesd"] = .85
    T["merge"] = q[4] - 1.0
    T["merged"] = .7
    T["me"] = T["merge"] + T["merged"]
    m4 = word_t(tl, 5, "circle") - .05
    m1 = T["me"] + .35
    T["morph"] = [m1 + (m4 - m1) * i / 3 for i in range(4)]
    T["cta"] = q[6]
    T["unroll"] = None
    assert T["morph"][1] - T["morph"][0] > PAUSE + .25, T["morph"]
    assert T["lanes"] > T["paint"] + .5, (T["lanes"], T["paint"])
    return T


# ---------------------------------------------------------------- worlds (rolling distance over time)
DT = 1 / 600


@functools.lru_cache(4)
def worlds(key):
    T = TT[0]
    end = T["end"] + .5
    ts = np.arange(0, end, DT)
    out = {}
    # hero square: speed W1, then the lane speed during the lane transition
    sp = np.array([W1 + (WL - W1) * M.prog(t, T["lanes"], T["lanesd"], M.CONTROL) for t in ts])
    d0 = 3 * period(4) + .35
    out[4] = (Road(4), d0 + np.concatenate([[0], np.cumsum(sp[:-1]) * DT]))
    for n, off in ((5, .4), (6, .9), (8, .2)):
        out[n] = (Road(n), off + WL * ts)
    # octagon after the merge: decelerate onto the first zone boundary, then zone by zone
    r8, d8 = out[8]
    d8 = d8.copy()
    me = T["me"]
    i_me = int(me / DT)
    dme = d8[i_me]
    m = T["morph"]
    P8 = period(8)
    b = [math.ceil(max(dme + WL * (m[0] - me) / 2, dme + .3 * P8) / P8) * P8]
    for i in range(3):
        nxt = SEQ[i + 1]
        dur = m[i + 1] - m[i] - PAUSE
        P = period(nxt)
        k = max(1, round(1.25 * dur / P))
        b.append(b[-1] + k * P)
    for i in range(4):
        r8.add(b[i], SEQ[i + 1])
    for idx, t in enumerate(ts):
        if t < me:
            continue
        if t < m[0]:
            x = (t - me) / (m[0] - me)
            d8[idx] = dme + (b[0] - dme) * (1 - (1 - x) ** 2)
            continue
        k = max(i for i in range(4) if t >= m[i])
        if k < 3:
            if t < m[k] + PAUSE:
                d8[idx] = b[k]
            else:
                d8[idx] = b[k] + (b[k + 1] - b[k]) * M.prog(t, m[k] + PAUSE, m[k + 1] - m[k] - PAUSE, M.CONTROL)
        else:
            tt = t - m[3] - PAUSE
            d8[idx] = b[3] if tt < 0 else b[3] + (WL * .8) * (tt * tt / (2 * .6) if tt < .6 else tt - .3)
    out[8] = (r8, d8)
    out["b"] = b
    return out


TT = [None]


def dist(n, t):
    r, d = worlds(id(TT[0]))[n]
    i = min(len(d) - 1, max(0, int(round(t / DT))))
    return r, float(d[i])


def morph_state(t, T):
    """(n0, n1, k) of the octagon world's wheel"""
    m = T["morph"]
    n0 = 8
    for i, tm in enumerate(m):
        if t >= tm + PAUSE:
            n0 = SEQ[i + 1]
        elif t >= tm:
            return SEQ[i], SEQ[i + 1], M.prog(t, tm, PAUSE, M.CONTROL)
    return n0, n0, 0.0


# ---------------------------------------------------------------- art
def hue_col(ang, sat=170, val=238):
    h = int(((ang + math.pi / 2) / (2 * math.pi)) % 1.0 * 180) % 180
    hsv = np.uint8([[[h, sat, val]]])
    r, g, b = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[0, 0]
    return int(r), int(g), int(b)


@functools.lru_cache(1)
def wall():
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(rng.standard_normal((H // 6, W // 6)).astype(np.float32), (0, 0), 2.5), (W, H))
    lamp = np.exp(-(((xx - 560) / 640) ** 2 + ((yy - 700) / 760) ** 2))
    base = np.array((14, 42, 46), np.float32)
    img = base * (.45 + 1.0 * lamp)[..., None] * (1 + .08 * n / (np.abs(n).max() + 1e-6))[..., None]
    img += np.array((48, 34, 14), np.float32) * (lamp ** 3)[..., None]
    img += rng.normal(0, 2.0, (H, W, 1)).astype(np.float32)
    out = np.clip(img, 0, 255).astype(np.uint8)
    # pegboard holes: a dark hole with a lit lower lip
    for y in range(520, 1500, 64):
        for x in range(40, W, 64):
            k = float(np.clip(.35 + 1.0 * lamp[y, x], 0, 1))
            cv2.circle(out, (x, y + 2), 7, tuple(int(c * (1 + .35 * k)) for c in out[y, x].tolist()), -1, cv2.LINE_AA)
            cv2.circle(out, (x, y), 6, (4, 12, 14), -1, cv2.LINE_AA)
    return out


@functools.lru_cache(1)
def walnut():
    """walnut grain, seamless along x (period W) so it can travel with the road"""
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = np.zeros((H, W), np.float32)
    for k in (1, 2, 3, 5, 8):
        ph = cv2.resize(rng.standard_normal((H // 40, 1)).astype(np.float32), (1, H), interpolation=cv2.INTER_CUBIC)
        n += np.sin(2 * np.pi * k * xx / W + 3 * ph) / k
    n /= np.abs(n).max() + 1e-6
    grain = .5 + .5 * np.sin(yy / 5.5 + 7 * n + 2.5 * np.sin(2 * np.pi * 5 * xx / W))
    raw = np.pad(rng.standard_normal((H, W)).astype(np.float32), ((0, 0), (64, 64)), mode="wrap")
    fine = cv2.GaussianBlur(raw, (0, 0), sigmaX=14, sigmaY=.8)[:, 64:64 + W]
    fine /= np.abs(fine).max() + 1e-6
    base = np.array((92, 56, 34), np.float32)
    img = base * (.78 + .28 * grain + .06 * fine)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def bench_light():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return (.5 + .7 * np.exp(-(((xx - 560) / 700) ** 2 + ((yy - 900) / 700) ** 2))).astype(np.float32)


def walnut_at(shift):
    w = np.roll(walnut(), -int(round(shift)) % W, axis=1)
    return (w * bench_light()[..., None]).astype(np.uint8)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .42 * np.hypot((xx - 540) / 820, (yy - 900) / 1150) ** 2, .45, 1.0)
    band = 1 - .38 * np.exp(-((yy - 370) / 150) ** 2) - .42 * np.exp(-((yy - 1500) / 100) ** 2)
    return (v * band).astype(np.float32)


def to_screen(ax, ay, s, d, x, y):
    return ax + s * (x - d), ay - s * y


def draw_road(img, light, road, d, ax, ay, s, wheel_theta_fn, floor_y=None, edge=10, half=None):
    """walnut body from the road curve down, brass inlay on top; left of the axle the inlay carries the colour of the
    side that laid it"""
    lo, hi = (-6, W + 7) if half is None else (max(-6, ax - half), min(W + 7, ax + half))
    if hi - lo < 8:
        return None
    xs = np.arange(lo, hi, 3, dtype=np.float64)
    wx = d + (xs - ax) / s
    ys = np.array([ay - s * road.y(x) for x in wx])
    bottom = floor_y if floor_y is not None else H + 10
    mask = np.zeros((H, W), np.uint8)
    pts = np.concatenate([np.stack([xs, ys], 1), [[xs[-1], bottom], [xs[0], bottom]]])
    cv2.fillPoly(mask, [np.round(pts * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    m = mask[..., None].astype(np.float32) / 255
    # the body is lit from above: darker with depth below the curve
    img[:] = (img * (1 - m) + walnut_at(d * s) * m).astype(np.uint8)
    if floor_y is not None:
        G.line(img, (xs[0], bottom), (xs[-1], bottom), (40, 26, 16), 4)
    curve = np.stack([xs, ys + edge * .5], 1)
    G.polyline(img, curve, (70, 50, 24), edge + 4)
    G.polyline(img, np.stack([xs, ys + edge * .5 - 1], 1), BRASS, edge)
    G.polyline(img, np.stack([xs, ys + 2], 1), (246, 214, 150), 2)
    # paint: arch by arch (or point by point on the flat road) the colour of the side that laid it
    left = xs <= ax
    if left.sum() > 1:
        idx = np.where(left)[0]
        cols = []
        for i in idx:
            th = road.theta(wx[i])
            n, j, u, _ = road.local(wx[i])
            if n != CIRCLE:
                th = road.theta(wx[i] - u)             # the arch's own side: its contact at the arch top
            cols.append(hue_col(-math.pi / 2 - th))
        seg_start = 0
        for k in range(1, len(idx) + 1):
            if k == len(idx) or cols[k] != cols[seg_start]:
                a, b2 = idx[seg_start], idx[min(k, len(idx) - 1)]
                seg = np.stack([xs[a:b2 + 1], ys[a:b2 + 1] + edge * .5 - 1], 1)
                if len(seg) > 1:
                    G.polyline(img, seg, cols[seg_start], edge)
                    G.polyline(light, seg, tuple(int(c * .45) for c in cols[seg_start]), edge + 4)
                seg_start = k
    return ys


def draw_wheel(img, light, ax, ay, s, n0, n1, k, theta, lamp=True):
    p = outline(n0, n1, k, theta)
    sp = np.stack([ax + s * p[:, 0], ay - s * p[:, 1]], 1)
    G.shadow(img, ax, ay + s * 1.02, s * .9, s * .12, .45, .5)
    G.poly(img, sp, (26, 22, 26))
    inner = outline(n0, n1, k, theta) * .9
    G.poly(img, np.stack([ax + s * inner[:, 0], ay - s * inner[:, 1]], 1), (40, 34, 40))
    # enamel edge: each sample coloured by its side's middle
    nn = n1 if k > .5 else n0
    ma = mid_angle(PHI, nn)
    band = outline(n0, n1, k, theta) * (1 - .07)
    bs = np.stack([ax + s * band[:, 0], ay - s * band[:, 1]], 1)
    w = max(4.0, s * .1)
    step = 6
    for i in range(0, len(PHI), step):
        j = (i + step) % len(PHI)
        col = hue_col(float(ma[i + step // 2 if i + step // 2 < len(PHI) else i]))
        G.line(img, bs[i], bs[j], col, w)
    # engraved ring and a brass hub with the axle lamp
    G.ring(img, (ax, ay), s * .55, (70, 60, 66), max(1.5, s * .012))
    for q in range(3):                                   # three spokes turn with the wheel
        a = theta + q * 2 * math.pi / 3 + .3
        G.line(img, (ax + s * .2 * math.cos(a), ay - s * .2 * math.sin(a)),
               (ax + s * .5 * math.cos(a), ay - s * .5 * math.sin(a)), (88, 74, 70), max(2, s * .03))
    G.circle(img, (ax, ay), s * .17, BRASS)
    G.circle(img, (ax, ay), s * .11, (250, 226, 160))
    if lamp:
        G.circle(light, (ax, ay), s * .16, (120, 96, 40))
    return sp


def draw_trail(img, light, ax, ay, s, half=None):
    x0 = 0 if half is None else max(0, ax - half)
    if ax - s * .17 > x0:
        G.line(img, (x0, ay), (ax - s * .17, ay), (250, 220, 140), max(2.0, s * .018))
        G.line(light, (x0, ay), (ax, ay), (90, 70, 26), max(4.0, s * .05))


def draw_tea(img, light, ax, ay, s, k=1.0):
    """fork from the hub to a tray above the wheel, a glass of tea with a level surface; k < 1 retracts it"""
    if k <= .01:
        return
    top = ay - s * (1.414 + .08) * k
    for dx in (-.08, .08):
        G.line(img, (ax + s * dx, ay), (ax + s * dx, top), BRASS, max(3, s * .035))
    G.rrect(img, (ax - s * .32 * k, top - s * .035, ax + s * .32 * k, top + s * .03), 6, (210, 170, 96))
    gw, gh = s * .19 * k, s * .3 * k
    gx0, gy1 = ax - gw / 2, top - s * .035
    glass_poly = [(gx0, gy1 - gh), (gx0 + gw, gy1 - gh), (gx0 + gw * .92, gy1), (gx0 + gw * .08, gy1)]
    lvl = gy1 - gh * .72
    tea = [(gx0 + gw * .02, lvl), (gx0 + gw * .98, lvl), (gx0 + gw * .92, gy1 - 3), (gx0 + gw * .08, gy1 - 3)]
    G.poly(img, tea, (150, 70, 22))
    G.line(img, (gx0 + gw * .02, lvl), (gx0 + gw * .98, lvl), (236, 160, 80), 3)
    G.polyline(img, glass_poly, (230, 236, 236), 3, closed=True)
    G.line(img, (gx0 + gw * .2, gy1 - gh * .9), (gx0 + gw * .24, gy1 - gh * .2), (255, 255, 255), 2)
    G.circle(light, (ax, lvl), gw * .6, (60, 30, 8))


def unroll_time(T):
    """the first moment after T['unroll0'] when the hero square finishes an arch (its corner reaches the valley)"""
    road, d = worlds(id(T))[4]
    P, L = period(4), half_w(4)
    i0 = int(T["unroll0"] / DT)
    j0 = math.floor((d[i0] + L) / P)
    for i in range(i0, len(d)):
        if math.floor((d[i] + L) / P) > j0:
            return i * DT, j0 * P                         # time, centre of the arch just completed
    raise AssertionError


def unroll(img, light, road, d, ax, ay, s):
    """'exactly one side long': the arch the wheel has just rolled over lifts off the road, straightens point by point
    by arc length and lays itself along the very side that rolled it (same colour); then it rides on that side, end
    to end, until the lane act"""
    T = TT[0]
    t = UNROLL_T[0]
    t0, c = T["unroll"], T["unroll_c"]
    k = M.prog(t, t0, .8, M.CONTROL)
    shrink = 1 - M.prog(t, T["lanes"], .35, M.CONTROL)
    if k <= 0 or shrink <= 0:
        return
    L = half_w(4)
    us = np.linspace(-L, L, 120)
    sig = np.sinh(us) + 1                                 # arc length from the arch's left end (0 .. 2)
    pxw = ax + s * (c + us - d)
    pyw = ay + s * np.cosh(us)
    # the side that rolled arch c: in body coordinates the side whose middle touched the arch top
    th_c = road.theta(c)
    th = road.theta(d)
    a = -math.pi / 2 - th_c                              # body angle of that side's middle
    off = 1.0 + .09                                      # just outside the enamel edge
    mx, my = off * math.cos(a), off * math.sin(a)
    tx, ty = -math.sin(a), math.cos(a)                   # along the side (counter-clockwise)
    # arc length 0 (arch left end) meets the side end that touched the arch's left end: the clockwise end (-t)
    bxs_b = mx + (sig - 1) * tx * shrink
    bys_b = my + (sig - 1) * ty * shrink
    cw, sw = math.cos(th), math.sin(th)
    bxw = bxs_b * cw - bys_b * sw
    byw = bxs_b * sw + bys_b * cw
    bxs = ax + s * bxw
    bys = ay - s * byw
    xs_s = pxw + (bxs - pxw) * k
    ys_s = pyw + (bys - pyw) * k
    col = hue_col(a)
    pts = np.stack([xs_s, ys_s], 1)
    G.polyline(img, pts, col, max(6, s * .055))
    G.polyline(light, pts, tuple(int(v * .6) for v in col), max(10, s * .09))
    if k >= 1:                                           # end ticks: the unrolled arch ends exactly at the corners
        for e in (0, -1):
            nx, ny = math.cos(a + th), math.sin(a + th)
            x0, y0 = pts[e]
            G.line(img, (x0 - nx * s * .04, y0 + ny * s * .04), (x0 + nx * s * .09, y0 - ny * s * .09), IVORY, 3)


UNROLL_T = [0.0]
FY, FS = 1362.0, 52.0             # contrast lane: flat road height on screen, scale
HERO_FLOOR = 1205.0


def flat_state(x):
    """square of inradius 1 rolling on a flat road (y = 0): it pivots on a corner. (axle height, rotation)"""
    c = 2 * round(x / 2)
    h = math.sqrt(max(0.0, 2 - (x - c) ** 2))
    return h, math.atan2(h, x - c) - 3 * math.pi / 4 - (math.pi / 2) * (c / 2)


def contrast_lane(img, light, t, T, st):
    ko = M.prog(t, T["lanes"], .6, M.CONTROL)
    if ko >= 1:
        return
    ax = 540 - 1300 * ko
    half = 720
    d = W1 * t + .3
    lo, hi = max(-6, ax - half), min(W + 6, ax + half)
    if hi - lo < 8:
        return
    mask = np.zeros((H, W), np.uint8)
    cv2.rectangle(mask, (int(lo), int(FY)), (int(hi), H), 255, -1)
    m = mask[..., None].astype(np.float32) / 255
    img[:] = (img * (1 - m) + walnut_at(d * FS) * m).astype(np.uint8)
    G.line(img, (lo, FY + 3), (hi, FY + 3), (70, 50, 24), 9)
    G.line(img, (lo, FY + 2), (hi, FY + 2), BRASS, 6)
    xs = np.arange(max(0, lo), ax, 3, dtype=np.float64)
    if len(xs) > 2:
        ys = [FY - FS * flat_state(d + (sx - ax) / FS)[0] for sx in xs]
        pts = np.stack([xs, ys], 1)
        G.polyline(img, pts, (250, 220, 140), 3)
        G.polyline(light, pts, (90, 70, 26), 6)
    h, th = flat_state(d)
    ay = FY - FS * h
    draw_wheel(img, light, ax, ay, FS, 4, 4, 0.0, th, lamp=True)
    p = outline(4, 4, 0.0, th)
    st["checks"].append(("flat", float(p[:, 1].min() + h), 0.0))
    lx = 80 - 1300 * ko
    if lx > 60:
        Ty.put(img, "flat road: axle bounces", lx, HERO_FLOOR + 30, 32, 800, LIGHT, "lm", 1.0, tag="flatlab")


def plaques(img, road, d, ax, ay, s, km):
    """brass plaques on the bench face where each new road zone begins"""
    if km < .6:
        return
    labs = []
    for i, (x0, n, _, _) in enumerate(road.zones[1:]):
        sx = ax + s * (x0 - d)
        if -300 < sx < W + 300:
            yr = ay - s * road.y(x0)
            yl = yr + 62 + 50 * i
            G.line(img, (sx, yr + 8), (sx, yl + 14), (150, 118, 62), 3)
            G.line(img, (sx, yl + 14), (sx + 10, yl + 14), (150, 118, 62), 3)
            labs.append((sx, yl, n))
    for sx, yl, n in labs:
        lab = "flat road" if n == CIRCLE else f"{n} sides"
        wl = Ty.measure(lab, 32, 800)[0]
        right = sx + 16 + wl
        a = min(1, (km - .6) / .4) * float(np.clip((950 - right) / 60, 0, 1)) * float(np.clip((sx - 70) / 40, 0, 1))
        if a > .02:
            lay = img.copy()
            G.rrect(lay, (sx + 8, yl - 21, right + 10, yl + 21), 10, (34, 20, 12))
            img[:] = G.mix(img, lay, .85 * a)
            Ty.put(img, lab, sx + 16, yl, 32, 800, (236, 214, 160), "lm", a, tag=f"zone{n}")


# ---------------------------------------------------------------- HUD
def pct(n):
    b = 100 * bump(n)
    return f"{b:.1f}%" if b >= 1 else f"{b:.2f}%"


def hud_rows(t, T):
    q = T["q"]
    if t < q[1]:
        return [("A SQUARE WHEEL", 60, GOLD, 900), ("can it ride smoothly?", 44, LIGHT, 800)], "q"
    if t < q[2]:
        return [("AXLE HEIGHT: CONSTANT", 54, IVORY, 900), ("the lamp draws a level line", 40, LIGHT, 800)], "a"
    if t < T["lanes"]:
        if t >= T["unroll"] + .5:
            return [("EACH BUMP = ONE SIDE", 56, GOLD, 900), ("unrolled arch 2.000 = side 2.000", 40, GOLD, 900)], "b2"
        return [("EACH BUMP = ONE SIDE", 56, GOLD, 900), ("arch length 2.000 = side 2.000", 40, LIGHT, 800)], "b"
    if t < T["me"]:
        return [("EVERY WHEEL, ITS OWN ROAD", 50, IVORY, 900), ("works from 4 sides up; a triangle hits its road", 36, LIGHT, 800)], "l"
    n0, n1, k = morph_state(t, T)
    n = n1 if k >= .5 else n0
    if n == CIRCLE:
        return [("A CIRCLE", 60, GOLD, 900), ("bump height 0: a flat road", 42, GOLD, 900)], "c"
    return [(f"SIDES: {n}", 60, IVORY, 900), (f"bump height: {pct(n)} of radius", 40, LIGHT, 800)], f"n{n}"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 476), 28, (6, 18, 20))
    img[:] = G.mix(img, lay, .84)
    y = 326
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 12 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .9 + 50
    hud.state = rows


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    TT[0] = T
    UNROLL_T[0] = t
    if T.get("unroll") is None:
        T["unroll"], T["unroll_c"] = unroll_time(T)
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = wall().copy()
    light = np.zeros((H, W, 3), np.uint8)
    st = {"checks": []}
    kl = M.prog(t, T["lanes"], T["lanesd"], M.CONTROL)
    km = M.prog(t, T["merge"], T["merged"], M.CONTROL)

    def world(n, ax, ay, s, floor=None, tea=0.0, morph=False, half=None):
        road, d = dist(n, t)
        if morph:
            n0, n1, k = morph_state(t, T)
        else:
            n0 = n1 = n
            k = 0.0
        th = road.theta(d)
        if ax < -2 * s or ax > W + 2 * s:
            return
        draw_road(img, light, road, d, ax, ay, s, None, floor_y=floor, edge=max(6, s * .05), half=half)
        draw_trail(img, light, ax, ay, s, half)
        draw_wheel(img, light, ax, ay, s, n0, n1, k, th)
        draw_tea(img, light, ax, ay, s, tea)
        if n == 4:
            unroll(img, light, road, d, ax, ay, s)
        if morph:
            plaques(img, road, d, ax, ay, s, km)
        g = min_gap(road, d, n0, n1, k, th)
        st["checks"].append((n, g, k))

    contrast_lane(img, light, t, T, st)
    if t < T["lanes"] + T["lanesd"] and km <= 0:
        # hero square shrinking into lane 1; lanes 2-4 slide in from the right
        s = S1 + (LS - S1) * kl
        ay = AY + (LANE_Y[0] - AY) * kl
        fl = max((LANE_Y[0] + LS * 1.414 + 22) + (HERO_FLOOR - (LANE_Y[0] + LS * 1.414 + 22)) * (1 - kl) ** 3, ay + s * 1.414 + 22)
        if kl > 0:
            for i in (3, 2, 1):
                ki = M.prog(t, T["lanes"] + .1 * i, T["lanesd"] - .1 * i, M.CONTROL)
                if ki > 0:
                    n = LANE_N[i]
                    world(n, 540 + 1150 * (1 - ki), LANE_Y[i], LS, floor=LANE_Y[i] + LS / math.cos(math.pi / n) + 22, half=720)
        world(4, 540, ay, s, floor=fl, tea=1 - M.prog(t, T["lanes"], .45))
    elif km <= 0:
        for i in (3, 2, 1, 0):
            n = LANE_N[i]
            world(n, 540, LANE_Y[i], LS, floor=LANE_Y[i] + LS / math.cos(math.pi / n) + 22)
    else:
        # lanes 1-3 slide out left; the octagon lane grows into the hero position
        s = LS + (S3 - LS) * km
        ay = LANE_Y[3] + (AY3 - LANE_Y[3]) * km
        f0 = LANE_Y[3] + LS / math.cos(math.pi / 8) + 22
        world(8, 540, ay, s, floor=f0 + (H + 10 - f0) * km if km < 1 else None, morph=True)
        if km < 1:
            for i in (2, 1, 0):
                ki = M.prog(t, T["merge"] + .07 * (2 - i), T["merged"] - .14, M.CONTROL)
                n = LANE_N[i]
                world(n, 540 - 1300 * ki, LANE_Y[i], LS, floor=LANE_Y[i] + LS / math.cos(math.pi / n) + 22, half=720)
    # lane labels
    if kl > 0 and km < 1:
        for i in range(4):
            land = T["lanes"] + T["lanesd"] - .05 + .06 * i
            ki = M.prog(t, land, .25)
            ko = M.prog(t, T["merge"] + .07 * (2 - i), T["merged"] - .14, M.CONTROL) if i < 3 else km
            x = 80 - 1300 * ko
            ae = (min(ki, 1 - ko) if i == 3 else ki) * float(np.clip((x - 66) / 30, 0, 1))
            if ae > .02:
                Ty.put(img, f"{LANE_N[i]} sides", x, (LANE_Y[i] - 92 if i else LANE_Y[0] - 70) + 14 * (1 - ki), 34, 800,
                       IVORY, "lm", ae, tag=f"lane{i}")
    G.glow(img, light, sigma=22, gain=1.0)
    img[:] = (img.astype(np.float32) * vignette()[..., None]).astype(np.uint8)
    hud(img, t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to", "an engineer."), 1405, t, T["cta"], ink=IVORY, accent=GOLD, px1=42, px2=58, gap=68)
    Ty.put(img, "@805scorelab", SX, 1572, 26, 700, (170, 190, 190), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    for n, g, k in frame.state.get("checks", []):
        out.append((f"wheel {n} never goes through its road", g > -3e-3, True))
        if k == 0:
            out.append((f"wheel {n} touches its road", g < 3e-3, True))
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    if "SIDES:" in rows:
        n0, n1, k = morph_state(t, T)
        n = n1 if k >= .5 else n0
        out.append(("bump shown = sec(pi/n) - 1", f"{pct(n)} of radius" in rows, True))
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


def _bell(f=2093.0, g=.7):
    a = S.glass(f, 1.8)
    b = S.glass(f * 1.5, 1.2)
    n = min(len(a), len(b))
    x = a.copy()
    x[:n] += .5 * b[:n]
    return S._norm(x, g)


def junctions(n, T, t0, t1, every=1):
    """times the wheel of world n tips over a corner (the contact crosses an arch end)"""
    road, d = worlds(id(T))[n]
    ev, last = [], None
    for i in range(int(t0 / DT), min(len(d), int(t1 / DT))):
        nn, j, u, _ = road.local(float(d[i]))
        key = (nn, j)
        if last is not None and key != last and j is not None and last[1] is not None and key[0] == last[0]:
            ev.append(i * DT)
        last = key
    return ev[::every]


def events(T):
    TT[0] = T
    ev = []
    reg("wh_tock", lambda: (S.wood(330.0) * .5).astype(np.float32))
    reg("wh_tock2", lambda: (S.wood(440.0) * .22).astype(np.float32))
    reg("wh_tock3", lambda: (S.wood(520.0) * .3).astype(np.float32))
    reg("wh_paint", lambda: (S.glass(1318.5, 1.2) * .35).astype(np.float32))
    reg("wh_sw", lambda: _whoosh(.8, .25))
    reg("wh_sw2", lambda: _whoosh(.7, .25, 200, 1800))
    reg("wh_bell", lambda: _bell(2093.0, .7))
    reg("wh_rise", lambda: (S.riser(1.0) * .35).astype(np.float32))
    for tt in junctions(4, T, 0, T["lanes"] + T["lanesd"]):
        ev.append(("wh_tock", tt))
    for tt in junctions(8, T, T["lanes"] + T["lanesd"], T["merge"]):
        ev.append(("wh_tock2", tt))
    for tt in junctions(8, T, T["me"], T["morph"][3]):
        ev.append(("wh_tock3", tt))
    ev.append(("wh_paint", T["paint"]))
    ev.append(("wh_sw", T["lanes"]))
    ev.append(("wh_sw2", T["merge"]))
    for i, tm in enumerate(T["morph"][:3]):
        f = (1568.0, 1760.0, 1975.5)[i]
        reg(f"wh_m{i}", lambda f=f: (S.glass(f, 1.2) * .6).astype(np.float32))
        ev.append((f"wh_m{i}", tm))
    ev.append(("wh_rise", T["morph"][3] - .9))
    ev.append(("wh_bell", T["morph"][3] + PAUSE))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .55


def stills(T, end):
    q, m = T["q"], T["morph"]
    return [0, .6, q[1] + .4, q[2] + .3, T["paint"] + .5, T["lanes"] - .2, T["lanes"] + .4, T["lanes"] + T["lanesd"] + .3,
            T["merge"] - .1, T["merge"] + .35, m[0] + .1, m[1] + .3, m[2] + .5, m[3] + .15, m[3] + .6, T["cta"] - .2,
            T["cta"] + .6, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["morph"][3], T["morph"][3] + 1.0, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7701,
                              tests=lambda T: [(0, 3.0), (T["lanes"] - .3, T["morph"][3] + 1.0)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
