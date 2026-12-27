"""805 Score Lab: 31 Pieces (studio-cake-v1). Pillar D, patterns and proofs without words.

Question: cut a round cake with one straight cut between every pair of candles on its rim. 1, 2, 4, 8, 16 pieces.
Six candles: 32?
Act 1 (counted objects in motion): candles land one by one and a glowing knife cuts to every earlier candle; every
time the knife reaches an earlier cut (amber spark, a crossing) or the far rim (teal spark) one piece splits off and
flashes; the counter is the number of pieces split so far: 1, 2, 4, 8, 16.
Signature: the sixth candle. Five slow cuts, fifteen splits, the counter stops at 31, one short of 32.
Second, bigger reveal (new representation): every piece lifts out of the cake and flies to a ledger sorted by what
made it: the whole cake 1, one piece per cut 15 (teal), one piece per crossing 15 (amber): 1 + 15 + 15 = 31.
Finale: the pieces fly home, four more candles land and 30 more cuts storm across the cake: 256 pieces, not 512.

One authoritative model: build/studio/cake_model.py. Verified in docs/studio/verification/studio-cake-v1.md.
Environment: a birthday table at night; deep teal linen, a porcelain plate with a gold band, a glossy chocolate
ganache cake with gold leaf, striped wax candles whose flames light the scene. All procedural.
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
import cake_model as CM  # noqa: E402

ID = "studio-cake-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT, ROSE = (250, 242, 226), (246, 196, 92), (222, 214, 204), (255, 128, 128)
TEAL = (96, 214, 200)
CREAM = (255, 236, 200)

# sprite space: the plate and cake are drawn once at full size, centre (C0, C0)
SZ, C0, RC, PR = 1100, 550.0, 420.0, 494.0
HOME = (1.0, 540.0, 905.0)                              # camera (scale, screen x of cake centre, screen y)
SMALL = (0.40, 540.0, 650.0)

A6, A10 = CM.ANG6, CM.ANG6 + CM.ANG10_EXTRA
assert CM.moser(6) == 31 and CM.moser(10) == 256
CANDLE_COL = [(250, 238, 214), (246, 160, 176), (150, 224, 190), (150, 196, 246), (204, 170, 240), (250, 220, 120),
              (250, 150, 120), (110, 210, 210), (250, 196, 150), (190, 180, 250)]

# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Cut a cake between every pair of candles.", show="Cut a cake between every pair of *candles.*"),
         R.Beat(say="Two, four, eight, sixteen. Six candles: thirty-two?", show="*2, 4, 8, 16.* Six candles: *32?*"),
         R.Beat(say="Count the pieces.", show="Count the pieces.", think=1.75),
         R.Beat(say="Thirty-one. Each cut adds a piece, plus one for every crossing.",
                show="*31.* Each cut adds a piece, plus one for every *crossing.*"),
         R.Beat(say="One cake, fifteen cuts, fifteen crossings.", show="*1* cake, *15* cuts, *15* crossings."),
         R.Beat(say="Send this to someone who said thirty-two.", show="Send this to someone who said 32.")]


# ---------------------------------------------------------------- model in sprite space
def sp_of(u):
    return (C0 + RC * u[0], C0 - RC * u[1])


def all_cuts():
    """every cut of the 10-candle cake in cut order (the first 15 are the 6-candle cake)"""
    return CM.cut_events(A10)


CUTS = all_cuts()
assert len(CUTS) == 45 and [len(c[4]) for c in CUTS[:15]] == [len(c[4]) for c in CM.cut_events(A6)]
STAGE = [k for j, k, *_ in CUTS]                       # candle that makes each cut


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    # act 1: candles 1..4 (0-based) land and cut; ends at "sixteen"
    base = [(.15, .45), (.78, .36), (1.68, .26), (2.64, .2)]
    raw_end = 2.72 + 4 * .2
    f = max(.85, (word_t(tl, 1, "16") + .05 - .15) / (raw_end - .15))
    land, sched = {0: -1.0}, []
    ci = 0
    for k in range(1, 5):
        t_l, d = base[k - 1]
        t_l = .15 + (t_l - .15) * f
        d *= f
        land[k] = t_l
        t = t_l + .08 * f
        for _ in range(k):
            sched.append((t, t + d))
            t += d
            ci += 1
    land[5] = max(word_t(tl, 1, "Six") - .05, sched[-1][1] + .15)
    T["q32"] = word_t(tl, 1, "32") - .05
    cs = max(word_t(tl, 2, "Count") - .1, land[5] + .45)
    ce = q[3] - .12
    w = [.55 + len(CUTS[i][4]) + 1 for i in range(10, 15)]
    span = ce - cs - .06 * 4
    t = cs
    for i, wi in enumerate(w):
        d = span * wi / sum(w)
        sched.append((t, t + d))
        t += d + .06
    T["slam"] = q[3]
    T["shrink"] = q[3] + .12
    T["lift0"] = max(word_t(tl, 3, "Each") - .05, T["shrink"] + .5)
    T["fly_cut"] = max(word_t(tl, 3, "cut") - .05, T["lift0"] + .45)
    T["fly_x"] = max(word_t(tl, 3, "crossing") - .45, T["fly_cut"] + 1.0)
    T["p1"], T["p15a"], T["p15b"] = word_t(tl, 4, "1"), word_t(tl, 4, "15"), word_t(tl, 4, "15", 1)
    T["sum"] = tl[4]["end"] - .15
    T["cta"] = q[5]
    T["sum"] = min(T["sum"], T["p15b"] + .55)
    T["ret"] = max(T["cta"] - .3, T["fly_x"] + FLY + SPREAD + .5, T["sum"] + .55)
    T["home"] = T["ret"] + .25 + FLY_BACK
    for i, k in enumerate(range(6, 10)):
        land[k] = T["home"] + .05 + .1 * i
    fs = land[9] + .2
    n_extra = len(CUTS) - 15
    ts = M.accel_times(n_extra + 1, fs, 1.75, 1.6)
    for i in range(n_extra):
        sched.append((ts[i], ts[i + 1] - .01))
    T["land"] = land
    T["sched"] = sched
    T["c16"] = sched[9][1]
    T["c31"] = sched[14][1]
    T["c256"] = sched[-1][1]
    return T


FLY, SPREAD, FLY_BACK = .5, 1.0, .5


@functools.lru_cache(1)
def event_list_cached(key):
    return None


def events_of(T):
    """[(t, kind, sprite point, cut index)] kind 'x' crossing reached, 'r' far rim reached, sorted by time"""
    if getattr(events_of, "key", None) == id(T):
        return events_of.val
    ev = []
    for ci, (j, k, p, q, us) in enumerate(CUTS):
        t0, t1 = T["sched"][ci]
        for u in us:
            ev.append((t0 + u * (t1 - t0), "x", sp_of((p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1]))), ci))
        ev.append((t1, "r", sp_of(q), ci))
    ev.sort(key=lambda e: e[0])
    events_of.key, events_of.val = id(T), ev
    return ev


def pieces_at(t, T):
    """completed pieces = 1 + splits so far (each crossing reached and each far rim reached splits one piece)"""
    return 1 + sum(1 for e in events_of(T) if e[0] <= t)


# ---------------------------------------------------------------- raster tracking of the 6-candle pieces
def _mask_upto(ci, u):
    """disc minus the cuts 0..ci-1 and cut ci up to parameter u (sprite space)"""
    m = np.zeros((SZ, SZ), np.uint8)
    cv2.circle(m, (int(C0), int(C0)), int(RC), 255, -1)
    for i in range(ci + 1):
        j, k, p, q, us = CUTS[i]
        uu = 1.0 if i < ci else u
        a, b = sp_of(p), sp_of(q)
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        a = (a[0] - 8 * ux, a[1] - 8 * uy)                 # run past the rim along the cut itself
        e = sp_of((p[0] + uu * (q[0] - p[0]), p[1] + uu * (q[1] - p[1])))
        if uu >= 1:
            e = (e[0] + 8 * ux, e[1] + 8 * uy)
        cv2.line(m, (int(round(a[0])), int(round(a[1]))), (int(round(e[0])), int(round(e[1]))), 0, 5)
    n, lab = cv2.connectedComponents(m, connectivity=4)
    area = np.bincount(lab.ravel(), minlength=n)
    keep = np.zeros(n, np.int32)
    for new, i in enumerate([i for i in range(1, n) if area[i] >= 80], 1):
        keep[i] = new
    return keep[lab]


def _label_at(L, y, x):
    y, x = int(round(y)), int(round(x))
    if L[y, x]:
        return L[y, x]
    for r in range(1, 12):
        win = L[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]
        nz = win[win > 0]
        if nz.size:
            return int(np.bincount(nz).argmax())
    return 0


def _rep(L, lab):
    m = (L == lab).astype(np.uint8)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    y, x = np.unravel_index(int(d.argmax()), d.shape)
    return float(y), float(x)


@functools.lru_cache(1)
def tracking():
    """for every split of the 6-candle cake (in event order): the mask of the new piece and its cause; then the
    final label map with each piece's cause. Pure geometry (no times)."""
    order = []
    for ci in range(15):
        j, k, p, q, us = CUTS[ci]
        for u in us:
            order.append((ci, u, "x"))
        order.append((ci, 1.0, "r"))
    reps = [((C0, C0), "cake")]
    flashes = []
    prev_u = {}
    for ci, u, kind in order:
        L = _mask_upto(ci, u)
        j, k, p, q, us = CUTS[ci]
        u0 = prev_u.get(ci, 0.0)
        um = (u0 + u) / 2
        mid = sp_of((p[0] + um * (q[0] - p[0]), p[1] + um * (q[1] - p[1])))
        dx, dy = q[0] - p[0], -(q[1] - p[1])
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        la = _label_at(L, mid[1] + ny * 7, mid[0] + nx * 7)
        lb = _label_at(L, mid[1] - ny * 7, mid[0] - nx * 7)
        assert la and lb and la != lb, (ci, u)
        owner = [i for i, ((ry, rx), _) in enumerate(reps) if _label_at(L, ry, rx) in (la, lb)]
        assert len(owner) == 1, (ci, u, owner)
        old = _label_at(L, *reps[owner[0]][0])
        new = lb if old == la else la
        reps[owner[0]] = (_rep(L, old), reps[owner[0]][1])
        reps.append((_rep(L, new), kind))
        ys, xs = np.nonzero(L == new)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        flashes.append(((y0, y1, x0, x1), (L[y0:y1, x0:x1] == new), kind))
        prev_u[ci] = u
    L = _mask_upto(14, 1.0)
    n = int(L.max())
    assert n == 31 and len(reps) == 31, (n, len(reps))
    cause = {}
    for (ry, rx), kind in reps:
        lab = _label_at(L, ry, rx)
        assert lab not in cause
        cause[lab] = kind
    assert sorted(cause.values()).count("x") == 15 and list(cause.values()).count("r") == 15
    return flashes, L, cause


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def table():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((18, 58, 62), np.float32)
    weave = .06 * np.sin(xx * 2.1) * np.sin(yy * 2.1 + .5) + .04 * np.sin(xx * .7 + yy * .05)
    img = base[None, None] * (1 + weave + .18 * _noise((H, W), 3, 40) + .06 * _noise((H, W), 4, 2))[..., None]
    pool = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 905) / 800) ** 2))
    img *= (.45 + .75 * pool)[..., None]
    img += (pool ** 3 * 22)[..., None] * np.array((1.0, .7, .4), np.float32)
    rng = np.random.default_rng(12)
    for i in range(26):                                  # a few gold confetti flakes on the linen
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(520, 760)
        cx, cy = 540 + r * math.cos(a), 905 + r * math.sin(a) * 1.15
        if not (0 < cx < W and 0 < cy < H):
            continue
        s = rng.uniform(5, 10)
        th = rng.uniform(0, math.pi)
        pts = [(cx + s * math.cos(th + d), cy + s * .5 * math.sin(th + d)) for d in (0, 1.9, 3.3, 4.6)]
        col = (200, 160, 80) if i % 3 else (150, 200, 196)
        cv2.fillPoly(img, [np.int32(pts)], col, cv2.LINE_AA)
    v = np.clip(1.15 - .55 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .3, 1)
    return np.clip(img * v[..., None], 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def plate():
    """RGBA porcelain plate with its shadow, sprite space"""
    yy, xx = np.mgrid[0:SZ, 0:SZ].astype(np.float32)
    r = np.hypot(xx - C0, yy - C0)
    ang = np.arctan2(yy - C0, xx - C0)
    col = np.zeros((SZ, SZ, 3), np.float32) + np.array((236, 232, 224), np.float32)
    shade = .86 + .14 * np.cos(ang + 2.3) * np.clip((r - RC) / (PR - RC), 0, 1)
    col *= shade[..., None]
    well = np.clip((r - (RC + 18)) / 10, 0, 1) * np.clip(((RC + 40) - r) / 10, 0, 1)
    col *= (1 - .08 * well)[..., None]
    band = np.clip(1 - np.abs(r - (PR - 22)) / 4.5, 0, 1)
    gold = np.array((214, 170, 80), np.float32) * (.85 + .3 * np.cos(ang * 3 + 1))[..., None]
    col = col * (1 - band[..., None]) + gold * band[..., None]
    rimhi = np.clip(1 - np.abs(r - (PR - 6)) / 3, 0, 1) * (.5 + .5 * np.cos(ang + 2.3))
    col += (rimhi * 30)[..., None]
    a_plate = np.clip(PR - r + .5, 0, 1)
    sh = cv2.GaussianBlur(np.clip(PR + 6 - np.hypot(xx - C0 - 10, yy - C0 - 18) + .5, 0, 1), (0, 0), 14) * .65
    alpha = np.maximum(a_plate, sh)
    rgb = np.where(a_plate[..., None] > 0, col, 0) * a_plate[..., None] / np.maximum(alpha, 1e-4)[..., None]
    return np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)


