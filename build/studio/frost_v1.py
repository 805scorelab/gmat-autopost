"""805 Score Lab: The Snowflake With No End (studio-frost-v1). Pillar F, infinity and scale.

Question: this snowflake's edge is infinitely long. Can it fit on your window?
Act 1 (signature, counted objects in motion): an ice triangle on a frosted night window. Every step, each edge cracks
into thirds and its middle third rises into a spike, in a wave around the flake: 3 -> 12 -> 48 -> 192 -> 768 -> 3,072
edges; the HUD counts edges and length as each edge finishes (each edge becomes 4/3 as long).
Act 2 (the edge, a new representation): the step-5 edge peels off the flake as one frost thread and lays itself in
rows across the glass, a gold tick at every side length of the first triangle: 12.64 sides. Every step multiplies it
by 4/3, so it has no end (step 20: 946 sides).
Act 3 (the bigger reveal, a new representation): the thread winds back, the flake rises and two gauges appear. Copies
of each step's spikes (3 of 1/9, 12 of 1/81, ...) melt off and fly into the AREA bar, which creeps 1.333, 1.481,
1.547, 1.577, 1.590 towards a gold line at 1.6 = 8/5 that it never passes; the flake stays inside the gold circle
around the first triangle (2.42 triangles). The EDGE bar keeps multiplying by 4/3 off the screen under the CTA.

One authoritative model: build/studio/koch_model.py. Verification: docs/studio/verification/studio-frost-v1.md.
Environment: a frosted window at night: navy glass, out-of-focus city lights (warm and cool bokeh), snow falling
outside, hexagonal frost dendrites growing in from the frame, condensation beads; the flake is cut ice with facets.
All procedural, original.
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
import koch_model as KM  # noqa: E402

ID = "studio-frost-v1"
W, H = G.W, G.H
SX = 540.0
IVORY, GOLD, LIGHT, ICE, CYAN = (246, 242, 232), (246, 200, 100), (214, 222, 232), (236, 248, 255), (130, 206, 255)
C1 = (540.0, 880.0, 440.0)          # flake centre and circumradius in acts 1-2
C3 = (540.0, 770.0, 320.0)          # act 3
NST = KM.STEPS
GROW = .45                          # one edge rising
WAVE = .35                          # the wave around the flake
LVL_DUR = [.95, .85, .7, .5, .45]  # melt of each step's spikes
BAR_X = 110.0
EU = 40.0                           # edge bar: px per side of the first triangle
AU = 340.0                          # area bar: px per triangle

# unit-geometry (centre 0, circumradius 1), computed once
UL = [np.array(p, float) for p in KM.levels(0.0, 0.0, 1.0)]
USP = [None] + [np.array(KM.spikes(0.0, 0.0, 1.0, k), float) for k in range(1, NST + 1)]
PER = [float(KM.perimeter(n)) for n in range(NST + 1)]
AREA = [float(KM.area(n)) for n in range(NST + 1)]


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="This edge grows forever. Can this snowflake fit on your window?",
                show="This edge *grows forever.* Can this snowflake fit on your *window?*"),
         R.Beat(say="Each step, every edge grows a spike, one third longer.",
                show="Each step, every edge grows a *spike,* *one third* longer."),
         R.Beat(say="Laid out in a line, the edge never ends.",
                show="Laid out in a line, the edge *never ends.*"),
         R.Beat(say="But the spikes shrink faster: the area never passes one point six times the triangle.",
                show="But the spikes *shrink faster:* the area never passes *1.6 times* the triangle."),
         R.Beat(say="Send this to someone who thinks infinite means huge.",
                show="Send this to someone who thinks infinite means huge.")]


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["g1"] = .12
    sp = max(.95, min(1.25, (q[2] - .1 - T["g1"] - (WAVE + GROW)) / (NST - 1)))
    for n in range(1, NST + 1):
        T[f"g{n}"] = T["g1"] + (n - 1) * sp
    T["gdone"] = T[f"g{NST}"] + WAVE + GROW
    T["u0"] = max(T["gdone"] + .2, q[2] - .45)
    T["u1"] = T["u0"] + 2.2
    T["r0"] = max(T["u1"] + .45, q[3] - .45)
    T["r1"] = T["r0"] + .7
    T["m1"] = T["r1"] + .55
    T["k1"] = max(T["m1"] + .05, word_t(tl, 3, "shrink") - .1)
    for k in range(2, NST + 1):
        T[f"k{k}"] = T[f"k{k - 1}"] + LVL_DUR[k - 2]
    T["kdone"] = T[f"k{NST}"] + LVL_DUR[-1]
    T["lim"] = max(T["kdone"] + .1, word_t(tl, 3, "1.6") - .05)
    T["cta"] = q[4]
    T["x0"] = T["lim"] + .4                     # edge bar keeps multiplying: steps 6..20 every 0.2 s
    T["yes"] = T["lim"] + 1.1                   # the answer to the hook: it fits inside the circle
    assert T["u0"] >= T["gdone"] and T["r0"] > T["u1"] + .4 and T["k1"] >= T["m1"], T
    return T


# ---------------------------------------------------------------- background: a frosted window at night
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


def _dendrite(img, p, ang, length, depth, rng, w):
    if depth == 0 or length < 6:
        return
    q = (p[0] + length * math.cos(ang), p[1] + length * math.sin(ang))
    cv2.line(img, (int(p[0] * 16), int(p[1] * 16)), (int(q[0] * 16), int(q[1] * 16)), 1.0, max(1, int(w)),
             cv2.LINE_AA, 4)
    nb = int(length / 14)
    for i in range(1, nb):
        f = i / nb
        b = (p[0] + f * length * math.cos(ang), p[1] + f * length * math.sin(ang))
        sl = length * (1 - f) * rng.uniform(.25, .5)
        for s in (-1, 1):
            if rng.random() < .85:
                _dendrite(img, b, ang + s * math.pi / 3, sl, depth - 1, rng, max(1, w * .6))
    _dendrite(img, q, ang + rng.uniform(-.15, .15), length * .45, depth - 1, rng, max(1, w * .7))


@functools.lru_cache(1)
def window():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = yy / H
    img = np.zeros((H, W, 3), np.float32)
    img += (np.array((5, 10, 26), np.float32) * (1 - k[..., None]) + np.array((14, 24, 48), np.float32) * k[..., None])
    # warm interior lamp reflected on the glass, top right; a cool street glow low left
    img += np.exp(-(((xx - 980) / 420) ** 2 + ((yy - 300) / 360) ** 2))[..., None] * np.array((52, 34, 18), np.float32)
    img += np.exp(-(((xx - 80) / 500) ** 2 + ((yy - 1750) / 420) ** 2))[..., None] * np.array((10, 22, 40), np.float32)
    # glass micro-texture and condensation haze
    img *= (1 + .04 * _noise((H, W), 3, 1.0))[..., None]
    haze = cv2.resize(_noise((H // 8, W // 8), 4, 6), (W, H))
    img += (np.clip(haze, 0, 1) * 10)[..., None]
    # hexagonal frost growing in from the frame (kept away from the flake band)
    fr = np.zeros((H * 1, W * 1), np.float32)
    rng = np.random.default_rng(805)
    seeds = [((0, y), 0.0) for y in range(40, H, 64)] + [((W, y), math.pi) for y in range(20, H, 64)] + \
            [((x, 0), math.pi / 2) for x in range(20, W, 64)] + [((x, H), -math.pi / 2) for x in range(40, W, 64)]
    for cx_, cy_, a0 in ((0, 0, 0), (W, 0, math.pi / 2), (W, H, math.pi), (0, H, -math.pi / 2)):
        for i in range(9):                         # dense rime fans in the four corners
            seeds.append(((cx_, cy_), a0 + i * (math.pi / 2) / 8))
    for (x, y), a in seeds:
        corner_d = min(math.hypot(x - cx_, y - cy_) for cx_, cy_ in ((0, 0), (W, 0), (0, H), (W, H)))
        ln = rng.uniform(40, 120) * (1.9 if corner_d < 10 else 1.0)
        _dendrite(fr, (x, y), a + rng.uniform(-.35, .35), ln, 4, rng, 1)
    ex = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy))
    cd = np.minimum.reduce([np.hypot(xx - a, yy - b) for a, b in ((0, 0), (W, 0), (0, H), (W, H))])
    fmask = np.clip(1 - ex / 170, 0, 1) ** 1.2 * .85 + np.clip(1 - cd / 330, 0, 1) * .6
    fr = np.clip(fr, 0, 1) * np.clip(fmask, 0, 1)
    frost_soft = cv2.GaussianBlur(fr, (0, 0), 4)
    rime = np.clip(1 - ex / 90, 0, 1) ** 2 * (0.5 + 0.5 * cv2.resize(_noise((H // 4, W // 4), 6, 2), (W, H)))
    rime = rime + np.clip(1 - cd / 240, 0, 1) ** 2 * .6
    fcol = np.array((205, 226, 244), np.float32)
    a = np.clip(fr * .7 + frost_soft * 1.1 + np.clip(rime, 0, 1) * .45, 0, .92)[..., None]
    img = img * (1 - a) + fcol * a
    # condensation beads: a few hundred tiny lenses with a highlight
    for i in range(420):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(1.2, 3.8)
        cv2.circle(img, (int(x * 16), int(y * 16)), int(r * 16), tuple(float(v) for v in (34, 46, 70)), -1, cv2.LINE_AA, 4)
        cv2.circle(img, (int((x - r * .35) * 16), int((y - r * .35) * 16)), int(max(1, r * .4) * 16),
                   (150, 170, 200), -1, cv2.LINE_AA, 4)
    vig = np.clip(1.08 - .42 * np.hypot((xx - 540) / 760, (yy - 900) / 1040) ** 2, .45, 1)
    img *= vig[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def bokeh():
    """two layers of out-of-focus city lights behind the glass; mixed with slowly breathing weights"""
    rng = np.random.default_rng(31)
    out = []
    for layer in range(2):
        L = np.zeros((H // 2, W // 2, 3), np.float32)
        for i in range(34):
            x = rng.uniform(0, W / 2)
            y = rng.uniform(H * .12, H / 2) if rng.random() < .7 else rng.uniform(0, H / 2)
            r = rng.uniform(10, 36)
            col = [(255, 170, 80), (120, 170, 255), (255, 230, 190), (255, 120, 90)][rng.integers(0, 4)]
            g = rng.uniform(.04, .13)
            cv2.circle(L, (int(x), int(y)), int(r), tuple(v * g for v in col), -1, cv2.LINE_AA)
            cv2.circle(L, (int(x), int(y)), int(r), tuple(v * g * 1.6 for v in col), 1, cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (0, 0), 2.5)
        out.append(cv2.resize(L, (W, H)))
    return out


SNOW = np.random.default_rng(7).uniform(0, 1, (110, 5))


def background(t):
    img = window().astype(np.float32)
    b0, b1 = bokeh()
    w0 = .75 + .25 * math.sin(2 * math.pi * t / 3.1)
    w1 = .75 + .25 * math.sin(2 * math.pi * t / 2.3 + 1.7)
    img = img + b0 * w0 + b1 * w1
    img = np.clip(img, 0, 255).astype(np.uint8)
    for x, y, z, s, ph in SNOW:                      # snow falling outside, behind the glass
        depth = .35 + .65 * z
        yy = (y * H + t * (40 + 90 * depth)) % H
        xx = x * W + 14 * math.sin(t * (.8 + s) + ph * 6)
        c = tuple(int(v * (.35 + .5 * depth)) for v in (190, 205, 230))
        G.circle(img, (xx, yy), 1.2 + 2.6 * depth, c)
    return img


@functools.lru_cache(1)
def ice_tex():
    """cut ice for the flake: crystalline noise, six facet planes, a cool key light (unit square 1200 px = 2 radii)"""
    n = 1200
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    u, v = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    ang = np.arctan2(v, u)
    rad = np.hypot(u, v)
    facet = np.cos(6 * ang) * .5 + .5
    sector = (np.floor((ang + math.pi) / (math.pi / 3)) % 2)
    base = np.array((120, 170, 215), np.float32)
    hi = np.array((225, 242, 255), np.float32)
    k = np.clip(.28 + .22 * facet + .14 * sector - .25 * rad + .18 * np.clip(-(u + v) * .7, -1, 1), 0, 1)
    k += .06 * _noise((n, n), 12, 1.5) + .05 * cv2.resize(_noise((n // 6, n // 6), 13, 2), (n, n))
    img = base * (1 - k[..., None]) + hi * k[..., None]
    lines = np.zeros((n, n), np.float32)
    for i in range(12):                              # facet ridges from the centre
        a = i * math.pi / 6
        cv2.line(lines, (n // 2, n // 2), (int(n / 2 + n * math.cos(a)), int(n / 2 + n * math.sin(a))), 1.0, 2,
                 cv2.LINE_AA)
    lines = cv2.GaussianBlur(lines, (0, 0), 1.2)
    img = img * (1 - .35 * lines[..., None]) + hi * .35 * lines[..., None]
    return np.clip(img, 0, 255).astype(np.float32)


# ---------------------------------------------------------------- the flake
def cam(t, T):
    k = M.prog(t, T["r1"], T["m1"] - T["r1"], M.CONTROL)
    return tuple(C1[i] + (C3[i] - C1[i]) * k for i in range(3))


def to_scr(P, C):
    return np.asarray(P, float) * C[2] + np.array((C[0], C[1]))


def step_state(t, T):
    """(n completed steps, edge progress array of the step in growth or None, its start)"""
    for n in range(NST, 0, -1):
        if t >= T[f"g{n}"]:
            E = KM.edges(n - 1)
            d = np.arange(E) / E * WAVE
            kk = np.clip((t - T[f"g{n}"] - d) / GROW, 0, 1)
            if kk.min() >= 1:
                return n, None
            return n - 1, kk
    return 0, None


def ease(k):
    k = np.clip(k, 0, 1)
    return k * k * (3 - 2 * k)


def flake_pts(t, T):
    n, kk = step_state(t, T)
    P = UL[n]
    if kk is None:
        return P, n, 0
    a = P
    b = np.roll(P, -1, axis=0)
    d = b - a
    nrm = np.stack((d[:, 1], -d[:, 0]), 1)
    ln = np.linalg.norm(d, axis=1)[:, None]
    nrm = nrm / np.maximum(ln, 1e-12)
    h = ease(kk)[:, None] * ln / 3 * math.sqrt(3) / 2
    out = np.stack((a, a + d / 3, a + d / 2 + nrm * h, a + 2 * d / 3), 1).reshape(-1, 2)
    return out, n, int((kk >= 1).sum())


def counts(t, T):
    """(edges, length in sides) shown by the HUD: completed steps plus edges finished in the current wave"""
    n, kk = step_state(t, T)
    done = 0 if kk is None else int((kk >= 1).sum())
    return KM.edges(n) + 3 * done, PER[n] + done * (1 / 3) ** (n + 1)


def fill_poly(img, pts, tex_k, C, alpha=.62, t=None):
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.round(pts * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    x0, y0 = max(0, int(pts[:, 0].min()) - 2), max(0, int(pts[:, 1].min()) - 2)
    x1, y1 = min(W, int(pts[:, 0].max()) + 3), min(H, int(pts[:, 1].max()) + 3)
    tex = ice_tex()
    s = 600.0 / C[2]
    Mi = np.float32([[1 / s, 0, C[0] - 600 / s], [0, 1 / s, C[1] - 600 / s]])     # tex -> screen
    full = cv2.warpAffine(tex, Mi, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    a = (mask[y0:y1, x0:x1].astype(np.float32) / 255 * alpha * tex_k)[..., None]
    roi = img[y0:y1, x0:x1].astype(np.float32)
    out = roi * (1 - a) + full[y0:y1, x0:x1] * a
    if t is not None:                               # a cool light sweeps across the ice facets
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        ph = ((t * 420) % 2600) - 700
        band = np.exp(-(((xx + yy * .6) - ph - C[1] * .6 + C[0] - 540) / 90) ** 2)
        m = mask[y0:y1, x0:x1].astype(np.float32) / 255 * tex_k
        out += (band * m * 70)[..., None] * np.array((.85, .95, 1.0), np.float32)
    img[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def draw_flake(img, light, pts, C, alpha=1.0, edge=True, glow=1.0, t=None):
    fill_poly(img, pts, alpha, C, t=t)
    if edge:
        G.polyline(light, pts, tuple(int(v * .55 * glow * alpha) for v in CYAN), 7, closed=True)
        G.polyline(img, pts, tuple(int(v * alpha + (1 - alpha) * 30) for v in ICE), 2.2, closed=True)


def sparkles(light, pts, t, n=26, seed=0, k=1.0):
    if k <= 0:
        return
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(pts), n)
    ph = rng.uniform(0, 1, n)
    for i, p in zip(idx, ph):
        a = max(0.0, math.sin(2 * math.pi * (t * .9 + p))) ** 6 * k
        if a < .05:
            continue
        x, y = pts[i]
        r = 10 + 12 * a
        c = tuple(int(v * a) for v in (255, 255, 255))
        G.line(light, (x - r, y), (x + r, y), c, 2)
        G.line(light, (x, y - r), (x, y + r), c, 2)
        G.circle(light, (x, y), 3, c)


def ring(img, light, C, t, k=1.0, pulse=0.0):
    if k <= 0:
        return
    r = C[2]
    a = (.42 + .5 * pulse) * k
    for i in range(72):
        if i % 2:
            continue
        a0, a1 = 2 * math.pi * i / 72, 2 * math.pi * (i + 1) / 72
        G.line(img, (C[0] + r * math.cos(a0), C[1] + r * math.sin(a0)), (C[0] + r * math.cos(a1), C[1] + r * math.sin(a1)),
               tuple(int(v * a + 20 * (1 - a)) for v in GOLD), 2.5)
    if pulse > 0:
        G.circle(light, (C[0], C[1]), r, tuple(int(v * .5 * pulse * k) for v in GOLD), 6)


# ---------------------------------------------------------------- act 2: the edge unrolled
DY = 74.0
XL, XR = 140.0, 940.0
Y0R = 476.0


@functools.lru_cache(1)
def path_geom():
    P = to_scr(UL[NST], C1)
    P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    return P, s, s[-1]


def row_point(s):
    """boustrophedon rows with half-circle turns; s in px from the start"""
    rw = XR - XL
    turn = math.pi * DY / 2
    per = rw + turn
    out = np.zeros((len(s), 2))
    r = np.floor(s / per).astype(int)
    f = s - r * per
    y = Y0R + r * DY
    on = f < rw
    dirn = np.where(r % 2 == 0, 1, -1)
    xs = np.where(dirn > 0, XL + f, XR - f)
    out[:, 0] = np.where(on, xs, 0)
    out[:, 1] = np.where(on, y, 0)
    g = (f - rw) / turn * math.pi                  # turn angle
    cx = np.where(dirn > 0, XR, XL)
    tx = cx + dirn * DY / 2 * np.sin(g)
    ty = y + DY / 2 - DY / 2 * np.cos(g)
    out[:, 0] = np.where(on, out[:, 0], tx)
    out[:, 1] = np.where(on, out[:, 1], ty)
    return out


BL = 420.0


def unroll_u(t, T):
    """front position (px) of the peel; rises during the unroll, falls during the rewind"""
    _, _, L = path_geom()
    full = L + BL
    if t < T["u0"]:
        return 0.0
    if t < T["r0"]:
        return full * M.prog(t, T["u0"], T["u1"] - T["u0"], M.NATURAL)
    return full * (1 - M.prog(t, T["r0"], T["r1"] - T["r0"], M.CONTROL))


def unrolled_sides(t, T):
    _, _, L = path_geom()
    side = C1[2] * math.sqrt(3)
    return max(0.0, min(L, unroll_u(t, T) - BL)) / side


def thread_pts(t, T):
    P, s, L = path_geom()
    u = unroll_u(t, T)
    w = ease((u - s) / BL)[:, None]
    return P * (1 - w) + row_point(s) * w, u


# ---------------------------------------------------------------- act 3: melting the spikes into the area bar
BAR_E_Y, BAR_A_Y = 1392.0, 1232.0


def arrived(t, T, k):
    """spikes of step k that have landed in the area bar"""
    n = len(USP[k])
    t0 = T[f"k{k}"]
    fl = LVL_DUR[k - 1] * .62                     # the step's spikes leave together as one compact flock
    st = t0 + np.arange(n) / n * .1
    return int((t >= st + fl).sum()), st, fl


def area_now(t, T):
    a = 1.0
    for k in range(1, NST + 1):
        if t < T[f"k{k}"]:
            break
        m, _, _ = arrived(t, T, k)
        a += m * (1 / 9) ** k
    return a


def edge_now(t, T):
    """edge bar value (sides): 12.64 at step 5, then x 4/3 every 0.3 s after T['x0']"""
    if t < T["x0"]:
        return PER[NST], NST
    n = NST + int((t - T["x0"]) / .2) + 1
    n = min(n, 20)
    return float(KM.perimeter(n)), n


def bars(img, light, t, T):
    k = M.prog(t, T["r1"] + .1, .45, M.CONTROL)
    if k <= 0:
        return
    dx = -60 * (1 - k)
    # edge bar
    ev, en = edge_now(t, T)
    ln = min(W + 40, ev * EU)
    x1 = BAR_X + ln * k + dx
    lay = img.copy()
    G.rrect(lay, (BAR_X + dx, BAR_E_Y - 12, x1, BAR_E_Y + 12), 8, (150, 210, 250))
    img[:] = G.mix(img, lay, .9 * k)
    G.line(light, (BAR_X + dx, BAR_E_Y), (min(x1, W), BAR_E_Y), tuple(int(v * .4 * k) for v in CYAN), 10)
    lbl = f"EDGE: {ev:,.2f} sides" if en == NST else f"EDGE after step {en}: {ev:,.0f} sides"
    Ty.put(img, lbl, BAR_X + dx, BAR_E_Y - 40, 34, 900, ICE, "lm", k, tag="edgelbl")
    if ev * EU > W - BAR_X:
        Ty.put(img, "no end", 950, BAR_E_Y - 40, 30, 900, CYAN, "rm", k * M.prog(t, T["x0"] + .9, .3), tag="noend")
    # area bar: the first triangle, then each step's melted spikes
    ka = k
    x = BAR_X + dx
    lay = img.copy()
    G.rrect(lay, (x, BAR_A_Y - 20, x + AU * 1.0 * ka, BAR_A_Y + 20), 8, (200, 140, 86))
    xs = x + AU
    cols = [(170, 220, 255), (190, 230, 255), (210, 238, 255), (226, 244, 255), (240, 250, 255)]
    for kk in range(1, NST + 1):
        if t < T[f"k{kk}"]:
            break
        m, _, _ = arrived(t, T, kk)
        wseg = m * (1 / 9) ** kk * AU
        if wseg > 0:
            G.rrect(lay, (xs, BAR_A_Y - 20, xs + wseg, BAR_A_Y + 20), 3 if wseg > 8 else 0, cols[kk - 1])
        xs += wseg
    img[:] = G.mix(img, lay, .92 * ka)
    G.line(img, (xs, BAR_A_Y - 20), (xs, BAR_A_Y + 20), (255, 255, 255), 2)
    if t < T["x0"]:
        Ty.put(img, f"AREA: {area_now(t, T):.3f} triangles", BAR_X + dx, BAR_A_Y - 50, 34, 900, ICE, "lm", ka, tag="arealbl")
    else:                                           # the area keeps creeping with the edge's steps, never 1.6
        av = KM.area(en)
        tr = math.floor(float(av) * 1e6) / 1e6
        Ty.put(img, f"AREA after step {en}: {tr:.6f}", BAR_X + dx, BAR_A_Y - 50, 34, 900, ICE, "lm", ka, tag="arealbl2")
    # each step's share, labelled while it lands (1/3, 4/27, 16/243): four times the spikes, each 1/9 the size
    fr_lbl = ["+1/3", "+4/27", "+16/243"]
    xs2 = BAR_X + AU
    for kk in range(1, 4):
        if t < T[f"k{kk}"]:
            break
        segw = float(KM.added_area(kk)) * AU
        land = T[f"k{kk}"] + .1 + LVL_DUR[kk - 1] * .62
        nxt = T[f"k{kk + 1}"] + .1 + LVL_DUR[kk] * .62
        kv = M.prog(t, land, .15) * (1 - M.prog(t, nxt - .15, .15))
        if kv > 0:
            Ty.put(img, fr_lbl[kk - 1], xs2 + segw / 2 + (14 if kk > 1 else 0), BAR_A_Y + 56, 30, 900, (170, 220, 255),
                   "mm", kv, tag=f"fr{kk}")
        xs2 += segw
    # scale marks: the first triangle (1), the limit 1.6, the circle 2.42
    for v, s in ((1.0, "1"),):
        xm = BAR_X + dx + AU * v
        G.line(img, (xm, BAR_A_Y + 24), (xm, BAR_A_Y + 34), LIGHT, 2)
        Ty.put(img, s, xm, BAR_A_Y + 56, 28, 800, LIGHT, "mm", ka, tag="m1")
    kl = M.prog(t, T["lim"], .35, M.PRECISE)
    if kl > 0:
        xm = BAR_X + AU * float(KM.AREA_LIMIT)
        G.line(img, (xm, BAR_A_Y - 34 - 30 * (1 - kl)), (xm, BAR_A_Y + 34), GOLD, 4)
        G.line(light, (xm, BAR_A_Y - 34), (xm, BAR_A_Y + 34), tuple(int(v * .6 * kl) for v in GOLD), 10)
        Ty.put(img, "1.6 = 8/5", xm, BAR_A_Y + 58, 30, 900, GOLD, "mm", kl, tag="lim")
        xc = BAR_X + AU * KM.CIRCLE_RATIO
        kc = M.prog(t, T["lim"] + .35, .35)
        if kc > 0:
            G.dashed(img, (xc, BAR_A_Y - 26), (xc, BAR_A_Y + 26), GOLD, 3, 8, 6, kc)
            Ty.put(img, "circle 2.42", xc + 24, BAR_A_Y + 58, 28, 800, GOLD, "rm", kc, tag="circ")


def melt(img, light, t, T, C):
    tgt_y = BAR_A_Y
    base_x = BAR_X + AU
    # the spots the spikes left go dark while they are measured; the flake refreezes at the 1.6 line
    d = 1 - M.prog(t, T["lim"], .6)
    if d > 0:
        lay = img.copy()
        for k in range(1, NST + 1):
            if t < T[f"k{k}"]:
                break
            for tri in USP[k]:
                G.poly(lay, to_scr(tri, C), (16, 26, 48))
        img[:] = G.mix(img, lay, .62 * d)
    for k in range(1, NST + 1):
        if t < T[f"k{k}"]:
            break
        m, st, fl = arrived(t, T, k)
        if m >= len(USP[k]):
            base_x += len(USP[k]) * (1 / 9) ** k * AU
            continue
        sp = USP[k]
        tip = base_x + m * (1 / 9) ** k * AU
        col = tuple(int(v) for v in ICE)
        for i in range(m, len(sp)):
            p = (t - st[i]) / fl
            if p <= 0:
                continue
            e = p * p * (3 - 2 * p)
            tri = to_scr(sp[i], C)
            cen = tri.mean(0)
            dst = np.array((tip + 4, tgt_y))
            pos = np.array(M.arc(tuple(cen), tuple(dst), e, lift=160))
            sc = 1 - .6 * e
            q = (tri - cen) * sc + pos
            G.poly(img, q, col)
            G.polyline(light, q, tuple(int(v * .7) for v in CYAN), 4, closed=True)
        # the step's spikes glow on the flake while their copies leave
        g = M.pulse(t, T[f"k{k}"], LVL_DUR[k - 1])
        if g > 0:
            for tri in sp[::max(1, len(sp) // 192)]:
                G.polyline(light, to_scr(tri, C), tuple(int(v * .8 * g) for v in (255, 255, 255)), 3, closed=True)
        base_x += len(USP[k]) * (1 / 9) ** k * AU


# ---------------------------------------------------------------- HUD
def hud_rows(t, T):
    if t < T["g1"] + .25:
        return [("AN EDGE THAT NEVER ENDS", 52, GOLD, 900), ("can it fit on your window?", 38, LIGHT, 800)], "q"
    if t < T["u0"]:
        e, p = counts(t, T)
        n, kk = step_state(t, T)
        return [(f"STEP {n + (0 if kk is None else 1)}", 60, IVORY, 900),
                (f"{e:,} edges, {p:.2f} sides long", 38, LIGHT, 800)], "s"
    if t < T["u1"] + .1:
        return [("UNROLL THE EDGE", 58, GOLD, 900), (f"unrolled: {unrolled_sides(t, T):.2f} triangle sides", 38, LIGHT, 800)], "u"
    if t < T["r0"]:
        return [("ONE THIRD LONGER EVERY STEP", 50, GOLD, 900), ("step 20: 946 sides. No end.", 38, LIGHT, 800)], "x"
    if t < T["k1"]:
        return [("BUT THE AREA?", 58, GOLD, 900), ("1 triangle = the first triangle's area", 34, LIGHT, 800)], "a"
    if t < T["kdone"]:
        for k in range(NST, 0, -1):
            if t >= T[f"k{k}"]:
                n = len(USP[k])
                return [(f"MELT STEP {k}'S SPIKES", 54, IVORY, 900),
                        (f"{n:,} spikes, each 1/{9 ** k:,} of a triangle", 36, LIGHT, 800)], f"m{k}"
    if t < T["yes"]:
        return [("AREA NEVER PASSES 1.6", 56, GOLD, 900), ("the edge: no end. the area: under 8/5", 36, LIGHT, 800)], "f"
    return [("ENDLESS EDGE, FINITE ICE", 54, GOLD, 900), ("it fits: the area never reaches 1.6", 36, LIGHT, 800)], "y"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 1010, 404), 28, (8, 12, 24))
    img[:] = G.mix(img, lay, .82)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


def burst(light, p, t, t0, col=GOLD, n=12, r0=16, r1=120):
    k = M.prog(t, t0, .55, M.PRECISE)
    if k <= 0 or k >= 1:
        return
    a = 1 - k
    for i in range(n):
        ang = 2 * math.pi * i / n + .2
        ra, rb = r0 + (r1 - r0) * k * .4, r0 + (r1 - r0) * k
        G.line(light, (p[0] + ra * math.cos(ang), p[1] + ra * math.sin(ang)),
               (p[0] + rb * math.cos(ang), p[1] + rb * math.sin(ang)), tuple(int(v * a) for v in col), 3)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = background(t)
    light = np.zeros((H, W, 3), np.uint8)
    C = cam(t, T)
    in_unroll = T["u0"] <= t < T["r1"]
    # the circle around the first triangle
    pul = M.pulse(t, T["lim"] + .35, .9)
    solid = M.prog(t, T["yes"], .45)
    if solid > 0:                                   # the answer: the circle that always holds the flake
        lay = img.copy()
        G.circle(lay, (C[0], C[1]), C[2], (120, 96, 40))
        img[:] = G.mix(img, lay, .16 * solid)
    ring(img, light, C, t, 1.0 if t < T["u0"] else (.35 if in_unroll else 1.0), max(pul, .7 * solid))
    if not in_unroll:
        pts, n, done = flake_pts(t, T)
        rot = .32 * max(0.0, t - T["yes"])          # the finished flake turns slowly inside its circle
        Rm = np.array([[math.cos(rot), math.sin(rot)], [-math.sin(rot), math.cos(rot)]])
        P = to_scr(pts @ Rm, C)
        draw_flake(img, light, P, C, t=t)
        sparkles(light, P, t, n=22 + 4 * n, seed=n)
        # a spark at each spike tip as it completes (sampled)
        nn, kk = step_state(t, T)
        if kk is not None:
            E = len(kk)
            st = T[f"g{nn + 1}"] + np.arange(E) / E * WAVE + GROW
            for i in range(0, E, max(1, E // 48)):
                if 0 <= t - st[i] < .3:
                    tipp = P[4 * i + 2]
                    a = 1 - (t - st[i]) / .3
                    G.circle(light, tipp, 6 + 10 * (1 - a), tuple(int(v * a) for v in (255, 255, 255)))
        kt = M.prog(t, T["r1"] + .1, .4) * (1 - .5 * M.prog(t, T["kdone"], .5))
        if kt > 0:                                  # the first triangle (1 unit of area) in copper, like its bar
            tri = to_scr(UL[0] @ Rm, C)
            G.polyline(light, tri, tuple(int(v * .5 * kt) for v in (214, 140, 80)), 8, closed=True)
            G.polyline(img, tri, tuple(int(30 + (v - 30) * kt) for v in (236, 160, 96)), 3, closed=True)
        if t >= T["k1"] - .01:
            melt(img, light, t, T, C)
    else:
        # the flake stays as a ghost; its edge peels off as one thread laid in rows
        P5 = to_scr(UL[NST], C)
        fill_poly(img, P5, .35, C)
        th, u = thread_pts(t, T)
        G.polyline(light, th, tuple(int(v * .6) for v in CYAN), 7)
        G.polyline(img, th, ICE, 2.4)
        # gold ticks every side length of the first triangle, numbered
        _, s, L = path_geom()
        side = C1[2] * math.sqrt(3)
        for j in range(1, int(L / side) + 1):
            sj = j * side
            if u - BL >= sj and t < T["r0"]:
                q = row_point(np.array([sj]))[0]
                kj = min(1.0, (u - BL - sj) / 220)
                G.line(img, (q[0], q[1] - 16), (q[0], q[1] + 16), GOLD, 3)
                Ty.put(img, str(j), q[0], q[1] - 34, 28, 900, GOLD, "mm", kj, tag=f"tk{j}")
        if t < T["r0"]:
            front = row_point(np.array([max(0.0, min(L, u - BL))]))[0]
            G.circle(light, front, 12, (255, 255, 255))
    bars(img, light, t, T)
    if solid > 0:
        Ty.put(img, "it never leaves this circle", SX, C[1] + C[2] + 30, 30, 900, GOLD, "mm", solid, tag="ringlbl")
    for n in range(1, NST + 1):
        burst(light, (C[0], C[1] - C[2]), t, T[f"g{n}"] + WAVE + GROW, CYAN, 10, 14, 90)
    burst(light, (BAR_X + AU * float(KM.AREA_LIMIT), BAR_A_Y), t, T["lim"], GOLD)
    G.glow(img, light, sigma=14, gain=1.1)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who thinks infinite means huge."), 1460, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=38, px2=44, gap=56)
    Ty.put(img, "@805scorelab", SX, 1600, 26, 700, (190, 196, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    if rows.startswith("STEP"):
        e, p = counts(t, T)
        pts, n, done = flake_pts(t, T)
        drawn_edges = len(pts) if done == 0 and step_state(t, T)[1] is None else KM.edges(n) + 3 * done
        out.append(("edge counter = edges drawn", f"{drawn_edges:,} edges" in rows, True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _ping(f, g=.3, dur=.8):
    return (S.glass(f, dur) * g).astype(np.float32)


def _shimmer(dur=.8, g=.2):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 997))
    x = S._bp(rng.standard_normal(len(t)), 4000, 11000)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return S._norm(x * env, g)


def _drops(n=8, dur=.6, g=.25, f0=1400):
    out = np.zeros(int(dur * S.SR) + 4000, np.float32)
    rng = np.random.default_rng(n * 31 + f0)
    for i in range(n):
        st = int(rng.uniform(0, dur) * S.SR)
        f = f0 * rng.uniform(.8, 1.6)
        tt = np.arange(3000) / S.SR
        out[st:st + 3000] += (np.sin(2 * np.pi * np.cumsum(np.geomspace(f, f * 1.8, 3000)) / S.SR) * np.exp(-tt * 40)).astype(np.float32)
    return S._norm(out, g)


def events(T):
    ev = []
    notes = [1046.5, 1174.7, 1318.5, 1568.0, 1760.0]
    for i, f in enumerate(notes):
        reg(f"fr_p{i}", lambda f=f: _ping(f, .3))
    reg("fr_sh", lambda: _shimmer())
    reg("fr_bell", lambda: _ping(2093.0, .42, 1.8))
    reg("fr_lo", lambda: _ping(784.0, .36, 1.2))
    reg("fr_thud", lambda: (S.thud() * .55).astype(np.float32))
    reg("fr_tick", lambda: (S.wood(1200) * .2).astype(np.float32))
    reg("fr_pull", lambda: (S.stretch(.9, 260, 620) * .22).astype(np.float32))
    reg("fr_back", lambda: (S.stretch(.5, 620, 240) * .24).astype(np.float32))
    for k in range(5):
        reg(f"fr_d{k}", lambda k=k: _drops(4 + 3 * k, LVL_DUR[k] * .8, .24, 1200 + 260 * k))
    for n in range(1, NST + 1):
        ev += [("fr_sh", T[f"g{n}"]), (f"fr_p{n - 1}", T[f"g{n}"] + WAVE + GROW)]
    ev += [("fr_pull", T["u0"])]
    _, s, L = path_geom()
    side = C1[2] * math.sqrt(3)
    full = L + BL
    for j in range(1, int(L / side) + 1):
        target = (j * side + BL) / full
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if M.prog(mid, 0, 1, M.NATURAL) < target:
                lo = mid
            else:
                hi = mid
        ev.append(("fr_tick", T["u0"] + (T["u1"] - T["u0"]) * lo))
    ev += [("fr_lo", T["u1"]), ("fr_back", T["r0"])]
    for k in range(1, NST + 1):
        ev.append((f"fr_d{k - 1}", T[f"k{k}"] + LVL_DUR[k - 1] * .25))
        ev.append((f"fr_p{k - 1}", T[f"k{k}"] + .1 + LVL_DUR[k - 1] * .62))
    ev += [("fr_bell", T["lim"]), ("fr_thud", T["lim"]), ("outro_swell", T["cta"]), ("fr_sh", T["lim"]), ("fr_lo", T["yes"])]
    for i in range(15):
        ev.append(("fr_tick", T["x0"] + .2 * i))
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .55, T["cta"] + 2.6)


def stills(T, end):
    return [0, .5, T["g2"] + .3, T["g3"] + .4, T["g4"] + .4, T["gdone"] + .1, T["u0"] + .6, T["u0"] + 1.4, T["u1"] + .2,
            T["r0"] + .35, T["m1"] + .1, T["k1"] + .4, T["k2"] + .4, T["k4"] + .3, T["lim"] + .3, T["lim"] + .9,
            T["cta"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["u0"], T["u1"], .75), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8201,
                              tests=lambda T: [(0, 3.5), (T["u0"] - .2, T["k3"])],
                              tests_only=test, stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
