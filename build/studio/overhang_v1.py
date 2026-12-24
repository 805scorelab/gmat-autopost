"""805 Score Lab: The Leaning Stack (studio-overhang-v1). Pillar E, mathematics of the physical world: the harmonic
block stack (the book-stacking problem).

Question: can four identical blocks, one per level, hang a whole block length past the edge of a table?
Signature mechanism (the mathematics is the spectacle): build from the top. Each new block slides in UNDER the stack
with its right end exactly below the stack's centre of mass (the weight sits on its edge), then the whole stack slides
out by 1/(2k) so the combined centre of mass returns to the table edge. The steps are 1/2, 1/4, 1/6, 1/8; with four
blocks the overhang is 25/24 > 1 and the top block's left end is 1/24 past the edge: it clears the table.
Second reveal, new representation: the steps fall onto a number line end to end. The overhang of n blocks is
(1 + 1/2 + ... + 1/n) / 2, half the harmonic series, which grows without bound: 31 blocks reach 2 lengths, 227 reach 3.

One authoritative model: exact Fractions for every resting position (r_j(m) = sum_{i=j..m} 1/(2i), block length 1),
the in-between motion is the same positions plus eased offsets; every HUD number, dot, bar and sound comes from it.
Assumptions stated on screen and in the caption: identical uniform rigid blocks, one block per level, balanced exactly
at the limit (the harmonic stack is optimal under this restriction; Paterson and Zwick 2009).
Environment: a walnut library desk edge at night, maple blocks, a brass rule, teal panelled wall, warm lamp light.
All art and sound are procedural and original.
"""
import functools
import math
import pathlib
import sys
from fractions import Fraction as Fr

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-overhang-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, SLATE = (246, 240, 226), (242, 200, 112), (168, 190, 190)
DIM = (120, 140, 140)
HB = 0.25                                   # block height in block lengths
NB = 4


# ---------------------------------------------------------------- the model (exact)
def H_(n):
    return sum(Fr(1, i) for i in range(1, n + 1))


def r_end(j, m):
    """right end of block j (1 = top) in the settled harmonic stack of m blocks; table edge at x = 0"""
    return sum(Fr(1, 2 * i) for i in range(j, m + 1))


def overhang(m):
    return r_end(1, m)


assert [overhang(m) for m in range(1, 5)] == [Fr(1, 2), Fr(3, 4), Fr(11, 12), Fr(25, 24)]
assert overhang(4) - 1 == Fr(1, 24)
for m in range(1, 60):                       # every sub-stack balances exactly on the edge below it
    for j in range(1, m + 1):
        com = sum(r_end(i, m) - Fr(1, 2) for i in range(1, j + 1)) / j
        assert com == (r_end(j + 1, m) if j < m else 0)
    assert overhang(m) == H_(m) / 2
N2 = next(n for n in range(1, 400) if H_(n) >= 4)
N3 = next(n for n in range(1, 400) if H_(n) >= 6)
assert (N2, N3) == (31, 227)
HF = [0.0]                                    # float H_n / 2 for the stream (exact checks above)
NEND = 450                                    # after 227 the steps keep landing under the CTA (it never stops)
for n in range(1, NEND + 1):
    HF.append(HF[-1] + 1 / (2 * n))
assert abs(HF[N3] - float(H_(N3) / 2)) < 1e-12

beats = [R.Beat(say="Can four blocks hang a whole block past the table?",
                show="Can four blocks hang a whole block past the *table?*"),
         R.Beat(say="Slide each new block under, weight on its edge.", show="Slide each new block under, weight on its *edge.*"),
         R.Beat(say="Steps of one half, one quarter, one sixth, and one eighth.", show="Steps of one half, one quarter, one sixth, and one *eighth.*"),
         R.Beat(say="Past one whole block. It clears the table.", show="Past *one whole block.* It clears the table."),
         R.Beat(say="End to end, thirty-one blocks reach two, two hundred twenty-seven reach three.",
                show="End to end, thirty-one blocks reach *two,* two hundred twenty-seven reach *three.*", think=.1),
         R.Beat(say="Send this to someone who thinks the edge is the limit.",
                show="Send this to someone who thinks the edge is the limit.")]


