"""805 Score Lab: the chocolate box (studio-odds-v1). Pillar D, patterns and proofs without words.

Question: add up the first ten odd numbers, 1 + 3 + 5 + ... + 19. Quick guess?
Act 1 (signature): each odd number arrives as one rigid L of chocolates (1, 3, 5, ... pieces) that slides in from the
corner and wraps the square already in the walnut tray; the tray grows with it, the side labels read k and k, and the
running total reads 1, 4, 9, 16, ... The tenth L (19 pieces) closes a 10 x 10 box: exactly 100, and the tray's gold
rim locks.
Second, bigger reveal in a new representation: the box turns 45 degrees; its rows now hold 1, 2, ..., 10, ..., 2, 1
chocolates. Row by row they slide out into left-aligned bars (a sideways mountain) with their counts: 100 again.
Scale: the chocolates fly back into the box and the camera pulls back while L's 11 to 100 sweep on: the first hundred
odd numbers fill a 100 x 100 box of 10,000.

One authoritative model: build/studio/odds_model.py. Verified in docs/studio/verification/studio-odds-v1.md.
Environment: a chocolatier's black marble bench at night under one warm lamp, a walnut tray with a gold rim; dark and
milk chocolate pralines alternate by L (one colour per odd number). All procedural.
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
import odds_model as OM  # noqa: E402

ID = "studio-odds-v1"
W, H = G.W, G.H
SX = 512.0
C = (540.0, 905.0)
FRAME_W = 700.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
WARM = (255, 214, 150)
DARK, MILK = (70, 40, 26), (134, 84, 50)
WALNUT, WALNUT_HI = (74, 46, 28), (120, 80, 48)
N = OM.N

beats = [R.Beat(say="Add the first ten odd numbers.",
                show="Add the first *ten odd numbers.*"),
         R.Beat(say="One, then four, then nine. Each wraps the box as an L.",
                show="1, then 4, then 9. Each wraps the box as an *L.*"),
         R.Beat(say="Always a perfect square. Ten of them make exactly one hundred.",
                show="Always a *perfect square.* Ten of them make exactly *100.*", think=.1),
         R.Beat(say="Now turn the box. Its rows count up to ten, and back down.",
                show="Now *turn* the box. Its rows count up to *10,* and back *down.*"),
         R.Beat(say="Fifty five plus forty five.",
                show="*55* plus *45.*"),
         R.Beat(say="The first hundred? Ten thousand.",
                show="The first *100?* Ten *thousand.*", think=.1),
         R.Beat(say="Send this to someone who adds them one by one.",
                show="Send this to someone who adds them one by one.")]


# ---------------------------------------------------------------- timing and the one clock
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    dock = [0.0] * (N + 1)
    dock[1] = .95
    dock[2] = word_t(tl, 1, "4") - .04
    dock[3] = word_t(tl, 1, "9") - .04
    dock[4] = dock[3] + .6
    T["one"] = word_t(tl, 1, "1") - .04
    th = word_t(tl, 2, "100") - .06
    span = th - dock[4]
    for k, f in zip(range(5, 11), (.17, .33, .48, .63, .80, 1.0)):
        dock[k] = dock[4] + span * f
    T["dock"] = dock
    T["hund"] = dock[10]
    T["sq"] = word_t(tl, 2, "perfect") - .1
    T["turn"] = word_t(tl, 3, "turn") - .12
    T["rows0"] = word_t(tl, 3, "rows") - .05
    t10 = word_t(tl, 3, "10") + .1
    tdn = word_t(tl, 3, "down") + .15
    rs = []
    for d in range(2 * N - 1):                      # rows 0..9 land by "ten", 10..18 by "down"
        if d <= 9:
            rs.append(T["rows0"] + (t10 - T["rows0"] - .4) * d / 9)
        else:
            rs.append(t10 - .4 + (tdn - t10) * (d - 9) / 9)
    T["row"] = rs
    T["f55"] = word_t(tl, 4, "55") - .05
    T["f45"] = word_t(tl, 4, "45") - .05
    T["again"] = T["f45"] + .5
    T["fly"] = q[5] - .1
    T["big"] = word_t(tl, 5, "thousand") - .05
    T["cta"] = q[6]
    return T


ROW_DUR = .4
FLY_DUR = .55


def kcont(t, T):
    """continuous count of docked L's (for the camera)"""
    d = T["dock"]
    if t <= d[1]:
        return max(0.0, t / d[1])
    for k in range(1, N):
        if t < d[k + 1]:
            return k + (t - d[k]) / (d[k + 1] - d[k])
    return float(N)


