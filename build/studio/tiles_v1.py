"""805 Score Lab: The Floor That Can't Be Tiled (studio-tiles-v1). Pillar D, patterns and proofs without words.

Question: two opposite corners are cut from an 8 x 8 floor of blue and white glazed tiles. Can 31 onyx slabs, each
two tiles long, cover the 62 tiles that are left?
Act 1 (counted objects in motion): a tiler lays the slabs twice; each try ends with two bare tiles (both white) and one
slab left over.
Signature (the mathematics is the spectacle): the slabs lift off carrying their two tiles and fly into a rack of 30
dominoes, each one blue tile + one white tile; the counters tick 30 blue, 32 white; two white tiles stay unpaired
because both cut corners were blue.
Second, bigger reveal in a new representation: the floor is rebuilt; one blue and one white tile are cut anywhere; a
single loop threads every tile (colours alternate along it); the two cuts split it into two strands of even length
(22 + 40) and the slabs run along both strands like two trains until all 31 fit. Under the CTA it happens again for a
different cut (28 + 34): Gomory's theorem.

One authoritative model: build/studio/tiles_model.py (colours, the two seeded tries, the loop, the cuts). Drawing,
counters, HUD and sound read the same state; display() checks every frame that the counters equal the tiles in the
rack and that the slab counter equals the slabs on the floor. Verified in docs/studio/verification/studio-tiles-v1.md.
Environment: a sunlit courtyard at the hour a carved window lattice throws its shadow; cobalt and cream glazed tiles on
a combed terracotta mortar bed, honey onyx slabs with a gold inlay, umber flagstones in the shade. All procedural.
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
import tiles_model as TM  # noqa: E402

ID = "studio-tiles-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT, ROSE = (248, 240, 224), (246, 196, 92), (226, 214, 200), (255, 128, 96)
CELL, X0, Y0 = 108, 108, 478
TS = CELL - 8                                   # tile sprite size
N = 8
FS, FGAP, FROWGAP = 70, 26, 22                  # rack: tile size, gap between dominoes, between rows
FY0 = 618
LY = FY0 + 6 * (FS + FROWGAP) + 70              # unpaired whites row

TRIES = TM.tries()
for _m, _bare in TRIES:
    assert len(_m) == 30 and len(_bare) == 2 and all(TM.colour(x) == TM.WHITE for x in _bare)
LOOP = TM.loop()
CUTS = TM.CUTS
GOM = [TM.gomory(b, w) for b, w in CUTS]
assert [(len(g[0]), len(g[1])) for g in GOM] == [(22, 40), (28, 34)]


def sweep(pairs):
    return sorted(pairs, key=lambda p: (min(p[0][0], p[1][0]), min(p[0][1], p[1][1])))


TRY = [sweep(m) for m, _ in TRIES]
BARE = [b for _, b in TRIES]


def cxy(rc):
    return X0 + CELL * (rc[1] + .5), Y0 + CELL * (rc[0] + .5)


def mid(a, b):
    (xa, ya), (xb, yb) = cxy(a), cxy(b)
    return (xa + xb) / 2, (ya + yb) / 2


def vert(a, b):
    return a[1] == b[1]


def rack_xy(k):
    r, c = divmod(k, 5)
    return 540 + (c - 2) * (2 * FS + 8 + FGAP), FY0 + r * (FS + FROWGAP)


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Cut two corners off this floor. Can thirty-one slabs cover it?",
                show="Cut two corners off this floor. Can *31 slabs* cover it?"),
         R.Beat(say="Every try leaves two tiles bare.", show="Every try leaves *2 tiles* bare."),
         R.Beat(say="Each slab covers one blue, one white. Both corners were blue, so it can never work.",
                show="Each slab covers *1 blue, 1 white.* Both corners were blue, so it can *never* work."),
         R.Beat(say="Now cut one blue and one white, anywhere.", show="Now cut *1 blue* and *1 white,* anywhere."),
         R.Beat(say="One loop runs through every tile, and both pieces pair up.",
                show="*One loop* runs through every tile, and both pieces *pair up.*"),
         R.Beat(say="Send this to someone who would try to tile it.", show="Send this to someone who would try to tile it.")]

DT1, DT2, DROP = .07, .04, .22
RK, RKD = .04, .55                              # rack stagger, flight time
FDT = .085                                       # gomory flow stagger


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["a1"] = .7
    T["s1"] = T["a1"] + 29 * DT1 + DROP + .05
    T["l1"] = max(q[1] + .05, T["s1"] + .35)
    T["a2"] = T["l1"] + .45
    T["s2"] = T["a2"] + 29 * DT2 + DROP + .05
    T["f0"] = max(q[2] + .1, T["s2"] + .35)
    T["lone"] = T["f0"] + 30 * RK + .05
    T["ghost"] = word_t(tl, 2, "corners") - .1
    T["never"] = max(word_t(tl, 2, "never") - .05, T["lone"] + RKD + .1)
    T["back"] = q[3] - .15
    T["cutb"] = max(word_t(tl, 3, "blue") - .05, T["back"] + 1.25)
    T["cutw"] = max(word_t(tl, 3, "white") - .05, T["cutb"] + .3)
    T["loop0"] = max(q[4] - .05, T["cutw"] + .4)
    T["flow0"] = T["loop0"] + .95
    T["cta"] = q[5]
    T["fdt"] = max(.05, min(.085, (q[5] - .45 - DROP - T["flow0"]) / 19))
    T["d2"] = T["cta"] + .1
    assert T["f0"] >= T["s2"] + .3 and T["back"] > T["lone"] + RKD + .4, T
    return T


def flow_done(T):
    return T["flow0"] + (max(len(GOM[0][2]), len(GOM[0][3])) - 1) * T["fdt"] + DROP


def demo2(T):
    """CTA demo times: slabs lift, the first cut returns, the second cut lifts, thread, flow"""
    d = T["d2"]
    return dict(lift=d, ret=d + .2, cut=d + .35, loop=d + .55, flow=d + .9)


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def courtyard():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array((54, 34, 26), np.float32)
    # umber flagstones in the shade, running bond, each stone its own tone
    rng = np.random.default_rng(805)
    sh, sw = 150, 230
    row = (yy // sh).astype(int)
    off = (row % 2) * sw / 2
    col = ((xx + off) // sw).astype(int)
    tone = rng.uniform(.82, 1.12, (40, 20))[row % 40, col % 20]
    img *= tone[..., None]
    jy = np.abs(((yy % sh) - sh / 2)) > sh / 2 - 3
    jx = np.abs((((xx + off) % sw) - sw / 2)) > sw / 2 - 3
    img[jy | jx] *= .55
    img += (_noise((H, W), 1, 2.5) * 10)[..., None]
    img += (_noise((H, W), 2, 30) * 12)[..., None]
    # terracotta frame of the floor
    out = np.clip(img, 0, 255).astype(np.uint8)
    G.rrect(out, (X0 - 26, Y0 - 26, X0 + 8 * CELL + 26, Y0 + 8 * CELL + 26), 10, (128, 62, 38))
    G.rrect(out, (X0 - 18, Y0 - 18, X0 + 8 * CELL + 18, Y0 + 8 * CELL + 18), 6, (164, 84, 52))
    # combed mortar bed
    x0, y0, x1, y1 = X0 - 4, Y0 - 4, X0 + 8 * CELL + 4, Y0 + 8 * CELL + 4
    bed = np.zeros((y1 - y0, x1 - x0, 3), np.float32) + np.array((132, 92, 64), np.float32)
    by, bx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    comb = np.sin((bx + 8 * np.sin(by / 60)) / 3.2)
    bed *= (.86 + .1 * comb)[..., None]
    bed += (_noise(bed.shape[:2], 3, 1.5) * 12)[..., None]
    out[y0:y1, x0:x1] = np.clip(bed, 0, 255).astype(np.uint8)
    return out


@functools.lru_cache(1)
def sunlight():
    """the carved window's light on the floor: lattice of eight-point stars inside an arch, cast obliquely"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (xx - 520) + .42 * (yy - 900)
    v = (yy - 900) * .95
    inside = ((np.abs(u) < 560) & (v < 640) & (v > -540 + 0 * u)) & ((v > -540) | (u * u + (v + 540) ** 2 < 560 ** 2))
    arch = (np.abs(u) < 560) & (v < 640) & ((v > -300) | (u * u + (v + 300) ** 2 < 560 ** 2))
    g = 118.0
    p1 = np.abs(((u + v) / g) % 1 - .5)          # two diagonal families of carved bars
    p2 = np.abs(((u - v) / g) % 1 - .5)
    ring = np.abs(np.hypot(((u + v) / g) % 1 - .5, ((u - v) / g) % 1 - .5) - .3)
    open_ = ((p1 > .055) & (p2 > .055) & (ring > .035)).astype(np.float32)
    lit = open_ * arch.astype(np.float32)
    del inside
    lit = cv2.GaussianBlur(lit, (0, 0), 3.5)
    vig = np.clip(1.08 - .42 * np.hypot((xx - 540) / 800, (yy - 900) / 1100) ** 2, .45, 1.0)
    return lit.astype(np.float32), vig.astype(np.float32)