@functools.lru_cache(1)
def cake():
    """RGBA glossy ganache cake top (sprite space), with its contact shadow on the plate"""
    yy, xx = np.mgrid[0:SZ, 0:SZ].astype(np.float32)
    dx, dy = xx - C0, yy - C0
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    base = np.array((66, 34, 22), np.float32)
    swirl = .07 * np.sin(r * .075 + 2.2 * np.sin(ang * 2 + r * .004)) + .05 * _noise((SZ, SZ), 21, 6)
    col = base[None, None] * (1 + swirl + .12 * _noise((SZ, SZ), 22, 60))[..., None]
    # key light from the upper left: broad sheen plus a soft specular
    sheen = np.exp(-(((dx + 140) / 260) ** 2 + ((dy + 170) / 200) ** 2))
    col += (sheen * 40)[..., None] * np.array((1.0, .8, .6), np.float32)
    spec = np.exp(-(((dx + 170) / 70) ** 2 + ((dy + 200) / 34) ** 2)) * (1 + .3 * np.sin(r * .075))
    col += (spec * 120)[..., None]
    # ganache edge: darker roll, bright bevel
    edge = np.clip((r - RC * .92) / (RC * .08), 0, 1)
    col *= (1 - .35 * edge ** 2)[..., None]
    bev = np.clip(1 - np.abs(r - RC * .955) / 3.5, 0, 1) * (.4 + .6 * np.clip(-np.cos(ang + .9), 0, 1))
    col += (bev * 70)[..., None]
    # gold leaf flakes
    rng = np.random.default_rng(31)
    for _ in range(14):
        a, rr = rng.uniform(0, 2 * math.pi), RC * math.sqrt(rng.uniform(.02, .55))
        cx, cy = C0 + rr * math.cos(a), C0 + rr * math.sin(a)
        s = rng.uniform(5, 11)
        pts = [(cx + s * rng.uniform(.6, 1.2) * math.cos(d), cy + s * rng.uniform(.6, 1.2) * math.sin(d))
               for d in np.linspace(0, 2 * math.pi, 7)[:-1]]
        cv2.fillPoly(col, [np.int32(pts)], (232, 186, 96), cv2.LINE_AA)
    col += (_noise((SZ, SZ), 23, .8) * 5)[..., None]
    a = np.clip(RC - r + .5, 0, 1)
    sh = cv2.GaussianBlur(np.clip(RC + 4 - np.hypot(dx - 6, dy - 12) + .5, 0, 1), (0, 0), 7) * .6
    alpha = np.maximum(a, sh)
    rgb = col * a[..., None] / np.maximum(alpha, 1e-4)[..., None]
    return np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)


