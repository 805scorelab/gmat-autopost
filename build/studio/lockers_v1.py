"""805 Score Lab: 100 Lockers (studio-lockers-v1). Pillar A, counterintuitive mathematics.

Question: 100 shut lockers, 100 students. Student k flips every k-th locker (k, 2k, 3k, ...). Which stay open?
(The intuitive guesses, about half or none, are wrong: exactly the ten perfect squares stay open.)
Act 1: the wall of 100 lockers rises into place; the question.
Signature (the mathematics is the spectacle): the students' passes play out on the doors themselves. Student 1 opens
all 100 in a ripple, student 2 shuts every second one, student 3 flips every third; then the passes accelerate, the
later students touch fewer and fewer doors, and the last 50 students each flip a single door, a zipper running along
the bottom rows that shuts almost everything. Student 100 opens locker 100: the open counter lands on 10.
The ten lit doors are labelled 1, 4, 9, ..., 100: the perfect squares.
Second, bigger reveal in a new representation: lockers 12 and 16 fly out of the wall and replay their flips. Each
number bursts into that many tiles, and the tiles rearrange into every rectangle they can form (1 x 12, 2 x 6, 3 x 4;
1 x 16, 2 x 8, 4 x 4). Each rectangle hands over its two side lengths, the divisors, and the door flips once per
divisor. 12's divisors pair up: 6 flips, shut. 16's 4 x 4 is a square: its middle divisor has no partner, 5 flips,
open.

One authoritative model: build/studio/lockers_model.py. Verified in docs/studio/verification/studio-lockers-v1.md.
Environment: a school corridor at night: a wall of deep-teal enamel box lockers with louvred doors, brass number
plates and chrome handles, painted cinder-block above, one fluorescent strip, polished terrazzo floor; an open
locker is lit from inside by a warm lamp. All procedural.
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
import lockers_model as L  # noqa: E402

ID = "studio-lockers-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
AQUA, CORAL = (112, 222, 232), (255, 132, 112)
TEAL, TEAL_D, BRASS = (38, 112, 118), (22, 66, 72), (196, 156, 84)
CW, CH = 86.0, 90.0                # locker cell
WX0, WY0 = 110.0, 504.0            # wall top-left
WY1 = WY0 + 10 * CH                # 1404
GY = WY1 + 6
PCX = (300.0, 750.0)               # act 3 panel centres
DOOR_Y = 720.0                     # act 3 big door centre
TYC = 1042.0                       # act 3 tile block centre
CHIP_Y = 1192.0
VERD_Y = 1262.0
SPECIAL = (12, 16)

beats = [R.Beat(say="A hundred lockers. Which ones end up open?",
                show="100 lockers. Which ones end up *open?*"),
         R.Beat(say="Kid one flips every door, kid two every second door, and so on up to kid one hundred.",
                show="Kid 1 flips *every* door, kid 2 every *second* door, and so on up to kid *100.*", think=1.3),
         R.Beat(say="Only ten stay open: the perfect squares.",
                show="Only *10* stay open: the *perfect squares.*"),
         R.Beat(say="A door flips once per divisor. They pair up, but a square has one with no partner.",
                show="A door flips once per *divisor.* They *pair up,* but a square has one with *no partner.*"),
         R.Beat(say="Send this to someone who says half.",
                show="Send this to someone who says half.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["rise"] = 0.0
    T["p1"] = word_t(tl, 1, "1") + .02
    T["p2"] = word_t(tl, 1, "2")
    T["p3"] = word_t(tl, 1, "and")
    T["fin"] = tl[1]["end"] + tl[1]["think"] - .05      # end of kid 100's pass; door 100 opens at its start
    T["sq0"] = word_t(tl, 2, "10")                      # labels pop between "10" and "squares"
    T["sq1"] = word_t(tl, 2, "squares")
    T["lift"] = max(q[3] - .45, T["sq1"] + .75)
    T["burst"] = T["lift"] + .5
    T["a0"] = word_t(tl, 3, "divisor")                  # 1 x n settles
    T["a1"] = word_t(tl, 3, "pair")                     # 2 x n/2
    T["a2"] = word_t(tl, 3, "square")                   # 3 x 4 and 4 x 4
    T["verd"] = word_t(tl, 3, "partner") + .05
    T["eq"] = T["verd"] + .35
    T["cta"] = max(q[4], T["eq"] + .9)
    T.update(pass_plan(T))
    return T


def pass_plan(T):
    d = [0.0] * 100
    d[0] = T["p2"] - T["p1"]
    d[1] = T["p3"] - T["p2"]
    d[2] = .6
    t4 = T["p3"] + d[2]
    win = T["fin"] - t4
    slow = {97: .26, 98: .3, 99: .36, 100: .45}           # the last kids walk slowly: 11, 10, 9, then 10
    win -= sum(slow.values())
    wts = [0.02 + 0.006 * len(range(k, 101, k)) for k in range(4, 97)]
    s = sum(wts)
    for i, k in enumerate(range(4, 97)):
        d[k - 1] = win * wts[i] / s
    for k, v in slow.items():
        d[k - 1] = v
    return {"durs": d, "t4": t4, "last": T["fin"] - d[99] + .2}   # door 100 fully open


@functools.lru_cache(4)
def doors(key):
    T = _T_CACHE[key]
    ev, end = L.schedule(T["p1"], T["durs"], spread=.8)
    return L.Doors(ev)


_T_CACHE = {}


def D(T):
    key = round(T["p1"], 6)
    _T_CACHE[key] = T
    return doors(key)


def cell(n):
    r, c = (n - 1) // 10, (n - 1) % 10
    return (WX0 + c * CW, WY0 + r * CH, WX0 + (c + 1) * CW, WY0 + (r + 1) * CH)


# ---------------------------------------------------------------- act 3 replay model (lockers 12 and 16)
def chips(n, T):
    """[(time, divisor, arrangement index)] in the order the rectangles hand them over"""
    out = []
    for j, (a, b) in enumerate(L.pairs(n)):
        t0 = T[f"a{j}"] + .05
        out.append((t0, a, j))
        if a != b:
            out.append((t0 + .2, b, j))
    return out


def replay_flips(n, t, T):
    return sum(1 for tc, _, _ in chips(n, T) if tc <= t)


def replay_angle(n, t, T, swing=.18):
    ts = [tc for tc, _, _ in chips(n, T) if tc <= t]
    if not ts:
        return 0.0
    u = min(1.0, (t - ts[-1]) / swing)
    u = u * u * (3 - 2 * u)
    return u if len(ts) % 2 == 1 else 1 - u


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def backdrop():
    """the corridor with the locker bank's shadow and top trim"""
    img = backdrop_bare().copy()
    G.rrect(img, (WX0 - 22, WY0 - 34, WX0 + 10 * CW + 22, WY1 + 4), 6, (16, 22, 26))
    G.poly(img, [(WX0 - 26, WY0 - 36), (WX0 + 10 * CW + 26, WY0 - 36), (WX0 + 10 * CW + 18, WY0 - 4), (WX0 - 18, WY0 - 4)],
           (30, 86, 92))
    G.line(img, (WX0 - 26, WY0 - 36), (WX0 + 10 * CW + 26, WY0 - 36), (120, 190, 196), 2)
    return img