def shade(img, t):
    lit, vig = sunlight()
    dx = int(round(6 * t))                       # the sun moves; the lattice shadow creeps
    if dx:
        lit = np.roll(lit, dx, axis=1)
    k = (.89 + .15 * lit) * vig
    f = img.astype(np.float32)
    f[..., 0] *= k * 1.02
    f[..., 1] *= k * (.97 + .02 * lit)
    f[..., 2] *= k * (.90 + .02 * lit)
    img[:] = np.clip(f, 0, 255).astype(np.uint8)


BLUE_BASE, WHITE_BASE = (30, 66, 152), (238, 228, 204)


@functools.lru_cache(16)
def tile_sprite(kind, var=0):
    rng = np.random.default_rng(100 + var * 2 + kind)
    j = rng.uniform(-8, 8, 3)
    base = tuple(int(np.clip(c + j[i], 0, 255)) for i, c in enumerate(BLUE_BASE if kind == 0 else WHITE_BASE))
    spr = G.block(TS, TS, base, bevel=6, radius=7, top_light=.22).copy()
    rgb = np.ascontiguousarray(spr[..., :3])
    ink = (232, 216, 170) if kind == 0 else (44, 84, 166)
    c = TS / 2
    for rot in (0, 45):                          # eight-point star: two squares
        pts = [(c + 27 * math.cos(math.radians(rot + 45 + 90 * i)) * 1.0, c + 27 * math.sin(math.radians(rot + 45 + 90 * i)))
               for i in range(4)]
        G.polyline(rgb, pts, ink, 3, closed=True)
    G.poly(rgb, [(c, c - 9), (c + 9, c), (c, c + 9), (c - 9, c)], ink)
    for (qx, qy) in ((0, 0), (TS, 0), (0, TS), (TS, TS)):   # corner quarter-rings: a pattern across the floor
        G.circle(rgb, (qx, qy), 17, ink, 3)
    yy, xx = np.mgrid[0:TS, 0:TS].astype(np.float32)
    gloss = np.exp(-(((xx - 30) / 34) ** 2 + ((yy - 24) / 22) ** 2)) * 46
    craz = (_noise((TS, TS), 7 + var, .8) > .55).astype(np.float32) * (6 if kind else 3)
    rgb = np.clip(rgb.astype(np.float32) + gloss[..., None] - craz[..., None], 0, 255)
    spr[..., :3] = rgb.astype(np.uint8)
    return spr