def over_rgba(img, spr, cam, region=None):
    """draw an RGBA sprite-space image with camera (s, cx, cy)"""
    s, cx, cy = cam
    Mx = np.float32([[s, 0, cx - s * C0], [0, s, cy - s * C0]])
    x0, y0 = max(0, int(cx - s * C0) - 2), max(0, int(cy - s * C0) - 2)
    x1, y1 = min(W, int(cx + s * C0) + 3), min(H, int(cy + s * C0) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    Mx[0, 2] -= x0
    Mx[1, 2] -= y0
    w = cv2.warpAffine(spr, Mx, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = w[..., 3:4].astype(np.float32) / 255
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (roi * (1 - a) + w[..., :3].astype(np.float32) * a).astype(np.uint8)


def to_scr(p, cam):
    s, cx, cy = cam
    return cx + s * (p[0] - C0), cy + s * (p[1] - C0)


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def screen_blend(img, layer, k):
    """img + k * layer (additive) without darkening anything"""
    cv2.addWeighted(img, 1.0, layer, k, 0, dst=img)


# ---------------------------------------------------------------- camera and candles
def camera(t, T):
    k = M.prog(t, T["shrink"], .5, M.CONTROL) * (1 - M.prog(t, T["ret"], .25 + FLY_BACK, M.CONTROL))
    s0, x0, y0 = tuple(a + (b - a) * k for a, b in zip(HOME, SMALL))
    # slow push-in while the sixth candle arrives and the guess hangs, eased back out as the counting starts
    push = .075 * M.prog(t, T["c16"] + .05, T["sched"][10][0] - T["c16"], M.NATURAL) \
        * (1 - M.prog(t, T["sched"][10][0], .6, M.CONTROL))
    return s0 * (1 + push), x0, y0 - 30 * push / .075


def candle_k(t, T, k):
    tl = T["land"][k]
    return M.prog(t, tl - .22, .22, M.NATURAL) if tl > -.5 else 1.0


def draw_candle(img, light, t, T, k, cam):
    kk = candle_k(t, T, k)
    if kk <= 0:
        return
    s = cam[0]
    p = to_scr(sp_of(CM.pt(A10[k])), cam)
    drop = (1 - kk) * 120
    sc = (1 + .7 * (1 - kk)) * max(.55, s)
    cx, cy = p[0], p[1] - drop
    col = CANDLE_COL[k]
    a = kk
    if kk >= 1:
        G.circle(img, (p[0] + 3 * sc, p[1] + 5 * sc), 16 * sc, (30, 18, 12))
    r = 16 * sc
    G.circle(img, (cx, cy), r, tuple(int(c * .62) for c in col))
    G.circle(img, (cx - 2 * sc, cy - 2 * sc), r * .82, col)
    for i in range(3):                                   # spiral stripes seen from above
        th0 = t * .0 + i * 2.09 + k
        G.ellipse_arc(img, (cx, cy), (r * .62, r * .62), math.degrees(th0), 0, 70, (255, 255, 255), 2.2 * sc)
    G.circle(img, (cx, cy), 3 * sc, (40, 30, 24))
    lit = M.prog(t, T["land"][k] + .02, .25, M.OUT_BACK) if T["land"][k] > -.5 else 1.0
    if lit <= 0:
        return
    fl = .85 + .15 * math.sin(t * 23 + k * 1.7) * math.sin(t * 7.1 + k)
    hgt = 30 * sc * lit * fl
    sway = 3 * sc * math.sin(t * 5 + k)
    tip = (cx + sway, cy - 4 * sc - hgt)
    body = [(cx - 6 * sc * lit, cy - 6 * sc), tip, (cx + 6 * sc * lit, cy - 6 * sc), (cx, cy + 1 * sc)]
    G.poly(img, body, (255, 170, 70))
    core = [(cx - 3.2 * sc * lit, cy - 6 * sc), (cx + sway * .6, cy - 4 * sc - hgt * .62), (cx + 3.2 * sc * lit, cy - 6 * sc),
            (cx, cy - 2 * sc)]
    G.poly(img, core, (255, 250, 226))
    G.circle(light, (cx + sway * .5, cy - 10 * sc - hgt * .3), 26 * sc * lit, tuple(int(v * .55 * a) for v in (255, 170, 80)))
    G.circle(light, (cx, cy - 4 * sc), 70 * sc * lit, tuple(int(v * .14 * a) for v in (255, 160, 70)))


# ---------------------------------------------------------------- cuts, knife, sparks
def cut_state(t, T, ci):
    t0, t1 = T["sched"][ci]
    if t < t0:
        return None
    return min(1.0, (t - t0) / (t1 - t0))


def groove(img, a, b, s):
    G.line(img, a, b, (22, 12, 8), max(1.6, 6.5 * s))
    G.line(img, a, b, (214, 176, 132), max(1.0, 2.6 * s))


def draw_cuts(img, light, t, T, cam, ledger):
    s = cam[0]
    tips = []
    for ci, (j, k, p, q, us) in enumerate(CUTS):
        u = cut_state(t, T, ci)
        if u is None:
            break
        if ledger and ci < 15:
            continue                                       # the pieces themselves carry the gaps now
        a = to_scr(sp_of(p), cam)
        e = to_scr(sp_of((p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1]))), cam)
        groove(img, a, e, s)
        if u < 1:
            tips.append((a, e))
    for a, e in tips:                                     # knife: a short bright blade at the tip
        dx, dy = e[0] - a[0], e[1] - a[1]
        L = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / L, dy / L
        bl = 46 * s
        tail = (e[0] - ux * bl, e[1] - uy * bl)
        G.poly(img, [(e[0], e[1]), (tail[0] - uy * 6 * s, tail[1] + ux * 6 * s), (tail[0] + uy * 3 * s, tail[1] - ux * 3 * s)],
               (226, 232, 240))
        G.line(light, tail, e, (200, 210, 230), 4 * s)
        G.circle(light, e, 14 * s, (255, 240, 210))


