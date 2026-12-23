"""805 Score Lab: Matches That Find Pi (studio-buffon-v1). Pillar C, probability: Buffon's needle with the ring proof.

Question/promise: throw matches on a wooden floor whose boards are exactly one match wide; count the matches that cross
a seam. Twice the throws divided by the crossings tends to pi. In this film: 100,000 throws, a fixed seed (805, chosen
before any run), estimate 3.1368 -> "3.14".
Signature (the mathematics is the spectacle): pi match-lengths line up and bend into a ring one board wide. Wherever the
ring lands it cuts the seams at exactly two points. Expected cuts are proportional to length (linearity of
expectation, Barbier 1860), so pi match-lengths -> 2 cuts and one match -> 2/pi cuts on average.

One authoritative model: throw i has offset u_i in [0, 1) inside its board, angle phi_i in [0, pi), landing time t_i and
a board/row drawn uniformly from the boards in view at t_i. It crosses iff min(u, 1 - u) <= |cos phi| / 2. Counters,
the estimate, the drawn matches, the sparks and the sounds all read the same arrays. Environment: a dark smoked-oak
plank floor in warm low light; pale matches with red heads; crossing matches lit gold. All art is procedural.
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

ID = "studio-buffon-v1"
W, H = G.W, G.H
SX, SY = 540.0, 1000.0                      # screen point of the camera centre
WX = 0.5                                    # camera centre in world x (middle of board 0); world y 0
IVORY, GOLD, EMBER, STEEL_T = (246, 240, 226), (240, 196, 112), (255, 214, 140), (196, 184, 170)
WOOD, WOOD_LIT, HEAD, HEAD_LIT = (222, 190, 140), (255, 208, 120), (158, 34, 30), (214, 58, 36)

# ---------------------------------------------------------------- the model (seed fixed before any run)
N = 100_000
SEED = 805
_rng = np.random.default_rng(SEED)
U = _rng.random(N)                           # offset of the match centre inside its board (seams at integers)
PHI = _rng.random(N) * math.pi               # angle to the seams' normal axis (x axis)
HALF = 0.5 * np.abs(np.cos(PHI))             # half the match's extent across the boards (length 1)
CROSS = (U <= HALF) | (U >= 1 - HALF)
CUM = np.cumsum(CROSS)
EST = 2 * N / CUM[-1]
assert CUM[-1] == 63759 and f"{EST:.2f}" == "3.14", (CUM[-1], EST)
_pos = np.random.default_rng(SEED + 1)       # positions (board, row) are a separate stream: they never decide a cross
PB = _pos.random(N)
PY = _pos.random(N)
HEADSIDE = _pos.random(N) < .5
N1 = 30                                      # throws shown one at a time before the flood

# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Throw matches on a floor, and they find pi.",
                show="Throw matches on a floor, and they find *π.*", think=.08),
         R.Beat(say="Count the ones that cross a line.", show="Count the ones that *cross a line.*", think=.1),
         R.Beat(say="Twice the throws, over the crossings: three point one four.",
                show="Twice the throws, over the crossings: *three point one four.*", think=.12),
         R.Beat(say="Why? Bend pi matches into a ring, one board wide.",
                show="Why? Bend *π matches* into a ring, one board wide.", think=0),
         R.Beat(say="It always cuts the lines twice, so one match: two over pi.",
                show="It always cuts the lines *twice,* so one match: *2 over π.*", think=.28),
         R.Beat(say="Send this to someone who thinks pi is just circles.",
                show="Send this to someone who thinks π is just circles.")]


def times(tl):
    q = [b["start"] for b in tl]
    e = [b["end"] for b in tl]
    T = {"q": q, "e": e}
    T["F0"] = q[2] - .05                                     # flood
    T["F1"] = word_t(tl, 2, "three") - .02                   # the 100,000th throw lands as "three" is said
    T["P1"] = T["F1"] + .3                                   # pull-back ends
    T["Z0"] = min(q[3] - .34, T["F1"] + .62)                                     # dive back to one board
    T["Z1"] = T["Z0"] + .8
    T["L0"] = T["Z0"] + .45                                  # pi match-lengths line up
    T["L1"] = word_t(tl, 3, "ring") + .05
    T["B0"] = T["L1"] + .05                                  # bend into the ring
    T["B1"] = max(T["B0"] + .9, word_t(tl, 3, "wide") + .1)
    T["R0"] = q[4] - .12                                     # the ring slides across a seam, then lands twice
    T["R1"] = T["R0"] + .8
    T["D1"] = T["R1"] + .02
    T["DX"] = word_t(tl, 4, "so") - .12                      # derivation
    T["D2"] = T["DX"] + .15
    T["cta"] = q[5]
    T["S0"] = T["DX"] + .05                                  # the ring splits into its pieces; cuts stay with them
    T["S1"] = T["S0"] + .7
    T["E0"] = T["S0"]
    return T


# ---------------------------------------------------------------- camera (one authoritative function)
PPU0, PPU_A, PPU_F, PPU_R, PPU_E = 236.0, 200.0, 6.6, 255.0, 400.0


def cam(t, T):
    """pixels per world unit and centre (world) at time t"""
    if t < T["F0"]:
        return PPU0 * (PPU_A / PPU0) ** M.prog(t, 0, T["F0"], M.NATURAL), WX, 0.0
    if t < T["Z0"]:
        k = M.prog(t, T["F0"], T["P1"] - T["F0"], (0.55, 0, 0.45, 1))
        return PPU_A * (PPU_F / PPU_A) ** k, WX, 0.0
    if t < T["B1"] - .25:
        k = M.prog(t, T["Z0"], T["Z1"] - T["Z0"], M.CONTROL)
        push = (PPU_R / 232.0) ** M.prog(t, T["Z1"] - .3, T["B1"] - .25 - (T["Z1"] - .3), M.LINEAR)
        return PPU_F * (232.0 / PPU_F) ** k * push, WX, 0.0
    k = M.prog(t, T["B1"] - .25, .75, M.CONTROL)                # close in on the ring once it is closed
    drift = 1 + .045 * max(0.0, t - T["S0"])                     # slow push to the end
    return PPU_R * (PPU_E / PPU_R) ** k * drift, WX, 0.0


def flood_n(t, T):
    """throws landed by time t during the flood: exponential in time (uniform on a log axis)"""
    k = M.prog(t, T["F0"], T["F1"] - T["F0"], (0.3, 0, 0.7, 1))
    return int(round(N1 * (N / N1) ** k)) if k < 1 else N


@functools.lru_cache(1)
def schedule(key):
    """landing time and world position of every throw (positions uniform over the boards in view at landing)"""
    T = schedule.T
    tl = np.zeros(N)
    t1 = [.2, .34, .5] + [.62 + (T["F0"] - .9) * (i / (N1 - 4)) ** .78 for i in range(N1 - 3)]
    tl[:N1] = t1
    ts = np.arange(int(T["F0"] * 30), int(T["F1"] * 30) + 2) / 30.0
    prev = N1
    for t in ts:
        n = flood_n(t, T)
        if n > prev:
            tl[prev:n] = t
            prev = n
    assert prev == N
    X, Y = np.zeros(N), np.zeros(N)
    for i in range(N):
        if i and tl[i] == tl[i - 1] and i >= N1:
            ppu = last
        else:
            ppu = cam(tl[i] - (.36 if i < N1 else 0), T)[0]
            last = ppu
        xm, xM = WX - 560 / ppu, WX + 560 / ppu
        ym, yM = (210 - SY) / ppu, (1730 - SY) / ppu
        if i < N1:
            xm, xM = WX - 430 / ppu, WX + 430 / ppu
            ym, yM = (690 - SY) / ppu, (1330 - SY) / ppu
        b0, b1 = math.floor(xm), math.ceil(xM) - 1
        X[i] = b0 + math.floor(PB[i] * (b1 - b0 + 1)) + U[i]
        Y[i] = ym + PY[i] * (yM - ym)
    return tl, X, Y


def landed(t, tl):
    return int(np.searchsorted(tl, t + 1e-9, side="right"))


# ---------------------------------------------------------------- the floor (procedural smoked oak, mip levels)
LEVELS = [236.0, 118.0, 59.0, 29.5, 14.75, 7.375]
LW, LH, LCX, LCY = 2160, 4040, 1080, 2020                 # level canvas; world (WX, 0) at (LCX, LCY)


def _hash(a, b=0, s=0):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


def floor_level(L):
    return np.concatenate([_floor_rows(L, r, min(LH, r + 505)) for r in range(0, LH, 505)], 0)


def _floor_rows(L, r0, r1):
    yy, xx = np.mgrid[r0:r1, 0:LW].astype(np.float64)
    X = WX + (xx - LCX) / L
    Y = (yy - LCY) / L
    i = np.floor(X)
    fx = X - i
    plen = 3.2 + 3.4 * _hash(i, 0, 1)
    off = _hash(i, 0, 2) * plen
    n = np.floor((Y + off) / plen)
    fy = (Y + off) / plen - n
    tone = _hash(i, n, 3)
    tone2 = _hash(i, n, 4)
    base = np.stack([62 + 34 * tone, 40 + 24 * tone, 26 + 14 * tone], -1) * (0.92 + 0.16 * tone2)[..., None]
    ph = _hash(i, n, 5) * 6.28
    f1 = 16 + 9 * _hash(i, n, 6)
    a1 = np.clip((L / f1 - 2.0) / 4.0, 0, 1) * 0.13
    g = np.sin(2 * np.pi * (fx * f1 + 0.55 * np.sin(Y * 0.31 + ph) + 0.2 * np.sin(Y * 1.17 + ph * 1.7)))
    g2 = np.sin(2 * np.pi * (fx * 47 + 0.3 * np.sin(Y * 0.9 + ph * 2.3))) * np.clip((L / 47 - 2.0) / 4.0, 0, 1) * .06
    fig = np.sin(2 * np.pi * (fx * 2.6 + 0.7 * np.sin(Y * 0.22 + ph * .7))) * 0.07
    pores = (_hash(np.floor(X * 60), np.floor(Y * 9), 7) > .93) * np.clip((L - 90) / 80, 0, 1) * -.10
    v = 1 + a1 * g + g2 + fig + pores
    # seams between boards (the lines) and fainter end joints, antialiased by coverage
    ds = np.minimum(fx, 1 - fx) * L
    w = 0.02 * L
    cov = np.clip(w / 2 + .5 - ds, 0, 1) * min(1.0, w)
    dj = np.minimum(fy, 1 - fy) * plen * L
    wj = 0.012 * L
    covj = np.clip(wj / 2 + .5 - dj, 0, 1) * min(1.0, wj) * .12
    edge = np.exp(-fx * L / max(1.0, .035 * L)) * .16 * min(1.0, L / 40)     # lit bevel on the left edge
    shade = np.exp(-(1 - fx) * L / max(1.0, .03 * L)) * .22 * min(1.0, L / 40)
    v = v * (1 + edge - shade)
    col = base * v[..., None]
    col = col * (1 - .88 * np.maximum(cov, covj))[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


class Floor:
    """clean levels, baked levels (matches drawn in), glow levels (light of the crossing matches)"""

    def __init__(self):
        cache = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        cache.mkdir(parents=True, exist_ok=True)
        self.clean = []
        for k, L in enumerate(LEVELS):
            p = cache / f"floor_L{k}.npy"
            if p.exists():
                a = np.load(p)
            else:
                a = floor_level(L)
                np.save(p, a)
            self.clean.append(a)
        self.reset()

    def reset(self):
        self.baked = [a.copy() for a in self.clean]
        self.glow = [np.zeros_like(a) for a in self.clean]
        self.n = 0

    def bake_to(self, n, X, Y):
        if n < self.n:
            self.reset()
        idx = np.arange(self.n, n)
        if len(idx):
            for k, L in enumerate(LEVELS):
                draw_matches(self.baked[k], self.glow[k], idx, X, Y, L, LCX - WX * L, LCY)
        self.n = n


def match_geom(i, X, Y):
    """centre, unit direction, head end of throw i (world)"""
    c, s = math.cos(PHI[i]), math.sin(PHI[i])
    d = np.array([c, s])
    return np.array([X[i], Y[i]]), d, (1 if HEADSIDE[i] else -1)


def cross_point(i, X, Y):
    if not CROSS[i]:
        return None
    xc = X[i]
    seam = math.floor(xc) if U[i] <= HALF[i] else math.floor(xc) + 1
    c = math.cos(PHI[i])
    tpar = (seam - xc) / c if abs(c) > 1e-9 else 0.0
    return np.array([seam, Y[i] + tpar * math.sin(PHI[i])])


def draw_match(img, cen, d, head, L, ox, oy, lit, alpha=1.0, glow=None, lift=0.0, spark=None, shadow=True):
    """one match drawn at scale L px per unit onto img (screen or level canvas); lift raises it off the floor"""
    p = lambda w: (ox + w[0] * L, oy + w[1] * L)
    nrm = np.array([-d[1], d[0]])
    a, b = cen - d * .5, cen + d * .5
    hd = cen + d * head * .45
    if L * .05 >= 2.2 and shadow:
        sh = np.array([.035, .06]) * (1 + 6 * lift)
        sw = .055 * (1 + 1.5 * lift)
        col = (14, 9, 6)
        P = [p(a + sh + nrm * sw / 2), p(b + sh + nrm * sw / 2), p(b + sh - nrm * sw / 2), p(a + sh - nrm * sw / 2)]
        if alpha >= 1 and lift < .02:
            G.poly(img, P, col)
        else:
            k = max(0.0, min(1.0, alpha * (1 - 1.6 * lift)))
            box = cv2.boundingRect(np.array(P, np.float32))
            x0, y0 = max(0, box[0] - 4), max(0, box[1] - 4)
            x1, y1 = min(img.shape[1], box[0] + box[2] + 4), min(img.shape[0], box[1] + box[3] + 4)
            if x1 > x0 and y1 > y0:
                roi = img[y0:y1, x0:x1]
                lay = roi.copy()
                G.poly(lay, [(x - x0, y - y0) for x, y in P], col)
                lay = cv2.GaussianBlur(lay, (0, 0), 1 + 5 * lift) if lift > 0 else lay
                img[y0:y1, x0:x1] = G.mix(roi, lay, k * .75)
    if L * .05 >= 2.2:
        w = .05
        body = WOOD_LIT if lit else WOOD
        P = [p(a + nrm * w / 2), p(b + nrm * w / 2), p(b - nrm * w / 2), p(a - nrm * w / 2)]
        hi = tuple(min(255, int(c * 1.12 + 18)) for c in body)
        lo = tuple(int(c * .72) for c in body)
        if alpha >= 1:
            G.poly(img, P, body)
            G.line(img, p(a - nrm * w * .28), p(b - nrm * w * .28), lo, max(1.0, L * .012))
            G.line(img, p(a + nrm * w * .18), p(b + nrm * w * .18), hi, max(1.0, L * .01))
            hc = HEAD_LIT if lit else HEAD
            G.circle(img, p(hd), L * .058, tuple(int(c * .8) for c in hc))
            G.circle(img, p(hd - nrm * .008 - d * head * .006), L * .05, hc)
            G.circle(img, p(hd + nrm * .022 - d * head * .012), L * .016, tuple(min(255, c + 90) for c in hc))
        else:
            box = cv2.boundingRect(np.array(P, np.float32))
            pad = int(L * .08) + 4
            x0, y0 = max(0, box[0] - pad), max(0, box[1] - pad)
            x1, y1 = min(img.shape[1], box[0] + box[2] + pad), min(img.shape[0], box[1] + box[3] + pad)
            if x1 > x0 and y1 > y0:
                roi = img[y0:y1, x0:x1]
                lay = roi.copy()
                draw_match(lay, cen, d, head, L, ox - x0, oy - y0, lit, 1.0, None, 0.0, shadow=False)
                img[y0:y1, x0:x1] = G.mix(roi, lay, alpha)
    else:
        wpx = max(1.0, .055 * L)
        col = WOOD_LIT if lit else tuple(int(c * .82) for c in WOOD)
        G.line(img, p(a), p(b), col, wpx)
        if L >= 9:
            G.circle(img, p(hd), max(.8, .06 * L), HEAD_LIT if lit else HEAD)
    if glow is not None and lit:
        G.line(glow, p(a), p(b), (120, 82, 30), max(1.0, .07 * L))
        if spark is not None:
            G.circle(glow, p(spark), max(1.5, .05 * L), (255, 220, 150))
    if spark is not None and L >= 40:
        G.circle(img, p(spark), L * .022 + 1, (255, 236, 190))


def draw_matches(img, glow, idx, X, Y, L, ox, oy):
    if L >= 40:
        px, py = ox + X[idx] * L, oy + Y[idx] * L
        idx = idx[(px > -L) & (px < LW + L) & (py > -L) & (py < LH + L)]
        for i in idx:
            cen, d, head = match_geom(i, X, Y)
            px, py = ox + cen[0] * L, oy + cen[1] * L
            if -L < px < LW + L and -L < py < LH + L:
                draw_match(img, cen, d, head, L, ox, oy, bool(CROSS[i]), glow=glow, spark=cross_point(i, X, Y))
        return
    # small scale: vectorised strokes, plain then lit (lit drawn last, they sit on top in the light)
    c, s = np.cos(PHI[idx]), np.sin(PHI[idx])
    ax, ay = ox + (X[idx] - .5 * c) * L, oy + (Y[idx] - .5 * s) * L
    bx, by = ox + (X[idx] + .5 * c) * L, oy + (Y[idx] + .5 * s) * L
    ok = (np.minimum(ax, bx) < LW) & (np.maximum(ax, bx) > 0) & (np.minimum(ay, by) < LH) & (np.maximum(ay, by) > 0)
    wpx = max(1, int(round(.06 * L)))
    for lit in (False, True):
        m = ok & (CROSS[idx] == lit)
        if not m.any():
            continue
        segs = np.stack([np.stack([ax[m], ay[m]], 1), np.stack([bx[m], by[m]], 1)], 1)
        segs = np.round(segs * G.SC).astype(np.int32)
        f = min(1.0, .62 + L / 100)
        col = tuple(int(v * f) for v in WOOD_LIT) if lit else tuple(int(v * (.62 if L >= 25 else .34) * f) for v in WOOD)
        cv2.polylines(img, list(segs), False, col, wpx, cv2.LINE_AA, G.SH)
        if lit:
            cv2.polylines(glow, list(segs), False, (60, 40, 14), wpx, cv2.LINE_AA, G.SH)
        if L >= 9:
            hs = np.where(HEADSIDE[idx][m], 1, -1)
            hx = ox + (X[idx][m] + .45 * hs * c[m]) * L
            hy = oy + (Y[idx][m] + .45 * hs * s[m]) * L
            hc = HEAD_LIT if lit else HEAD
            for x, y in zip(hx, hy):
                cv2.circle(img, (int(x * G.SC), int(y * G.SC)), int(.065 * L * G.SC), hc, -1, cv2.LINE_AA, G.SH)


def view(src, L, ppu):
    """warp a level canvas to the screen for display scale ppu (camera centre fixed at world (WX, 0))"""
    z = ppu / L
    Mx = np.float32([[z, 0, SX - z * LCX], [0, z, SY - z * LCY]])
    return cv2.warpAffine(src, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def level_pair(ppu):
    """the two levels bracketing ppu and the blend toward the finer one"""
    for k in range(len(LEVELS) - 1):
        if ppu >= LEVELS[k + 1]:
            hi, lo = LEVELS[k], LEVELS[k + 1]
            f = (math.log(ppu) - math.log(lo)) / (math.log(hi) - math.log(lo))
            return k, k + 1, min(1.0, max(0.0, f))
    return len(LEVELS) - 1, len(LEVELS) - 1, 1.0


def floor_view(fl, layer, ppu):
    k0, k1, f = level_pair(ppu)
    src = getattr(fl, layer)
    a = view(src[k0], LEVELS[k0], ppu)
    if k1 == k0 or f >= .999:
        return a
    b = view(src[k1], LEVELS[k1], ppu)
    return cv2.addWeighted(a, f, b, 1 - f, 0)


@functools.lru_cache(4)
def light_map(kind=0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    key = np.exp(-(((xx - W * .32) / (W * .85)) ** 2 + ((yy - H * .42) / (H * .55)) ** 2))
    vig = 1 - .5 * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / H - .52) * 1.2) ** 2, 0, 1)
    lum = (.5 + .75 * key) * vig
    if kind == 1:                                                    # text bands, applied after every light
        top = 1 - .74 * np.clip((650 - yy) / 400, 0, 1) ** 1.1
        bot = 1 - .78 * np.clip((yy - 1360) / 200, 0, 1) ** 1.2
        return (top * np.where(yy > 1370, bot, 1))[..., None].astype(np.float32)
    lum = (.52 + .6 * key) * vig
    warm = np.stack([lum * 1.04, lum, lum * .9], -1)
    return warm.astype(np.float32)


def sheen(t):
    """a slow varnish reflection band across the floor (screen space), multiplicative"""
    yy, xx = SHEEN_GRID
    u = (xx * .6 + yy * .35) / 1000 - (t * .05 % 2.0) + .2
    return 1 + .10 * np.exp(-((u - .6) / .12) ** 2)


SHEEN_GRID = tuple(a.astype(np.float32) for a in np.mgrid[0:H:8, 0:W:8])


# ---------------------------------------------------------------- the ring (pi match-lengths)
SEGS = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, math.pi)]          # three matches and the 0.14 piece
RING_C = np.array([WX, 0.08])
SPLIT = 0.0                                                          # how far the pieces move apart (world units)


def piece_offset(st, pt):
    """offset of the ring piece that carries the point pt when the ring splits"""
    sp = st.get("split", 0.0)
    if sp <= 0:
        return np.zeros(2)
    aw = math.atan2(pt[0] - st["c"][0], -(pt[1] - st["c"][1]))
    s = ((aw - st["rot"]) % (2 * math.pi)) / 2
    for a, b in SEGS:
        if a - 1e-9 <= s <= b + 1e-9:
            am = a + b + st["rot"]
            return sp * SPLIT * np.array([math.sin(am), -math.cos(am)])
    return np.zeros(2)


def strip_points(k, n=240):
    """the strip of length pi bent to curvature k * 2 (k = 0 straight, 1 the closed ring of diameter 1); its midpoint
    stays on the ring's top, so the closed ring is centred on RING_C. Returns arc length samples and points."""
    s = np.linspace(0, math.pi, n)
    kap = 2.0 * k
    sm = s - math.pi / 2
    if kap < 1e-6:
        P = np.stack([sm, np.zeros_like(sm)], 1)
    else:
        P = np.stack([np.sin(kap * sm) / kap, (1 - np.cos(kap * sm)) / kap], 1)
    top = RING_C + np.array([0, -.5])
    return s, P + top


