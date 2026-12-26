"""805 Score Lab: 64 Panes, 65 Panes (studio-glass-v1). Pillar A, counterintuitive mathematics.

Question: an 8 x 8 stained-glass window (64 panes) is cut into four pieces; moved without stretching they fill a
5 x 13 window. 65 panes?
Act 1 (counted objects in motion): the four pieces lift out of the square and glide, turning a quarter turn where
needed, into a tall 5 x 13 iron frame; rulers tick 5 across and 13 up: 65.
Signature (the mathematics is the spectacle): sunlight leaks through a slit along the diagonal; the camera dives to the
bend where a 3-in-8 edge meets a 2-in-5 edge. The slit of light itself is then sheared five times (the Euclidean
algorithm on its sides, area 1 at every frame) into one square of light that sits exactly on one pane.
Second, bigger reveal: the pieces fly home, the window regrows to 13 x 13 (169) with Fibonacci pieces 5, 8, 13 and is
rebuilt as 8 x 21 = 168: now the glass overlaps by exactly one pane (a rose seam). Cassini's identity: always one off.

One authoritative model: build/studio/glass_model.py. Verified in docs/studio/verification/studio-glass-v1.md.
Environment: a chapel wall at sunset; cool ashlar stone, a black iron window frame, cathedral glass in ruby, emerald,
cobalt and amber with lead cames, warm sky behind, dust motes in the light. All procedural.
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
import glass_model as GM  # noqa: E402

ID = "studio-glass-v1"
W, H = G.W, G.H
SX, SCY = 512.0, 908.0
IVORY, GOLD, LIGHT, ROSE = (248, 240, 224), (246, 196, 92), (226, 214, 200), (255, 120, 120)
SKY = np.array((246, 200, 150), np.float32)
TINT = {"A": (214, 40, 60), "B": (30, 168, 104), "C": (44, 92, 214), "D": (240, 160, 44)}
ORDER = ["C", "A", "D", "B"]

P8, P13 = GM.poses(3, 5), GM.poses(5, 8)
assert GM.cassini(3, 5) == 1 and GM.cassini(5, 8) == -1
SLQ, SLU, SLV = GM.slit(3, 5)
CHAIN, _fu, _fv = GM.euclid_chain(SLU, SLV)
assert len(CHAIN) == 5 and abs(GM.det(SLU, SLV)) == 1
KINK = (SLQ[1][0] - 2.5, SLQ[1][1] - 6.5)              # bend of the staircase, world coordinates
SLQ13, _u13, _v13 = GM.slit(5, 8)
KINK13 = (SLQ13[1][0] - 4.0, SLQ13[1][1] - 10.5)
CHAIN13, _f13u, _f13v = GM.euclid_chain(_u13, _v13)
assert len(CHAIN13) == 6 and abs(GM.det(_u13, _v13)) == 1
SH13 = .28
BADGE_L, BADGE_R = (872.0, 700.0), (872.0, 1040.0)      # +1 light, -1 doubled glass
OVER13 = [(x - 4.0, y - 10.5) for x, y in SLQ13]       # the overlap parallelogram of the 13 window (area 1)

# ---------------------------------------------------------------- narration
beats = [R.Beat(say="Sixty-four panes of glass. Move four pieces: sixty-five?",
                show="*64* panes of glass. Move 4 pieces: *65?*"),
         R.Beat(say="Count it: five across, thirteen up. Sixty-five.",
                show="Count it: *5* across, *13* up. *65.*"),
         R.Beat(say="But light leaks through. The cut is not straight.",
                show="But *light* leaks through. The cut is not *straight.*"),
         R.Beat(say="Spread out, that slit is exactly one pane.", show="Spread out, that slit is exactly *one pane.*"),
         R.Beat(say="Thirteen by thirteen does it backwards. One pane goes missing.",
                show="*13 by 13* does it backwards. One pane goes *missing.*"),
         R.Beat(say="Send this to someone who counted sixty-five.", show="Send this to someone who counted 65.")]

MV1, ST1, MV2, ST2, RET, RST = 1.9, .28, .9, .07, .6, .04
TX, TY_, SH = .09, .055, .25


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["glint"] = .08
    T["m0"] = .25
    T["land"] = T["m0"] + 3 * ST1 + MV1
    T["cx"] = max(word_t(tl, 1, "5") - .05, T["land"] + .15)
    T["cy"] = max(word_t(tl, 1, "13") - .05, T["cx"] + 5 * TX + .1)
    T["c65"] = max(word_t(tl, 1, "65") - .05, T["cy"] + 13 * TY_ + .05)
    T["leak"] = q[2] - .05
    T["zoom"] = max(word_t(tl, 2, "cut") - .35, T["leak"] + .4)
    T["lab"] = T["zoom"] + .55
    T["zout"] = max(q[3] - .1, T["lab"] + .8)
    T["sh0"] = T["zout"] + .5
    T["sh1"] = T["sh0"] + len(CHAIN) * SH
    T["fly"] = max(T["sh1"] + .3, word_t(tl, 3, "pane") - .1)
    T["plus"] = T["fly"] + .45
    T["ret"] = max(q[4] - .1, T["plus"] + .3)
    T["mo"] = T["ret"] + 3 * RST + RET + .05
    T["m2"] = T["mo"] + .75
    T["land2"] = T["m2"] + 3 * ST2 + MV2
    T["cta"] = q[5]
    T["ov0"] = T["land2"] + .3
    T["ov1"] = T["ov0"] + len(CHAIN13) * SH13
    T["ovfly"] = T["ov1"] + .3
    assert T["land2"] < T["cta"] + .3, T
    return T


# ---------------------------------------------------------------- geometry over time
def quarter_pose(pose, centre):
    q, (tx, ty) = pose
    return (q % 4) * 90.0, (tx - centre[0], ty - centre[1])


def pose_world(p, th, tr):
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    return (c * p[0] - s * p[1] + tr[0], s * p[0] + c * p[1] + tr[1])


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def blend_pose(poly, a, b, k, lift_dir=1.0):
    """rigid move between poses a=(th, tr) and b; the centroid travels on an arc"""
    cl = centroid(poly)
    w0, w1 = pose_world(cl, *a), pose_world(cl, *b)
    th = a[0] + (b[0] - a[0]) * k
    wx, wy = M.arc(w0, w1, k, lift=-1.2 * lift_dir)          # math y-up: negative lift bows the path outwards
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    return th, (wx - (c * cl[0] - s * cl[1]), wy - (s * cl[0] + c * cl[1]))


def params(t, T):
    """(a, b) of the current window: 3, 5 until the morph, then grows to 5, 8"""
    k = M.prog(t, T["mo"], .7, M.CONTROL)
    return 3 + 2 * k, 5 + 3 * k


def pieces_now(t, T):
    """{key: (local polygon, th, tr, lift 0..1)}"""
    a, b = params(t, T)
    c = a + b
    sq = GM.square_pieces(a, b)
    out = {}
    for i, key in enumerate(ORDER):
        poly = sq[key]
        S8 = (0.0, (-4.0, -4.0))
        R8 = quarter_pose(P8[key], (2.5, 6.5))
        if t < T["ret"]:
            k = M.prog(t, T["m0"] + i * ST1, MV1, M.CONTROL)
            th, tr = blend_pose(poly, S8, R8, k, 1 if key in "AB" else -1)
            out[key] = (poly, th, tr, math.sin(math.pi * k))
        elif t < T["m2"]:
            k = M.prog(t, T["ret"] + i * RST, RET, M.CONTROL)
            if k < 1:
                th, tr = blend_pose(poly, R8, S8, k, -1 if key in "AB" else 1)
                out[key] = (poly, th, tr, math.sin(math.pi * k))
            else:
                out[key] = (poly, 0.0, (-c / 2, -c / 2), 0.0)
        else:
            S13 = (0.0, (-6.5, -6.5))
            R13 = quarter_pose(P13[key], (4.0, 10.5))
            k = M.prog(t, T["m2"] + i * ST2, MV2, M.CONTROL)
            th, tr = blend_pose(poly, S13, R13, k, 1 if key in "AB" else -1)
            out[key] = (poly, th, tr, math.sin(math.pi * k))
    return out


def opening(t, T):
    """iron frame opening (x0, y0, x1, y1) in world units"""
    if t < T["ret"]:
        k = M.prog(t, T["m0"] + .1, MV1 + 2 * ST1, M.CONTROL)
        hw, hh = 4 + (2.5 - 4) * k, 4 + (6.5 - 4) * k
    elif t < T["m2"]:
        a, b = params(t, T)
        c = a + b
        k = M.prog(t, T["ret"], RET + 2 * RST, M.CONTROL)
        hw, hh = 2.5 + (c / 2 - 2.5) * k, 6.5 + (c / 2 - 6.5) * k
    else:
        k = M.prog(t, T["m2"] + .05, MV2 + 2 * ST2, M.CONTROL)
        hw, hh = 6.5 + (4 - 6.5) * k, 6.5 + (10.5 - 6.5) * k
    return -hw, -hh, hw, hh


def _lerp_cam(a, b, k):
    """zoom about the fixed point: log scale, centre moves so the zoom target glides smoothly"""
    s = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * k)
    if abs(b[0] - a[0]) < 1e-6:
        w = k
    else:
        w = (1 / s - 1 / a[0]) / (1 / b[0] - 1 / a[0])
    return s, a[1] + (b[1] - a[1]) * w, a[2] + (b[2] - a[2]) * w


def camera(t, T):
    a, b = params(t, T)
    c = a + b
    sq8, r8 = (100.0, 0.0, 0.0), (72.0, 0.0, 0.0)
    zin = (420.0, KINK[0], KINK[1])
    shear = (96.0, 0.0, 0.0)
    keys = [(T["m0"] + .05, MV1 + .2, sq8, r8),
            (T["zoom"], .95, r8, zin),
            (T["zoom"] + .95, max(.1, T["zout"] - T["zoom"] - .95), zin, (470.0, KINK[0], KINK[1])),
            (T["zout"], .5, (470.0, KINK[0], KINK[1]), r8),
            (T["sh0"], T["sh1"] - T["sh0"], r8, shear),
            (T["fly"], .5, shear, r8),
            (T["ret"], RET + .1, r8, sq8),
            (T["m2"], MV2 + .25, (800.0 / 13, 0.0, 0.0), (936.0 / 21, 0.0, 0.0)),
            (T["ov0"] - .45, .6, (936.0 / 21, 0.0, 0.0), (125.0, 0.0, 0.0)),
            (T["ovfly"], .6, (125.0, 0.0, 0.0), (936.0 / 21, 0.0, 0.0)),
            (T["ovfly"] + .6, 3.0, (936.0 / 21, 0.0, 0.0), (46.0, 0.0, 0.0))]
    if T["mo"] <= t < T["m2"]:
        return 800.0 / c, 0.0, 0.0
    cur = sq8
    for t0, d, A, B in keys:
        if t < t0:
            return cur
        k = M.prog(t, t0, d, M.CONTROL)
        cur = _lerp_cam(A, B, k)
        if k < 1:
            return cur
    return cur


def to_screen(p, cam):
    s, wx, wy = cam
    return 540 + s * (p[0] - wx), SCY - s * (p[1] - wy)


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma, wrap=False):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(shape).astype(np.float32)
    if wrap:                                           # tileable: blur a 3 x 3 tiling, keep the centre
        h, w = shape
        n = cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), sigma)[h:2 * h, w:2 * w].copy()
    else:
        n = cv2.GaussianBlur(n, (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


TEXS = 64.0                                            # stone texture px per world unit
TX0, TY0 = 16.0, 22.0


@functools.lru_cache(1)
def stone():
    Wt, Ht = int(2 * TX0 * TEXS), int(2 * TY0 * TEXS)
    yy, xx = np.mgrid[0:Ht, 0:Wt].astype(np.float32)
    X, Y = xx / TEXS - TX0, TY0 - yy / TEXS
    bh, bw = 1.15, 2.3
    row = np.floor(Y / bh).astype(int)
    off = (row % 2) * bw / 2
    col = np.floor((X + off) / bw).astype(int)
    rng = np.random.default_rng(805)
    tone = rng.uniform(.8, 1.15, (80, 40))[row % 80, col % 40]
    img = np.zeros((Ht, Wt, 3), np.float32) + np.array((70, 72, 84), np.float32)
    img *= tone[..., None]
    fy = np.abs((Y / bh) % 1 - .5) * bh
    fx = np.abs(((X + off) / bw) % 1 - .5) * bw
    mort = np.clip(1 - np.minimum(bh / 2 - fy, bw / 2 - fx) / .05, 0, 1)
    img *= (1 - .5 * mort)[..., None]
    edge = np.clip(1 - np.minimum(bh / 2 - fy, bw / 2 - fx) / .16, 0, 1) * (1 - mort)
    img *= (1 - .12 * edge)[..., None]
    img += (_noise((Ht, Wt), 1, 1.2) * 9)[..., None]
    img += (_noise((Ht, Wt), 2, 14) * 12)[..., None]
    chis = np.sin((X * 7 + Y * 19) + 3 * _noise((Ht, Wt), 3, 30)) * 3
    img += chis[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def glass_noise():
    n = _noise((512, 512), 11, 9, wrap=True) * .7 + _noise((512, 512), 12, 2.5, wrap=True) * .3
    return (n / np.abs(n).max()).astype(np.float32)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .35, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def sdf_convex(poly, U, V):
    """signed distance (world units, positive inside) to a convex CCW polygon"""
    d = None
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-9:
            continue
        e = ((x1 - x0) * (V - y0) - (y1 - y0) * (U - x0)) / L
        d = e if d is None else np.minimum(d, e)
    return d


def pane_hash(iu, iv, seed):
    h = np.sin(iu * 12.9898 + iv * 78.233 + seed * 3.17) * 43758.5453
    return h - np.floor(h)


def settled_now(t, T):
    return (1 - max(pc[3] for pc in pieces_now(t, T).values())) ** 2


def leak_gain(t, T):
    return .42 + .58 * M.prog(t, T["leak"] - .1, 1.0, M.NATURAL)


def dim_gain(t, T):
    return 1 - .55 * M.prog(t, T["sh0"] - .25, .3) * (1 - M.prog(t, T["fly"] + .2, .35))


def draw_world(img, light, t, T, cam):
    s, wx, wy = cam
    pcs = pieces_now(t, T)
    ox0, oy0, ox1, oy1 = opening(t, T)
    # stone
    Mx = np.float32([[s / TEXS, 0, 540 - s * (TX0 + wx)], [0, s / TEXS, SCY - s * (TY0 - wy)]])
    bg = cv2.warpAffine(stone(), Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img[:] = bg
    # bounding box of everything that needs per-pixel work
    pts = [(ox0 - .4, oy0 - .4), (ox1 + .4, oy1 + .4)]
    for poly, th, tr, lift in pcs.values():
        pts += [pose_world(p, th, tr) for p in poly]
    sp = np.array([to_screen(p, cam) for p in pts])
    x0, y0 = int(max(0, sp[:, 0].min() - 40)), int(max(0, sp[:, 1].min() - 40))
    x1, y1 = int(min(W, sp[:, 0].max() + 60)), int(min(H, sp[:, 1].max() + 70))
    if x1 <= x0 or y1 <= y0:
        return {}
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    X = wx + (xx - 540) / s
    Y = wy - (yy - SCY) / s
    roi = img[y0:y1, x0:x1].astype(np.float32)
    # warm spill of the window on the stone
    dxo = np.maximum(np.maximum(ox0 - X, X - ox1), 0)
    dyo = np.maximum(np.maximum(oy0 - Y, Y - oy1), 0)
    dist = np.hypot(dxo, dyo)
    spill = np.exp(-dist / 1.6) * .5
    roi *= (1 + spill[..., None] * np.array((.55, .38, .2), np.float32)[None, None] * 1.0)
    # sky in the opening
    oa = np.clip(np.minimum.reduce([X - ox0, ox1 - X, Y - oy0, oy1 - Y]) * s + .5, 0, 1)
    lg = leak_gain(t, T)
    skyc = SKY[None, None] * (.5 + .5 * settled_now(t, T)) * (.75 + .25 * np.clip((Y - oy0) / max(1e-3, oy1 - oy0), 0, 1))[..., None] * lg
    roi = roi * (1 - oa[..., None]) + skyc * oa[..., None]
    # iron frame
    fw = .2
    fo = np.minimum.reduce([X - (ox0 - fw), (ox1 + fw) - X, Y - (oy0 - fw), (oy1 + fw) - Y])
    fa = np.clip(fo * s + .5, 0, 1) * (1 - oa)
    prof = np.clip(fo / fw, 0, 1)
    iron = (26 + 34 * np.sin(np.pi * prof))[..., None] * np.array((1.0, .96, .92), np.float32)[None, None]
    roi = roi * (1 - fa[..., None]) + iron * fa[..., None]
    # shadows of lifted pieces
    for key in ORDER:
        poly, th, tr, lift = pcs[key]
        if lift > .02:
            c, sn = math.cos(math.radians(-th)), math.sin(math.radians(-th))
            Xs, Ys = X - (.25 * lift), Y + (.4 * lift)
            U = c * (Xs - tr[0]) - sn * (Ys - tr[1])
            V = sn * (Xs - tr[0]) + c * (Ys - tr[1])
            d = sdf_convex(poly, U, V)
            m = np.clip(d * s / 18 + .5, 0, 1)
            roi *= (1 - .5 * lift * m)[..., None]
    # glass
    tex = glass_noise()
    union = np.zeros(X.shape, np.float32)
    cov = np.zeros(X.shape, np.float32)
    dg = dim_gain(t, T)
    lum = (.93 + .09 * np.sin(.9 * (X * .6 + Y * .25) - 1.7 * t)) * dg
    if t > T["ovfly"] + .5:                            # a band of sunlight sweeps up the finished window
        yb = -14 + (t - T["ovfly"] - .5) * 12.0
        lum = lum * (1 + .35 * np.exp(-((Y - .4 * X - yb) / 1.6) ** 2))
    hw = .045
    rest13 = t >= T["land2"] - .02
    for key in sorted(ORDER, key=lambda k_: pcs[k_][3]):
        poly, th, tr, lift = pcs[key]
        c, sn = math.cos(math.radians(-th)), math.sin(math.radians(-th))
        U = c * (X - tr[0]) - sn * (Y - tr[1])
        V = sn * (X - tr[0]) + c * (Y - tr[1])
        d = sdf_convex(poly, U, V)
        al = np.clip(d * s + .5, 0, 1)
        if not al.any():
            continue
        iu, iv = np.floor(U), np.floor(V)
        var = .84 + .3 * pane_hash(iu, iv, ord(key))
        mu = ((U * 128.0) % 512).astype(np.float32)
        mv = ((V * 128.0) % 512).astype(np.float32)
        n = cv2.remap(tex, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        col = np.array(TINT[key], np.float32)[None, None] * (var * (1 + .13 * n) * lum)[..., None]
        hi = np.clip(1 - np.abs(pane_hash(iu, iv, 7) - .5) * 4, 0, 1) * .1
        col += 255 * hi[..., None] * lum[..., None]
        fu = np.minimum(np.abs(U - np.round(U)), np.abs(V - np.round(V)))
        came = np.clip((hw - fu) * s + .5, 0, 1)
        cprof = np.clip(1 - fu / hw, 0, 1)
        came_col = (22 + 46 * cprof)[..., None] * np.array((1, .97, .93), np.float32)[None, None]
        col = col * (1 - came[..., None]) + came_col * came[..., None]
        rim = np.clip(1 - d / .035, 0, 1)
        col *= (1 - .5 * rim)[..., None]
        bev = np.clip(1 - np.abs(d - .05) / .015, 0, 1) * .25
        col += 255 * bev[..., None]
        if lift > .01:
            col *= 1 + .12 * lift
        over = ((cov > .5) & rest13)[..., None]
        col = np.where(over, roi * (np.array(TINT[key], np.float32) / 255.0)[None, None] * 1.35, col)
        roi = roi * (1 - al[..., None]) + col * al[..., None]
        union = 1 - (1 - union) * (1 - al)
        cov += al
    np.clip(roi, 0, 255, out=roi)
    img[y0:y1, x0:x1] = roi.astype(np.uint8)
    gap = oa * (1 - union)
    lroi = light[y0:y1, x0:x1].astype(np.float32)
    lift_out = M.prog(t, T["sh0"] - .25, .25) * (1 - M.prog(t, T["fly"] + .3, .3))
    settled = (1 - max(pc[3] for pc in pcs.values())) ** 3
    lroi += (gap * lg * lg * (1 - .85 * lift_out) * settled)[..., None] * np.array((255, 214, 150), np.float32)[None, None] * .9
    over2 = np.clip(cov - 1, 0, 1) if rest13 else np.zeros_like(cov)
    if over2.any():
        pz = .7 + .3 * math.sin(2 * math.pi * t / .8)
        lroi += over2[..., None] * np.array(ROSE, np.float32)[None, None] * .9 * pz
    light[y0:y1, x0:x1] = np.clip(lroi, 0, 255).astype(np.uint8)
    return dict(gap_px=float(gap.sum()), over_px=float(over2.sum()))


def motes(img, light, t):
    rng = np.random.default_rng(42)
    n = 70
    bx, by = rng.uniform(80, 1000, n), rng.uniform(300, 1500, n)
    sp, ph, sz = rng.uniform(8, 26, n), rng.uniform(0, 6.28, n), rng.uniform(1.2, 3.0, n)
    for i in range(n):
        x = (bx[i] + 30 * math.sin(.4 * t + ph[i])) % 1080
        y = (by[i] - sp[i] * t) % 1300 + 300
        a = .5 + .5 * math.sin(1.3 * t + ph[i] * 3)
        G.circle(light, (x, y), sz[i], tuple(int(v * .35 * a) for v in (255, 220, 170)))


# ---------------------------------------------------------------- overlays
def rulers(img, light, t, T, cam):
    k_out = 1 - M.prog(t, T["leak"] + .2, .3)
    if t < T["cx"] or k_out <= 0:
        return 0, 0
    nx = sum(1 for i in range(5) if t >= T["cx"] + i * TX)
    ny = sum(1 for j in range(13) if t >= T["cy"] + j * TY_)
    ox0, oy0, ox1, oy1 = opening(t, T)
    for i in range(nx):
        x0 = to_screen((ox0 + i, oy0), cam)
        x1 = to_screen((ox0 + i + 1, oy0), cam)
        yb = x0[1] + 30
        G.line(img, (x0[0] + 4, yb), (x1[0] - 4, yb), tuple(int(v * k_out) for v in GOLD), 4)
        G.line(img, (x1[0], yb - 10), (x1[0], yb + 10), tuple(int(v * k_out) for v in GOLD), 3)
        Ty.put(img, str(i + 1), (x0[0] + x1[0]) / 2, yb + 30, 30, 800, IVORY, "mm", k_out, tag=f"rx{i}")
    for j in range(ny):
        p0 = to_screen((ox0, oy0 + j), cam)
        p1 = to_screen((ox0, oy0 + j + 1), cam)
        xl = p0[0] - 30
        G.line(img, (xl, p0[1] - 4), (xl, p1[1] + 4), tuple(int(v * k_out) for v in GOLD), 4)
        G.line(img, (xl - 10, p1[1]), (xl + 10, p1[1]), tuple(int(v * k_out) for v in GOLD), 3)
        Ty.put(img, str(j + 1), xl - 34, (p0[1] + p1[1]) / 2, 30, 800, IVORY, "mm", k_out, tag=f"ry{j}")
    return nx, ny


def kink_labels(img, light, t, T, cam):
    k = M.prog(t, T["lab"] - .2, .35) * (1 - M.prog(t, T["zout"], .2))
    if k <= 0:
        return
    Q0 = (SLQ[0][0] - 2.5, SLQ[0][1] - 6.5)
    Q2 = (SLQ[2][0] - 2.5, SLQ[2][1] - 6.5)
    # dashed true diagonal, drawn as a pen
    a, b = to_screen(Q0, cam), to_screen(Q2, cam)
    G.dashed(img, a, b, tuple(int(v * k) for v in IVORY), 3, 16, 12, M.prog(t, T["lab"] - .2, .5))
    q1 = to_screen(KINK, cam)
    G.circle(light, q1, 26, tuple(int(v * .6 * k) for v in GOLD))
    G.circle(img, q1, 46, tuple(int(v * k) for v in GOLD), 4)
    # labels: the bent edge (2 in 5) to the left, the straight edge (3 in 8) to the right
    lay = img.copy()
    G.rrect(lay, (86, 1010, 470, 1080), 22, (24, 14, 10))
    G.rrect(lay, (600, 760, 950, 830), 22, (24, 14, 10))
    img[:] = G.mix(img, lay, .82 * k)
    Ty.put(img, "2 in 5 = 0.400", 278, 1045, 38, 900, GOLD, "mm", k, tag="kl")
    Ty.put(img, "3 in 8 = 0.375", 775, 795, 38, 900, IVORY, "mm", k, tag="kr")
    pD = to_screen((KINK[0] + .35 * SLU[0] / -1 * -1 * -.2, KINK[1] - .5), cam)
    del pD


def sheared(chain, u, v, t0, step, t):
    """spanning vectors of a parallelogram under the chain of shears started at t0 (area constant every frame)"""
    for i, (which, uu, vv, new) in enumerate(chain):
        k = M.prog(t, t0 + i * step, step * .85, M.CONTROL)
        if k <= 0:
            break
        if which == "v":
            u, v = uu, (vv[0] + (new[0] - vv[0]) * k, vv[1] + (new[1] - vv[1]) * k)
        else:
            u, v = (uu[0] + (new[0] - uu[0]) * k, uu[1] + (new[1] - uu[1]) * k), vv
    return u, v


def para(u, v, c=(0.0, 0.0)):
    c0 = (c[0] - (u[0] + v[0]) / 2, c[1] - (u[1] + v[1]) / 2)
    return [c0, (c0[0] + u[0], c0[1] + u[1]), (c0[0] + u[0] + v[0], c0[1] + u[1] + v[1]), (c0[0] + v[0], c0[1] + v[1])]


def badge(img, light, sp, col, glow_col, alpha=1.0):
    G.poly(img, sp, tuple(int(c * alpha) for c in col))
    G.poly(light, sp, tuple(int(c * .8 * alpha) for c in glow_col))
    G.polyline(img, sp, tuple(int(c * alpha) for c in GOLD), 2, closed=True)


def fly_to(sp, target, k, size):
    """move a screen polygon on an arc to target, scaling its width to size px"""
    cx, cy = sum(p[0] for p in sp) / 4, sum(p[1] for p in sp) / 4
    w = max(p[0] for p in sp) - min(p[0] for p in sp)
    tx, ty = M.arc((cx, cy), target, k, lift=90)
    sc = 1 + (size / max(w, 1) - 1) * k
    return [(tx + (p[0] - cx) * sc, ty + (p[1] - cy) * sc) for p in sp]


def draw_slit(img, light, t, T, cam):
    """act 3: the slit of light shears into one pane, flies to the +1 badge beside the window and stays there"""
    if not (T["sh0"] - .25 <= t < T["mo"]):
        return None
    u, v = sheared(CHAIN, SLU, SLV, T["sh0"], SH, t)
    sp = [to_screen(p, cam) for p in para(u, v)]
    k_in = M.prog(t, T["sh0"] - .25, .25)
    kf = M.prog(t, T["fly"], .45, M.CONTROL)
    if kf > 0:
        sp = fly_to(sp, BADGE_L, kf, 70)
    ko = 1 - M.prog(t, T["ret"], .35, M.CONTROL)
    if ko < 1:                                   # the badge drops back into the window as the pieces go home
        cx, cy = BADGE_L
        sp = [(cx + (p[0] - cx) * ko - 330 * (1 - ko), cy + (p[1] - cy) * ko + 200 * (1 - ko)) for p in sp]
    if ko <= .02:
        return None
    badge(img, light, sp, (255, 244, 214), (255, 210, 140), k_in)
    kl = M.prog(t, T["plus"] - .05, .2) * ko
    if kl > 0:
        Ty.put(img, "+1 pane", BADGE_L[0], BADGE_L[1] + 74, 36, 900, GOLD, "mm", kl, tag="bl1")
        Ty.put(img, "of light", BADGE_L[0], BADGE_L[1] + 124, 30, 800, IVORY, "mm", kl, tag="bl2")
    return abs(GM.det(u, v))


def draw_overlap(img, light, t, T, cam):
    """act 5: the doubled glass of the 13 window, tinted rose, shears into one pane and flies to the -1 badge"""
    if t < T["ov0"] - .3:
        return None
    u, v = sheared(CHAIN13, _u13, _v13, T["ov0"], SH13, t)
    k_in = M.prog(t, T["ov0"] - .3, .3)
    kc = M.prog(t, T["ov1"] - .1, .2)                 # settle onto a whole pane of the grid
    sp = [to_screen(p, cam) for p in para(u, v, (.5 * kc, 0.0))]
    kf = M.prog(t, T["ovfly"], .45, M.CONTROL)
    if kf > 0:
        sp = fly_to(sp, BADGE_R, kf, 80)
    if kf <= 0:
        G.polyline(light, sp, tuple(int(c * k_in) for c in (255, 140, 160)), 6, closed=True)
    badge(img, light, sp, (255, 120, 146), (255, 120, 140), k_in)
    kl = M.prog(t, T["ovfly"] + .4, .2)
    if kl > 0:
        Ty.put(img, "-1 pane", BADGE_R[0], BADGE_R[1] + 74, 36, 900, ROSE, "mm", kl, tag="br1")
        Ty.put(img, "of glass", BADGE_R[0], BADGE_R[1] + 124, 30, 800, IVORY, "mm", kl, tag="br2")
    return abs(GM.det(u, v))


# ---------------------------------------------------------------- HUD
def hud_rows(t, T, nx, ny):
    if t < T["land"]:
        return [("64 = 65?", 72, GOLD, 900), ("8 x 8 panes of glass, 4 pieces", 38, LIGHT, 800)], "q"
    if t < T["cx"]:
        return [("SAME 4 PIECES", 60, IVORY, 900), ("nothing stretched, nothing added", 38, LIGHT, 800)], "s"
    if t < T["c65"]:
        return [(f"{nx} ACROSS, {ny} UP", 58, IVORY, 900), ("count the window", 38, LIGHT, 800)], "n"
    if t < T["leak"]:
        return [("5 x 13 = 65", 68, GOLD, 900), ("but the glass was only 64", 38, LIGHT, 800)], "65"
    if t < T["zoom"] + .4:
        return [("LIGHT LEAKS THROUGH", 58, GOLD, 900), ("a slit along the diagonal", 38, LIGHT, 800)], "l"
    if t < T["sh0"] - .2:
        return [("NOT ONE STRAIGHT LINE", 54, ROSE, 900), ("two slopes meet at a bend", 38, LIGHT, 800)], "z"
    if t < T["plus"]:
        return [("THE SLIT, SHEARED", 58, GOLD, 900), ("its area stays 1 pane", 38, LIGHT, 800)], "sh"
    if t < T["ret"]:
        return [("64 GLASS + 1 LIGHT = 65", 54, GOLD, 900), ("nothing was created", 38, LIGHT, 800)], "p"
    if t < T["land2"] - .1:
        return [("NOW 13 x 13 = 169", 58, IVORY, 900), ("same cut, pieces 5, 8, 13", 38, LIGHT, 800)], "13"
    if t < T["ov0"]:
        return [("8 x 21 = 168", 68, ROSE, 900), ("the glass overlaps by 1 pane", 38, LIGHT, 800)], "168"
    if t < max(T["cta"] + .6, T["ovfly"] + .5):
        return [("8 x 21 = 168", 68, ROSE, 900), ("the pieces overlap: 1 pane", 38, LIGHT, 800)], "169"
    return [("ALWAYS 1 PANE OFF", 58, GOLD, 900), ("5, 8, 13, 21: Fibonacci", 38, LIGHT, 800)], "f"


def hud(img, t, T, nx, ny):
    rows, key = hud_rows(t, T, nx, ny)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 258, 954, 420), 28, (20, 14, 16))
    img[:] = G.mix(img, lay, .84)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


# ---------------------------------------------------------------- frame
def glints(img, light, t, T, cam):
    """the three cut lines light up as a pen before the pieces lift"""
    k = M.prog(t, T["glint"], .32, M.NATURAL)
    ka = 1 - M.prog(t, T["m0"] + .1, .25)
    if k <= 0 or ka <= 0:
        return
    for p, q in (((-4, -4), (4, -1)), ((-4, -1), (4, -1)), ((1, -1), (-1, 4))):
        a, b = to_screen(p, cam), to_screen(q, cam)
        e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        G.line(light, a, e, tuple(int(v * .9 * ka) for v in GOLD), 5)
        G.circle(light, e, 14, tuple(int(v * ka) for v in (255, 230, 170)))


def overlap_mark(img, light, t, T, cam):
    k = M.prog(t, T["land2"], .3)
    if k <= 0:
        return
    pz = .7 + .3 * math.sin(2 * math.pi * (t - T["land2"]) / .8)
    sp = [to_screen(p, cam) for p in OVER13]
    G.polyline(light, sp, tuple(int(v * .8 * k * pz) for v in ROSE), 4, closed=True)
    G.poly(img, sp, tuple(int(v * .55) for v in (90, 20, 40)))
    G.polyline(img, sp, tuple(int(v * k) for v in ROSE), 2, closed=True)


def outline_trace(img, light, t, T, cam):
    """after the landing a pen of light runs once round the new outline, then the outline breathes until the count"""
    k = M.prog(t, T["land"] - .05, .9, M.NATURAL)
    ka = 1 - M.prog(t, T["leak"], .3)
    if k <= 0 or ka <= 0:
        return
    ox0, oy0, ox1, oy1 = opening(t, T)
    c = [to_screen(p, cam) for p in ((ox0, oy0), (ox0, oy1), (ox1, oy1), (ox1, oy0))]
    seg = [(c[i], c[(i + 1) % 4]) for i in range(4)]
    L = [math.dist(p, q) for p, q in seg]
    run = k * sum(L)
    pz = .75 + .25 * math.sin(2 * math.pi * (t - T["land"]) / .9)
    for (p, q), l in zip(seg, L):
        if run <= 0:
            break
        f = min(1.0, run / l)
        e = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
        G.line(light, p, e, tuple(int(v * .7 * ka * pz) for v in GOLD), 5)
        run -= l
    if k < 1:
        G.circle(light, e, 16, tuple(int(v * ka) for v in (255, 230, 170)))


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    cam = camera(t, T)
    img = np.zeros((H, W, 3), np.uint8)
    light = np.zeros((H, W, 3), np.uint8)
    st = draw_world(img, light, t, T, cam)
    glints(img, light, t, T, cam)
    outline_trace(img, light, t, T, cam)
    overlap_mark(img, light, t, T, cam)
    area = draw_slit(img, light, t, T, cam)
    area13 = draw_overlap(img, light, t, T, cam)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    motes(img, light, t)
    glow_only(img, light, 26, 1.1)
    cv2.add(img, (light * .5).astype(np.uint8), dst=img)
    nx, ny = rulers(img, light, t, T, cam)
    kink_labels(img, light, t, T, cam)
    # caption scrim
    lay = img.copy()
    G.rrect(lay, (60, 1452, 964, 1626), 30, (14, 10, 12))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T, nx, ny)
    st.update(nx=nx, ny=ny, area=area, area13=area13)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who counted 65."), 1466, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=54)
    Ty.put(img, "@805scorelab", SX, 1600, 26, 700, (200, 184, 170), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    st = getattr(frame, "state", {})
    if "ACROSS" in rows:
        out.append(("ruler counters = ticks drawn", f"{st.get('nx')} ACROSS, {st.get('ny')} UP" in rows, True))
    if rows.startswith("5 x 13 = 65"):
        out.append(("outline = b (c + b)", 5 * 13 == 65 and GM.cassini(3, 5) == 1, True))
        out.append(("all ticks drawn", (st.get("nx"), st.get("ny")) == (5, 13), True))
    if st.get("area") is not None:
        out.append(("slit area stays 1 pane", abs(st["area"] - 1) < 1e-9, True))
    if st.get("area13") is not None:
        out.append(("overlap area stays 1 pane", abs(st["area13"] - 1) < 1e-9, True))
    if rows.startswith("8 x 21 = 168"):
        out.append(("13 x 13 outline = 168", 8 * 21 == 13 * 13 + GM.cassini(5, 8), True))
    return out


# ---------------------------------------------------------------- sound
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


def _clink(f, g):
    t = np.arange(int(.5 * S.SR)) / S.SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16)
         + .3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30))
    return S._norm(x, g).astype(np.float32)


def events(T):
    ev = []
    for i, f in enumerate((1568, 1760, 1976, 2093)):
        reg(f"gl_k{i}", lambda f=f: _clink(f, .32))
    reg("gl_tick", lambda: _clink(2637, .16))
    reg("gl_sw", lambda: _whoosh(.7, .26))
    reg("gl_sw2", lambda: _whoosh(.45, .2, 500, 4000))
    reg("gl_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("gl_rise", lambda: (S.riser(.8) * .26).astype(np.float32))
    reg("gl_shim", lambda: (S.glass(2349.3, 1.6) * .38).astype(np.float32))
    reg("gl_snap", lambda: (S.snap() * .4).astype(np.float32))
    reg("gl_ping", lambda: (S.glass(1318.5, 1.2) * .45).astype(np.float32))
    reg("gl_lo", lambda: (S.glass(523.3, 1.4) * .45).astype(np.float32))
    ev += [("gl_shim", T["glint"]), ("gl_sw", T["m0"])]
    for i in range(4):
        ev.append((f"gl_k{i}", T["m0"] + i * ST1 + MV1))
    for i in range(5):
        ev.append(("gl_tick", T["cx"] + i * TX))
    for j in range(0, 13, 2):
        ev.append(("gl_tick", T["cy"] + j * TY_))
    ev += [("gl_thud", T["c65"]), ("gl_rise", T["leak"] - .3), ("gl_shim", T["leak"] + .05), ("gl_sw2", T["zoom"]),
           ("gl_ping", T["lab"]), ("gl_sw2", T["zout"])]
    for i in range(len(CHAIN)):
        ev.append(("gl_snap", T["sh0"] + i * SH + SH * .85))
    ev += [("gl_sw2", T["fly"]), ("gl_ping", T["plus"]), ("gl_sw", T["ret"])]
    for i in range(4):
        ev.append((f"gl_k{3 - i}", T["ret"] + i * RST + RET))
    ev += [("gl_rise", T["mo"]), ("gl_sw", T["m2"])]
    for i in range(4):
        ev.append((f"gl_k{i}", T["m2"] + i * ST2 + MV2))
    ev += [("gl_lo", T["land2"]), ("gl_thud", T["land2"]), ("outro_swell", T["cta"])]
    for i in range(len(CHAIN13)):
        ev.append(("gl_snap", T["ov0"] + i * SH13 + SH13 * .85))
    ev += [("gl_sw2", T["ovfly"]), ("gl_lo", T["ovfly"] + .45)]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .6, T["ovfly"] + 1.4)


def stills(T, end):
    return [0, .3, T["m0"] + .5, T["land"] + .1, T["cy"] + .3, T["c65"] + .2, T["leak"] + .4, T["zoom"] + .4,
            T["lab"] + .3, T["zout"] + .3, T["sh0"] + .4, T["sh0"] + 1.0, T["sh1"] + .1, T["fly"] + .25, T["plus"] + .1,
            T["ret"] + .3, T["mo"] + .35, T["m2"] + .5, T["land2"] + .2, T["ov0"] + .5, T["ovfly"] + .2, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: round(v, 2) for k, v in T.items() if isinstance(v, float)}, [round(b["start"], 2) for b in tl])
        import time
        for t in stills(T, end):
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions())
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["leak"], T["sh1"], .65), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8105,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