@functools.lru_cache(1)
def backdrop_bare():
    """corridor at night: painted cinder-block, one fluorescent strip"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((44, 52, 66), np.float32)
    lamp = np.exp(-((xx - 540) / 700) ** 2 - ((yy - 160) / 900) ** 2)
    img = base[None, None] * (.5 + .7 * lamp[..., None])
    # cinder blocks 200 x 100 in running bond
    by = (yy / 100.0)
    row = np.floor(by)
    bx = (xx + (row % 2) * 100) / 200.0
    fy, fx = by - row, bx - np.floor(bx)
    mortar = np.clip(np.minimum(np.minimum(fy, 1 - fy) * 100, np.minimum(fx, 1 - fx) * 200) / 3.0, 0, 1)
    img *= (.72 + .28 * mortar)[..., None]
    img += (_noise((H, W), 3, 1.5) * 4 + _noise((H, W), 4, 9) * 5)[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    # fluorescent strip and its housing
    G.rrect(img, (300, 150, 780, 178), 6, (34, 36, 42))
    G.rrect(img, (310, 172, 770, 184), 5, (250, 252, 240))
    return img


@functools.lru_cache(1)
def light_base():
    lay = np.zeros((H, W, 3), np.uint8)
    G.rrect(lay, (290, 150, 790, 200), 20, (120, 124, 110))
    return lay


@functools.lru_cache(1)
def floor():
    """polished terrazzo below the lockers (float)"""
    hgt = H - int(GY)
    rng = np.random.default_rng(12)
    img = np.zeros((hgt, W, 3), np.float32)
    img[:] = (58, 60, 66)
    chips_ = np.zeros((hgt, W, 3), np.float32)
    for _ in range(2600):
        x, y = rng.uniform(0, W), rng.uniform(0, hgt)
        r = rng.uniform(1.2, 3.6) * (.5 + y / hgt)
        c = [(150, 146, 136), (96, 120, 126), (180, 160, 120), (40, 44, 50)][rng.integers(0, 4)]
        cv2.circle(chips_, (int(x), int(y)), int(r), c, -1, cv2.LINE_AA)
    m = (chips_.sum(-1) > 0)[..., None]
    img = np.where(m, chips_, img)
    yy = np.arange(hgt, dtype=np.float32)[:, None, None]
    img *= .55 + .45 * np.exp(-yy / 260)
    return img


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


# ---------------------------------------------------------------- one locker at any scale
def _quad_pt(q, u, v):
    """bilinear point in quad q = (tl, tr, br, bl)"""
    tl, tr, br, bl = q
    top = (tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u)
    bot = (bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u)
    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)


def draw_locker(img, light, box, a, num=None, s=1.0, lamp=1.0, plate_px=None, frame_col=None):
    """box = the whole cell; a = door opening 0 (shut) .. 1 (open, 76 degrees); num on the brass plate when shut"""
    x0, y0, x1, y1 = box
    fc = frame_col or (18, 46, 52)
    G.rrect(img, (x0 + 1, y0 + 1, x1 - 1, y1 - 1), 3 * s, fc)
    i = 5 * s
    ix0, iy0, ix1, iy1 = x0 + i, y0 + i, x1 - i, y1 - i
    dw, dh = ix1 - ix0, iy1 - iy0
    if a > 0:
        # interior: dark steel, a shelf and a coat hook, lit by a warm lamp
        G.rrect(img, (ix0, iy0, ix1, iy1), 2 * s, (26, 24, 26))
        k = a * lamp
        warm = tuple(int(c * (.35 + .65 * k)) for c in (120, 84, 46))
        G.rrect(img, (ix0 + 3 * s, iy0 + 3 * s, ix1 - 3 * s, iy1 - 3 * s), 2 * s, warm)
        G.rrect(img, (ix0 + 8 * s, iy0 + 6 * s, ix1 - 8 * s, iy0 + 24 * s), 6 * s,
                tuple(int(c * (.4 + .6 * k)) for c in (200, 150, 86)))
        G.line(img, (ix0 + 3 * s, iy0 + dh * .3), (ix1 - 3 * s, iy0 + dh * .3), (60, 44, 30), max(1.0, 2 * s))
        G.line(img, (ix0 + dw * .5, iy0 + dh * .34), (ix0 + dw * .5, iy0 + dh * .44), (170, 170, 176), max(1.0, 2 * s))
        G.rrect(light, (ix0, iy0, ix1, iy1), 2 * s, tuple(int(c * .55 * k) for c in (255, 170, 80)))
    th = math.radians(76 * a)
    fx = ix0 + dw * math.cos(th)
    sk = .07 * dh * math.sin(th)
    q = ((ix0, iy0), (fx, iy0 - sk), (fx, iy1 + sk), (ix0, iy1))
    sh = 1 - .45 * math.sin(th)
    base = tuple(int(c * sh) for c in TEAL)
    G.poly(img, list(q), base)
    # door details mapped onto the quad
    G.line(img, _quad_pt(q, .04, .03), _quad_pt(q, .96, .03), tuple(int(c * sh) for c in (90, 170, 176)), max(1.0, 1.5 * s))
    for v in (.10, .15, .20):
        G.line(img, _quad_pt(q, .22, v), _quad_pt(q, .78, v), tuple(int(c * sh) for c in TEAL_D), max(1.0, 3 * s))
        G.line(img, _quad_pt(q, .22, v + .018), _quad_pt(q, .78, v + .018), tuple(int(c * sh) for c in (78, 150, 156)), max(1.0, 1 * s))
    pq = [_quad_pt(q, .24, .30), _quad_pt(q, .76, .30), _quad_pt(q, .76, .50), _quad_pt(q, .24, .50)]
    G.poly(img, pq, tuple(int(c * sh) for c in BRASS))
    G.polyline(img, pq, tuple(int(c * sh * .55) for c in BRASS), max(1.0, 1 * s), closed=True)
    hq = [_quad_pt(q, .84, .56), _quad_pt(q, .9, .56), _quad_pt(q, .9, .74), _quad_pt(q, .84, .74)]
    G.poly(img, hq, tuple(int(c * sh) for c in (196, 204, 212)))
    G.line(img, _quad_pt(q, .02, .0), _quad_pt(q, .02, 1.0), (10, 30, 34), max(1.0, 1.5 * s))
    if num is not None and a < .02:
        px = plate_px or 21 * s
        arr, ox, oy, adv, cap = Ty.sprite(str(num), int(px), 900, (40, 26, 12))
        cx, cy = (pq[0][0] + pq[1][0]) / 2, (pq[0][1] + pq[2][1]) / 2
        G.over(img, arr, cx - adv / 2 - ox, cy + cap / 2 - oy)


@functools.lru_cache(1)
def wall_closed():
    """the full bank with every door shut, plates numbered (static)"""
    img = backdrop().copy()
    light = np.zeros_like(img)
    for n in range(1, 101):
        draw_locker(img, light, cell(n), 0.0, n)
    return img


def draw_wall(img, light, t, T, angles):
    """lockers whose door is not shut are redrawn over the static bank"""
    for n in range(1, 101):
        a = angles[n]
        if a > 0:
            draw_locker(img, light, cell(n), a, n, lamp=1.0)


def touch_flash(img, light, t, T, dd):
    """gold outline on each locker in the moment a student flips it"""
    for n, dt in dd.last_touch(t, .24):
        kid = dd.student(t - dt + 1e-6)
        if 4 <= kid <= 96:
            continue
        k = 1 - dt / .24
        x0, y0, x1, y1 = cell(n)
        G.rrect(light, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), 6, tuple(int(c * .7 * k) for c in GOLD))
        lay_c = tuple(int(255 * k + c * (1 - k)) for c in GOLD)
        G.polyline(img, [(x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y1 - 2), (x0 + 2, y1 - 2)], lay_c, 3, closed=True)


def scan_flash(img, light, t, T):
    """the opening: a light runs along the plates 1 to 100, counting the lockers"""
    t0, t1 = .3, T["p1"] - .45
    for n in range(1, 101):
        ts = t0 + (t1 - t0) * (n - 1) / 99
        dt = t - ts
        if 0 <= dt < .3:
            k = 1 - dt / .3
            x0, y0, x1, y1 = cell(n)
            G.rrect(light, (x0 + 14, y0 + 26, x1 - 14, y1 - 40), 6, tuple(int(c * .9 * k) for c in GOLD))
            G.polyline(img, [(x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y1 - 2), (x0 + 2, y1 - 2)],
                       tuple(int(c * k + 40 * (1 - k)) for c in GOLD), 2, closed=True)


def square_labels(img, light, t, T, kb=0.0):
    """the ten open lockers get their numbers in gold, in order, between "10" and "squares" """
    out = []
    for j, n in enumerate(L.SQUARES):
        tj = T["sq0"] + (T["sq1"] - T["sq0"]) * j / 9
        k = M.prog(t, tj, .22, M.OUT_BACK)
        if k <= 0:
            continue
        x0, y0, x1, y1 = cell(n)
        cx, cy = min((x0 + x1) / 2 + 6, 905.0), (y0 + y1) / 2 + 10
        pz = M.pulse(t, tj, .45)
        if kb > 0:                                # a gold ripple runs 1, 4, 9, ... 100 again and again
            ph = ((t - T["cta"]) * .9 - j / 10) % 1
            pz = max(pz, kb * max(0.0, 1 - ph / .25))
        G.circle(light, (cx, cy), 30 + 12 * pz, tuple(int(c * (.25 + .5 * pz)) for c in GOLD))
        kk = min(1.0, k)
        rr = (30 if n < 100 else 34) * (.7 + .3 * kk)
        lay = img.copy()
        G.rrect(lay, (cx - rr, cy - 24 * (.7 + .3 * kk), cx + rr, cy + 24 * (.7 + .3 * kk)), 12, (14, 16, 22))
        img[:] = G.mix(img, lay, .9 * kk)
        Ty.put(img, str(n), cx, cy, 38 if n < 100 else 32, 900, GOLD, "mm", kk,
               scale=.7 + .3 * min(1.0, k), tag=f"sq{n}")
        out.append(n)
    return out


# ---------------------------------------------------------------- act 3
def panel_k(t, T):
    return M.prog(t, T["lift"], .6, M.CONTROL)


def back_k(t, T):
    """under the CTA the panels slide up and away and the wall of lit squares returns"""
    return M.prog(t, T["cta"] - .1, .65, M.CONTROL)


def big_box(i, k):
    """door box of locker SPECIAL[i] flying from its wall cell (k = 0) to its panel (k = 1)"""
    x0, y0, x1, y1 = cell(SPECIAL[i])
    w0, h0 = x1 - x0, y1 - y0
    cx0, cy0 = (x0 + x1) / 2, (y0 + y1) / 2
    s = 1 + 1.6 * k
    cx = cx0 + (PCX[i] - cx0) * k
    cy = cy0 + (DOOR_Y - cy0) * k - 160 * math.sin(math.pi * k)
    return (cx - w0 * s / 2, cy - h0 * s / 2, cx + w0 * s / 2, cy + h0 * s / 2), s


def tile_layout(n, j):
    """centres and tile size of n tiles in arrangement j (rows a, cols b) of panel n"""
    a, b = L.pairs(n)[j]
    pitch = min(56.0, 384.0 / b)
    return a, b, pitch


def tiles(img, light, t, T, i):
    """the number's tiles: burst from the plate, then every rectangle in turn"""
    n = SPECIAL[i]
    if t < T["burst"]:
        return
    cx = PCX[i]
    stages = [(T["a0"] - .45, 0), (T["a1"] - .3, 1), (T["a2"] - .3, 2)]
    # current and previous arrangement
    j = 0
    for ts, jj in stages:
        if t >= ts:
            j = jj
    ts = stages[j][0]
    kb = M.prog(t, T["burst"], .4, M.CONTROL)
    a, b, p = tile_layout(n, j)
    if j > 0:
        pa, pb, pp = tile_layout(n, j - 1)
    sqr = (a == b)
    gold_k = M.prog(t, T["a2"], .25) if sqr and j == 2 else 0.0
    bx, by = cx, DOOR_Y - 20
    for idx in range(n):
        r, c = idx // b, idx % b
        x1 = cx + (c - (b - 1) / 2) * p
        y1 = TYC + (r - (a - 1) / 2) * p
        size = p - 4
        if j == 0:
            u = min(1.0, max(0.0, (kb * 1.25 - .25 * idx / n)))
            u = u * u * (3 - 2 * u)
            x0_, y0_ = bx, by
            s0 = 8.0
            x, y = x0_ + (x1 - x0_) * u, y0_ + (y1 - y0_) * u - 90 * math.sin(math.pi * u)
            size = s0 + (size - s0) * u
            vis = kb > 0
        else:
            pr, pc = idx // pb, idx % pb
            xp = cx + (pc - (pb - 1) / 2) * pp
            yp = TYC + (pr - (pa - 1) / 2) * pp
            u0 = min(1.0, max(0.0, (t - ts) / .28 * 1.3 - .3 * idx / n))
            u = u0 * u0 * (3 - 2 * u0)
            x, y = xp + (x1 - xp) * u, yp + (y1 - yp) * u - 40 * math.sin(math.pi * u)
            size = (pp - 4) + ((p - 4) - (pp - 4)) * u
            vis = True
        if not vis:
            continue
        col = tuple(int(AQUA[q_] + (GOLD[q_] - AQUA[q_]) * gold_k) for q_ in range(3))
        G.rrect(img, (x - size / 2, y - size / 2, x + size / 2, y + size / 2), max(2, size * .18), tuple(int(c * .55) for c in col))
        G.rrect(img, (x - size / 2 + 1.5, y - size / 2 + 1.5, x + size / 2 - 1.5, y + size / 2 - 3), max(2, size * .16), col)
        if gold_k > 0:
            G.rrect(light, (x - size / 2, y - size / 2, x + size / 2, y + size / 2), 4, tuple(int(c * .45 * gold_k) for c in GOLD))
    # side-length labels on the settled rectangle
    ks = M.prog(t, stages[j][0] + (.42 if j == 0 else .3), .15)
    if ks > 0 and t >= T["burst"] + .4:
        wpx, hpx = b * p, a * p
        Ty.put(img, str(b), cx, TYC - hpx / 2 - 22, 30, 850, LIGHT, "mm", ks, tag=f"tw{i}")
        Ty.put(img, str(a), cx - wpx / 2 - 22, TYC, 30, 850, LIGHT, "mm", ks, tag=f"th{i}")