def ring_cuts(c, rad=.5):
    """intersection points of the circle (centre c, radius rad) with the seams x = integer"""
    out = []
    for X in range(math.floor(c[0] - rad), math.ceil(c[0] + rad) + 1):
        dx = X - c[0]
        if abs(dx) <= rad:
            h = math.sqrt(max(0.0, rad * rad - dx * dx))
            out += [(X, c[1] - h), (X, c[1] + h)] if h > 1e-9 else [(X, c[1])]
    return out


def ring_state(t, T):
    """bend, centre, rotation and lift of the ring"""
    if t < T["B0"]:
        return dict(k=0.0, c=RING_C.copy(), rot=0.0, lift=0.0)
    k = M.prog(t, T["B0"], T["B1"] - T["B0"], M.CONTROL)
    st = dict(k=k, c=RING_C.copy(), rot=0.0, lift=0.0)
    if t >= T["R0"]:                                          # slide across the seam at x = 1 and back to x = 0.62
        u = M.prog(t, T["R0"], T["R1"] - T["R0"], M.CONTROL)
        cx = WX + M.lerp(0, .6, M.prog(u, 0, .6, M.CONTROL)) - M.lerp(0, .36, M.prog(u, .6, .4, M.CONTROL))
        st["c"] = np.array([cx, RING_C[1]])
        st["rot"] = -(cx - WX) / .5
    for t0, dest, spin in ((T["D1"], (WX + .24, -.04), 2.3),):
        if t >= t0:
            u = M.prog(t, t0, .42, M.CONTROL)
            st["c"] = M.lerp(st["c"], np.array(dest), u)
            st["rot"] += spin * u
            st["lift"] = math.sin(math.pi * u) * .5
    st["split"] = M.prog(t, T["S0"], T["S1"] - T["S0"], M.OUT_BACK) if t >= T["S0"] else 0.0
    st["rot"] += .16 * max(0.0, t - T["S1"])                    # the parted ring turns slowly under the CTA
    return st