def docked(t, T):
    return sum(1 for k in range(1, N + 1) if t >= T["dock"][k])


def act1_view(t, T):
    kc = kcont(t, T)
    region = min(kc + 1.0, N)
    m = max(2.6, region + .55)
    cs = FRAME_W / m
    return cs, (C[0] - region / 2 * cs, C[1] - region / 2 * cs)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def marble():
    """black marble bench with white and gold veins under one warm lamp"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    turb = _noise((H, W), 21, 170) * 1.6 + _noise((H, W), 22, 40) * .35 + _noise((H, W), 25, 9) * .08
    v1 = np.exp(-np.abs(np.sin(xx * .0031 + yy * .0019 + turb * 1.5)) * 22)
    v2 = np.exp(-np.abs(np.sin(xx * -.0012 + yy * .0036 + turb * 1.1 + 1.3)) * 34)
    lamp = np.exp(-((xx - 560) / 700) ** 2 - ((yy - 860) / 820) ** 2)
    base = np.array((20, 19, 21), np.float32)
    img = base[None, None] * (1 + .12 * _noise((H, W), 23, 3)[..., None])
    img += v1[..., None] * np.array((92, 88, 84), np.float32) * .32
    img += v2[..., None] * np.array((150, 118, 64), np.float32) * .3
    img *= (.42 + .9 * lamp)[..., None]
    img += (_noise((H, W), 24, .8) * 3)[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    img = cv2.GaussianBlur(img, (0, 0), 1.1)
    # a second lamp reflection, soft, on the polished stone
    return img


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.08 - .5 * np.hypot((xx - 540) / 760, (yy - 930) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- chocolates
def flavour(k):
    return DARK if k % 2 else MILK


@functools.lru_cache(512)
def praline(s, k_par):
    """a square praline of side s px (RGBA): bevelled, glossy, decorated (dark: gold leaf fleck; milk: cocoa swirl)"""
    s = max(4, int(s))
    base = DARK if k_par else MILK
    bev = max(2, int(s * .13))
    spr = G.block(s, s, base, bevel=bev, radius=max(2, int(s * .17)), top_light=.28, edge_dark=.5).copy()
    if s >= 16:
        col = spr[..., :3].astype(np.float32)
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) / s
        gloss = np.exp(-((xx - .32) / .22) ** 2 - ((yy - .26) / .12) ** 2) * (70 if k_par else 55)
        col += gloss[..., None]
        if k_par:                                   # gold leaf fleck, diagonal
            fl = np.exp(-((xx - yy) / .035) ** 2) * ((xx > .38) & (xx < .66))
            col = col * (1 - fl[..., None] * .8) + np.array((236, 190, 96), np.float32) * fl[..., None] * .8
        else:                                       # a darker piped swirl
            r = np.hypot(xx - .5, yy - .52)
            sw = np.exp(-((r - .2) / .03) ** 2) * (np.arctan2(yy - .52, xx - .5) > -1.2)
            col = col * (1 - sw[..., None] * .45)
        spr[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    return spr


@functools.lru_cache(2048)
def praline_rot(s, k_par, rot_q):
    return G.transform(praline(s, k_par), 1.0, rot_q)


def put_praline(img, shadow, cx, cy, s, k, rot=0.0, alpha=1.0, lift=0.0):
    s = int(round(s))
    if s < 3:
        return
    if shadow is not None and s >= 8:
        o = max(2, s * (.08 + .25 * lift))
        G.rrect(shadow, (cx - s / 2 + o, cy - s / 2 + o * 1.3, cx + s / 2 + o, cy + s / 2 + o * 1.3), max(2, s * .2), 255)
    rq = round(rot / 1.5) * 1.5
    spr = praline_rot(s, k % 2, rq) if rq else praline(s, k % 2)
    h, w = spr.shape[:2]
    G.over(img, spr, cx - w / 2, cy - h / 2, alpha)


def apply_shadow(img, shadow, blur, strength=.55):
    sh = cv2.GaussianBlur(shadow, (0, 0), blur).astype(np.float32) / 255.0
    f = img.astype(np.float32) * (1 - strength * sh[..., None])
    img[:] = np.clip(f, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- positions per act
def cell_act1(cell, cs, o):
    i, j = cell
    return o[0] + (i + .5) * cs, o[1] + (j + .5) * cs


def l_offset(t, T, k):
    """an L slides in rigidly from the outside corner (bottom right) and docks"""
    t1 = T["dock"][k]
    dur = .5 if k <= 4 else min(.45, .3 + .04 * (k - 4))
    if k == 1:
        dur = .95
    if k == N:
        dur = .55
    p = M.prog(t, t1 - dur, dur, M.PRECISE)
    return 1 - p, t >= t1 - dur - (2.6 if k in (2, 3) else 0)


ANG = 45.0


def form_k(t, T, k, n, count):
    """L2 and L3 assemble piece by piece, off to the corner, before they slide in (the L is built from its pieces)"""
    if k not in (2, 3):
        return 1.0
    dur = .5
    t_slide = T["dock"][k] - dur
    t0 = max(T["dock"][k - 1] + .15, t_slide - (2.4 if k == 2 else .7))
    if t >= t_slide or t_slide - t0 < .5:
        return 1.0 if t >= t_slide - .35 else 0.0
    step = (t_slide - t0 - .35) / count
    return M.prog(t, t0 + n * step, .35, M.PRECISE)


def turn_k(t, T):
    return M.prog(t, T["turn"], .8, M.CONTROL)


def cs2():
    return FRAME_W / (N + .55) * .89


def cell_turned(cell, t, T):
    """position and rotation during the turn (about the box centre C)"""
    k = turn_k(t, T)
    cs0 = FRAME_W / (N + .55)
    cs = cs0 + (cs2() - cs0) * k
    a = math.radians(ANG * k)
    x, y = (cell[0] + .5 - N / 2) * cs, (cell[1] + .5 - N / 2) * cs
    return (C[0] + math.cos(a) * x - math.sin(a) * y, C[1] + math.sin(a) * x + math.cos(a) * y), cs, ANG * k


BAR_X0 = 250.0


def row_of(cell):
    return cell[0] + cell[1]


SPLIT = 34.0


def split_k(t, T):
    return M.prog(t, T["f55"] - .1, .4, M.PRECISE) if "f55" in T else 0.0


def row_y(d, t=None, T=None):
    p = cs2() * math.sqrt(.5)
    y = C[1] + (d - (N - 1)) * p
    if T is not None and t is not None:
        k = split_k(t, T) * (1 - M.prog(t, T["fly"], .25))
        y += (-SPLIT / 2 if d <= N - 1 else SPLIT / 2) * k
    return y


def bar_slot(cell, t=None, T=None):
    d = row_of(cell)
    rc = OM.row_cells(d)
    n = rc.index(tuple(cell))
    p = cs2() * math.sqrt(.5)
    return (BAR_X0 + (n + .5) * p, row_y(d, t, T)), p


def row_k(t, T, d):
    return M.prog(t, T["row"][d], ROW_DUR, M.PRECISE)


def rows_landed(t, T):
    return [d for d in range(2 * N - 1) if t >= T["row"][d] + ROW_DUR]


# act 3: the 100 x 100 box
def kvis(t, T):
    t0 = T["fly"] + BACK_DUR
    if t <= t0:
        return float(N)
    x = min(1.0, (t - t0) / (T["big"] - t0))
    return N + (OM.BIG - N) * (x ** 1.6)


def act3_view(t, T):
    kv = kvis(t, T)
    region = min(OM.BIG, math.floor(kv) + 1.0) if kv < OM.BIG else float(OM.BIG)
    region = kv + (1.0 if kv < OM.BIG else 0.0)
    region = min(region, OM.BIG)
    m = region + .55 * (N + .55) / (region + .55) * (region / N) ** 0 * 1.0
    m = region * (1 + .055)
    cs = FRAME_W / m * (1 + .07 * M.prog(t, T["big"] + .25, T.get("end", T["big"] + 4) - T["big"] - .2, None))
    return cs, (C[0] - region / 2 * cs, C[1] - region / 2 * cs)


def bands_shown(t, T):
    return min(OM.BIG, int(math.floor(kvis(t, T) + 1e-9)))


BACK_DUR = .8


def back_row_k(t, T, d):
    """rows slide back into the diamond as rigid rows, bottom row first"""
    st = (2 * N - 2 - d) / (2 * N - 2) * .18
    return M.prog(t, T["fly"] + st, .32, M.PRECISE)


def back_turn_k(t, T):
    return M.prog(t, T["fly"] + .42, .38, M.CONTROL)


# ---------------------------------------------------------------- procedural grid (act 3 outer bands)
def grid_layer(img, t, T, cs, o, k_lo, k_hi, alpha_last):
    """draw L bands k_lo..k_hi (1-based) as praline tiles via a per-pixel map"""
    x0, y0 = o
    side = k_hi * cs
    X0, Y0 = max(0, int(x0)), max(0, int(y0))
    X1, Y1 = min(W, int(math.ceil(x0 + side))), min(H, int(math.ceil(y0 + side)))
    if X1 <= X0 or Y1 <= Y0:
        return
    xs = (np.arange(X0, X1, dtype=np.float32) + .5 - x0) / cs
    ys = (np.arange(Y0, Y1, dtype=np.float32) + .5 - y0) / cs
    ii, jj = np.floor(xs)[None, :], np.floor(ys)[:, None]
    L = np.maximum(ii, jj) + 1
    fu, fv = (xs - np.floor(xs))[None, :], (ys - np.floor(ys))[:, None]
    gap = 0.0 if cs < 9 else (.1 if cs < 14 else .07)
    inside = (fu > gap) & (fu < 1 - gap) & (fv > gap) & (fv < 1 - gap)
    sel = (L >= k_lo) & (L <= k_hi) & inside
    odd = (L % 2 == 1)
    milk = np.array(MILK, np.float32) * (1.0 + .35 * min(1.0, max(0.0, (14 - cs) / 8)))
    base = np.where(odd[..., None], np.array(DARK, np.float32), milk)
    shade = (1.08 + .4 * (.5 - fv) + .12 * (.5 - fu) + .5 * np.exp(-((fu - .32) / .2) ** 2 - ((fv - .26) / .12) ** 2)) if cs >= 6 else np.ones_like(fu * fv) * 1.1
    col = base * (shade[..., None] if np.ndim(shade) else shade)
    a = sel.astype(np.float32)
    if alpha_last < 1:
        a = a * np.where(L == k_hi, alpha_last, 1.0)
    roi = img[Y0:Y1, X0:X1].astype(np.float32)
    img[Y0:Y1, X0:X1] = np.clip(roi * (1 - a[..., None]) + col * a[..., None], 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- tray
def tray(img, light, shadow, t, T, cs, o, k_tray, rimk, rot=0.0, alpha=1.0, size=None):
    if alpha <= 0:
        return
    side = k_tray * cs if size is None else size
    pad = max(8.0, cs * .16)
    if rot == 0:
        box = (o[0] - pad, o[1] - pad, o[0] + side + pad, o[1] + side + pad)
        lay = img.copy()
        G.rrect(shadow, (box[0] + 14, box[1] + 22, box[2] + 14, box[3] + 22), 18, 255)
        G.rrect(lay, box, 16, WALNUT)
        G.rrect(lay, (box[0] + 4, box[1] + 4, box[2] - 4, box[3] - 4), 13, (54, 33, 20))
        rc = tuple(int(WALNUT_HI[c] + (GOLD[c] - WALNUT_HI[c]) * rimk) for c in range(3))
        pts = [(box[0] + 3, box[1] + 3), (box[2] - 3, box[1] + 3), (box[2] - 3, box[3] - 3), (box[0] + 3, box[3] - 3)]
        G.polyline(lay, pts, rc, 3 + 2 * rimk, closed=True)
        img[:] = G.mix(img, lay, alpha)
        if rimk > 0:
            G.polyline(light, pts, tuple(int(c * .5 * rimk) for c in GOLD), 10, closed=True)
        return
    # rotated tray (act 2): a square about C
    half = side / 2 + pad
    a = math.radians(rot)
    corners = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = sx * half, sy * half
        corners.append((C[0] + math.cos(a) * x - math.sin(a) * y, C[1] + math.sin(a) * x + math.cos(a) * y))
    lay = img.copy()
    G.poly(shadow, [(x + 14, y + 22) for x, y in corners], 255)
    G.poly(lay, corners, WALNUT)
    inner = [(C[0] + (x - C[0]) * .985, C[1] + (y - C[1]) * .985) for x, y in corners]
    G.poly(lay, inner, (54, 33, 20))
    G.polyline(lay, corners, GOLD, 4, closed=True)
    img[:] = G.mix(img, lay, alpha)
    G.polyline(light, corners, tuple(int(c * .3 * alpha) for c in GOLD), 8, closed=True)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def odd_sum_text(k):
    if k <= 0:
        return "1 + 3 + 5 + ... + 19 = ?"
    terms = [OM.odd(j) for j in range(1, k + 1)]
    if k <= 4:
        s = " + ".join(str(x) for x in terms)
    else:
        s = f"1 + 3 + ... + {terms[-1]}"
    return f"{s} = {OM.fmt(OM.total(k))}"


def row_sum_text(landed):
    if not landed:
        return "rows: 1, 2, 3 ..."
    r = OM.rows()
    terms = [r[d] for d in landed]
    if len(terms) <= 4:
        s = " + ".join(str(x) for x in terms)
    elif len(terms) <= N:
        s = f"1 + 2 + ... + {terms[-1]}"
    elif len(terms) < 2 * N - 1:
        down = terms[N:]
        s = OM.fmt(sum(OM.rows()[:N])) + " + " + (" + ".join(str(x) for x in down) if len(down) <= 3 else f"{down[0]} + ... + {down[-1]}")
    else:
        s = "1 + 2 + ... + 10 + ... + 2 + 1"
    return f"{s} = {OM.fmt(sum(terms))}"


def hud_rows(t, T):
    if t >= T["fly"]:
        b = bands_shown(t, T)
        big = b >= OM.BIG
        return [(odd_sum_text(b), 60, GOLD if big else IVORY),
                (f"the first {b} odd numbers: {b} x {b}", 40, IVORY if big else GOLD)], "a3"
    if t >= T["turn"]:
        land = rows_landed(t, T)
        done = len(land) == 2 * N - 1
        if t >= T["f45"]:
            return [("55 + 45 = 100", 66, GOLD), ("so 1 + 2 + ... + 10 = 55, for free", 40, IVORY)], "a2h"
        return [(row_sum_text(land), 60, GOLD if done else IVORY),
                ("the same 100, counted up to 10 and back down", 38, IVORY if done else GOLD)], "a2"
    k = docked(t, T)
    if k == 0 or t < T["dock"][2]:
        return [("1 + 3 + 5 + ... + 19 = ?", 64, IVORY), ("the first ten odd numbers, added", 40, GOLD)], "q"
    if k == N:
        return [(odd_sum_text(k), 64, GOLD), ("10 x 10: a perfect square", 42, IVORY)], "a1"
    return [(odd_sum_text(k), 64, IVORY), (f"{k} x {k}: a perfect square", 42, GOLD)], "a1"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 420), 28, (10, 10, 12))
    img[:] = G.mix(img, lay, .8)
    y = 308
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 8 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .6 + .4 * k,
               tag=f"{key}{i}")
        y += px * .7 + 34
    hud.state = (rows, key)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = marble().copy()
    light = np.zeros_like(img)
    shadow = np.zeros((H, W), np.uint8)
    frame.drawn = 0
    frame.bars = 0
    if t < T["turn"]:
        act1(img, light, shadow, t, T)
    elif t < T["fly"]:
        act2(img, light, shadow, t, T)
    else:
        act3(img, light, shadow, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .25).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 12))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who", "adds them one by one."), 1450, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def act1(img, light, shadow, t, T):
    cs, o = act1_view(t, T)
    k = docked(t, T)
    # the tray grows to the new square as each L docks
    kt = 0.0
    for j in range(1, N + 1):
        kt += M.prog(t, T["dock"][j] - .05, .22, M.PRECISE)
    kt = max(kt, .0001)
    rimk = M.prog(t, T["hund"], .25)
    under = img.copy()
    tray(under, light, shadow, t, T, cs, o, max(kt, .4), rimk)
    img[:] = under
    pieces = []
    for j in range(1, N + 1):
        off, vis = l_offset(t, T, j)
        if not vis:
            continue
        d = min(1.4 + .12 * j, (260.0 if j <= 3 else 150.0) / cs) * off
        new = t < T["dock"][j] + .5
        cells = OM.l_cells(j)
        for n_, cell in enumerate(cells):
            x, y = cell_act1(cell, cs, o)
            x, y = x + d * cs * .9, y + d * cs * 1.1
            kf = form_k(t, T, j, n_, len(cells))
            if kf <= 0:
                continue
            y += (1 - kf) * 520
            pieces.append((x, y, j, off, new and t >= T["dock"][j]))
    # shadows first, then pieces
    for x, y, j, off, _ in pieces:
        G.rrect(shadow, (x - cs * .42 + cs * .06 * (1 + 3 * off), y - cs * .42 + cs * .09 * (1 + 3 * off),
                         x + cs * .42 + cs * .06 * (1 + 3 * off), y + cs * .42 + cs * .09 * (1 + 3 * off)), cs * .14, 255)
    apply_shadow(img, shadow, max(2, cs * .08), .6)
    shadow[:] = 0
    for x, y, j, off, fresh in pieces:
        put_praline(img, None, x, y, cs * .86, j)
        if off == 0:
            frame.drawn += 1
        if fresh:                                    # the newest L glows as it lands
            g = 1 - (t - T["dock"][j]) / .5
            G.rrect(light, (x - cs * .4, y - cs * .4, x + cs * .4, y + cs * .4), cs * .14,
                    tuple(int(c * .35 * g) for c in GOLD))
    # "One": the first chocolate pulses when it is named
    pk = M.pulse(t, T["one"], .45) if hasattr(M, "pulse") else 0
    if pk and k >= 1:
        x, y = cell_act1((0, 0), cs, o)
        G.circle(light, (x, y), cs * .6, tuple(int(c * .4 * pk) for c in GOLD))
    # side labels k and k
    if k >= 1:
        kk = M.prog(t, T["dock"][k], .2)
        side = k * cs
        col = GOLD if k == N else IVORY
        Ty.put(img, str(k), o[0] + side / 2, o[1] - max(8, cs * .16) - 34, 40, 900, col, "mm", kk, tag="sideT")
        Ty.put(img, str(k), o[0] - max(8, cs * .16) - 30, o[1] + side / 2, 40, 900, col, "mm", kk, tag="sideL")
    if rimk > 0:
        fl = max(0.0, 1 - (t - T["hund"]) / .6)
        G.rrect(light, (o[0] - 10, o[1] - 10, o[0] + N * cs + 10, o[1] + N * cs + 10), 16,
                tuple(int(c * .25 * fl) for c in GOLD))


def act2(img, light, shadow, t, T):
    kslide = M.prog(t, T["row"][0] - .1, .5)
    rot = ANG * turn_k(t, T)
    tray(img, light, shadow, t, T, cs2(), None, N, 1.0, rot=rot if rot > 0 else 0.0001,
         alpha=1 - M.prog(t, T["rows0"], 1.6), size=N * (FRAME_W / (N + .55) + (cs2() - FRAME_W / (N + .55)) * turn_k(t, T)))
    apply_shadow(img, shadow, 14, .5)
    shadow[:] = 0
    items = []
    for i in range(N):
        for j in range(N):
            cell = (i, j)
            (x, y), cs, r = cell_turned(cell, t, T)
            d = row_of(cell)
            kr = row_k(t, T, d)
            s = cs * .86
            if kr > 0:
                (bx, by), p = bar_slot(cell, t, T)
                lift = math.sin(math.pi * kr) * 18
                x, y = x + (bx - x) * kr, y + (by - y) * kr - lift
                r = ANG * (1 - kr)
                s = s + (p * .86 - s) * kr
            items.append((y, x, s, OM.which_l(cell), r, kr))
    for y, x, s, L, r, kr in items:
        o = s * .08
        G.rrect(shadow, (x - s * .5 + o, y - s * .5 + o * 1.3, x + s * .5 + o, y + s * .5 + o * 1.3), s * .2, 255)
    apply_shadow(img, shadow, 4, .55)
    for y, x, s, L, r, kr in sorted(items, key=lambda a: a[5]):
        put_praline(img, None, x, y, s, L, rot=-r)
    frame.drawn = len(items)
    row_labels(img, light, t, T, 1.0)


def row_labels(img, light, t, T, alpha):
    p = cs2() * math.sqrt(.5)
    rr = OM.rows()
    for d in range(2 * N - 1):
        kl = M.prog(t, T["row"][d] + ROW_DUR - .05, .15) * alpha
        if kl <= 0:
            continue
        Ty.put(img, str(rr[d]), BAR_X0 + rr[d] * p + 22, row_y(d, t, T), 32, 900, GOLD if rr[d] == N else IVORY,
               "lm", kl, tag=f"row{d}")
        frame.bars += 1
    # the halves: a bracket and a total for each (55 on top, 45 below)
    xb = BAR_X0 + N * p + 92
    for key, rows_, tot in (("f55", range(0, N), 55), ("f45", range(N, 2 * N - 1), 45)):
        kh = M.prog(t, T[key], .3) * alpha
        if kh <= 0:
            continue
        y0, y1 = row_y(rows_[0], t, T) - p * .4, row_y(rows_[-1], t, T) + p * .4
        lay = img.copy()
        G.line(lay, (xb, y0), (xb, y1), GOLD, 4)
        G.line(lay, (xb - 14, y0), (xb, y0), GOLD, 4)
        G.line(lay, (xb - 14, y1), (xb, y1), GOLD, 4)
        G.line(lay, (xb, (y0 + y1) / 2), (xb + 14, (y0 + y1) / 2), GOLD, 4)
        img[:] = G.mix(img, lay, kh)
        Ty.put(img, str(tot), xb + 30, (y0 + y1) / 2, 62, 900, GOLD, "lm", kh, tag=f"half{tot}")
        fl = max(0.0, 1 - (t - T[key]) / .6) * alpha
        if fl > 0:
            for d in rows_:
                yy = row_y(d, t, T)
                G.line(light, (BAR_X0, yy), (BAR_X0 + rr[d] * p, yy), tuple(int(c * .32 * fl) for c in GOLD), int(p * .8))


def act3(img, light, shadow, t, T):
    cs, o = act3_view(t, T)
    b = bands_shown(t, T)
    kv = kvis(t, T)
    # outer bands (L 11 and up), the newest fading in
    if b > N or kv > N:
        hi = min(OM.BIG, int(math.ceil(kv - 1e-9)))
        a_last = 1.0 if hi <= b else (kv - b)
        sh_o = 10 + .02 * (hi * cs)
        G.rrect(shadow, (o[0] + sh_o, o[1] + sh_o * 1.4, o[0] + hi * cs + sh_o, o[1] + hi * cs + sh_o * 1.4), 14, 255)
        apply_shadow(img, shadow, 16, .5)
        shadow[:] = 0
        grid_layer(img, t, T, cs, o, N + 1, hi, a_last)
    # the first 100 slide back into the diamond row by row, then the box turns back and docks in the corner
    items = []
    ka = back_turn_k(t, T)
    for i in range(N):
        for j in range(N):
            cell = (i, j)
            (bx, by), p = bar_slot(cell, t, T)
            kb = back_row_k(t, T, row_of(cell))
            (dx, dy), _, _ = cell_turned(cell, T["turn"] + 5, T)
            x, y = bx + (dx - bx) * kb, by + (dy - by) * kb
            s_ = p * .86 + (cs2() * .86 - p * .86) * kb
            r = ANG * kb
            if ka > 0:
                tx, ty = cell_act1(cell, cs, o)
                x, y = x + (tx - x) * ka, y + (ty - y) * ka
                s_ = s_ + (cs * .86 - s_) * ka
                r = ANG * (1 - ka)
            items.append((x, y, s_, OM.which_l(cell), r))
    for x, y, s_, L, r in items:
        if s_ >= 6:
            put_praline(img, None, x, y, s_, L, rot=-r)
        else:
            G.rrect(img, (x - s_ / 2, y - s_ / 2, x + s_ / 2, y + s_ / 2), 1, flavour(L))
    frame.drawn = len(items)
    # row labels fade out as the pieces leave
    kl = 1 - M.prog(t, T["fly"], .2)
    if kl > 0:
        row_labels(img, light, t, T, kl)
    # the first 10 x 10 outlined in gold once it is small, and the side labels of the big box
    if kv > N + 1:
        kg = M.prog(t, T["fly"] + BACK_DUR + .3, .4)
        G.polyline(img, [(o[0], o[1]), (o[0] + N * cs, o[1]), (o[0] + N * cs, o[1] + N * cs), (o[0], o[1] + N * cs)],
                   GOLD, 2 + kg, closed=True)
    if t >= T["big"]:
        kb = M.prog(t, T["big"], .25)
        side = OM.BIG * cs
        Ty.put(img, "100", o[0] + side / 2, o[1] - 34, 40, 900, GOLD, "mm", kb, tag="bigT")
        Ty.put(img, "100", o[0] - 40, o[1] + side / 2, 40, 900, GOLD, "mm", kb, tag="bigL")
        fl = max(0.0, 1 - (t - T["big"]) / .8)
        G.rrect(light, (o[0] - 6, o[1] - 6, o[0] + side + 6, o[1] + side + 6), 8, tuple(int(c * .22 * fl) for c in GOLD))
        # a slow light sweep keeps the finale moving
        u = ((t - T["big"]) / 2.6) % 1.4 - .2
        cx = o[0] + side * u
        for w_, g in ((60, .05), (24, .08)):
            G.line(light, (cx - side * .5, o[1] + side), (cx + side * .5, o[1]), tuple(int(c * g) for c in WARM), w_)


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    if key == "a1":
        k = docked(t, T)
        out.append(("docked pralines = running total", frame.drawn, OM.total(k)))
        out.append(("HUD total", rows[0][0], odd_sum_text(k)))
        out.append(("square", frame.drawn, k * k))
    if key == "a2":
        land = rows_landed(t, T)
        out.append(("all 100 pralines drawn", frame.drawn, 100))
        out.append(("HUD row sum", rows[0][0], row_sum_text(land)))
    if key == "a3":
        b = bands_shown(t, T)
        out.append(("bands shown = HUD", rows[0][0], odd_sum_text(b)))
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


def _clack(f, g=.28):
    """a praline set down in a wooden tray: a short knock plus a soft body"""
    t = np.arange(int(.18 * S.SR)) / S.SR
    rng = np.random.default_rng(int(f))
    x = S._bp(rng.standard_normal(len(t)), 600, 3200) * np.exp(-t * 60)
    x += np.sin(2 * np.pi * f * t) * np.exp(-t * 30) * .8
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _rush(dur, g=.18):
    """the big box filling: a rising granular patter"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(9)
    x = S._bp(rng.standard_normal(len(t)), 1200, 6000) * (rng.random(len(t)) < (.002 + .05 * (t / dur) ** 1.5))
    x = S._lp(x, 5000) * 6 + S._lp(rng.standard_normal(len(t)), 300) * .2 * (t / dur)
    env = np.minimum(1, t / .1) * np.minimum(1, (dur - t) / .1)
    return S._norm(x * env, g).astype(np.float32)