def chip_row(img, light, t, T, i):
    """the divisors handed over so far, pairs joined by a bar; the square's lone middle one ringed"""
    n = SPECIAL[i]
    cs = chips(n, T)
    shown = [(tc, d, j) for tc, d, j in cs if tc <= t]
    if not shown:
        return 0
    # layout: all chips of n in one row, pairs side by side
    allc = [(d, j) for _, d, j in cs]
    px = 30
    wch = [max(46, Ty.measure(str(d), px, 900)[0] + 22) for d, _ in allc]
    gaps = []
    for q_ in range(len(allc) - 1):
        gaps.append(22 if allc[q_][1] == allc[q_ + 1][1] else 26)
    total = sum(wch) + sum(gaps)
    x = PCX[i] - total / 2
    pos = []
    for q_, w in enumerate(wch):
        pos.append((x, x + w))
        x += w + (gaps[q_] if q_ < len(gaps) else 0)
    for q_, (tc, d, j) in enumerate(cs):
        if tc > t:
            continue
        k = M.prog(t, tc, .2, M.OUT_BACK)
        xa, xb = pos[q_]
        dy = -40 * (1 - min(1.0, k))
        lone = L.pairs(n)[j][0] == L.pairs(n)[j][1]
        col = GOLD if lone else AQUA
        G.rrect(img, (xa, CHIP_Y - 24 + dy, xb, CHIP_Y + 24 + dy), 14, tuple(int(c * .22) for c in col))
        G.polyline(img, [(xa, CHIP_Y - 24 + dy), (xb, CHIP_Y - 24 + dy), (xb, CHIP_Y + 24 + dy), (xa, CHIP_Y + 24 + dy)],
                   col, 2, closed=True)
        Ty.put(img, str(d), (xa + xb) / 2, CHIP_Y + dy, px, 900, col, "mm", min(1.0, k), tag=f"ch{i}_{q_}")
        if q_ + 1 < len(cs) and cs[q_ + 1][2] == j and cs[q_ + 1][0] <= t:
            Ty.put(img, "\u00d7", xb + 11, CHIP_Y, 24, 800, LIGHT, "mm", 1.0, tag=f"x{i}_{q_}")
        pz = M.pulse(t, tc, .35)
        if pz > 0:
            G.rrect(light, (xa, CHIP_Y - 24, xb, CHIP_Y + 24), 14, tuple(int(c * .6 * pz) for c in col))
        if lone and k > .5:
            G.ellipse_arc(light, ((xa + xb) / 2, CHIP_Y), ((xb - xa) / 2 + 12, 34), 0, 0, 360,
                          tuple(int(c * (.4 + .3 * M.pulse(t, tc, .6))) for c in GOLD), 3)
    return len(shown)