def draw_ring(img, ppu, st, T, t):
    """the strip/ring as four wooden segments with three red heads; sparks at its cuts with the seams once closed"""
    p = lambda w: np.stack([SX + (w[..., 0] - WX) * ppu, SY + w[..., 1] * ppu], -1)
    if st["k"] >= 1 - 1e-9:
        ang = np.linspace(0, 2 * math.pi, 361)
        s = ang / 2
        P = np.stack([st["c"][0] + .5 * np.sin(ang + st["rot"]), st["c"][1] - .5 * np.cos(ang + st["rot"])], 1)
        sp = st.get("split", 0.0)
        if sp > 0:
            for a, b in SEGS:
                m = (s >= a) & (s <= b)
                am = a + b + st["rot"]
                P[m] += sp * SPLIT * np.array([math.sin(am), -math.cos(am)])
    else:
        s, P = strip_points(st["k"])
        c0 = RING_C
        P = P + (st["c"] - c0)
    lift = st["lift"]
    sc = 1 + .35 * lift
    if False:
        hal = np.zeros_like(img)
        cc = (SX + (st["c"][0] - WX) * ppu, SY + st["c"][1] * ppu)
        G.circle(hal, cc, .5 * ppu, (90, 62, 24), w=max(3, .16 * ppu))
        G.glow(img, hal, sigma=max(6, .25 * ppu), gain=.55 * M.prog(t, T["E0"], .8))
    cen = st["c"]
    P = cen + (P - cen) * sc
    S = p(P)
    # shadow
    sh = S + np.array([.035, .06]) * ppu * (1 + 6 * lift)
    lay = img.copy()
    G.polyline(lay, sh, (14, 9, 6), .07 * ppu * (1 + lift), closed=st["k"] >= 1 - 1e-9)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.5 + 8 * lift)
    img[:] = G.mix(img, lay, .7)
    wpx = .055 * ppu * sc
    hl = [0.0] * 4
    if st["k"] >= 1 - 1e-9 and t >= T["S0"]:
        for j in range(4):
            hl[j] = M.pulse(t, T["S0"] + .28 * j, .5)
        if t >= T["S0"] + 1.4:
            hl = [.35] * 4
    for j, (a, b) in enumerate(SEGS):
        m = (s >= a + .03) & (s <= b - .03) if t >= T["S0"] else (s >= a + .012) & (s <= b - .012)
        if m.sum() >= 2 and hl[j] > 0:
            lay = np.zeros_like(img)
            G.polyline(lay, S[m], tuple(int(c * hl[j]) for c in (150, 105, 40)), wpx * 2.2)
            G.glow(img, lay, sigma=10, gain=.9)
        if m.sum() < 2:
            continue
        seg = S[m]
        G.polyline(img, seg, tuple(int(c * .7) for c in WOOD_LIT), wpx + 2)
        G.polyline(img, seg, WOOD_LIT, wpx)
        G.polyline(img, seg + np.array([-.25, -.25]) * wpx * .5, tuple(min(255, c + 30) for c in WOOD_LIT), max(1, wpx * .25))
        if j < 3:                                              # each whole match keeps its red head
            hd = seg[-6] if len(seg) > 6 else seg[-1]
            G.circle(img, hd, .062 * ppu * sc, tuple(int(c * .8) for c in HEAD_LIT))
            G.circle(img, hd, .052 * ppu * sc, HEAD_LIT)
    return S