def events(T):
    ev = []
    scale = [392.0, 440.0, 493.9, 523.3, 587.3, 659.3, 740.0, 784.0, 880.0, 987.8]
    for k in range(1, N + 1):
        reg(f"od_c{k}", lambda k=k: _clack(180 + 14 * k, .3))
        reg(f"od_p{k}", lambda k=k: (S.pluck(scale[k - 1], .8) * (.28 if k < N else .4)).astype(np.float32))
        ev += [(f"od_c{k}", T["dock"][k]), (f"od_p{k}", T["dock"][k])]
    reg("od_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("od_glass", lambda: (S.glass(1568.0, 1.4) * .3).astype(np.float32))
    ev += [("od_thud", T["hund"]), ("od_glass", T["hund"] + .02)]
    reg("od_one", lambda: _tick(784.0, .16))
    ev.append(("od_one", T["one"]))
    reg("od_sw", lambda: _whoosh(.7, .2, 250, 2400))
    ev.append(("od_sw", T["turn"]))
    rr = OM.rows()
    for d in range(2 * N - 1):
        f = 523.3 * 2 ** ((rr[d] - 1) / 12)
        reg(f"od_r{d}", lambda f=f: _tick(f, .14, .25, 16))
        ev.append((f"od_r{d}", T["row"][d] + ROW_DUR))
    reg("od_h55", lambda: (S.glass(1174.7, 1.0) * .26).astype(np.float32))
    reg("od_h45", lambda: (S.glass(1318.5, 1.2) * .28).astype(np.float32))
    ev += [("od_h55", T["f55"]), ("od_h45", T["f45"])]
    reg("od_fly", lambda: _whoosh(.55, .18, 500, 3600))
    ev.append(("od_fly", T["fly"]))
    reg("od_rush", lambda: _rush(T["big"] - T["fly"] - BACK_DUR))
    ev.append(("od_rush", T["fly"] + BACK_DUR))
    reg("od_dock", lambda: _clack(260, .3))
    ev.append(("od_dock", T["fly"] + .8))
    reg("od_big", lambda: (S.thud() * .55).astype(np.float32))
    reg("od_shim", lambda: (S.glass(2093.0, 1.6) * .25).astype(np.float32))
    ev += [("od_big", T["big"]), ("od_shim", T["big"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .4, T["cta"] + 2.0)


def stills(T, end):
    d = T["dock"]
    return [0, .3, d[2] - .2, d[2] + .1, d[4] + .1, d[6], d[8] + .1, d[10] - .2, d[10] + .3, T["turn"] + .4,
            T["row"][3], T["row"][9] + .45, T["row"][18] + .45, T["f55"] + .3, T["f45"] + .3, T["fly"] + .25, T["fly"] + .6, T["fly"] + 1.0,
            (T["fly"] + T["big"]) / 2 + .3, T["big"] + .2, T["cta"] + .3, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "dock", "row")},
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
                              dips=lambda T: [(T["hund"] - .1, T["hund"] + .6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8221,
                              stills=stills, allow=("a20",))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