def panels(img, light, t, T):
    """act 3: lockers 12 and 16 replay their flips, tiles and divisors beneath"""
    k = panel_k(t, T)
    if k <= 0:
        return None
    res = {}
    for i, n in enumerate(SPECIAL):
        kc = M.prog(t, T["lift"] + .25, .4)
        x0p, x1p = PCX[i] - 210, PCX[i] + 210
        lay = img.copy()
        G.rrect(lay, (x0p, 540, x1p, 1310), 26, (10, 14, 22))
        img[:] = G.mix(img, lay, .78 * kc)
        Ty.put(img, f"LOCKER {n}", PCX[i], 572, 32, 900, IVORY, "mm", M.prog(t, T["lift"] + .5, .2), tag=f"pt{i}")
        # the door flies out; on the way it swings shut (the replay starts from shut)
        box, s = big_box(i, k)
        a0 = 1.0 if n in L.SQUARES else 0.0
        a = a0 * (1 - M.prog(t, T["lift"] + .6, .3)) if t < T["a0"] else replay_angle(n, t, T)
        if a0 and T["lift"] + .5 <= t < T["a0"]:
            kr = M.prog(t, T["lift"] + .5, .15) * (1 - M.prog(t, T["a0"] - .1, .1))
            Ty.put(img, "reset: shut", PCX[i], 864, 30, 800, CORAL, "mm", kr, tag=f"rs{i}")
        draw_locker(img, light, box, a, n, s=s, plate_px=21 * s)
        f = replay_flips(n, t, T)
        res[n] = f
        tiles(img, light, t, T, i)
        chip_row(img, light, t, T, i)
        # flip tally beside the door
        if t >= T["a0"]:
            kk = M.prog(t, T["a0"], .2)
            Ty.put(img, f"flips: {f}", PCX[i], 864, 32, 850, LIGHT, "mm", kk, tag=f"fl{i}")
        kv = M.prog(t, T["verd"], .25, M.OUT_BACK)
        if kv > 0:
            op = L.pairs(n)[-1][0] == L.pairs(n)[-1][1]
            txt, col = ("ODD: OPEN", GOLD) if op else ("EVEN: SHUT", CORAL)
            pz = M.pulse(t, T["verd"], .5)
            G.rrect(light, (PCX[i] - 150, VERD_Y - 30, PCX[i] + 150, VERD_Y + 30), 20,
                    tuple(int(c * (.15 + .35 * pz)) for c in col))
            Ty.put(img, txt, PCX[i], VERD_Y, 44, 900, col, "mm", min(1.0, kv), scale=.8 + .2 * min(1.0, kv), tag=f"vd{i}")
    return res