def draw_sparks(img, light, t, T, cam):
    s = cam[0]
    nmark = 0
    for te, kind, sp, ci in events_of(T):
        if te > t:
            break
        p = to_scr(sp, cam)
        age = t - te
        col = GOLD if kind == "x" else TEAL
        if age < .45:
            k = 1 - age / .45
            G.circle(light, p, (14 + 50 * age) * s, tuple(int(c * k) for c in col))
            for i in range(6):
                th = i * 1.047 + ci
                rr = (10 + 90 * age) * s
                G.circle(light, (p[0] + rr * math.cos(th), p[1] + rr * math.sin(th)), 3.5 * s, tuple(int(c * k) for c in (255, 240, 200)))
        if kind == "x" and ci < 15 and t < T["shrink"] + .3:
            G.circle(img, p, 6.5 * s, (40, 24, 8))
            G.circle(img, p, 4.8 * s, GOLD)
            nmark += 1
    return nmark


def draw_flashes(img, light, t, T, cam):
    """each split piece of the 6-candle cake flashes in the colour of its cause as it splits off"""
    if t > T["shrink"]:
        return
    flashes = tracking()[0]
    ev = [e for e in events_of(T) if e[3] < 15]
    s, cx, cy = cam
    for (te, kind, sp, ci), ((y0, y1, x0, x1), m, kd) in zip(ev, flashes):
        age = t - te
        if age < 0 or age > .55:
            continue
        k = (1 - age / .55) ** 1.5
        col = np.array(GOLD if kd == "x" else TEAL, np.float32)
        X0, Y0 = int(round(cx + s * (x0 - C0))), int(round(cy + s * (y0 - C0)))
        mm = m.astype(np.float32)
        if s != 1.0:
            mm = cv2.resize(mm, (max(1, int((x1 - x0) * s)), max(1, int((y1 - y0) * s))))
        hh, ww = mm.shape
        roi = img[Y0:Y0 + hh, X0:X0 + ww].astype(np.float32)
        a = (mm[:roi.shape[0], :roi.shape[1]] * .45 * k)[..., None]
        img[Y0:Y0 + hh, X0:X0 + ww] = np.clip(roi * (1 - a) + col * a, 0, 255).astype(np.uint8)
        lroi = light[Y0:Y0 + hh, X0:X0 + ww].astype(np.float32)
        light[Y0:Y0 + hh, X0:X0 + ww] = np.clip(lroi + col * (a * .5), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the ledger
BANDS = {"cake": (900, "THE WHOLE CAKE", (150, 96, 60)), "r": (970, "ONE PER CUT", (18, 128, 118)),
         "x": (1170, "ONE PER CROSSING", (184, 116, 18))}
COL0, DCOL = 160, 100
INK = (40, 26, 20)
SLOT = 78.0


@functools.lru_cache(1)
def piece_sprites():
    """per final piece: RGBA sprite (cake texture + side wall), home centre (sprite space), cause, slot centre"""
    _, L, cause = tracking()
    ck = cake()
    out = []
    order = {"cake": [], "r": [], "x": []}
    for lab in range(1, int(L.max()) + 1):
        ys, xs = np.nonzero(L == lab)
        y0, y1, x0, x1 = ys.min() - 3, ys.max() + 4, xs.min() - 3, xs.max() + 4
        m = (L[y0:y1, x0:x1] == lab).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), .7)
        rgb = ck[y0:y1, x0:x1, :3].astype(np.float32)
        spr = np.dstack([rgb, m * 255]).astype(np.uint8)
        c = (float(xs.mean()), float(ys.mean()))
        (_, _), (rw, rh), ra = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
        if rw < rh:
            rw, rh, ra = rh, rw, ra + 90
        ra = ((ra + 90) % 180) - 90                       # turn the long side level, never more than 90 degrees
        fit = min(SLOT / rw, 56.0 / max(rh, 1), .9)
        order[cause[lab]].append((lab, spr, (x0, y0), c, cause[lab], (fit, ra)))
    for key in order:
        order[key].sort(key=lambda e: (e[3][1], e[3][0]))
    res = []
    for key, items in order.items():
        y, _, _ = BANDS[key]
        for i, it in enumerate(items):
            row, col = divmod(i, 8)
            sx = COL0 + col * DCOL if key != "cake" else 620
            sy = y + 58 + row * 76 if key != "cake" else y
            res.append(dict(lab=it[0], spr=it[1], org=it[2], c=it[3], cause=key, fit=it[5][0], rot=it[5][1],
                            slot=(sx, sy), idx=i))
    return res