def tvar(rc):
    return (rc[0] * 5 + rc[1] * 3) % 4


SW, SH_ = 2 * CELL - 14, CELL - 14


@functools.lru_cache(16)
def slab_sprite(vertical, var=0):
    spr = G.block(SW, SH_, (206, 166, 112), bevel=8, radius=9, top_light=.2).copy()
    yy, xx = np.mgrid[0:SH_, 0:SW].astype(np.float32)
    rng = np.random.default_rng(300 + var)
    p = rng.uniform(0, 6.28, 4)
    v = np.sin(xx / 31 + 2.4 * np.sin(yy / 19 + p[0]) + 1.6 * np.sin((xx + yy) / 47 + p[1]) + p[2])
    vein = np.exp(-(v ** 2) / .012)
    band = .5 + .5 * np.sin(xx / 70 + 1.3 * np.sin(yy / 33 + p[3]))
    rgb = spr[..., :3].astype(np.float32)
    rgb *= (1 - .34 * vein)[..., None]
    rgb += (np.array((26, 18, 4), np.float32) * band[..., None])
    spec = np.exp(-(((xx - yy * 1.6) - SW * .38) / 26) ** 2) * 38
    edge = np.clip(1 - np.minimum.reduce([xx, yy, SW - 1 - xx, SH_ - 1 - yy]) / 9, 0, 1)
    rgb += spec[..., None]
    rgb *= (1 - .25 * edge)[..., None]
    rgb = np.ascontiguousarray(np.clip(rgb, 0, 255).astype(np.uint8))
    G.rrect(rgb, (7, 7, SW - 7, 9), 1, (236, 190, 96))
    G.polyline(rgb, [(8, 8), (SW - 8, 8), (SW - 8, SH_ - 8), (8, SH_ - 8)], (230, 182, 88), 2, closed=True)
    spr[..., :3] = rgb
    if vertical:
        spr = np.ascontiguousarray(np.rot90(spr))
    return spr


@functools.lru_cache(4)
def slab_shadow(vertical):
    pad = 30
    m = np.zeros((SH_ + 2 * pad, SW + 2 * pad), np.uint8)
    cv2.rectangle(m, (pad, pad), (pad + SW, pad + SH_), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 7)
    spr = np.zeros(m.shape + (4,), np.uint8)
    spr[..., 3] = m
    if vertical:
        spr = np.ascontiguousarray(np.rot90(spr))
    return spr