def glare(light, t, T):
    """under the CTA a glare band sweeps the gold square and the open door"""
    if t < T["eq"]:
        return
    ph = ((t - T["eq"]) / 1.2) % 1
    x = PCX[1] - 260 + 520 * ph
    lay = np.zeros_like(light)
    G.poly(lay, [(x, 560), (x + 70, 560), (x - 50, 1290), (x - 120, 1290)], (80, 72, 50))
    m = np.zeros(light.shape[:2], np.uint8)
    m[560:1290, int(PCX[1] - 210):int(PCX[1] + 210)] = 1
    cv2.add(light, lay * m[..., None], dst=light)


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
    G.line(img, (0, gy), (W, gy), (24, 26, 30), 3)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def ordinal(k):
    return {1: "every", 2: "every 2nd", 3: "every 3rd"}.get(k, f"every {k}th")


def hud_rows(t, T, st):
    if t >= T["eq"]:
        return [("ONLY SQUARES STAY OPEN", 54, GOLD), ("divisors pair up, except a square's middle one", 34, LIGHT)], "end"
    if t >= T["lift"]:
        return [("WHY? COUNT THE FLIPS", 56, IVORY), ("lockers 12 and 16: one flip per divisor", 36, LIGHT)], "replay"
    k, m = st["student"], st["open"]
    if t >= T["last"] and k == 100 and m == 10:
        return [("10 OPEN", 62, GOLD), ("1, 4, 9, 16, 25, 36, 49, 64, 81, 100", 36, LIGHT)], "ten"
    if k == 0:
        return [("WHICH STAY OPEN?", 62, GOLD), ("half? none? guess before kid 1", 38, LIGHT)], "q"
    return [(f"KID {k}", 58, IVORY), (f"open lockers: {m}", 40, GOLD)], "pass"