def fly_k(t, T, pc):
    if pc["cause"] == "cake":
        t0 = T["lift0"]
    elif pc["cause"] == "r":
        t0 = T["fly_cut"] + SPREAD * pc["idx"] / 14
    else:
        t0 = T["fly_x"] + SPREAD * pc["idx"] / 14
    k_out = M.prog(t, t0, FLY, M.CONTROL)
    k_back = M.prog(t, T["ret"] + .25 * (pc["lab"] % 8) / 7, FLY_BACK, M.CONTROL)
    return k_out * (1 - k_back), t0 + FLY


def draw_pieces(img, light, t, T, cam):
    """the cake as 31 separate pieces; each flies to its ledger slot and back"""
    s, cx, cy = cam
    docked = {"cake": 0, "r": 0, "x": 0}
    pcs = piece_sprites()
    lay = sorted(pcs, key=lambda pc: fly_k(t, T, pc)[0])
    for pc in lay:
        k, t_dock = fly_k(t, T, pc)
        if t >= t_dock and k > .999:
            docked[pc["cause"]] += 1
        home = to_scr(pc["c"], cam)
        sc = s + (pc["fit"] - s) * k
        th = math.radians(-pc["rot"] * k)
        px, py = M.arc(home, pc["slot"], k, lift=140 if pc["cause"] != "cake" else 60)
        if k > .999:                                       # the band bobs when the narration names it
            wt = {"cake": T["p1"], "r": T["p15a"], "x": T["p15b"]}[pc["cause"]]
            bob = M.pulse(t, wt - .1 + .035 * pc["idx"], .4)
            py -= 16 * bob
            G.circle(light, (px, py), 40 * bob, tuple(int(c * .5 * bob) for c in BANDS[pc["cause"]][2]))
        spr = pc["spr"]
        ox, oy = pc["org"]
        lc = (pc["c"][0] - ox, pc["c"][1] - oy)
        cth, sth = math.cos(th) * sc, math.sin(th) * sc
        Mx = np.float32([[cth, -sth, px - (cth * lc[0] - sth * lc[1])], [sth, cth, py - (sth * lc[0] + cth * lc[1])]])
        hh, ww = spr.shape[:2]
        corners = np.array([[0, 0], [ww, 0], [0, hh], [ww, hh]], np.float32)
        cc = corners @ Mx[:, :2].T + Mx[:, 2]
        X0, Y0 = int(max(0, cc[:, 0].min() - 14)), int(max(0, cc[:, 1].min() - 14))
        X1, Y1 = int(min(W, cc[:, 0].max() + 18)), int(min(H, cc[:, 1].max() + 22))
        if X1 <= X0 or Y1 <= Y0:
            continue
        Mx[0, 2] -= X0
        Mx[1, 2] -= Y0
        w = cv2.warpAffine(spr, Mx, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = w[..., 3].astype(np.float32) / 255
        roi = img[Y0:Y1, X0:X1].astype(np.float32)
        lift = math.sin(math.pi * min(1, k)) if 0 < k < 1 else 0
        if k > 0:                                          # shadow and a sponge side wall when out of the cake
            off = 4 + 14 * lift
            sha = cv2.GaussianBlur(np.roll(np.roll(a, int(off * .6), 1), int(off), 0), (0, 0), 3 + 4 * lift)
            roi *= (1 - .5 * sha)[..., None]
            wall = np.roll(a, max(2, int(5 * sc / max(s, .3))), 0)
            wa = np.clip(wall - a, 0, 1)[..., None]
            roi = roi * (1 - wa) + np.array((196, 150, 104), np.float32) * wa
        rgb = w[..., :3].astype(np.float32)
        if k > 0:
            col = np.array(BANDS[pc["cause"]][2], np.float32)
            edge = np.clip(a - cv2.erode(a, np.ones((5, 5), np.uint8)), 0, 1)
            tint = min(1.0, k * 3)
            rgb = rgb * (1 - .1 * tint) + col * .1 * tint + 18 * tint
            rgb = rgb * (1 - edge[..., None] * tint) + col * edge[..., None] * tint
        roi = roi * (1 - a[..., None]) + rgb * a[..., None]
        img[Y0:Y1, X0:X1] = np.clip(roi, 0, 255).astype(np.uint8)
    return docked


def ledger_k(t, T):
    return M.prog(t, T["lift0"] - .1, .35) * (1 - M.prog(t, T["ret"], .3))


def ledger_panel(img, t, T):
    k = ledger_k(t, T)
    if k <= 0:
        return
    lay = img.copy()
    G.rrect(lay, (70, 860, 954, 1418), 30, (232, 220, 198))
    img[:] = G.mix(img, lay, .94 * k)
    for key, (y, label, col) in BANDS.items():
        if key != "cake":
            for i in range(15):                          # empty slots wait for the pieces
                row, c = divmod(i, 8)
                G.circle(img, (COL0 + c * DCOL, y + 58 + row * 76), 5, tuple(int(232 + (v - 232) * .6 * k) for v in col))


def draw_ledger(img, light, t, T, docked):
    k = ledger_k(t, T)
    if k <= 0:
        return
    for key, (y, label, col) in BANDS.items():
        n = docked[key]
        tot = {"cake": 1, "r": 15, "x": 15}[key]
        pul = 1 + .12 * max(M.pulse(t, T["p1"] - .05, .35) if key == "cake" else 0,
                            M.pulse(t, T["p15a"] - .05, .35) if key == "r" else 0,
                            M.pulse(t, T["p15b"] - .05, .35) if key == "x" else 0)
        if t >= T["ret"]:
            n = tot                                       # the totals stay while the pieces fly home
        Ty.put(img, label, 100, y, 36, 850, col, "lm", k, tag=f"bl{key}")
        Ty.put(img, f"{n}", 920, y, 50, 900, INK, "rm", k, scale=pul, tag=f"bn{key}")
    ks = M.prog(t, T["sum"], .3) * k
    if ks > 0:
        Ty.put(img, "1 + 15 + 15 = 31", 540, 1378, 44, 900, INK, "mm", ks, tag="sum")


# ---------------------------------------------------------------- HUD
def hud_rows(t, T, n):
    pat = "1, 2, 4, 8, 16"
    land = T["land"]
    if t < T["sched"][0][1]:
        return [("HOW MANY PIECES?", 64, GOLD, 900), ("one cut between every pair of candles", 34, LIGHT, 800)], "q"
    if t < land[5]:
        nc = 1 + max(k for k in range(5) if candle_k(t, T, k) >= 1)
        return [(f"{n} PIECES", 72, IVORY, 900), (f"{nc} candles", 36, LIGHT, 800)], "a"
    if t < T["sched"][10][0] + .2:
        return [("32 PIECES?", 72, GOLD, 900), (f"6 candles: {pat}, ...", 36, LIGHT, 800)], "32"
    if t < T["slam"]:
        return [(f"{n} PIECES", 72, IVORY, 900), ("6 candles: count every split", 36, LIGHT, 800)], "b"
    if t < T["lift0"]:
        return [("31, NOT 32", 76, ROSE, 900), ("6 candles, 31 pieces", 36, LIGHT, 800)], "31"
    if t < T["ret"]:
        return [("WHERE EACH PIECE CAME FROM", 46, IVORY, 900), ("31 pieces, sorted", 36, LIGHT, 800)], "l"
    if t < T["sched"][15][0]:
        return [("31 PIECES", 72, IVORY, 900), ("now 10 candles", 36, LIGHT, 800)], "r"
    if t < T["c256"]:
        return [(f"{n} PIECES", 72, IVORY, 900), ("10 candles", 36, LIGHT, 800)], "c"
    return [("256, NOT 512", 76, GOLD, 900), ("10 candles: 1 + 45 + 210", 36, LIGHT, 800)], "256"


def hud(img, t, T, n):
    rows, key = hud_rows(t, T, n)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .18)
    lay = img.copy()
    G.rrect(lay, (70, 258, 954, 412), 28, (10, 18, 20))
    img[:] = G.mix(img, lay, .8)
    y = 304
    big = 1 + .1 * M.pulse(t, T["slam"], .3) + .08 * M.pulse(t, T["c256"], .3)
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, scale=big if i == 0 else 1.0, tag=f"h{i}")
        y += px * .7 + 30
    hud.state = (rows, key)