def draw_seam_glow(img, ppu, a, xs=None):
    """the seams (the lines) lit gold at strength a"""
    if a <= 0:
        return
    lay = np.zeros_like(img)
    x0 = math.floor(WX - SX / ppu) - 1
    x1 = math.ceil(WX + (W - SX) / ppu) + 1
    for X in range(x0, x1 + 1):
        if xs is not None and X not in xs:
            continue
        x = SX + (X - WX) * ppu
        G.line(lay, (x, 660), (x, 1370), tuple(int(c * a) for c in (180, 130, 60)), max(1.0, .012 * ppu))
    G.glow(img, lay, sigma=8, gain=.8)


# ---------------------------------------------------------------- frame
FL = {}


def fmt(n):
    return f"{n:,}"


def frame(t, T, tl, end):
    if "floor" not in FL:
        FL["floor"] = Floor()
    fl = FL["floor"]
    schedule.T = T
    tland, X, Y = schedule(round(T["F0"], 4))
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1468, ink=IVORY, accent=GOLD, px=50, maxw=820, cx=SX, dim=.82)
        frame.cap.hide = [(0, T["q"][1] - .1), (T["cta"] - .3, end + 1)]
        frame.cap_end = end
    ppu, _, _ = cam(t, T)
    n = landed(t, tland)
    fl.bake_to(n, X, Y)
    state = {"n": n, "c": int(CUM[n - 1]) if n else 0}
    # floor: baked (matches) fading to clean on the dive, back to the matches at the end
    carpet = 1 - M.prog(t, T["Z0"] + .25, .5, M.CONTROL) 
    carpet = min(1.0, max(0.0, carpet))
    base = floor_view(fl, "baked", ppu) if carpet > 0 else None
    if carpet < 1:
        cl = floor_view(fl, "clean", ppu)
        base = cl if base is None else G.mix(cl, base, carpet)
    img = base.astype(np.float32) * light_map()
    sh = cv2.resize(sheen(t), (W, H), interpolation=cv2.INTER_LINEAR)
    img = (img * sh[..., None]).clip(0, 255).astype(np.uint8)
    if carpet > 0 and n:
        gl = floor_view(fl, "glow", ppu)
        hot = 1.0 + 1.2 * M.pulse(t, T["F1"], .8)
        G.glow(img, (gl.astype(np.float32) * light_map() * carpet * .5 * hot).clip(0, 255).astype(np.uint8),
               sigma=14, gain=.7)
    # seams lit while "cross a line" is said
    q = T["q"]
    seam_a = M.pulse(t, word_t(tl, 1, "cross") - .15, 1.1) * .9
    draw_seam_glow(img, ppu, seam_a)
    # act 1: matches in the air, landing flashes
    if t < T["F0"] + .4:
        for i in range(min(N1, n + 6)):
            t0 = tland[i]
            if t0 - .36 <= t < t0:
                k = (t - (t0 - .36)) / .36
                cen, d, head = match_geom(i, X, Y)
                lift = (1 - k) ** 1.6 * .9
                ang = (1 - k) ** 2 * (2.2 if i % 2 else -2.6)
                ca, sa = math.cos(ang), math.sin(ang)
                d2 = np.array([d[0] * ca - d[1] * sa, d[0] * sa + d[1] * ca])
                cen2 = cen + np.array([0, -.9 * (1 - k) ** 2])
                L = ppu * (1 + .5 * lift)
                ox, oy = SX - WX * L + (cen2[0] - WX) * (ppu - L) * 0, SY
                ox = SX + (cen2[0] - WX) * ppu - cen2[0] * L
                oy = SY + cen2[1] * ppu - cen2[1] * L
                draw_match(img, cen2, d2, head, L, ox, oy, False, alpha=min(1, k * 4), lift=lift)
            elif t0 <= t < t0 + .5 and CROSS[i]:
                k = (t - t0) / .5
                cp = cross_point(i, X, Y)
                cen, d, head = match_geom(i, X, Y)
                hd = cen + d * head * .45
                lay = np.zeros_like(img)
                pt = lambda w: (SX + (w[0] - WX) * ppu, SY + w[1] * ppu)
                G.circle(lay, pt(cp), (.06 + .18 * k) * ppu, tuple(int(c * (1 - k)) for c in (255, 200, 120)))
                G.circle(lay, pt(hd), (.05 + .12 * k) * ppu, tuple(int(c * (1 - k) ** 1.5) for c in (255, 150, 60)))
                G.glow(img, lay, sigma=16, gain=1.2)
    # the ring act
    rst = None
    if t >= T["L0"]:
        rst = ring_state(t, T)
        draw_lineup(img, t, T, ppu, rst)
    img = (img.astype(np.float32) * light_map(1)).astype(np.uint8)
    hud(img, t, T, tl, state, rst, ppu)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who thinks π is just circles."), 1420, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=44, px2=56, gap=68)
    Ty.put(img, "@805scorelab", SX, 1568, 26, 700, (178, 164, 148), "mm", tag="handle")
    frame.state = state
    return img