def draw_tile(img, rc, x, y, scale=1.0, alpha=1.0, lift=0.0):
    if alpha <= .01:
        return
    if lift > .5:
        G.shadow(img, x + 4 + lift * .25, y + 6 + lift * .3, TS * .5 * scale, TS * .5 * scale, .45 * alpha, .7)
    G.over_center(img, tile_sprite(TM.colour(rc), tvar(rc)), x, y, alpha, scale)


def draw_slab(img, light, a, b, k=1.0, alpha=1.0, var=0, at=None, scale=1.0, rot=None):
    """k: landing progress (0 = held above, 1 = laid)"""
    if alpha <= .01:
        return
    v = vert(a, b)
    x, y = at if at else mid(a, b)
    lift = (1 - k)
    sc = scale * (1 + .12 * lift)
    y -= 56 * lift
    if rot is None:
        G.over_center(img, slab_shadow(v), x + 5 + 26 * lift, y + 8 + 40 * lift, alpha * (.55 - .2 * lift), sc)
        G.over_center(img, slab_sprite(v, var), x, y, alpha, sc)
    else:
        G.over_center(img, slab_sprite(False, var), x, y, alpha, sc, rot)
    if k >= 1 and alpha > .5 and not at:
        pass


# ---------------------------------------------------------------- state
def corner_tile(rc, t, T):
    """the two cut corners: lift away at the start, drop back in for act 4"""
    if t < T["back"] + .2:
        k = M.prog(t, -.05, .6, M.CONTROL)
        if k >= 1:
            return None
        x, y = cxy(rc)
        return x - 40 * k * (1 if rc[1] == 0 else -1), y - 190 * k, 1 + .3 * k, 1 - k * k, 60 * k
    k = M.prog(t, T["back"] + .25, .4, M.PRECISE)
    x, y = cxy(rc)
    return x, y - 120 * (1 - k), 1 + .25 * (1 - k), k, 40 * (1 - k)


def cut_state(rc, t, T):
    """alpha/offset of the act-4 and CTA cuts; None = no cut affects this cell"""
    d = demo2(T)
    (b1, w1), (b2, w2) = CUTS
    if rc in (b1, w1):
        t0 = T["cutb"] if rc == b1 else T["cutw"]
        k_out = M.prog(t, t0, .4, M.CONTROL)
        k_in = M.prog(t, d["ret"], .3, M.PRECISE)
        if k_in > 0:
            return 1 - k_in
        return k_out
    if rc in (b2, w2):
        return M.prog(t, d["cut"] + (.12 if rc == w2 else 0), .4, M.CONTROL)
    return None


def try_pair(k, cell):
    for i, p in enumerate(TRY[1]):
        if cell in p:
            return i
    return None


def tile_state(rc, t, T):
    """(x, y, scale, alpha, lift) or None"""
    if rc in TM.CORNERS:
        return corner_tile(rc, t, T)
    x, y = cxy(rc)
    if T["f0"] <= t < T["back"] + 1.3:
        # fly to the rack with its try-2 slab, or to the unpaired row
        i = try_pair(1, rc)
        if i is not None:
            a, b = TRY[1][i]
            blue = a if TM.colour(a) == 0 else b
            rx, ry = rack_xy(i)
            tx = rx - (FS / 2 + 4) if rc == blue else rx + (FS / 2 + 4)
            t0 = T["f0"] + i * RK
        else:
            j = BARE[1].index(rc)
            tx, ty0 = 540 + (-1 if j == 0 else 1) * 190, LY
            rx, ry = tx, ty0
            t0 = T["lone"]
        ty = ry
        k = M.prog(t, t0, RKD, M.CONTROL)
        idx = rc[0] * 8 + rc[1]
        kb = M.prog(t, T["back"] + idx * .01, .55, M.CONTROL)
        if kb > 0:
            px, py = M.arc((tx, ty), (x, y), kb, lift=60)
            sc = FS / TS + (1 - FS / TS) * kb
            return px, py, sc, 1.0, 40 * math.sin(math.pi * kb)
        px, py = M.arc((x, y), (tx, ty), k, lift=80)
        return px, py, 1 + (FS / TS - 1) * k, 1.0, 50 * math.sin(math.pi * k)
    cs = cut_state(rc, t, T)
    if cs is not None and cs > 0:
        if cs >= 1:
            return None
        return x + 30 * cs, y - 170 * cs, 1 + .3 * cs, 1 - cs * cs, 60 * cs
    return x, y, 1.0, 1.0, 0.0