# ---------------------------------------------------------------- frame
@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip(1.08 - .4 * np.hypot((xx - 540) / 800, (yy - 900) / 1100) ** 2, .45, 1.0)[..., None]


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1510, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    cam = camera(t, T)
    img = table().copy()
    light = np.zeros((H, W, 3), np.uint8)
    over_rgba(img, plate(), cam)
    ledger = T["lift0"] - .02 <= t < T["home"] + .02
    docked = {"cake": 0, "r": 0, "x": 0}
    if ledger:
        ledger_panel(img, t, T)
        docked = draw_pieces(img, light, t, T, cam)
    else:
        over_rgba(img, cake(), cam)
    draw_cuts(img, light, t, T, cam, ledger)
    draw_flashes(img, light, t, T, cam)
    nmark = draw_sparks(img, light, t, T, cam)
    for k in range(10):
        draw_candle(img, light, t, T, k, cam)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 30, 1.15)
    cv2.add(img, (light * .55).astype(np.uint8), dst=img)
    draw_ledger(img, light, t, T, docked)
    lay = img.copy()
    G.rrect(lay, (60, 1452, 964, 1626), 30, (8, 14, 16))
    img[:] = G.mix(img, lay, .6)
    n = pieces_at(t, T)
    hud(img, t, T, n)
    frame.state = dict(n=n, docked=docked, nmark=nmark)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who said 32."), 1470, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=54)
    Ty.put(img, "@805scorelab", SX, 1600, 26, 700, (196, 188, 176), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    st = getattr(frame, "state", {})
    n = st.get("n")
    txt = rows[0][0] if rows else ""
    if key in ("a", "b", "c"):
        out.append(("piece counter = 1 + splits so far", txt, f"{n} PIECES"))
    if key == "a":
        done = [k for k in range(1, 5) if t >= T["sched"][[i for i, s in enumerate(STAGE) if s == k][-1]][1]]
        if done:
            out.append(("after candle n: moser(n)", n >= CM.moser(done[-1] + 1), True))
    if key == "31":
        out.append(("6 candles", n, CM.moser(6)))
    if key == "256":
        out.append(("10 candles", n, CM.moser(10)))
    if key == "l":
        d = st.get("docked", {})
        out.append(("docked never exceeds the causes", (d.get("cake", 0) <= 1, d.get("r", 0) <= 15, d.get("x", 0) <= 15),
                    (True, True, True)))
    if key == "32":
        out.append(("16 pieces before the sixth candle cuts", n, 16))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _whoosh(dur=.4, g=.25, lo=900, hi=6000):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4, g)