def draw_lineup(img, t, T, ppu, rst):
    """three matches and a 0.14 piece slide in end to end (labelled), then bend into the ring; sparks at the cuts"""
    k_in = [M.prog(t, T["L0"] + .14 * j, .42, M.PRECISE) for j in range(4)]
    if t < T["B0"]:
        _, P = strip_points(0.0)
        s = np.linspace(0, math.pi, len(P))
        for j, (a, b) in enumerate(SEGS):
            if k_in[j] <= 0:
                continue
            off = np.array([0, -1.6 * (1 - k_in[j]) ** 2 + (j - 1.5) * .0]) + np.array([(1 - k_in[j]) * (j - 1.5) * .6, 0])
            m = (s >= a + .012) & (s <= b - .012)
            seg = P[m] + off
            cen = seg.mean(0)
            d = np.array([1.0, 0.0])
            lenf = (b - a)
            if j < 3:
                draw_match(img, cen, d, 1, ppu, SX - WX * ppu, SY, True, alpha=min(1, k_in[j] * 2.5),
                           lift=(1 - k_in[j]) * .6)
            else:
                pt = lambda w: (SX + (w[0] - WX) * ppu, SY + w[1] * ppu)
                G.line(img, pt(seg[0]), pt(seg[-1]), tuple(int(c * .7) for c in WOOD_LIT), .055 * ppu + 2)
                G.line(img, pt(seg[0]), pt(seg[-1]), WOOD_LIT, .055 * ppu)
        S = None
    else:
        S = draw_ring(img, ppu, rst, T, t)
    # labels under the strip: 1 2 3 0.14, and the pi bracket
    la = M.prog(t, T["L0"] + .35, .3) * (1 - M.prog(t, T["B0"] + .05, .25))
    if la > 0:
        y = SY + (RING_C[1] - .5) * ppu
        for j, (a, b) in enumerate(SEGS):
            x = SX + ((a + b) / 2 - math.pi / 2 + RING_C[0] - WX) * ppu
            Ty.put(img, ("1", "2", "3", "0.14")[j], min(x, 912), y - 58, 40 if j < 3 else 32, 850, IVORY, "mm",
                   la * min(1, k_in[j] * 2), tag=f"seg{j}")
        xa = SX + (RING_C[0] - math.pi / 2 - WX) * ppu
        xb = SX + (RING_C[0] + math.pi / 2 - WX) * ppu
        yb = y + 50
        lay = img.copy()
        G.line(lay, (xa, yb), (xb, yb), IVORY, 3)
        G.line(lay, (xa, yb - 12), (xa, yb + 2), IVORY, 3)
        G.line(lay, (xb, yb - 12), (xb, yb + 2), IVORY, 3)
        img[:] = G.mix(img, lay, la)
        Ty.put(img, "π match lengths", SX, yb + 46, 40, 850, GOLD, "mm", la, tag="pilen")
    # one board wide: a dimension across the closed ring, aligned to the seams
    if rst is not None and t >= T["B1"] - .1 and t < T["R0"] + .25:
        a = M.prog(t, T["B1"] - .1, .25) * (1 - M.prog(t, T["R0"], .2))
        c = rst["c"]
        yl = SY + (c[1] + .5) * ppu + 46
        x0, x1 = SX + (c[0] - .5 - WX) * ppu, SX + (c[0] + .5 - WX) * ppu
        lay = img.copy()
        G.line(lay, (x0, yl), (x1, yl), IVORY, 3)
        for x in (x0, x1):
            G.line(lay, (x, yl - 14), (x, yl + 14), IVORY, 3)
        img[:] = G.mix(img, lay, a)
        Ty.put(img, "1 board wide", SX + (c[0] - WX) * ppu, yl + 44, 38, 850, IVORY, "mm", a, tag="board")
        Ty.put(img, "π around", SX + (c[0] - WX) * ppu, SY + (c[1] - .5) * ppu - 50, 38, 850, GOLD, "mm", a, tag="around")
    # cuts: sparks where the closed ring meets a seam
    if rst is not None and rst["k"] >= 1 - 1e-9 and t >= T["R0"] - .05:
        cuts = ring_cuts(rst["c"], .5 * (1 + .35 * rst["lift"]))
        if rst["lift"] > .02:
            cuts = []
        lay = np.zeros_like(img)
        pt = lambda w: (SX + (w[0] - WX) * ppu, SY + w[1] * ppu)
        for cx, cy in cuts:
            o = piece_offset(rst, (cx, cy))
            cx, cy = cx + o[0], cy + o[1]
            z = min(1.3, max(.55, ppu / 280))
            G.circle(lay, pt((cx, cy)), 16 * z, (255, 214, 150))
            G.circle(img, pt((cx, cy)), 8 * z, (255, 246, 220))
        G.glow(img, lay, sigma=14, gain=1.3)
        draw_lineup.cuts = len(cuts) if rst["lift"] <= .02 else None
        xs = {round(c[0]) for c in cuts}
        draw_seam_glow(img, ppu, .55, xs)
    else:
        draw_lineup.cuts = None


