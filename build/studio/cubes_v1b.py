"""805 Score Lab: Cubes That Make a Square (studio-cubes-v1). Pillar D, patterns and proofs without words:
Nicomachus's theorem, 1^3 + 2^3 + ... + n^3 = (1 + 2 + ... + n)^2, told with coloured sugar cubes on a slate counter.

Question: add up these cubes (1, 8, 27, 64). What do you get? 100 = 10^2, and 10 = 1 + 2 + 3 + 4.
Signature mechanism (the mathematics is the spectacle): the n x n x n block splits into n flat layers that wrap
around the corner of the square built so far (side T(n-1) = n(n-1)/2) as an L-shaped border of width n. The border
holds exactly n layers: the corner layer, then (n-1)/2 layers along each arm when n is odd; when n is even one layer
splits into two halves that close the two ends. So the square's side grows by n each time and the total is always
T(n)^2. Second reveal, new representation: the square's edge is the stack of widths 1 | 2 | 3 | 4 (one per cube), and
the cubes 5 to 10 rain in to make a 55 x 55 square: 3,025 cubes.

One authoritative model: a list of settled rectangles (each with the cube it came from), and per stage the layer
flights computed by slab_plan(). Every drawn cube, HUD number, chalk label and sound event comes from it.
Environment: a dark slate counter with chalk annotations, warm pendant light, pastel rock-sugar cubes. All art is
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

ID = "studio-cubes-v1"
W, H = G.W, G.H
SX = 512.0                                   # centre of the safe column (x 65-960)
IVORY, GOLD, CHALK, SLATE_T = (246, 240, 226), (240, 202, 122), (226, 230, 232), (170, 180, 192)

# ---------------------------------------------------------------- the model
NMAX = 10


def tri(n):
    return n * (n + 1) // 2


def slab_plan(n):
    """the n layer targets of cube n around the square of side a = T(n-1): list of lists of rects (x0, y0, w, h);
    a split layer has two rects. Order: corner first, then alternating arms outward."""
    a = tri(n - 1)
    plan = [[(a, a, n, n)]]
    full = (a // n)
    for m in range(full):
        plan.append([(a, a - n * (m + 1), n, n)])
        plan.append([(a - n * (m + 1), a, n, n)])
    if len(plan) < n:                                        # even n: one layer splits into the two end halves
        h = n // 2
        plan.append([(a, 0, n, h), (0, a, h, n)])
    assert len(plan) == n, (n, len(plan))
    return plan


def _check_plan():
    for n in range(1, 60):
        a, b = tri(n - 1), tri(n)
        grid = np.zeros((b, b), np.int32)
        grid[:a, :a] += 1
        for lay in slab_plan(n):
            assert sum(w * h for _, _, w, h in lay) == n * n
            for x0, y0, w, h in lay:
                grid[y0:y0 + h, x0:x0 + w] += 1
        assert (grid == 1).all(), n                         # the border is filled exactly once: a b x b square
        assert sum(k ** 3 for k in range(1, n + 1)) == b * b


_check_plan()
assert sum(k ** 3 for k in range(1, 5)) == 100 == tri(4) ** 2
assert sum(k ** 3 for k in range(1, 11)) == 3025 == 55 ** 2 and tri(10) == 55

TINT = {1: (252, 234, 192), 2: (246, 172, 180), 3: (160, 220, 192), 4: (160, 194, 240), 5: (208, 184, 244),
        6: (250, 196, 136), 7: (238, 122, 112), 8: (96, 192, 182), 9: (222, 124, 206), 10: (240, 222, 120)}
TXT = {k: tuple(int(c + (255 - c) * .25) for c in v) for k, v in TINT.items()}

# ---------------------------------------------------------------- projection (orthographic, 45 deg azimuth)
PHI = math.radians(52)
A, B, CZ = math.sqrt(.5), math.sqrt(.5) * math.sin(PHI), math.cos(PHI)
X0, Y0 = SX, 930.0
ORBIT = {"a": 0.0, "c": (27.5, 27.5)}             # slow turn of the counter in the finale (radians about the centre)


class Cam:
    def __init__(self, s, cu, cv):
        self.s, self.cu, self.cv = s, cu, cv

    def p(self, x, y, z=0.0):
        if ORBIT["a"]:
            c, sn, (ox, oy) = math.cos(ORBIT["a"]), math.sin(ORBIT["a"]), ORBIT["c"]
            x, y = ox + (x - ox) * c - (y - oy) * sn, oy + (x - ox) * sn + (y - oy) * c
        return (X0 + ((x - y) * A - self.cu) * self.s, Y0 + ((x + y) * B - z * CZ - self.cv) * self.s)


def uv(x, y, z=0.0):
    return (x - y) * A, (x + y) * B - z * CZ


def fit(boxes, box=(95, 520, 930, 1330)):
    """camera that fits 3D boxes (x0, y0, z0, w, d, h) into the screen rectangle"""
    us, vs = [], []
    for x0, y0, z0, w, d, h in boxes:
        for x in (x0, x0 + w):
            for y in (y0, y0 + d):
                for z in (z0, z0 + h):
                    u, v = uv(x, y, z)
                    us.append(u)
                    vs.append(v)
    s = min((box[2] - box[0]) / (max(us) - min(us)), (box[3] - box[1]) / (max(vs) - min(vs)))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return Cam(s, (min(us) + max(us)) / 2 - (cx - X0) / s, (min(vs) + max(vs)) / 2 - (cy - Y0) / s)


def lerp_cam(a, b, k):
    if k <= 0:
        return a
    if k >= 1:
        return b
    s = math.exp(math.log(a.s) + (math.log(b.s) - math.log(a.s)) * k)
    # keep the screen centre's world point moving linearly in screen terms
    return Cam(s, a.cu + (b.cu - a.cu) * k, a.cv + (b.cv - a.cv) * k)


# hook blocks 2..4 stand in a row to the right of cube 1 (y < 0, outside the square they will build)
GAP = 1.5


def _blocks():
    """cubes 2-4 stand in a rising diagonal along the back-right edge of the future square (y < 0)"""
    pos, x = {1: (0.0, 0.0)}, 1.0 + GAP
    for n in (2, 3, 4):
        pos[n] = (x, -GAP - n + .2)
        assert pos[n][1] + n < 0
        x += n + GAP
    return pos


BLOCK = _blocks()

beats = [R.Beat(say="Add up these cubes. What do you get?", show="Add up these *cubes.* What do you get?", think=.15),
         R.Beat(say="Split each cube into flat layers,", show="Split each cube into flat *layers,*"),
         R.Beat(say="and wrap the layers around the corner.", show="and wrap the layers around the *corner.*"),
         R.Beat(say="Each cube builds the next square.", show="Each cube builds the next *square.*"),
         R.Beat(say="One hundred. Ten squared.", show="*One hundred.* Ten squared."),
         R.Beat(say="And ten is one plus two plus three plus four.",
                show="And ten is one plus two plus three plus *four.*"),
         R.Beat(say="Up to ten cubes?", show="Up to ten cubes?", think=.75),
         R.Beat(say="Fifty-five squared.", show="*Fifty-five squared.*", think=.3),
         R.Beat(say="Send this to someone who thinks cubes can't make a square.",
                show="Send this to someone who thinks cubes can't make a square.")]

D_SLAB = {2: .9, 3: .85, 4: .8}
STG = {2: .8, 3: .65, 4: .55}
FLOOD = list(range(5, NMAX + 1))


def times(tl):
    q = [b["start"] for b in tl]
    e = [b["end"] for b in tl]
    T = {"q": q, "e": e}
    T["drop"] = {1: -.40, 2: -.10, 3: .30, 4: .72}           # cube 4 lands at 1.06 s           # hook: cubes 3 and 4 land inside the first second
    T["S2"] = 1.4                                             # the first split starts under the question
    T["done"] = {}
    T["done"][2] = T["S2"] + STG[2] + D_SLAB[2]
    T["S3"] = T["done"][2] + .08
    T["done"][3] = T["S3"] + STG[3] * 2 + D_SLAB[3]
    T["S4"] = T["done"][3] + .08
    T["done"][4] = T["S4"] + STG[4] * 3 + D_SLAB[4]
    T["R1"] = max(T["done"][4] + .05, word_t(tl, 4, "one") - .05)   # the 100 fires only when the square is complete
    T["br"] = [word_t(tl, 5, w) for w in ("one", "two", "three", "four")]
    T["br10"] = word_t(tl, 5, "ten")
    T["F0"] = q[6] - .25
    T["fdesc"], T["fd"], T["fstg"] = .12, .2, .015
    T["fl"], t = {}, T["F0"]
    for n in FLOOD:                                           # one cube at a time: each lands before the next falls
        T["fl"][n] = t
        T["done"][n] = t + T["fdesc"] + T["fstg"] * (n - 2) + T["fd"]
        t = T["done"][n] + .01
    T["R2"] = max(T["done"][NMAX] + .05, word_t(tl, 7, "fifty") - .05)
    T["cta"] = q[8]
    return T


def launches(n, T):
    """(launch time, duration) of each layer of cube n, in slab_plan order"""
    if n <= 4:
        return [(T[f"S{n}"] + STG[n] * f, D_SLAB[n]) for f in range(n)]
    t0 = T["fl"][n] + T["fdesc"]
    out = [(t0 - .02, .02)]                                   # the bottom layer lands as the corner
    out += [(t0 + T["fstg"] * (f - 1), T["fd"]) for f in range(1, n)]
    return out


def settled(t, T):
    """settled rects (x0, y0, w, h, n) at time t: the seed cube plus every layer that has landed"""
    out = [(0, 0, 1, 1, 1)]
    for n in range(2, NMAX + 1):
        for lay, (t0, d) in zip(slab_plan(n), launches(n, T)):
            if t >= t0 + d:
                out += [(x0, y0, w, h, n) for x0, y0, w, h in lay]
    return out


def expected_count(t, T):
    """independent closed form: completed cubes sum k^3, plus n^2 per landed layer of the cube in progress"""
    total = 1
    for n in range(2, NMAX + 1):
        ls = launches(n, T)
        landed = sum(1 for t0, d in ls if t >= t0 + d)
        total += n ** 3 if landed == n else n * n * landed
    return total


# ---------------------------------------------------------------- environment: slate counter, warm pendant light
@functools.lru_cache(1)
def slate_tex():
    rng = np.random.default_rng(805)
    Hs, Ws = int(H * 1.6), int(W * 1.6)
    base = np.zeros((Hs, Ws, 3), np.float32) + np.array((27, 31, 39), np.float32)
    lo = cv2.resize(rng.standard_normal((Hs // 64, Ws // 64)).astype(np.float32), (Ws, Hs), interpolation=cv2.INTER_CUBIC)
    st = cv2.resize(rng.standard_normal((Hs // 14, Ws // 40)).astype(np.float32), (Ws, Hs), interpolation=cv2.INTER_CUBIC)
    Mr = cv2.getRotationMatrix2D((Ws / 2, Hs / 2), -28, 1.25)
    st = cv2.warpAffine(st, Mr, (Ws, Hs), borderMode=cv2.BORDER_REFLECT)
    fine = rng.standard_normal((Hs, Ws)).astype(np.float32)
    fine = cv2.GaussianBlur(fine, (0, 0), .7)
    v = 5.0 * lo + 1.4 * st + 2.4 * fine
    img = base + v[..., None] * np.array((1.0, 1.02, 1.08), np.float32)
    return img


def chalk_dust():
    return None


def background(cam, t):
    tex = slate_tex()
    Hs, Ws = tex.shape[:2]
    k = (cam.s / 40.0) ** .35                               # mild parallax: the counter recedes as the camera pulls out
    du, dv = cam.cu * cam.s * .12, cam.cv * cam.s * .12
    Mt = np.float32([[k, 0, Ws / 2 - k * W / 2 + du], [0, k, Hs / 2 - k * H / 2 + dv]])
    img = cv2.warpAffine(tex, Mt, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    lit = light_map()
    img = img * lit[..., None] + warm()[..., None] * np.array((30, 20, 8), np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def light_map():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - 520) / 760, (yy - 820) / 980)
    vig = np.clip(1.18 - .55 * r ** 1.6, .45, 1.2)
    return vig.astype(np.float32)


@functools.lru_cache(1)
def warm():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - 500) / 520, (yy - 760) / 640)
    return np.exp(-r * r * 1.4).astype(np.float32)


# ---------------------------------------------------------------- sugar boxes
def shade(tint, f):
    return tuple(int(min(255, c * f)) for c in tint)


def seam_w(s):
    return max(.8, min(2.2, s * .05))


def draw_box(img, cam, x0, y0, z0, w, d, h, tint, rot=0.0, alpha=1.0, hide=None, seams=True):
    """a w x d x h block of unit sugar cubes (rot: radians about its own centre). hide(face) -> True skips a side
    face (a landing layer next to settled cubes)."""
    s = cam.s
    cx, cy = x0 + w / 2, y0 + d / 2
    c, sn = math.cos(rot), math.sin(rot)

    def wp(lx, ly, lz):
        dx, dy = lx - w / 2, ly - d / 2
        return cam.p(cx + dx * c - dy * sn, cy + dx * sn + dy * c, z0 + lz)

    lay = img if alpha >= 1 else img.copy()
    faces = [("+x", (c, sn), lambda a, b: (w, a, b), d), ("+y", (-sn, c), lambda a, b: (a, d, b), w),
             ("-x", (-c, -sn), lambda a, b: (0, a, b), d), ("-y", (sn, -c), lambda a, b: (a, 0, b), w)]
    sw = seam_w(s)
    sk = min(1.0, s / 14.0)
    for name, (nx, ny), fp, L in faces:
        if nx + ny <= 1e-6 or (hide and hide(name)):
            continue
        f = .72 + .08 * (ny - nx)
        col = shade(tint, f)
        P = [wp(*fp(0, 0)), wp(*fp(L, 0)), wp(*fp(L, h)), wp(*fp(0, h))]
        G.poly(lay, P, col)
        if seams and s > 3.5:
            sc = shade(tint, f * (1 - .22 * sk))
            for i in range(1, int(round(L))):
                G.line(lay, wp(*fp(i, 0)), wp(*fp(i, h)), sc, sw)
            for k in range(1, int(round(h))):
                G.line(lay, wp(*fp(0, k)), wp(*fp(L, k)), sc, sw)
        G.line(lay, wp(*fp(0, h)), wp(*fp(L, h)), shade(tint, min(1.25, f * 1.18)), max(1.0, sw * .9))
    top = [wp(0, 0, h), wp(w, 0, h), wp(w, d, h), wp(0, d, h)]
    G.poly(lay, top, shade(tint, 1.0))
    if seams and s > 3.5:
        sc, hl = shade(tint, 1 - .2 * sk), shade(tint, 1 + .1 * sk)
        o = .07
        for i in range(1, int(round(w))):
            G.line(lay, wp(i, 0, h), wp(i, d, h), sc, sw)
            if s > 9:
                G.line(lay, wp(i + o, 0, h), wp(i + o, d, h), hl, sw * .7)
        for j in range(1, int(round(d))):
            G.line(lay, wp(0, j, h), wp(w, j, h), sc, sw)
            if s > 9:
                G.line(lay, wp(0, j + o, h), wp(w, j + o, h), hl, sw * .7)
    G.polyline(lay, top, shade(tint, 1.12), max(1.0, sw * .8), closed=True)
    if alpha < 1:
        img[:] = G.mix(img, lay, alpha)


def draw_layer(img, cam, rects, occ):
    """the settled single-cube-thick floor: exposed front faces first, then every top (no top hides a face)"""
    s = cam.s
    sw = seam_w(s)
    for x0, y0, w, h, n in rects:
        tint = TINT[n]
        # +x face cells
        for j in range(h):
            if x0 + w < occ.shape[1] and occ[y0 + j, x0 + w]:
                continue
            P = [cam.p(x0 + w, y0 + j, 1), cam.p(x0 + w, y0 + j + 1, 1), cam.p(x0 + w, y0 + j + 1, 0),
                 cam.p(x0 + w, y0 + j, 0)]
            G.poly(img, P, shade(tint, .64))
            if s > 4:
                G.line(img, P[0], P[3], shade(tint, .52), sw)
        for i in range(w):
            if y0 + h < occ.shape[0] and occ[y0 + h, x0 + i]:
                continue
            P = [cam.p(x0 + i, y0 + h, 1), cam.p(x0 + i + 1, y0 + h, 1), cam.p(x0 + i + 1, y0 + h, 0),
                 cam.p(x0 + i, y0 + h, 0)]
            G.poly(img, P, shade(tint, .80))
            if s > 4:
                G.line(img, P[0], P[3], shade(tint, .66), sw)
    for x0, y0, w, h, n in rects:
        draw_box(img, cam, x0, y0, 0, w, h, 1, TINT[n], hide=lambda f: True)


def occupancy(rects, size=60):
    occ = np.zeros((size, size), bool)
    for x0, y0, w, h, n in rects:
        occ[y0:y0 + h, x0:x0 + w] = True
    return occ


def shadows(img, cam, boxes_low, boxes_high):
    """soft contact shadows on the slate (key light from the back left): one layer for objects on the counter,
    a softer, wider one for layers in flight"""
    for boxes, blur, k in ((boxes_low, max(2.0, cam.s * .25), .55), (boxes_high, max(5.0, cam.s * .9), .38)):
        if not boxes:
            continue
        m = np.zeros((H // 2, W // 2), np.float32)
        for x0, y0, z0, w, d, h in boxes:
            off = (z0 + h * .6) * .35
            P = [cam.p(x0 + off, y0 + off * .2, 0), cam.p(x0 + w + off, y0 + off * .2, 0),
                 cam.p(x0 + w + off, y0 + d + off * .2, 0), cam.p(x0 + off, y0 + d + off * .2, 0)]
            fade = 1 / (1 + z0 * .25)
            cv2.fillPoly(m, [np.int32(np.array(P) / 2)], fade, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), blur / 2)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        img[:] = (img.astype(np.float32) * (1 - k * np.clip(m, 0, 1))[..., None]).astype(np.uint8)


# ---------------------------------------------------------------- motion of the layers
def flights(t, T):
    """boxes in motion or waiting: (x0, y0, z0, w, d, h, n, rot, rect_target or None)"""
    out = []
    for n in range(2, NMAX + 1):
        plan, ls = slab_plan(n), launches(n, T)
        if n <= 4:
            bx, by = BLOCK[n]
            t_drop = T["drop"][n]
            if t < t_drop:
                continue
            zd = 4.2 * (1 - M.prog(t, t_drop, .34, (.55, 0, 1, .45)))     # falls onto the counter
            bounce = .22 * math.exp(-9 * max(0, t - t_drop - .34)) * abs(math.sin(14 * max(0, t - t_drop - .34)))
            zbase = zd + bounce
            # layers still in the block: top layers leave first (layer f is level n-1-f)
            for f in range(n):
                t0, d = ls[f]
                lvl = n - 1 - f
                if t < t0:
                    out.append((bx, by, zbase + lvl, n, n, 1, n, 0.0, None))
                elif t < t0 + d:
                    out += layer_in_flight(n, plan[f], (bx, by, zbase + lvl), (t - t0) / d)
        else:
            t1 = T["fl"][n]
            if t < t1:
                continue
            a = tri(n - 1)
            hz = n + 3.5
            tz = T["fdesc"]
            zb = hz * (1 - M.prog(t, t1, tz, (.55, 0, 1, .7)))
            for f in range(n):
                t0, d = ls[f]
                lvl = 0 if f == 0 else n - f                       # bottom layer = the corner; upper layers fan out
                if t < t0:
                    out.append((a, a, zb + lvl, n, n, 1, n, 0.0, None))
                elif t < t0 + d:
                    out += layer_in_flight(n, plan[f], (a, a, zb + lvl), (t - t0) / d, lift=.6 + .08 * n)
    return out


def layer_in_flight(n, lay, start, k, lift=1.6):
    """one layer: peel up, travel on an arc, settle. A split layer parts in two; the second half turns 90 degrees."""
    sx, sy, sz = start
    e = M.CONTROL
    kk = M.bezier(e)(min(1, max(0, k)))
    out = []
    if len(lay) == 1:
        x0, y0, w, h = lay[0]
        x = sx + (x0 - sx) * kk
        y = sy + (y0 - sy) * kk
        z = sz * (1 - kk) + lift * 4 * kk * (1 - kk) + .25 * math.sin(math.pi * min(1, k * 2.2)) * (1 - kk)
        out.append((x, y, max(0.0, z), w, h, 1, n, 0.0, lay[0]))
    else:
        hh = n // 2
        sep = .35 * math.sin(math.pi * min(1.0, k * 1.6))         # the layer parts down the middle
        for idx, rect in enumerate(lay):
            x0, y0, w, h = rect
            # source half: idx 0 = rows 0..hh-1 of the layer (n wide, hh deep), idx 1 = the other rows
            hx0, hy0 = sx, sy + (hh if idx else 0) + (sep if idx else -sep)
            rot = 0.0
            if idx == 1:                                         # n x hh turns into hh x n: rotate about its centre
                rot = (math.pi / 2) * kk
                # centre path: from the half's centre to the target's centre
                c0 = (hx0 + n / 2, hy0 + hh / 2)
                c1 = (x0 + w / 2, y0 + h / 2)
                cxm, cym = c0[0] + (c1[0] - c0[0]) * kk, c0[1] + (c1[1] - c0[1]) * kk
                bx, by = cxm - n / 2, cym - hh / 2
                z = sz * (1 - kk) + lift * 4 * kk * (1 - kk)
                out.append((bx, by, max(0.0, z), n, hh, 1, n, rot, rect))
            else:
                x = hx0 + (x0 - hx0) * kk
                y = hy0 + (y0 - hy0) * kk
                z = sz * (1 - kk) + lift * 4 * kk * (1 - kk)
                out.append((x, y, max(0.0, z), w, h, 1, n, 0.0, rect))
    return out


# ---------------------------------------------------------------- camera
def cam_at(t, T):
    sq = lambda S_: (0, 0, 0, S_, S_, 1)
    blk = lambda n: (BLOCK[n][0], BLOCK[n][1], 0, n, n, n)
    K_hook = fit([blk(n) for n in (1, 2, 3, 4)] + [(0, 0, 0, 1, 1, 1)], (95, 560, 930, 1250))
    K2 = fit([sq(3)] + [blk(n) for n in (2, 3, 4)], (95, 560, 930, 1330))
    K3 = fit([sq(6)] + [blk(n) for n in (3, 4)], (95, 560, 930, 1330))
    K4 = fit([sq(10)] + [blk(4)], (95, 560, 930, 1330))
    K10 = fit([sq(10)], (150, 560, 930, 1330))
    q = T["q"]
    if t < T["S2"]:
        push = 1 + .08 * M.prog(t, 0, T["S2"], M.LINEAR)
        c = K_hook
        cam = Cam(c.s * push, c.cu, c.cv)
        return lerp_cam(cam, K2, M.prog(t, T["S2"] - .25, .5, M.CONTROL))
    if t < T["S3"] - .2:
        return lerp_cam(K2, K3, M.prog(t, T["S3"] - .55, .4, M.CONTROL))
    if t < T["S4"] - .2:
        return lerp_cam(K3, K4, M.prog(t, T["S4"] - .5, .4, M.CONTROL))
    if t < T["F0"]:
        c = lerp_cam(K4, K10, M.prog(t, T["done"][4] - .35, .9, M.CONTROL))
        push = 1 + .06 * M.prog(t, T["done"][4] + .4, T["F0"] - T["done"][4] - .4, M.LINEAR)
        return Cam(c.s * push, c.cu, c.cv - 40 * (push - 1))
    # flood: frame the square being completed (side T(n)) plus the falling cube, log-smoothly
    sides = [(T["F0"], 10.0)] + [(T["fl"][n] + T["fdesc"], float(tri(n))) for n in FLOOD]
    S_ = sides[-1][1]
    for (ta, sa), (tb, sb) in zip(sides, sides[1:]):
        if t < tb:
            k = M.prog(t, ta, tb - ta, M.NATURAL)
            S_ = math.exp(math.log(sa) + (math.log(sb) - math.log(sa)) * k)
            break
    cf = fit([sq(S_)], (110, 600, 950, 1330))
    push = 1 + .09 * M.prog(t, T["R2"], T["e"][-1] - T["R2"] + .5, M.LINEAR)
    return lerp_cam(K10, Cam(cf.s * push, cf.cu, cf.cv), M.prog(t, T["F0"] - .05, .35, M.CONTROL))


# ---------------------------------------------------------------- typography
def multi(img, parts, y, px, alpha=1.0, gap=16, cx=SX, tagp="eq", scale=1.0):
    """parts: [(text, colour, weight)] centred on cx"""
    ws = [Ty.measure(s, px, w)[0] for s, _, w in parts]
    x = cx - (sum(ws) + gap * (len(ws) - 1)) / 2
    for i, ((s, col, w), wd) in enumerate(zip(parts, ws)):
        Ty.put(img, s, x, y, px, w, col, "lm", alpha, tag=f"{tagp}{i}")
        x += wd + gap


def hud(img, t, T, count):
    q = T["q"]
    a_eq = 1 - M.prog(t, T["br10"] - .34, .2)                    # equation of the first four cubes
    absorbed = {1: True, 2: t >= T["done"][2], 3: t >= T["done"][3], 4: t >= T["done"][4]}
    if a_eq > 0:
        parts = []
        for n, val in ((1, "1"), (2, "8"), (3, "27"), (4, "64")):
            col = TXT[n] if (absorbed[n] or t < T["S2"]) else tuple(int(c * .55) for c in TXT[n])
            parts.append((val, col, 900))
            if n < 4:
                parts.append(("+", SLATE_T, 700))
        multi(img, parts, 312, 64, a_eq, tagp="eq")
        # line 2: "= ?" in the hook, then the running total of cubes in the square
        if t < T["R1"]:
            Ty.put(img, "= ?", SX, 404, 78, 900, GOLD, "mm", a_eq, tag="l2")
            k = M.prog(t, T["S2"] + .1, .25)
            side = math.isqrt(count)
            pop = max([M.pulse(t, T["done"][n], .35) for n in (2, 3, 4)] + [0])
            txt = f"in the square: {count}" + (f" = {side} \u00d7 {side}" if side * side == count and count > 1 else "")
            Ty.put(img, txt, SX, 482, 38, 800, SLATE_T if pop == 0 else IVORY, "mm", k, scale=1 + .1 * pop, tag="l3")
            hud.shown = count if k > 0 else None
        else:
            side = math.isqrt(count)
            sqr = side * side == count
            pop = max([M.pulse(t, T["done"][n], .35) for n in (2, 3, 4)] + [0])
            big = t >= T["R1"]
            if big:
                kk = M.prog(t, T["R1"], .3, M.OUT_BACK)
                multi(img, [("=", SLATE_T, 700), ("100", IVORY, 900), ("=", SLATE_T, 700), ("10\u00b2", GOLD, 900)],
                      406, 84, a_eq, tagp="l2", scale=1)
                hud.shown = count
                Ty.put(img, "cubes in the square", SX, 482, 34, 700, SLATE_T, "mm", a_eq * kk, tag="l3")
            else:
                parts = [("=", SLATE_T, 700), (f"{count}", IVORY, 900)]
                if sqr and count > 1:
                    parts += [("=", SLATE_T, 700), (f"{side}\u00b2", GOLD, 900)]
                multi(img, parts, 406, 70, min(1, M.prog(t, T["S2"] + .1, .25)), tagp="l2")
                hud.shown = count
    else:
        hud.shown = None
    # B5: the side is 1 + 2 + 3 + 4
    if T["br10"] - .12 <= t < T["F0"] + .2:
        k = M.prog(t, T["br10"] - .12, .25) * (1 - M.prog(t, T["F0"], .19))
        parts = [("10", GOLD, 900), ("=", SLATE_T, 700)]
        for i, n in enumerate((1, 2, 3, 4)):
            on = t >= T["br"][i] - .05
            parts.append((str(n), TXT[n] if on else tuple(int(c * .4) for c in TXT[n]), 900))
            if n < 4:
                parts.append(("+", SLATE_T, 700))
        multi(img, parts, 340, 76, k, tagp="side")
        Ty.put(img, "the side of the square", SX, 428, 32, 700, SLATE_T, "mm", k, tag="sideL")
    # flood and final: the general statement
    if t >= T["F0"] + .21:
        k = M.prog(t, T["F0"] + .21, .25)
        done = [n for n in FLOOD if t >= T["done"][n]]
        top = done[-1] if done else 4
        multi(img, [("1\u00b3 + 2\u00b3 + \u2026 +", IVORY, 800), (f"{top}\u00b3", TXT[top], 900)], 306, 56, k, tagp="gen")
        if t < T["R2"]:
            side = tri(top)
            multi(img, [("=", SLATE_T, 700), (f"{side}\u00b2", GOLD, 900), ("=", SLATE_T, 700), (f"{side * side:,}", IVORY, 900)],
                  392, 70, k, tagp="gr")
        else:
            kk = M.prog(t, T["R2"], .3, M.OUT_BACK)
            multi(img, [("=", SLATE_T, 700), ("55\u00b2", GOLD, 900), ("=", SLATE_T, 700), ("3,025", IVORY, 900)],
                  396, 92, 1.0, tagp="gr")
            Ty.put(img, "55 = 1 + 2 + \u2026 + 10", SX, 482, 38, 800, TXT[10], "mm", kk, tag="g55")
        hud.final = (top, tri(top) ** 2)
    else:
        hud.final = None


def brackets(img, cam, t, T):
    """chalk brackets along the left edge of the square: the widths 1 | 2 | 3 | 4 left by the four cubes"""
    if not (T["br10"] - .1 <= t < T["F0"]):
        return
    fade = 1 - M.prog(t, T["F0"] - .2, .18)
    g10 = M.pulse(t, T["br10"] - .05, .6)
    if g10 > 0:
        lay = img.copy()
        G.line(lay, cam.p(0, 0, 1), cam.p(0, 10, 1), (255, 246, 220), 7)
        G.line(lay, cam.p(0, 10, 1), cam.p(0, 10, 0), (255, 246, 220), 5)
        img[:] = G.mix(img, lay, .9 * g10)
    edges = [(0, 1, 1), (1, 3, 2), (3, 6, 3), (6, 10, 4)]
    for i, (y0, y1, n) in enumerate(edges):
        k = M.prog(t, T["br"][i] - .05, .3) * fade
        if k <= 0:
            continue
        off = .55
        p0, p1 = cam.p(-off, y0 + .08, 0), cam.p(-off, y1 - .08, 0)
        pe = (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k)
        col = TXT[n]
        G.line(img, p0, pe, col, 9)
        for pp in (p0, p1):
            if k > .95:
                q0 = cam.p(-off + .3, (y0 if pp is p0 else y1), 0)
                G.line(img, pp, q0, col, 7)
        m = cam.p(-off - 1.3, (y0 + y1) / 2, 0)
        Ty.put(img, str(n), m[0], m[1], 64, 900, col, "mm", k, scale=1 + .25 * M.pulse(t, T["br"][i], .35), tag=f"br{n}")
        # the matching strip of the square glows: the edge of each L border
        if t < T["br"][i] + .5:
            g = M.pulse(t, T["br"][i] - .05, .55)
            if g > 0:
                a = tri(n - 1)
                P = [cam.p(0, a, 1), cam.p(tri(n), a, 1), cam.p(tri(n), tri(n), 1), cam.p(0, tri(n), 1)]
                lay = img.copy()
                G.polyline(lay, P, (255, 250, 236), 5, closed=True)
                img[:] = G.mix(img, lay, .8 * g)


def _clip(poly, a, b, c):
    """keep the part of a polygon with a x + b y <= c (Sutherland-Hodgman)"""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if fp * fq < 0:
            k = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
    return out


def sweep(img, cam, S_, c, width=2.2, gain=.32):
    """a band of light crossing the tops of the square along x + y = c (the pendant light catching the sugar)"""
    poly = [(0, 0), (S_, 0), (S_, S_), (0, S_)]
    lay = img.copy()
    for lo, hi, g in ((c - width, c + width, .5), (c - width * .4, c + width * .4, 1.0)):
        pp = _clip(_clip(poly, 1, 1, hi), -1, -1, -lo)
        if len(pp) >= 3:
            G.poly(lay, [cam.p(x, y, 1) for x, y in pp], (255, 248, 230))
            img[:] = G.mix(img, lay, gain * g)
            lay = img.copy()


def chalk(img, cam, t, T):
    """chalk on the slate: labels under the hook cubes, the outline of the next square before each cube wraps"""
    k = 1 - M.prog(t, T["S2"] - .45, .3)
    if k > 0:
        for n in (1, 2, 3, 4):
            bx, by = BLOCK[n]
            p = cam.p(bx + n + .5, by + n + .5, 0)
            kd = M.prog(t, T["drop"][n] + .3, .25) * k
            Ty.put(img, f"{n}\u00b3", p[0], p[1] + 34, 44, 800, CHALK, "mm", kd * .9, tag=f"c{n}")
    for n in (2, 3, 4):
        t0 = T[f"S{n}"] - .3
        if t0 <= t < T["done"][n] + .2:
            S_ = tri(n)
            kk = M.prog(t, t0, .45, M.CONTROL) * (1 - M.prog(t, T["done"][n] - .05, .25))
            pts = [cam.p(0, 0, 0), cam.p(S_, 0, 0), cam.p(S_, S_, 0), cam.p(0, S_, 0), cam.p(0, 0, 0)]
            lay = img.copy()
            for p0, p1 in zip(pts, pts[1:]):
                G.dashed(lay, p0, p1, CHALK, 3, 14, 10, min(1, kk * 1.4))
            img[:] = G.mix(img, lay, .55 * min(1, kk * 2))
            if kk > .3:
                m = cam.p(S_ + .6, S_ / 2, 0)
                Ty.put(img, f"{S_} \u00d7 {S_}", m[0] + 10, m[1], 36, 800, CHALK, "lm", .8 * min(1, (kk - .3) * 3), tag=f"o{n}")


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1468, ink=IVORY, accent=GOLD, px=50, maxw=800, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    if t < T["S2"] + .4:                                         # hook: the counter turns slowly toward the view
        ORBIT["c"] = (6.0, -3.0)
        ORBIT["a"] = math.radians(-9) * (1 - M.prog(t, 0, T["S2"] + .4, M.NATURAL))
    else:
        ORBIT["c"] = (27.5, 27.5)
        ORBIT["a"] = math.radians(10) * M.prog(t, T["R2"] - .1, end - T["R2"] + .1, M.LINEAR)
    cam = cam_at(t, T)
    img = background(cam, t)
    rects = settled(t, T)
    fl = flights(t, T)
    occ = occupancy(rects)
    count = sum(w * h for _, _, w, h, _ in rects)
    low = [(x0, y0, 0, w, h, 1) for x0, y0, w, h, _ in rects] + [(b[0], b[1], b[2], b[3], b[4], b[5]) for b in fl if b[2] < .05]
    high = [(b[0], b[1], b[2], b[3], b[4], b[5]) for b in fl if b[2] >= .05]
    shadows(img, cam, low, high)
    chalk(img, cam, t, T)
    draw_layer(img, cam, rects, occ)
    # boxes in motion: back to front
    for b in sorted(fl, key=lambda b: (b[0] + b[3] / 2) + (b[1] + b[4] / 2) + 2.2 * b[2]):
        x0, y0, z0, w, d, h, n, rot, tgt = b

        def hide(face, x0=x0, y0=y0, z0=z0, w=w, d=d):
            if z0 > .9 or rot:
                return False
            xi, yi = int(round(x0)), int(round(y0))
            if face == "+x":
                xs = xi + int(round(w))
                return 0 <= xs < occ.shape[1] and occ[max(0, yi):max(0, yi) + int(round(d)), xs].any()
            if face == "+y":
                ys = yi + int(round(d))
                return 0 <= ys < occ.shape[0] and occ[ys, max(0, xi):max(0, xi) + int(round(w))].any()
            return False
        draw_box(img, cam, x0, y0, z0, w, d, h, TINT[n], rot=rot, hide=hide)
    if T["R1"] - .05 <= t < T["R1"] + 1.3:                       # the completed 10 x 10 catches the light
        sweep(img, cam, 10, -3 + 26 * M.prog(t, T["R1"] - .05, 1.3, M.NATURAL))
    if t >= T["R2"] - .05:                                       # finale: slow passes of light over 3,025 cubes
        ph = (t - T["R2"] + .05) / 1.5
        sweep(img, cam, 55, -12 + 134 * (ph % 1), width=8, gain=.38)
    brackets(img, cam, t, T)
    hud(img, t, T, count)
    frame.state = (hud.shown, expected_count(t, T), count, hud.final)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who thinks", "cubes can't make a square."), 1414, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=42, px2=54, gap=66)
    Ty.put(img, "@805scorelab", SX, 1566, 26, 700, (150, 162, 176), "mm", tag="handle")
    return img


def display(t, T):
    shown, exp, count, final = frame.state
    out = [("cubes drawn = model", count, exp)]
    if shown is not None:
        out.append(("HUD = cubes in the square", shown, exp))
    if final is not None:
        top, val = final
        out.append(("general line = sum of cubes", val, sum(k ** 3 for k in range(1, top + 1))))
    return out


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
def _tock(f, g=.5, dur=.12):
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + .45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 110)
    x += S._bp(np.random.default_rng(int(f)).standard_normal(len(t)), 1800, 7000) * np.exp(-t * 300) * .6
    return S._norm(x, g)


def _crunch(dur=.18, g=.3):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(31)
    grains = (rng.random(len(t)) < .012).astype(np.float32) * rng.standard_normal(len(t))
    x = S._bp(grains, 2000, 9000) * np.exp(-t * 18)
    return S._norm(x, g)


_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


NOTES = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0]


def events(T):
    ev = []
    for n in (1, 2, 3, 4):                                        # hook: the cubes land
        ev.append((reg(f"c_drop{n}", lambda n=n: (S.thud() * .35 + np.pad(_tock(420 - 40 * n, .5), (0, 0)))
                       if False else _tock(420 - 40 * n, .55)), T["drop"][n] + .34))
    reg("c_crunch", lambda: _crunch())
    for i, f in enumerate(NOTES):
        reg(f"c_tock{i}", lambda f=f: _tock(f, .5))
    for i, f in enumerate((1318.5, 1568.0, 1760.0, 2093.0)):
        reg(f"c_chime{i}", lambda f=f: (S.glass(f, 1.6) * .9).astype(np.float32))

    def low():
        g, d = S.glass(659.3, 2.4) * .9, S.thud() * .55
        g[:len(d)] += d
        return g.astype(np.float32)
    reg("c_low", low)
    for n in (2, 3, 4):
        for f, (t0, d) in enumerate(launches(n, T)):
            ev.append(("c_crunch", t0))
            ev.append((f"c_tock{min(9, f + 2 * (n - 2))}", t0 + d))
        ev.append((f"c_chime{n - 2}", T["done"][n]))
    ev.append(("c_low", T["R1"]))
    for i, tb in enumerate(T["br"]):
        ev.append((f"c_tock{5 + i}", tb))
    ev.append((reg("c_rise", lambda d=T["done"][NMAX] - T["F0"]: S.riser(d) * .8), T["F0"]))
    for n in FLOOD:
        ls = launches(n, T)
        ev.append((f"c_tock{(n - 5) % 4}", ls[0][0] + ls[0][1]))
        for f, (t0, d) in enumerate(ls[1:]):
            if f % 2 == 0:
                ev.append((f"c_tock{min(9, 4 + f // 2)}", t0 + d))
    ev.append(("c_low", T["R2"]))
    ev.append(("c_chime3", T["R2"] + .02))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .5


def stills(T, end):
    q = T["q"]
    return [0, .4, .9, T["S2"] + .3, T["S2"] + .6, T["done"][2] + .05, T["S3"] + .4, T["done"][3], T["S4"] + .35,
            T["S4"] + .8, T["done"][4], T["R1"] + .3, T["br"][1] + .1, T["br"][3] + .2, T["F0"] + .4, T["fl"][8] + .3,
            T["done"][NMAX] - .2, T["R2"] + .3, T["cta"] + .6, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["R1"] - .1, T["R1"] + 1.0, .6), (T["R2"] - .1, T["R2"] + 1.0, .6),
                                              (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7301,
                              tests=lambda T: [(0, 2.5), (T["S4"] - .2, T["R1"] + .6)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