def _tick(f, g, dec=40):
    t = np.arange(int(.25 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * dec) + .4 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * dec * 1.6)
    return S._norm(x, g).astype(np.float32)


def events(T):
    ev = []
    reg("ck_knife", lambda: _whoosh(.32, .16, 2500, 9000))
    reg("ck_drop", lambda: (S.wood(520) * .4).astype(np.float32))
    reg("ck_lit", lambda: _whoosh(.25, .14, 600, 3000))
    reg("ck_slam", lambda: (S.thud() * .8).astype(np.float32))
    reg("ck_dock", lambda: _tick(1320, .14, 30))
    reg("ck_rise", lambda: (S.riser(.7) * .22).astype(np.float32))
    reg("ck_glass", lambda: (S.glass(1568, 1.4) * .4).astype(np.float32))
    notes = [523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5]
    for i, f in enumerate(notes):
        reg(f"ck_x{i}", lambda f=f: _tick(f * 1.5, .22))
        reg(f"ck_r{i}", lambda f=f: _tick(f, .26, 26))
    for k in range(1, 10):
        tl = T["land"][k]
        ev += [("ck_drop", tl), ("ck_lit", tl + .03)]
    for ci in range(15):
        ev.append(("ck_knife", T["sched"][ci][0]))
    n = 0
    for te, kind, sp, ci in events_of(T):
        if ci >= 15:
            break
        n += 1
        ev.append((f"ck_{'x' if kind == 'x' else 'r'}{min(7, n * 8 // 31)}", te))
    ev += [("ck_slam", T["slam"]), ("ck_rise", T["shrink"])]
    for pc in piece_sprites():
        _, td = fly_k(T["lift0"] + 9, T, pc) if False else (0, None)
    for i in range(15):
        ev.append(("ck_dock", T["fly_cut"] + SPREAD * i / 14 + FLY))
        ev.append(("ck_dock", T["fly_x"] + SPREAD * i / 14 + FLY))
    ev += [("ck_dock", T["lift0"] + FLY), ("ck_glass", T["sum"]), ("ck_rise", T["ret"]), ("outro_swell", T["cta"])]
    ts = [e[0] for e in events_of(T) if e[3] >= 15]
    for i in range(0, len(ts), 9):
        ev.append((f"ck_x{(i // 9) % 8}", ts[i]))
    ev += [("ck_slam", T["c256"]), ("ck_glass", T["c256"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .7, T["c256"] + .9)


def stills(T, end):
    s = T["sched"]
    return [0, .4, s[1][1] + .05, s[5][0] + .1, T["c16"] + .1, T["land"][5] + .3, s[10][0] + .3, s[12][0] + .2,
            s[14][1] - .2, T["slam"] + .1, T["shrink"] + .3, T["lift0"] + .3, T["fly_cut"] + .4, T["fly_x"] + .4,
            T["fly_x"] + 1.6, T["sum"] + .2, T["ret"] + .3, T["home"] + .2, s[25][0], T["c256"] + .1, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: round(v, 2) for k, v in T.items() if isinstance(v, float)}, [round(b["start"], 2) for b in tl],
              round(end, 2))
        import time
        sel = [float(a) for a in sys.argv[2:]] or stills(T, end)
        for t in sel:
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), display(t, T))
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["slam"] - .2, T["sum"], .65), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8106,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