def tiles_in_rack(t, T):
    nb = nw = 0
    for i, (a, b) in enumerate(TRY[1]):
        if t >= T["f0"] + i * RK + RKD and t < T["back"]:
            nb += 1
            nw += 1
    if T["lone"] + RKD <= t < T["back"]:
        nw += 2
    return nb, nw


def slabs_laid(t, T):
    """slabs resting on the floor in act 4 (the first cut's flow)"""
    if not (T["flow0"] <= t < demo2(T)["lift"]):
        return 0
    s1, s2, a, c = GOM[0]
    n = sum(1 for k in range(len(a)) if t >= T["flow0"] + k * T["fdt"] + DROP * .3)
    n += sum(1 for k in range(len(c)) if t >= T["flow0"] + k * T["fdt"] + DROP * .3)
    return n


# ---------------------------------------------------------------- frame
def hud_rows(t, T):
    if t < T["s1"]:
        return [("CUT TWO CORNERS", 62, GOLD, 900), ("62 tiles, 31 slabs: can they cover it?", 38, LIGHT, 800)], "q"
    if t < T["a2"]:
        return [("TRY 1: 2 TILES BARE", 56, IVORY, 900), ("30 slabs laid, 1 slab left over", 38, LIGHT, 800)], "t1"
    if t < T["s2"]:
        return [("TRY 2", 60, IVORY, 900), ("a different layout", 38, LIGHT, 800)], "t2a"
    if t < T["f0"]:
        return [("TRY 2: 2 TILES BARE", 56, IVORY, 900), ("both bare tiles white, again", 38, LIGHT, 800)], "t2"
    if t < T["back"]:
        nb, nw = tiles_in_rack(t, T)
        line2 = ("each slab: 1 blue + 1 white", 38, LIGHT, 800) if t < T["ghost"] else \
            ("both cut corners were blue", 38, ROSE, 800)
        if t >= T["never"]:
            return [("31 SLABS: IMPOSSIBLE", 60, ROSE, 900), ("30 blue can pair with only 30 white", 38, LIGHT, 800)], "x"
        return [(f"BLUE {nb}   WHITE {nw}", 58, GOLD, 900), line2], "f"
    if t < T["loop0"]:
        return [("CUT 1 BLUE + 1 WHITE", 58, GOLD, 900), ("anywhere on the floor", 38, LIGHT, 800)], "c"
    if t < T["flow0"]:
        if t < T["loop0"] + .6:
            return [("ONE LOOP THROUGH ALL 64", 54, GOLD, 900), ("colours alternate along it", 38, LIGHT, 800)], "l"
        return [("2 CUTS, 2 EVEN PIECES", 56, GOLD, 900), ("opposite colours: 22 and 40 tiles", 38, LIGHT, 800)], "l2"
    if t < flow_done(T):
        n = slabs_laid(t, T)
        return [(f"SLABS LAID: {n} / 31", 56, IVORY, 900), ("pieces of 22 and 40 tiles: both even", 36, GOLD, 800)], "w"
    if t < demo2(T)["lift"]:
        return [("31 SLABS FIT", 60, GOLD, 900), ("pieces of 22 and 40 tiles: both even", 36, LIGHT, 800)], "g0"
    if t < demo2(T)["cut"] + .4:
        return [("ANY BLUE + ANY WHITE: IT FITS", 50, GOLD, 900), ("try another cut", 36, LIGHT, 800)], "g1"
    return [("ANY BLUE + ANY WHITE: IT FITS", 50, GOLD, 900), ("new cut: pieces of 28 and 34", 36, LIGHT, 800)], "g"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 404), 28, (30, 16, 10))
    img[:] = G.mix(img, lay, .84)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