def hud(img, t, T, st):
    rows, key = hud_rows(t, T, st)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "pass") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (10, 14, 22))
    img[:] = G.mix(img, lay, .8)
    y = 306 if len(rows) > 1 else 352
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = "open" if (key == "pass" and i == 1) else f"h{i}"
        if key == "pass" and i == 0:
            tag = "student"
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .7 + 30
    rule = "kid k flips lockers k, 2k, 3k, ..." if t < T["lift"] else "a flip opens a shut door, shuts an open one"
    Ty.put(img, rule, SX, 440, 32, 700, (170, 184, 204), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- scene
def scene_angles(t, T, dd):
    return {n: dd.angle(n, t) for n in range(1, 101)}


def rise_offset(n, t):
    """the bank rises into place row by row in the opening (bottom rows first); frame 0 already shows most of it"""
    r = (n - 1) // 10
    t0 = -.5 + .09 * (9 - r)
    u = min(1.0, max(0.0, (t - t0) / .45))
    u = 1 - (1 - u) ** 3
    return 120 * (1 - u), u


def camera(img, t, T):
    s = (1 + .06 * (1 - M.prog(t, 0, 1.8, M.NATURAL)) + .03 * M.prog(t, T["cta"], 2.2, M.NATURAL)
         + .07 * M.prog(t, T["fin"], T["lift"] - T["fin"], M.NATURAL) * (1 - M.prog(t, T["lift"], .5, M.NATURAL)))
    if abs(s - 1) < 1e-4:
        return img
    cx, cy = 540.0, 950.0
    A = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    dd = D(T)
    st = dict(student=dd.student(t), open=len(dd.open_set(t)))
    light = light_base().copy()
    if t < .6:
        img = backdrop().copy()
        wc = wall_closed()
        for n in range(1, 101):
            dy, u = rise_offset(n, t)
            x0, y0, x1, y1 = [int(v) for v in cell(n)]
            src = wc[y0:y1, x0:x1]
            yy0 = int(y0 + dy)
            yy1 = min(int(WY1), yy0 + (y1 - y0))
            if yy1 > yy0:
                img[yy0:yy1, x0:x1] = (src[:yy1 - yy0].astype(np.float32) * (.4 + .6 * u)).astype(np.uint8)
    else:
        img = wall_closed().copy()
    angles = scene_angles(t, T, dd)
    draw_wall(img, light, t, T, angles)
    if t < T["lift"]:
        touch_flash(img, light, t, T, dd)
    if t < T["p1"]:
        scan_flash(img, light, t, T)
    kb = back_k(t, T)
    kd = max(M.prog(t, T["last"], .7) * (1 - M.prog(t, T["lift"], .3)), kb)
    if kd > 0:                                    # the reveal: every shut door sinks into shadow
        for n in range(1, 101):
            if angles[n] <= 0:
                x0, y0, x1, y1 = [int(v) for v in cell(n)]
                img[y0:y1, x0:x1] = (img[y0:y1, x0:x1].astype(np.float32) * (1 - .5 * kd)).astype(np.uint8)
    labels = square_labels(img, light, t, T, kb) if (t < T["lift"] + .2 or kb > 0) else []
    # act 3: the bank slides down and darkens while 12 and 16 fly out
    kp = panel_k(t, T) * (1 - kb)
    if kp > 0:
        dy = int(1000 * kp)
        wall = img[int(WY0) - 40:int(WY1) + 6].copy()
        lwall = light[int(WY0) - 40:int(WY1) + 6].copy()
        base = backdrop_bare().copy()
        y0 = int(WY0) - 40 + dy
        hh = min(H - y0, wall.shape[0])
        img = base
        light = light_base().copy()
        if hh > 0:
            img[y0:y0 + hh] = (wall[:hh].astype(np.float32) * (1 - .55 * kp)).astype(np.uint8)
            light[y0:y0 + hh] = (lwall[:hh].astype(np.float32) * (1 - .8 * kp)).astype(np.uint8)
        pass
    reflection(img, light)
    if kb > 0:
        base, lbase = img.copy(), light.copy()
        res = panels(img, light, t, T)
        dy = int(1150 * kb)
        y0, y1 = 530, 1320
        if y1 - dy > y0 - 100:
            src0 = max(y0, y0 + (y0 - 100 - (y0 - dy)) if y0 - dy < 0 else y0)
            a0 = max(y0 - dy, 486)
            s0 = a0 + dy
            if y1 - dy > a0:
                base[a0:y1 - dy, 80:980] = img[s0:y1, 80:980]
                lbase[a0:y1 - dy, 80:980] = light[s0:y1, 80:980]
        img, light = base, lbase
        # the sliding card occludes what is under it: its text leaves the collision registry, and the wall labels
        # it covers are hidden (not drawn over), so they leave it too while the card passes
        pref = ("pt", "vd", "fl", "ch", "tw", "th", "x0_", "x1_")
        Ty.REG[:] = [(tg, bx) for tg, bx in Ty.REG if not (tg.startswith(pref) or (tg.startswith("sq") and kb < 1))]
    else:
        res = panels(img, light, t, T)
        glare(light, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .35).astype(np.uint8), dst=img)
    img = camera(img, t, T)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T, st)
    frame.state = dict(st=st, res=res, labels=labels)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who says half."), 1450, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=50)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    st = fs.get("st")
    rows, key = getattr(hud, "state", ([], ""))
    if st is None:
        return out
    dd = D(T)
    if key == "pass":
        out.append(("HUD student = model", int(rows[0][0].split()[1]), dd.student(t)))
        out.append(("HUD open = doors open", int(rows[1][0].split()[-1]), len(dd.open_set(t))))
    if key == "ten":
        out.append(("ten open = the squares", sorted(dd.open_set(t)), L.SQUARES))
    res = fs.get("res")
    if res:
        for n, f in res.items():
            out.append((f"replay flips {n} <= divisors", f <= len(L.divisors(n)), True))
        if t >= T["verd"]:
            out.append(("12 flips = 6 divisors", res[12], len(L.divisors(12))))
            out.append(("16 flips = 5 divisors", res[16], len(L.divisors(16))))
    for n in fs.get("labels", []):
        if t < T["lift"]:
            out.append((f"label {n} is open", dd.is_open(n, t), True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _clank(seed, g=.5, bright=1.0):
    """a steel locker door: latch click plus a short metallic ring"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.22 * S.SR)) / S.SR
    f = rng.uniform(380, 520)
    x = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) * np.exp(-t * d)
            for a, m, d in ((.8, 1.0, 26), (.5, 2.71, 38), (.35, 4.13, 55), (.2, 6.3, 70)))
    click = S._bp(rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 260) * 1.2 * bright
    return S._norm(x + click, g).astype(np.float32)


def _cluster(offsets, gain, seed):
    """one pass: a clank per flipped door at its offset"""
    n = int((max(offsets) + .3) * S.SR)
    out = np.zeros(n, np.float32)
    for j, off in enumerate(offsets):
        c = _clank(seed * 131 + j, 1.0)
        a = int(off * S.SR)
        seg = c[: n - a] * gain
        out[a:a + len(seg)] += seg
    return out


def _whoosh(dur=.4, g=.22, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _tick(f, g):
    t = np.arange(int(.35 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + .5 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 22)
    return S._norm(x, g).astype(np.float32)


def events(T):
    ev = []
    dd = D(T)
    by = {}
    for te, k, n in dd.events:
        by.setdefault(k, []).append(te)
    for k, ts in by.items():
        t0 = min(ts)
        offs = [x - t0 for x in ts]
        g = .5 / math.sqrt(len(ts)) + (.12 if len(ts) == 1 else 0)
        if k <= 3:
            g = .9 / math.sqrt(len(ts)) * 1.4
        reg(f"lk_p{k}", lambda offs=offs, g=g, k=k: _cluster(offs, g, k))
        ev.append((f"lk_p{k}", t0))
    reg("lk_thud", lambda: (S.thud() * .75).astype(np.float32))
    reg("lk_shim", lambda: (S.glass(2093.0, 1.6) * .3).astype(np.float32))
    reg("lk_sw", lambda: _whoosh(.5, .2))
    reg("lk_rise", lambda: (S.riser(1.0) * .16).astype(np.float32))
    ev += [("lk_thud", T["last"]), ("lk_shim", T["last"] + .02), ("lk_rise", T["last"] - 1.0)]
    scale = [523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5, 1174.7, 1318.5]
    for j in range(10):
        tj = T["sq0"] + (T["sq1"] - T["sq0"]) * j / 9
        reg(f"lk_n{j}", lambda j=j: _tick(scale[j], .22))
        ev.append((f"lk_n{j}", tj))
    reg("lk_scan", lambda: _tick(2093.0, .05))
    for n in range(1, 101, 3):
        ev.append(("lk_scan", .3 + (T["p1"] - .75) * (n - 1) / 99))
    ev.append(("lk_sw", T["lift"]))
    ev.append(("lk_sw", T["burst"] - .05))
    for i, n in enumerate(SPECIAL):
        for q_, (tc, d, j) in enumerate(chips(n, T)):
            reg(f"lk_c{n}_{q_}", lambda q_=q_, n=n: (_clank(900 + n * 10 + q_, .4)))
            ev.append((f"lk_c{n}_{q_}", tc))
    reg("lk_tk", lambda: _tick(1568.0, .2))
    ev += [("lk_thud", T["verd"]), ("lk_shim", T["verd"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.0)


def stills(T, end):
    return [0, .3, .9, T["p1"] + .3, T["p1"] + .8, T["p2"] + .4, T["p3"] + .4, T["t4"] + .4, (T["t4"] + T["fin"]) / 2,
            T["fin"] - .4, T["fin"] + .1, T["sq0"] + .3, T["sq1"] + .2, T["lift"] + .3, T["burst"] + .3, T["a0"] + .3,
            T["a1"] + .4, T["a2"] + .4, T["verd"] + .3, T["eq"] + .4, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "durs")},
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
                              dips=lambda T: [(T["last"] - .1, T["last"] + .7, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8121,
                              stills=stills, allow=("open", "student", "fl0", "fl1"))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