draw_lineup.cuts = None


def hud(img, t, T, tl, state, rst, ppu):
    q = T["q"]
    hk = 1 - M.prog(t, q[1] - .32, .26)
    if hk > 0:
        Ty.put(img, "Throw matches on a floor.", SX, 318, 48, 800, IVORY, "mm", hk, tag="h1")
        Ty.put(img, "They find π.", SX, 416, 96, 900, GOLD, "mm", hk, tag="h2")
    a = M.prog(t, q[1] - .04, .3) * (1 - M.prog(t, T["Z0"], .3))
    hud.shown = None
    if a > 0:
        n, c = state["n"], state["c"]
        pop_n = M.pulse(t, T["F1"], .5)
        Ty.put(img, "THROWS", 300, 290, 30, 850, GOLD, "mm", a, tag="lt")
        Ty.put(img, fmt(n), 300, 352, 64, 900, IVORY, "mm", a, scale=1 + .1 * pop_n, tag="nt")
        Ty.put(img, "CROSSING A LINE", 780, 290, 30, 850, GOLD, "mm", a, tag="lc")
        Ty.put(img, fmt(c), 780, 352, 64, 900, EMBER, "mm", a, scale=1 + .1 * pop_n, tag="nc")
        qa = a * (1 - M.prog(t, T["F0"] - .26, .2))
        Ty.put(img, "each match is one board wide", SX, 436, 36, 700, STEEL_T, "mm", qa, tag="qual")
        ea = a * M.prog(t, T["F0"] - .03, .3)
        hud.shown = ("counts", n, c)
        if ea > 0 and c:
            Ty.put(img, f"2 × {fmt(n)} ÷ {fmt(c)} ≈", SX, 436, 40, 750, IVORY, "mm", ea, tag="formula")
            est = 2 * n / c
            pop = M.pulse(t, T["F1"], .6)
            col = GOLD if n == N else IVORY
            Ty.put(img, f"{est:.2f}", 600, 540, 112, 900, col, "rm", ea, scale=1 + .16 * pop, tag="est")
            fa = ea * M.prog(t, T["F1"], .3)
            Ty.put(img, "π = 3.14159…", 636, 540, 42, 800, IVORY, "mm" if False else "lm", fa, tag="pi")
            hud.shown = ("counts", n, c, f"{est:.2f}")
    # ring act: "Why pi?", then the cut counter
    wa = M.prog(t, T["Z0"] + .31, .3) * (1 - M.prog(t, T["R0"] - .45, .25))
    Ty.put(img, "Why π?", SX, 360, 96, 900, GOLD, "mm", wa, tag="why")
    if rst is not None and t >= T["R0"]:
        ca = M.prog(t, T["R0"], .25) * (1 - M.prog(t, T["DX"] - .3, .25))
        if ca > 0:
            shown = draw_lineup.cuts
            Ty.put(img, "THE RING CUTS THE LINES", SX, 296, 30, 850, GOLD, "mm", ca, tag="lcut")
            pop = max(M.pulse(t, T["D1"] + .42, .4), M.pulse(t, T["D2"] + .42, .4))
            Ty.put(img, str(shown) if shown is not None else "2", SX, 372, 92, 900, EMBER, "mm",
                   ca * (1 if shown is not None else .3), scale=1 + .12 * pop, tag="ncut")
            Ty.put(img, "times, wherever it lands", SX, 448, 36, 700, STEEL_T, "mm", ca, tag="where")
            hud.shown = ("cuts", shown)
    if t >= T["DX"]:
        k1 = M.prog(t, T["DX"], .3)
        k2 = M.prog(t, word_t(tl, 4, "2") - .1, .3)
        k3 = M.prog(t, T["e"][4] + .05, .3)
        k4 = M.prog(t, T["S0"] + .15, .3)
        Ty.put(img, "ring = π match lengths: always 2 cuts", SX, 290, 38, 800, IVORY, "mm", k1, tag="d1")
        Ty.put(img, "cuts add up piece by piece", SX, 350, 36, 700, STEEL_T, "mm", k4, tag="d4")
        Ty.put(img, "1 match: 2 ÷ π cuts on average", SX, 422, 48, 850, GOLD, "mm", k2, tag="d2")
        Ty.put(img, f"so 2 × {fmt(N)} ÷ {fmt(int(CUM[-1]))} ≈ π", SX, 498, 40, 800, IVORY, "mm", k3, tag="d3")