def thread(img, light, cut, t0, dur, t, alpha=1.0):
    """the loop through all 64 cells, drawn from LOOP[0]; segments touching a cut cell are skipped; strand colours"""
    k = M.prog(t, t0, dur, M.NATURAL)
    if k <= 0 or alpha <= .01:
        return
    b, w = cut
    s1, s2, _, _ = TM.gomory(b, w)
    s1 = set(s1)
    head = k * 64
    base = img
    img = img.copy() if alpha < 1 else img
    for i in range(64):
        if i > head:
            break
        a, c = LOOP[i], LOOP[(i + 1) % 64]
        if a in (b, w) or c in (b, w):
            continue
        part = min(1.0, head - i)
        (xa, ya), (xc, yc) = cxy(a), cxy(c)
        xe, ye = xa + (xc - xa) * part, ya + (yc - ya) * part
        col = GOLD if a in s1 else ROSE
        G.line(img, (xa, ya), (xe, ye), col, 8)
        G.line(light, (xa, ya), (xe, ye), tuple(int(v * .45 * alpha) for v in col), 12)
        G.circle(img, (xa, ya), 6, col)
    if k < 1:
        i = int(head)
        a, c = LOOP[i % 64], LOOP[(i + 1) % 64]
        (xa, ya), (xc, yc) = cxy(a), cxy(c)
        s = head - i
        G.circle(light, (xa + (xc - xa) * s, ya + (yc - ya) * s), 16, (200, 170, 90))
    if alpha < 1:
        base[:] = G.mix(base, img, alpha)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = courtyard().copy()
    light = np.zeros((H, W, 3), np.uint8)
    st = {}
    d = demo2(T)
    # ghost outlines of the two cut corners while the rack is shown
    kg = M.prog(t, T["ghost"], .25) * (1 - M.prog(t, T["back"], .2))
    if kg > 0:
        pz = .6 + .4 * math.sin(2 * math.pi * (t - T["ghost"]) / .7)
        for rc in TM.CORNERS:
            x, y = cxy(rc)
            lay = img.copy()
            G.rrect(lay, (x - TS / 2, y - TS / 2, x + TS / 2, y + TS / 2), 7, BLUE_BASE)
            img[:] = G.mix(img, lay, .55 * kg)
            G.polyline(img, [(x - TS / 2, y - TS / 2), (x + TS / 2, y - TS / 2), (x + TS / 2, y + TS / 2),
                             (x - TS / 2, y + TS / 2)], tuple(int(c * kg) for c in ROSE), 3, closed=True)
            G.circle(light, (x, y), 40, tuple(int(c * .35 * kg * pz) for c in ROSE))
    # tiles on the floor (drawn first), flying tiles after
    fly = []
    for r in range(N):
        for c in range(N):
            rc = (r, c)
            s = tile_state(rc, t, T)
            if s is None:
                continue
            x, y, sc, a, lift = s
            if lift > .5 or sc != 1.0:
                fly.append((lift, rc, s))
            else:
                draw_tile(img, rc, x, y, sc, a, lift)
    # glaze glints: a slow sweep of light across resting tiles
    for r in range(N):
        for c in range(N):
            ph = math.sin((c * .9 + r * .6) - 2.2 * t)
            if ph > .85:
                x, y = cxy((r, c))
                G.circle(light, (x - 22, y - 26), 7, tuple(int(v * (ph - .85) * 2.2) for v in (120, 110, 90)))
    # bare tiles pulse after each try
    for k_, (ts, te) in enumerate(((T["s1"], T["l1"] + .2), (T["s2"], T["f0"] + .1))):
        if ts <= t < te:
            pz = .55 + .45 * math.sin(2 * math.pi * (t - ts) / .6)
            kk = M.prog(t, ts, .15) * (1 - M.prog(t, te - .2, .2))
            for rc in BARE[k_]:
                x, y = cxy(rc)
                G.polyline(img, [(x - 46, y - 46), (x + 46, y - 46), (x + 46, y + 46), (x - 46, y + 46)],
                           tuple(int(v * kk) for v in ROSE), 4, closed=True)
                G.circle(light, (x, y), 46, tuple(int(v * .32 * kk * pz) for v in ROSE))
    # try 1 and try 2 slabs
    for tr, (ta, dt, tl_) in enumerate(((T["a1"], DT1, T["l1"]), (T["a2"], DT2, T["f0"]))):
        for i, (a, b) in enumerate(TRY[tr]):
            k = M.prog(t, ta + i * dt, DROP, M.PRECISE)
            if k <= 0:
                continue
            if tr == 0:
                kl = M.prog(t, tl_ + i * .012, .3)
                if kl >= 1:
                    continue
                draw_slab(img, light, a, b, k * (1 - kl), (1 - kl) ** 1.5, var=i % 6)
            else:
                if t < T["f0"] + i * RK:
                    draw_slab(img, light, a, b, k, 1.0, var=i % 6)
    # the spare slab hovers over a bare tile, rocking: it has nowhere to go
    for k_, (ts, te) in enumerate(((T["s1"] - .1, T["l1"] + .25), (T["s2"] - .1, T["f0"] + .05))):
        ka = M.prog(t, ts, .25) * (1 - M.prog(t, te - .25, .25))
        if ka > 0:
            bx, by = cxy(BARE[k_][0])
            rock = 7 * math.sin(2 * math.pi * (t - ts) / .45)
            G.over_center(img, slab_shadow(False), bx + CELL / 2 + 40, by - 10, .35 * ka)
            G.over_center(img, slab_sprite(False, 5), bx + CELL / 2, by - 82, ka, 1.0, rock)
    # flying tiles, lowest first; then the rack's slabs as gold frames
    fly.sort(key=lambda f: f[0])
    for lift, rc, (x, y, sc, a, lf) in fly:
        draw_tile(img, rc, x, y, sc, a, lf)
    if T["f0"] <= t < T["back"] + .3:
        kb = 1 - M.prog(t, T["back"], .25)
        for i, (a, b) in enumerate(TRY[1]):
            k = M.prog(t, T["f0"] + i * RK, RKD, M.CONTROL)
            if k <= 0:
                continue
            sa, sb = tile_state(a, t, T), tile_state(b, t, T)
            mx, my = (sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2
            if k < 1:
                rot = (90 if vert(a, b) else 0) * (1 - k)
                ka_ = max(0.0, 1 - k / .35)
                draw_slab(img, light, a, b, 1, ka_ ** 1.5, var=i % 6, at=(mx, my - 60 * k), scale=1 + .15 * k, rot=rot)
            fa = M.prog(t, T["f0"] + i * RK + RKD, .12) * kb
            if fa > 0:
                hw, hh = FS + 8, FS / 2 + 5
                G.polyline(img, [(mx - hw, my - hh), (mx + hw, my - hh), (mx + hw, my + hh), (mx - hw, my + hh)],
                           tuple(int(v * fa) for v in GOLD), 3, closed=True)
                G.line(light, (mx - hw, my - hh), (mx + hw, my - hh), tuple(int(v * .3 * fa) for v in GOLD), 6)
        # the spare slab with the two unpaired whites
        ks = M.prog(t, T["lone"], RKD, M.CONTROL) * kb
        if ks > 0:
            bx, by = cxy(BARE[1][0])
            px, py = M.arc((bx + CELL / 2, by - 82), (540, LY), ks, lift=60)
            G.over_center(img, slab_sprite(False, 5), px, py, .35 + .65 * ks, 1 - .3 * ks)
            if ks >= 1:
                pz = .55 + .45 * math.sin(2 * math.pi * (t - T["lone"]) / .6)
                for j in (-1, 1):
                    G.circle(light, (540 + j * 190, LY), 44, tuple(int(v * .4 * pz * kb) for v in ROSE))
        kl = M.prog(t, T["lone"] + RKD, .3) * kb
        if kl > 0:
            lay = img.copy()
            G.rrect(lay, (SX - 300, LY + 56, SX + 300, LY + 108), 22, (28, 14, 10))
            img[:] = G.mix(img, lay, .8 * kl)
            Ty.put(img, "2 white tiles, no blue partner", SX, LY + 82, 36, 900, ROSE, "mm", kl, tag="lone")
    # act 4: the loop, then the slabs follow both strands
    if T["loop0"] <= t < d["lift"] + .4:
        ka = 1 - M.prog(t, d["lift"], .3)
        thread(img, light, CUTS[0], T["loop0"], .75, t, ka)
    for (cut_i, f0, lift_t, dt) in ((0, T["flow0"], d["lift"], T["fdt"]), (1, d["flow"], 1e9, .045)):
        s1, s2, a1, a2 = GOM[cut_i]
        kl_all = M.prog(t, lift_t, .3)
        for strand in (a1, a2):
            for k_, (a, b) in enumerate(strand):
                k = M.prog(t, f0 + k_ * dt, DROP)
                if k <= 0:
                    continue
                kl = M.prog(t, lift_t + k_ * .01, .3) if cut_i == 0 else 0
                if kl >= 1:
                    continue
                draw_slab(img, light, a, b, k * (1 - kl), (1 - kl) ** 1.5, var=(k_ + cut_i) % 6)
    if d["loop"] <= t:
        thread(img, light, CUTS[1], d["loop"], .4, t, 1 - M.prog(t, d["flow"] + .9, .3))
    fd2 = d["flow"] + 16 * .045 + DROP
    if t > fd2:
        s1, s2, _, _ = GOM[1]
        for strand, colr in ((s1, GOLD), (s2, ROSE)):
            hd = (t - fd2) * 14 % (len(strand) + 6)
            for m_, rc in enumerate(strand):
                w_ = max(0.0, 1 - abs(m_ - hd) / 3)
                if w_ > 0:
                    G.circle(light, cxy(rc), 34, tuple(int(v * .35 * w_) for v in colr))
    kd = M.prog(t, flow_done(T), .2) * (1 - M.prog(t, d["lift"], .2))
    if kd > 0:
        G.polyline(light, [(X0 - 14, Y0 - 14), (X0 + 8 * CELL + 14, Y0 - 14), (X0 + 8 * CELL + 14, Y0 + 8 * CELL + 14),
                           (X0 - 14, Y0 + 8 * CELL + 14)], tuple(int(v * .6 * kd) for v in GOLD), 6, closed=True)
    shade(img, t)
    G.glow(img, light, sigma=20, gain=1.0)
    hud(img, t, T)
    st["rack"] = tiles_in_rack(t, T)
    st["laid"] = slabs_laid(t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who would try to tile it."), 1440, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=40, px2=52, gap=60)
    Ty.put(img, "@805scorelab", SX, 1590, 26, 700, (200, 184, 170), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    if rows.startswith("BLUE"):
        nb, nw = tiles_in_rack(t, T)
        out.append(("rack counters = tiles in the rack", f"BLUE {nb}   WHITE {nw}" in rows, True))
        if t >= T["lone"] + RKD:
            out.append(("rack ends 30 blue, 32 white", (nb, nw) == (30, 32), True))
    if "SLABS LAID" in rows:
        out.append(("slab counter = slabs on the floor", f"SLABS LAID: {slabs_laid(t, T)} / 31" in rows, True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _clack(f, g):
    t = np.arange(int(.22 * S.SR)) / S.SR
    rng = np.random.default_rng(int(f))
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 48) + .5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 80)
         + S._bp(rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 160) * .6)
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.5, g=.3, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    d = demo2(T)
    for i in range(6):
        reg(f"tl_c{i}", lambda i=i: _clack(520 + 70 * i, .34))
    reg("tl_cut", lambda: (S.snap() * .5 + 0).astype(np.float32))
    reg("tl_ping", lambda: (S.glass(1318.5, 1.0) * .4).astype(np.float32))
    reg("tl_lo", lambda: (S.glass(659.3, 1.2) * .45).astype(np.float32))
    reg("tl_sw", lambda: _whoosh(.6, .28))
    reg("tl_rise", lambda: (S.riser(.9) * .28).astype(np.float32))
    reg("tl_bell", lambda: (S.glass(1568.0, 1.8) * .5).astype(np.float32))
    reg("tl_thud", lambda: (S.thud() * .7).astype(np.float32))
    ev += [("tl_cut", 0.02), ("tl_sw", 0.0)]
    for i in range(30):
        ev.append((f"tl_c{i % 6}", T["a1"] + i * DT1 + DROP))
    ev += [("tl_lo", T["s1"]), ("tl_sw", T["l1"])]
    for i in range(0, 30, 2):
        ev.append((f"tl_c{(i // 2) % 6}", T["a2"] + i * DT2 + DROP))
    ev += [("tl_lo", T["s2"]), ("tl_sw", T["f0"])]
    for i in range(0, 30, 3):
        f = 880 * 2 ** (i / 30)
        reg(f"tl_r{i}", lambda f=f: (S.glass(f, .5) * .25).astype(np.float32))
        ev.append((f"tl_r{i}", T["f0"] + i * RK + RKD))
    ev += [("tl_thud", T["never"]), ("tl_lo", T["ghost"] + .05), ("tl_sw", T["back"]),
           ("tl_c0", T["back"] + .65), ("tl_cut", T["cutb"]), ("tl_ping", T["cutb"] + .02), ("tl_cut", T["cutw"]),
           ("tl_ping", T["cutw"] + .02), ("tl_rise", T["loop0"] - .1)]
    for k in range(0, 20, 2):
        ev.append((f"tl_c{(k // 2) % 6}", T["flow0"] + k * T["fdt"] + DROP))
    ev += [("tl_bell", flow_done(T)), ("tl_thud", flow_done(T)), ("outro_swell", T["cta"]),
           ("tl_sw", d["lift"]), ("tl_cut", d["cut"])]
    for k in range(0, 17, 3):
        ev.append((f"tl_c{(k // 3) % 6}", d["flow"] + k * .045 + DROP))
    ev.append(("tl_ping", d["flow"] + 16 * .045 + DROP))
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .45, demo2(T)["flow"] + 16 * .045 + DROP + .85)


def stills(T, end):
    q = T["q"]
    return [0, .5, T["a1"] + 1.0, T["s1"] + .2, T["a2"] + .6, T["s2"] + .2, T["f0"] + .5, T["f0"] + 1.2,
            T["lone"] + .8, T["ghost"] + .3, T["back"] + .5, T["cutw"] + .3, T["loop0"] + .5, T["flow0"] + .5,
            flow_done(T) + .2, T["cta"] + .4, demo2(T)["flow"] + .3, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["f0"], T["f0"] + 1.5, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7907,
                              tests=lambda T: [(0, 3.5), (T["f0"] - .3, T["f0"] + 2.6), (T["loop0"], T["cta"] + 2.5)],
                              tests_only=test, stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