def times(tl):
    q = [b["start"] for b in tl]
    e = [b["end"] for b in tl]
    T = {"q": q, "e": e}
    T["slide1"] = (.08, .62)                                  # block 1 slides out to 1/2 by 0.70 s
    T["ghost"] = .78                                          # a ghost copy pushed further tips off (0.78-2.3 s)
    T["words"] = [word_t(tl, 2, w) for w in ("half", "quarter", "sixth", "eighth")]
    T["add"] = {}
    e2 = word_t(tl, 1, "edge") + .12
    s2 = q[1] - .25
    T["add"][2] = (s2, e2 - s2 - .55, .55)                    # (start, in-phase, shift)
    e3 = T["words"][2] + .02
    s3 = e2 + .04
    T["add"][3] = (s3, e3 - s3 - .5, .5)
    s4 = e3 + .04
    e4 = max(T["words"][3] + .05, s4 + 1.15)
    T["add"][4] = (s4, e4 - s4 - .48, .48)
    for k, (s, a, b) in T["add"].items():
        assert a >= .55, (k, a)
    T["done"] = {k: s + a + b for k, (s, a, b) in T["add"].items()}
    s, a, b = T["add"][4]
    # crossing: the top block's left end passes the edge when 11/12 + (1/8) e = 1  ->  e = 2/3 of the eased shift
    T["X1"] = s + a + b * _inv_ease(2 / 3)
    T["push"] = T["done"][4] + .1
    T["P0"] = q[4] - .4                                       # second reveal: steps fall onto the number line
    T["fly"] = [T["P0"] + .1 + .1 * i for i in range(4)]
    T["t2"] = word_t(tl, 4, "two") - .02
    T["t3"] = word_t(tl, 4, "three") - .02
    a5 = M.accel_times(N2 - 4, T["fly"][-1] + .62, T["t2"] - T["fly"][-1] - .62, 1.6)
    a5 = [x - (a5[-1] - T["t2"]) for x in a5]
    a6 = M.accel_times(N3 - N2, T["t2"] + .08, T["t3"] - T["t2"] - .08, 1.5)
    a6 = [x - (a6[-1] - T["t3"]) for x in a6]
    T["land"] = {n: tt for n, tt in zip(range(5, N3 + 1), a5 + a6)}
    T["tail0"] = T["t3"] + .35                               # 228 .. 1000 land at a steady, slowing rate to the end
    T["tailN"] = q[5] + 3.2
    for i, n in enumerate(range(N3 + 1, NEND + 1)):
        T["land"][n] = T["tail0"] + (T["tailN"] - T["tail0"]) * ((i + 1) / (NEND - N3)) ** 1.25
    T["cta"] = q[5]
    return T


def _inv_ease(y, ease=M.CONTROL):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if M.prog(m, 0, 1, ease) < y else (lo, m)
    return (lo + hi) / 2


# ---------------------------------------------------------------- stack state
def stack(t, T):
    """blocks at time t: list of (j, x_left, y_bottom); plus settled count m and the exact overhang shown"""
    a0, d0 = T["slide1"]
    if t < T["add"][2][0]:
        k = M.prog(t, a0, d0, M.CONTROL)
        return [(1, -1.0 + .5 * k, 0.0)], 1 if t >= a0 + d0 else 0
    blocks, m = None, 1
    for k in (2, 3, 4):
        s, a, b = T["add"][k]
        if t < s:
            break
        prev = [(j, float(r_end(j, k - 1)) - 1, (k - 1 - j) * HB) for j in range(1, k)]
        if t < s + a:
            u = (t - s) / a
            lift = HB * (1.12 * M.prog(u, 0, .32, M.CONTROL) - .12 * M.prog(u, .82, .18, M.NATURAL))
            xn = -2.5 + 1.5 * M.prog(u, .05, .8, M.CONTROL)
            blocks = [(j, x, y + lift) for j, x, y in prev] + [(k, xn, 0.0)]
            m = k - 1
        else:
            sh = float(Fr(1, 2 * k)) * M.prog(t, s + a, b, M.CONTROL)
            blocks = [(j, float(r_end(j, k - 1)) - 1 + sh, (k - j) * HB) for j in range(1, k)] + [(k, -1 + sh, 0.0)]
            m = k
    return blocks, m


def shown_overhang(m):
    return overhang(m) if m >= 1 else Fr(0)


# ---------------------------------------------------------------- camera: (scale px per block length, x of edge, y of table top)
K0 = (400.0, 470.0, 1130.0)
K1 = (540.0, 492.0, 1236.0)
K2 = (215.0, 255.0, 960.0)


def cam_at(t, T):
    def lerp(a, b, k):
        return (math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * k), a[1] + (b[1] - a[1]) * k,
                a[2] + (b[2] - a[2]) * k)
    c = K0
    drift = 1 + .035 * M.prog(t, 0, T["push"], M.LINEAR)
    c = (c[0] * drift, c[1], c[2] + 20 * (drift - 1) / .035)
    c = lerp(c, K1, M.prog(t, T["push"] - .1, .75, M.CONTROL))
    if t > T["push"] + .65:
        k = M.prog(t, T["push"] + .65, T["P0"] - T["push"] - .4, M.LINEAR)
        c = (c[0] * (1 + .06 * k), c[1] - 12 * k, c[2] + 26 * k)
    c = lerp(c, K2, M.prog(t, T["P0"] - .25, .9, M.CONTROL))
    if t > T["t3"]:
        k = M.prog(t, T["t3"] + .2, T["tailN"] - T["t3"], (.4, 0, .6, 1))
        c = (c[0] * (1 - .1 * k), c[1], c[2] - 24 * k)
    return c


def P(cam, x, y):
    s, xe, yt = cam
    return xe + x * s, yt - y * s