def display(t, T):
    """independent recomputation of what the HUD must show"""
    sh = getattr(hud, "shown", None)
    if not sh:
        return []
    if sh[0] == "counts":
        tland = schedule.cache_info() and schedule(round(T["F0"], 4))[0]
        n = int((tland <= t + 1e-9).sum())
        u, ph = U[:n], PHI[:n]
        c = int(np.sum(np.minimum(u, 1 - u) <= .5 * np.abs(np.cos(ph))))
        out = [("throws", sh[1], n), ("crossings", sh[2], c)]
        if len(sh) > 3:
            out.append(("estimate", sh[3], f"{2 * n / c:.2f}"))
        return out
    if sh[0] == "cuts" and sh[1] is not None:
        st = ring_state(t, T)                                   # angles where x(theta) = cx + r sin(theta) hits a seam
        cx, r = st["c"][0], .5
        sols = set()
        for X in range(math.floor(cx - 1), math.ceil(cx + 1) + 1):
            v = (X - cx) / r
            if -1 <= v <= 1:
                a1 = math.asin(v) % (2 * math.pi)
                a2 = (math.pi - math.asin(v)) % (2 * math.pi)
                sols |= {(X, round(a1, 9)), (X, round(a2, 9))}
        return [("ring cuts", sh[1], len(sols)), ("ring cuts = 2", 2, len(sols))]
    return []