# ---------------------------------------------------------------- art: wall, desk, maple blocks
@functools.lru_cache(1)
def wall():
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((18, 40, 44), np.float32)
    g = 1.0 - .45 * (yy / H)
    img = base[None, None, :] * g[..., None]
    lamp = np.exp(-(((xx - 160) / 620) ** 2 + ((yy - 380) / 760) ** 2))
    img += lamp[..., None] * np.array((70, 52, 30), np.float32)
    n = cv2.resize(rng.standard_normal((H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    img += n[..., None] * 2.2
    vig = np.clip(1.15 - .5 * np.hypot((xx - 540) / 800, (yy - 900) / 1150) ** 1.8, .35, 1.1)
    return np.clip(img * vig[..., None], 0, 255).astype(np.float32)


def background(cam, t):
    img = wall().copy()
    s, xe, yt = cam
    off = (xe * .25) % 180                                   # panel seams drift with the camera (parallax)
    for i in range(-1, 8):
        x = 40 + i * 180 + off
        if -4 < x < W + 4:
            img[:, int(x):int(x) + 2] *= .86
            img[:, int(x) + 2:int(x) + 3] *= 1.06
    rail = yt - 1.9 * s * .35 - 260                           # chair rail far behind
    if 0 < rail < H - 6:
        img[int(rail):int(rail) + 5] *= .8
        img[int(rail) + 5:int(rail) + 7] *= 1.1
    return np.clip(img, 0, 255).astype(np.uint8)


def _grain(seed, w, h, freq=26, base=(222, 184, 128), amp=.11, ring=True):
    rng = np.random.default_rng(seed)
    a = cv2.resize(rng.standard_normal((freq, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(rng.standard_normal((freq * 3, 18)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = 6 * np.sin(xx / w * 2 * math.pi * (1 + rng.random()) + rng.random() * 6)
    stripes = np.sin((yy + warp + a * 9) / h * math.pi * (freq * .9)) * .5 + .5
    v = .6 * stripes ** 3 + .35 * b + .25 * a
    img = np.array(base, np.float32)[None, None, :] * (1 + amp * (v - .4)[..., None])
    return img


@functools.lru_cache(8)
def block_tex(j):
    w, h = 800, 200
    img = _grain(100 + j, w, h, freq=22 + 3 * j, base=(226, 186, 128) if j % 2 else (214, 172, 116))
    yy = np.arange(h, dtype=np.float32)[:, None]
    img *= (1.06 - .14 * (yy / h))[..., None]                 # lit from above
    img[:6] = img[:6] * 1.16
    img[-5:] *= .72
    img[:, :7] *= .82
    img[:, -7:] *= .82
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def desk_tex():
    w, h = 1600, 640                                        # 320 px per block length; x -5..0, y -2..0
    img = _grain(7, w, h, freq=34, base=(84, 52, 34), amp=.18)
    yy = np.arange(h, dtype=np.float32)[:, None]
    img *= (1.0 - .35 * (yy / h))[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def paste_rect(img, tex, x0, y0, x1, y1, alpha=1.0):
    """tex resized into the screen rectangle (sub-pixel edges approximated by coverage on the border columns)"""
    X0, Y0, X1, Y1 = int(math.floor(x0)), int(math.floor(y0)), int(math.ceil(x1)), int(math.ceil(y1))
    if X1 <= 0 or Y1 <= 0 or X0 >= W or Y0 >= H or X1 - X0 < 2 or Y1 - Y0 < 2:
        return
    sw, sh = X1 - X0, Y1 - Y0
    t = cv2.resize(tex, (sw, sh), interpolation=cv2.INTER_AREA if sw < tex.shape[1] else cv2.INTER_LINEAR).astype(np.float32)
    a = np.ones((sh, sw), np.float32) * alpha
    a[:, 0] *= 1 - (x0 - X0)
    a[:, -1] *= 1 - (X1 - x1)
    a[0, :] *= 1 - (y0 - Y0)
    a[-1, :] *= 1 - (Y1 - y1)
    cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
    sub = t[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0]
    aa = a[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0][..., None]
    roi = img[cy0:cy1, cx0:cx1].astype(np.float32)
    img[cy0:cy1, cx0:cx1] = (roi * (1 - aa) + sub * aa).astype(np.uint8)


def depth(cam):
    return (.075 * cam[0], -.055 * cam[0])


def draw_desk(img, cam):
    s, xe, yt = cam
    dx, dy = depth(cam)
    # top surface (seen at a slight angle), then the front face with a brass trim
    top = [P(cam, -6, 0), P(cam, 0, 0), (xe + dx, yt + dy), (xe - 6 * s + dx, yt + dy)]
    G.poly(img, top, (104, 68, 44))
    G.line(img, (xe - 6 * s + dx, yt + dy), (xe + dx, yt + dy), (128, 88, 58), 2)
    side = [P(cam, 0, 0), (xe + dx, yt + dy), (xe + dx, H + 40), (xe, H + 40)]
    G.poly(img, side, (40, 25, 17))
    paste_rect(img, desk_tex(), xe - 5 * s, yt, xe, yt + 2 * s)
    if xe - 5 * s > 0:
        G.poly(img, [(0, yt), (xe - 5 * s, yt), (xe - 5 * s, H), (0, H)], (60, 38, 26))
    trim = max(3.0, .03 * s)
    G.poly(img, [(-10, yt), (xe, yt), (xe, yt + trim), (-10, yt + trim)], (214, 170, 92))
    G.line(img, (-10, yt + trim), (xe, yt + trim), (120, 86, 40), 2)
    G.line(img, (xe, yt), (xe, H + 10), (150, 110, 60), 2)
    # soft shadow of the desk top edge onto the front face
    lay = img.copy()
    G.poly(lay, [(-10, yt + trim), (xe, yt + trim), (xe, yt + trim + .12 * s), (-10, yt + trim + .12 * s)], (20, 12, 8))
    img[:] = G.mix(img, lay, .35)


def draw_block(img, cam, x, y, j, alpha=1.0, rot=0.0, pivot=None, outline=None):
    s = cam[0]
    dx, dy = depth(cam)
    tint_top = (238, 206, 152) if j % 2 else (230, 194, 140)
    tint_end = (176, 132, 84)
    if rot:
        # rotated block (the ghost): flat polygons only
        px, py = pivot
        c, sn = math.cos(rot), math.sin(rot)

        def rp(X, Y):
            u, v = X - px, Y - py
            return P(cam, px + u * c - v * sn, py + u * sn + v * c)
        lay = img.copy()
        corners = [rp(x, y), rp(x + 1, y), rp(x + 1, y + HB), rp(x, y + HB)]
        G.poly(lay, [(a + dx, b + dy) for a, b in corners[2:]] + corners[2:][::-1], tint_top)
        G.poly(lay, corners, (212, 172, 118))
        G.polyline(lay, corners, (255, 240, 210), 2, closed=True)
        img[:] = G.mix(img, lay, alpha)
        return
    x0, y0 = P(cam, x, y + HB)
    x1, y1 = P(cam, x + 1, y)
    lay = img if alpha >= 1 else img.copy()
    G.poly(lay, [(x0, y0), (x1, y0), (x1 + dx, y0 + dy), (x0 + dx, y0 + dy)], tint_top)          # top face
    G.poly(lay, [(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)], tint_end)          # end grain
    for kk in range(1, 4):
        G.line(lay, (x1 + dx * kk / 4, y0 + dy * kk / 4), (x1 + dx * kk / 4, y1 + dy * kk / 4), (160, 118, 74), 1)
    paste_rect(lay, block_tex(j), x0, y0, x1, y1)
    G.line(lay, (x0, y0), (x1, y0), (252, 226, 178), max(1.0, s * .006))
    if outline:
        G.polyline(lay, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], outline, 3, closed=True)
    if alpha < 1:
        img[:] = G.mix(img, lay, alpha)


def contact_shadow(img, cam, blocks):
    """soft occlusion under every block (onto the block or desk below) and a long shadow on the desk top"""
    s = cam[0]
    m = np.zeros((H // 2, W // 2), np.float32)
    for j, x, y in blocks:
        x0, y0 = P(cam, x + .02, y + .01)
        x1, _ = P(cam, x + 1.0, y)
        hgt = max(3.0, .05 * s)
        cv2.rectangle(m, (int(x0 / 2), int(y0 / 2)), (int(x1 / 2), int((y0 + hgt) / 2)), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(1.5, s * .012))
    m = cv2.resize(m, (W, H))
    img[:] = (img.astype(np.float32) * (1 - .45 * np.clip(m, 0, 1))[..., None]).astype(np.uint8)


# ---------------------------------------------------------------- overlays: balance dots, steps, goal, number line
def frac(img, f, x, y, px, col, alpha=1.0, tag="f", anchor="m", weight=900):
    """stacked fraction centred (anchor m) or left-aligned (l) at x, its bar at y; returns width"""
    if f.denominator == 1:
        b = Ty.put(img, str(f.numerator), x, y, px * 1.15, weight, col, ("l" if anchor == "l" else "m") + "m", alpha, tag=tag + "w")
        return (b[2] - b[0]) if b else 0
    ns, ds = str(f.numerator), str(f.denominator)
    wd = max(Ty.measure(ns, px, weight)[0], Ty.measure(ds, px, weight)[0]) + px * .25
    cx = x + wd / 2 if anchor == "l" else x
    Ty.put(img, ns, cx, y - px * .5, px, weight, col, "mm", alpha, tag=tag + "n")
    Ty.put(img, ds, cx, y + px * .62, px, weight, col, "mm", alpha, tag=tag + "d")
    lay = img.copy()
    G.line(lay, (cx - wd / 2, y + px * .05), (cx + wd / 2, y + px * .05), col, max(2, px * .07))
    img[:] = G.mix(img, lay, alpha)
    return wd


def com_marks(img, cam, blocks, t, T, alpha=1.0):
    """for every support, a gold point where the weight above it acts; a plumb thread from the whole stack's
    centre of mass to the table"""
    if alpha <= 0 or not blocks:
        return
    bl = sorted(blocks, key=lambda b: -b[2])                 # top first
    lay = img.copy()
    for i in range(1, len(bl)):
        above = bl[:i]
        if abs(bl[i][2] + HB - above[-1][2]) > 1e-6:          # lifted stack: not resting on this block
            continue
        cx = sum(x + .5 for _, x, _ in above) / len(above)
        p = P(cam, cx, bl[i][2] + HB)
        G.circle(lay, p, max(4.0, cam[0] * .016), GOLD)
    resting = all(abs(b[2] - (len(bl) - 1 - i) * HB) < 1e-6 for i, b in enumerate(bl))
    cx = sum(x + .5 for _, x, _ in bl) / len(bl)
    cy = sum(y + HB / 2 for _, _, y in bl) / len(bl)
    if resting:
        p0, p1 = P(cam, cx, cy), P(cam, cx, 0)
        G.dashed(lay, p0, p1, GOLD, 2, 10, 8)
        G.circle(lay, p0, max(6.0, cam[0] * .022), GOLD)
        G.circle(lay, p0, max(3.0, cam[0] * .010), (60, 40, 20))
        G.circle(lay, p1, max(5.0, cam[0] * .018), GOLD)
    img[:] = G.mix(img, lay, alpha)


def step_bars(blocks, m):
    """the exact steps of the settled stack: (k, x0, x1, y) where block k overhangs the support below by 1/(2k)"""
    if m < 1 or len(blocks) != m:
        return []
    out = []
    for k in range(1, m + 1):
        x1 = float(r_end(k, m))
        x0 = float(r_end(k + 1, m)) if k < m else 0.0
        out.append((k, x0, x1, (m - k) * HB))
    return out


def draw_steps(img, cam, bars, t, T, hide=()):
    for k, x0, x1, y in bars:
        if k in hide:
            continue
        w = T["words"][k - 1] if k <= 4 else 99
        on = M.prog(t, w - .12, .2)
        if on <= 0:
            continue
        g = M.pulse(t, w - .1, .5)
        a, b = P(cam, x0, y), P(cam, x1, y)
        th = max(5.0, cam[0] * .022) * (1 + .5 * g)
        lay = img.copy()
        G.poly(lay, [(a[0], a[1] - th / 2), (b[0], b[1] - th / 2), (b[0], b[1] + th / 2), (a[0], a[1] + th / 2)], GOLD)
        img[:] = G.mix(img, lay, on * .95)
        mid = ((a[0] + b[0]) / 2, a[1] + th + 30)
        fk = Fr(1, 2 * k)
        if t < T["P0"]:
            frac(img, fk, mid[0], mid[1], 28, GOLD, on * (1 if t < T["push"] else 1 - M.prog(t, T["push"], .3)),
                 tag=f"st{k}")


def goal(img, cam, t, T, m):
    """the target: a dashed outline of one whole block standing just past the edge, at the top block's level;
    and the dashed edge line"""
    a = 1 - M.prog(t, T["P0"] - .3, .3)
    if a <= 0:
        return
    s = cam[0]
    lay = img.copy()
    top = NB * HB + .12
    G.dashed(lay, P(cam, 0, 0), P(cam, 0, top), (210, 220, 214), 2, 12, 9)
    hit = t >= T["X1"]
    y = (NB - 1) * HB
    col = GOLD if hit else (196, 210, 204)
    pts = [P(cam, 0, y), P(cam, 1, y), P(cam, 1, y + HB), P(cam, 0, y + HB), P(cam, 0, y)]
    if not hit:
        for p0, p1 in zip(pts, pts[1:]):
            G.dashed(lay, p0, p1, col, 3, 16, 10)
    if hit:
        G.poly(lay, pts[:4], (240, 196, 100))
    img[:] = G.mix(img, lay, a * (.8 if not hit else .22 * (1 - M.prog(t, T["P0"] - .6, .3))))
    if not hit:
        p = P(cam, .5, y + HB)
        Ty.put(img, "goal: fully past the edge", p[0], p[1] - 62, 30, 700, (206, 218, 212), "mm", a * .95, tag="goal")
    pe = P(cam, 0, top)
    ae = a * (1 - M.prog(t, T["X1"] - .2, .2))
    Ty.put(img, "edge", pe[0] - 12, pe[1] + 4, 28, 700, (206, 218, 212), "rm", ae * .9, tag="edge")


def gap_glow(img, cam, t, T):
    """after the crossing: the 1/24 strip between the edge line and the top block's left end lights up"""
    if not (T["X1"] <= t < T["P0"] - .1):
        return
    k = M.prog(t, T["X1"], .25) * (1 - M.prog(t, T["P0"] - .4, .3))
    y = (NB - 1) * HB
    x0, y0 = P(cam, 0, y + HB + .12)
    x1, y1 = P(cam, 1 / 24, y - .02)
    light = np.zeros((H, W, 3), np.uint8)
    col = tuple(int(c * .55 * k) for c in GOLD)
    cv2.rectangle(light, (int(x0), int(y0)), (int(math.ceil(x1)), int(y1)), col, -1)
    G.glow(img, light, sigma=14, gain=1.4)
    lay = img.copy()
    G.line(lay, P(cam, 1 / 24, y - .05), P(cam, 1 / 24, y + HB + .05), (255, 236, 190), 3)
    img[:] = G.mix(img, lay, k)
    if t >= T["push"]:
        kk = M.prog(t, T["push"] + .2, .3) * (1 - M.prog(t, T["P0"] - .4, .3))
        p = P(cam, 0, y + HB / 2)
        frac(img, Fr(1, 24), p[0] - 64, p[1] - 10, 38, GOLD, kk, tag="gap")
        Ty.put(img, "clear of the edge", p[0] - 30, p[1] - 92, 28, 700, GOLD, "rm", kk, tag="gapl")


# number line (second reveal)
NL_DY = .9                                                  # number line below the table top, in block lengths


def nl_y(cam):
    return cam[2] + NL_DY * cam[0] + 40


def seg_col(n):
    return (246, 206, 118) if n % 2 else (214, 160, 72)


def number_line(img, cam, t, T, segs_landed, flying):
    k = M.prog(t, T["P0"] + .5, .3)
    if k <= 0:
        return
    s, xe, yt = cam
    y = nl_y(cam)
    lay = img.copy()
    G.dashed(lay, (xe, yt + 8), (xe, y), (206, 218, 212), 2, 10, 8, k)
    xm = xe + max(3.28, HF[segs_landed] + .3) * s
    G.line(lay, (xe, y + 9), (xe + (xm - xe) * k, y + 9), (150, 170, 166), 3)
    img[:] = G.mix(img, lay, k)
    for v in range(0, 4):
        X = xe + v * s
        if y + 80 > 1405:
            continue
        G.line(img, (X, y + 2), (X, y + 22), IVORY if v else (206, 218, 212), 3)
        Ty.put(img, str(v), X, y + 56, 38, 800, IVORY, "mm", k, tag=f"tick{v}")
    # landed segments end to end from 0: the step of block n has width 1/(2n)
    hgt = 24
    for n in range(1, segs_landed + 1):
        x0 = xe + HF[n - 1] * s
        x1 = xe + HF[n] * s
        if x1 - x0 < .35:
            continue
        G.poly(img, [(x0, y - hgt / 2), (x1, y - hgt / 2), (x1, y + hgt / 2), (x0, y + hgt / 2)], seg_col(n))
    if segs_landed > 30:                                     # the tail: thin segments drawn as one bar, alternating ticks
        x0 = xe + HF[30] * s
        x1 = xe + HF[segs_landed] * s
        G.poly(img, [(x0, y - hgt / 2), (x1, y - hgt / 2), (x1, y + hgt / 2), (x0, y + hgt / 2)], (234, 186, 96))
        for n in range(31, segs_landed + 1, 4):
            X = xe + HF[n] * s
            G.line(img, (X, y - hgt / 2), (X, y + hgt / 2), (200, 146, 64), 1)
    for (x0w, x1w, yy, n) in flying:
        a, b = (xe + x0w * s, yy), (xe + x1w * s, yy)
        G.poly(img, [(a[0], yy - hgt / 2), (b[0], yy - hgt / 2), (max(b[0], a[0] + 1.5), yy + hgt / 2), (a[0], yy + hgt / 2)], seg_col(n))
    # the first four steps keep their fractions above the line
    for i, n in enumerate((1, 2, 3, 4)):
        if segs_landed >= n:
            mx = xe + (HF[n - 1] + HF[n]) / 2 * s
            kk = M.prog(t, T["fly"][i] + .55, .2) * (1 - M.prog(t, T["t2"] - .5, .3))
            frac(img, Fr(1, 2 * n), mx, y - (122 if n == 4 else 70), 30 if n > 1 else 34, IVORY, kk, tag=f"nf{n}")
    # crossings: 4 blocks pass 1, 31 pass 2, 227 pass 3
    for v, n, tt in ((1, 4, T["fly"][-1] + .55), (2, N2, T["t2"]), (3, N3, T["t3"])):
        if t >= tt:
            g = M.pulse(t, tt, .5)
            X = xe + v * s
            kk = M.prog(t, tt, .2)
            if g > 0:
                lay = img.copy()
                G.circle(lay, (X, y), 26 * (1 + g), GOLD, 3)
                img[:] = G.mix(img, lay, g)
            Ty.put(img, f"{n}", X, y + 108, 40 if v > 1 else 32, 900, GOLD if v > 1 else SLATE, "mm", kk,
                   scale=1 + .2 * g, tag=f"cross{v}")
            Ty.put(img, "blocks", X, y + 146, 26, 700, GOLD if v > 1 else SLATE, "mm", kk, tag=f"crossb{v}")
    if t >= T["t3"] + .15:
        kk = M.prog(t, T["t3"] + .15, .4)
        X = xe + (HF[segs_landed] + .04) * s
        lay = img.copy()
        G.line(lay, (X, y), (X + .2 * s * kk, y), GOLD, 4)
        G.poly(lay, [(X + .2 * s * kk + 14, y), (X + .2 * s * kk, y - 9), (X + .2 * s * kk, y + 9)], GOLD)
        img[:] = G.mix(img, lay, kk)


def flights(t, T, cam, bars):
    """segments in flight: the four steps of the stack fall onto the line; later blocks' steps drop from above"""
    out, landed = [], 0
    y_line = nl_y(cam)
    for i, n in enumerate((1, 2, 3, 4)):
        t0 = T["fly"][i]
        if t < t0:
            continue
        k = M.prog(t, t0, .55, M.CONTROL)
        if k >= 1:
            landed = n
            continue
        src = next(b for b in bars if b[0] == n)
        s, xe, yt = cam
        y0 = yt - src[3] * s
        x0 = src[1] + (HF[n - 1] - src[1]) * k
        x1 = src[2] + (HF[n] - src[2]) * k
        yy = y0 + (y_line - y0) * k - 120 * 4 * k * (1 - k)
        out.append((x0, x1, yy, n))
    for n in range(5, NEND + 1):
        tl = T["land"][n]
        if t >= tl:
            landed = n
            continue
        d = .3 if n <= N2 else .22
        if t >= tl - d:
            k = M.prog(t, tl - d, d, M.NATURAL)
            out.append((HF[n - 1], HF[n], y_line - 36 * (1 - k), n))
    return out, landed


# ---------------------------------------------------------------- HUD
def hud(img, t, T, m, landed, visible=0):
    hud.state = []
    if t < T["P0"] - .05:
        a = 1 - M.prog(t, T["P0"] - .3, .25)
        Ty.put(img, "OVERHANG", SX, 292, 32, 800, SLATE, "mm", a, tag="h1")
        f = shown_overhang(m)
        hit = t >= T["X1"]
        g = M.pulse(t, T["X1"], .45)
        pops = [M.pulse(t, T["done"][k], .3) for k in (2, 3, 4)] + [M.pulse(t, sum(T["slide1"]), .3)]
        sc = 1 + .12 * max(pops) + .15 * g
        col = GOLD if hit else IVORY
        if f == 0:
            Ty.put(img, "0", SX, 410, 96 * sc, 900, col, "mm", a, tag="hv")
        else:
            wd = frac(img, f, SX - 40, 410, 64 * sc, col, a, tag="hv")
            Ty.put(img, "block" if f <= 1 else "blocks", SX - 40 + wd / 2 + 20, 410, 40, 700, col, "lm", a, tag="hu")
        nb = max(m, visible)
        if hit:
            Ty.put(img, "more than one whole block", SX, 530, 36, 800, GOLD, "mm", a * M.prog(t, T["X1"], .2), tag="h3")
        else:
            Ty.put(img, (f"{nb} block" + ("s" if nb != 1 else "") + ", one per level") if nb else "one block on a table",
                   SX, 530, 34, 700, SLATE, "mm", a, tag="h3")
        hud.state = [("overhang shown = model", f, shown_overhang(m))]
    else:
        a = M.prog(t, T["P0"], .3)
        Ty.put(img, "steps laid end to end:", SX, 292, 32, 800, SLATE, "mm", a, tag="r1")
        Ty.put(img, "\u00bd + \u00bc + \u2159 + \u215b + \u2026", SX, 350, 46, 700, IVORY, "mm", a, fam="inter", tag="r2")
        n = max(4, landed) if landed >= 4 else landed
        val = HF[n] if n else 0.0
        if landed >= 4:
            g = max(M.pulse(t, T["t2"], .4), M.pulse(t, T["t3"], .4))
            vs = f"{math.floor(val * 1000 + 1e-9) / 1000:.3f}"
            w1, w2 = Ty.measure(f"{n} blocks", 64, 900)[0], Ty.measure(f"overhang {vs}", 40, 800)[0]
            x0 = SX - (w1 + 30 + w2) / 2
            Ty.put(img, f"{n} blocks", x0, 446, 64, 900, GOLD if g > .3 else IVORY, "lm", a, tag="rn")
            Ty.put(img, f"overhang {vs}", x0 + w1 + 30, 452, 40, 800, GOLD, "lm", a, tag="rv")
            ex = H_(n) / 2
            hud.state = [("overhang decimal = floor(H_n/2)", vs, f"{math.floor(ex * 1000) / 1000:.3f}")] if n in (4, N2, N3, NEND) else []
        Ty.put(img, "one block per level, balanced at the limit", SX, 534, 30, 600, DIM, "mm", a, tag="r3")


# ---------------------------------------------------------------- frame
def ghost(img, cam, t, T):
    """a copy of block 1 pushed further than half tips over the edge and falls (why one block stops at 1/2)"""
    g0 = T["ghost"]
    if not (g0 <= t < g0 + 1.5):
        return
    push = .2 * M.prog(t, g0, .35, M.NATURAL)
    x = -.5 + push
    tip = M.prog(t, g0 + .3, .75, (.55, 0, 1, .45))
    rot = -math.radians(85) * tip
    drop = 1.6 * max(0.0, tip - .45) ** 2
    a = .55 * (1 - M.prog(t, g0 + .95, .5))
    draw_block(img, cam, x, -drop, 1, alpha=a, rot=rot if rot else -1e-4, pivot=(0.0, -drop))
    if t < g0 + .7:
        k = M.prog(t, g0 + .05, .2) * (1 - M.prog(t, g0 + .55, .15))
        cx = x + .5
        p = P(cam, cx, HB / 2)
        lay = img.copy()
        G.circle(lay, p, 9, (240, 110, 90))
        G.dashed(lay, p, P(cam, cx, 0), (240, 110, 90), 2, 8, 6)
        img[:] = G.mix(img, lay, k)
        Ty.put(img, "past half, it tips", p[0] + 40, p[1] - 120, 36, 800, (246, 156, 136), "mm", k, tag="tip")


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1472, ink=IVORY, accent=GOLD, px=48, maxw=820, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    cam = cam_at(t, T)
    img = background(cam, t)
    draw_desk(img, cam)
    blocks, m = stack(t, T)
    contact_shadow(img, cam, blocks)
    for j, x, y in sorted(blocks, key=lambda b: b[2]):
        hit = t >= T["X1"] and j == 1 and t < T["P0"]
        draw_block(img, cam, x, y, j, outline=(255, 226, 150) if hit and M.pulse(t, T["X1"], .6) > .1 else None)
    ghost(img, cam, t, T)
    moving = any(T["add"][k][0] + T["add"][k][1] <= t < T["done"][k] for k in (2, 3, 4))
    bars = step_bars(blocks, m) if not moving else []
    fl, landed = flights(t, T, cam, bars) if t >= T["P0"] else ([], 0)
    hide = {n for n in (1, 2, 3, 4) if t >= T["fly"][n - 1]} if t >= T["P0"] else set()
    draw_steps(img, cam, bars, t, T, hide)
    goal(img, cam, t, T, m)
    com_marks(img, cam, blocks, t, T, alpha=1 - M.prog(t, T["P0"], .3))
    gap_glow(img, cam, t, T)
    number_line(img, cam, t, T, landed, fl)
    hud(img, t, T, m, landed, len(blocks))
    frame.state = (m, landed, blocks)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who thinks", "the edge is the limit."), 1418, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=42, px2=56, gap=68)
    Ty.put(img, "@805scorelab", SX, 1568, 26, 700, (150, 170, 168), "mm", tag="handle")
    return img


def display(t, T):
    m, landed, blocks = frame.state
    out = list(hud.state)
    # drawn positions = exact model whenever the stack is settled
    if m >= 1 and len(blocks) == m and all(abs(b[2] - (m - b[0]) * HB) < 1e-9 for b in blocks):
        settled = all(abs(x + 1 - float(r_end(j, m))) < 1e-9 for j, x, _ in blocks)
        moving = any(T["add"][k][0] + T["add"][k][1] <= t < T["done"][k] for k in (2, 3, 4))
        if not moving and t >= sum(T["slide1"]):
            out.append(("settled stack = harmonic positions", settled, True))
    return out


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _slide(dur=.5, g=.35, lo=300, hi=2400):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000))
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return S._norm(x * env, g)


def _tick(f, g=.4):
    t = np.arange(int(.09 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .3 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 120)
    return S._norm(x, g)


def events(T):
    ev = []
    reg("o_slide", lambda: _slide(.55))
    reg("o_slide_s", lambda: _slide(.4, .25, 500, 3000))
    reg("o_knock", lambda: (S.wood(300) * .9).astype(np.float32))
    reg("o_knock_hi", lambda: (S.wood(420) * .6).astype(np.float32))
    reg("o_fall", lambda: (S.thud() * .4).astype(np.float32))
    notes = [523.3, 659.3, 784.0, 1046.5]
    for i, f in enumerate(notes):
        reg(f"o_pl{i}", lambda f=f: (S.pluck(f, 1.0) * .8).astype(np.float32))
    for i in range(12):
        reg(f"o_tk{i}", lambda i=i: _tick(900 * 2 ** (i / 12)))

    def slam():
        g, d = S.glass(1318.5, 2.2) * .8, S.thud() * .7
        g[:len(d)] += d
        return g.astype(np.float32)
    reg("o_slam", slam)
    reg("o_glass", lambda: (S.glass(1568.0, 1.6) * .8).astype(np.float32))
    reg("o_glass3", lambda: (S.glass(2093.0, 2.2) * .9).astype(np.float32))
    a0, d0 = T["slide1"]
    ev += [("o_slide_s", a0), ("o_knock_hi", a0 + d0)]
    ev += [("o_slide_s", T["ghost"]), ("o_fall", T["ghost"] + 1.05)]
    for k, (s, a, b) in T["add"].items():
        ev.append(("o_slide", s + a * .12))
        ev.append(("o_knock", s + a))
        ev.append(("o_slide_s", s + a + .02))
        ev.append(("o_knock_hi", s + a + b))
    for i, w in enumerate(T["words"]):
        ev.append((f"o_pl{i}", w - .05))
    ev.append(("o_slam", T["X1"]))
    for i, t0 in enumerate(T["fly"]):
        ev.append((f"o_tk{i * 2}", t0 + .55))
    for n in range(5, N3 + 1):
        if n > N3:
            if n % 60 == 0:
                ev.append(("o_tk11", T["land"][n]))
            continue
        if n <= N2 and n % 2 == 1 or n > N2 and n % 12 == 0:
            ev.append((f"o_tk{min(11, 4 + (n - 5) // 12) if n > N2 else (n - 5) // 4 % 12}", T["land"][n]))
    ev.append(("o_glass", T["t2"]))
    ev.append(("o_slam", T["t3"]))
    ev.append(("o_glass3", T["t3"] + .03))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .45


def stills(T, end):
    q = T["q"]
    s2, a2, b2 = T["add"][2]
    s4, a4, b4 = T["add"][4]
    return [0, .4, .75, T["ghost"] + .5, T["ghost"] + 1.0, s2 + a2 * .5, s2 + a2 + .2, T["done"][2] + .1,
            T["add"][3][0] + .5, T["done"][3], s4 + a4 * .6, T["X1"] + .1, T["push"] + .6, T["q"][3] + 1.6, T["fly"][1] + .3,
            T["fly"][3] + .6, T["t2"] + .1, (T["t2"] + T["t3"]) / 2, T["t3"] + .3, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["X1"] - .1, T["X1"] + 1.0, .6), (T["t3"] - .1, T["t3"] + 1.0, .6),
                                              (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.45, display=display, end_at=end_at, seed=7401,
                              tests=lambda T: [(0, 3.0), (T["add"][4][0], T["push"] + 1.0)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