# ---------------------------------------------------------------- sound (original synthesis)
def _tock(f, g=.6):
    t = np.arange(int(.22 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 48) + .4 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 80)
    x += S._bp(np.random.default_rng(int(f)).standard_normal(len(t)), 1800, 7000) * np.exp(-t * 260) * .5
    return S._norm(x, g)


def _strike(g=.5):
    """a match strike: a rasp of filtered noise and a soft flare"""
    t = np.arange(int(.42 * S.SR)) / S.SR
    rng = np.random.default_rng(7)
    rasp = S._bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-((t - .04) / .03) ** 2)
    flare = S._bp(rng.standard_normal(len(t)), 300, 2500) * np.minimum(1, t / .05) * np.exp(-t * 7) * .5
    return S._norm(rasp + flare, g)


def _rain(dur, dens):
    """a downpour of tiny wooden ticks whose density follows the model's landing rate dens(t)"""
    n = int(dur * S.SR)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(805)
    tks = [_tock(f, .25) for f in (1900, 2400, 3100, 3700)]
    t = 0.0
    while t < dur:
        r = max(8.0, dens(t))
        t += rng.exponential(1 / r)
        j = int(t * S.SR)
        if j >= n:
            break
        k = tks[rng.integers(4)]
        out[j:j + len(k)] += k[:max(0, n - j)] * rng.uniform(.3, 1)
    return S._norm(out * np.minimum(1, np.linspace(0, 8, n)), .55)


_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def events(T):
    schedule.T = T
    tland, X, Y = schedule(round(T["F0"], 4))
    ev = []
    for j, f in enumerate((520, 610, 700, 820)):
        reg(f"b_tock{j}", lambda f=f: _tock(f, .6))
    reg("b_strike", lambda: _strike(.5))
    for i, f in enumerate((1568.0, 1760.0, 2093.0, 2349.3)):
        reg(f"b_ping{i}", lambda f=f: (S.glass(f, 1.4) * .9).astype(np.float32))

    def low():
        g, d = S.glass(587.3, 2.6) * .9, S.thud() * .55
        g[:len(d)] += d
        return g.astype(np.float32)
    reg("b_low", low)
    for i in range(N1):
        ev.append((f"b_tock{i % 4}", float(tland[i])))
        if CROSS[i]:
            ev.append(("b_strike", float(tland[i]) + .01))
    dur = T["F1"] - T["F0"] + .25

    def dens(x, T=T):
        t = T["F0"] + x
        return (flood_n(t + 1 / 30, T) - flood_n(t, T)) * 30 * .02
    ev.append((reg("b_rain", lambda: _rain(dur, dens)), T["F0"]))
    ev.append(("b_low", T["F1"]))
    ev.append(("fill", T["Z0"]))
    for j in range(4):
        ev.append((f"b_tock{3 - j}", T["L0"] + .14 * j + .42))
    ev.append((reg("b_bend", lambda d=T["B1"] - T["B0"]: S.stretch(d, 240, 520) * .8), T["B0"]))
    ev.append(("b_ping2", T["B1"]))
    ev.append(("b_ping0", T["R0"] + .02))
    ev += [("b_tock2", T["S0"] + .02), ("b_tock0", T["S0"] + .07), ("b_tock3", T["S0"] + .12)]   # the pieces part
    for t0 in (T["D1"],):
        ev += [("b_tock1", t0 + .42), ("b_ping1", t0 + .43), ("b_ping3", t0 + .5)]
    ev.append(("b_low", word_t_cache["two"]))
    ev.append(("outro_swell", T["cta"]))
    return ev


word_t_cache = {}


def end_at(T, tl):
    word_t_cache["two"] = word_t(tl, 4, "2")
    return tl[-1]["end"] + .5


def stills(T, end):
    q = T["q"]
    return [0, .2, .6, 1.2, 2.0, q[1] + .3, q[1] + 1.2, T["F0"] + .3, (T["F0"] + T["F1"]) / 2, T["F1"] + .05,
            T["F1"] + .5, T["Z0"] + .35, T["Z0"] + .7, T["L1"] - .1, (T["B0"] + T["B1"]) / 2, T["B1"] + .1,
            T["R0"] + .5, T["D1"] + .2, T["D1"] + .5, T["S0"] + .3, T["S1"] + .2, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["F0"], T["F1"] + .4, .55), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.08, tail=.55, display=display, end_at=end_at,
                              tests=lambda T: [(0, 3.0), (T["F0"] - .2, T["R1"] + .3)], tests_only=test,
                              stills=stills, allow=("est",))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
