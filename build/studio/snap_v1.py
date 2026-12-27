"""805 Score Lab: The Broken Breadstick (studio-snap-v1). Pillar C, probability and chance.

Question: snap a breadstick at two random places. Can the three pieces make a triangle?
Act 1 (on a walnut breadboard): real trials. The longest piece becomes the base and the other two swing up from its
ends: they meet (a golden triangle) or they lie flat with a gap (one piece is over half the stick).
Signature (the mathematics is the spectacle): a triangular sheet of baking paper whose height is exactly one stick
slides in. Each snap's three pieces fly onto it and stand as the three perpendiculars from one point to the three
sides (Viviani: they always fit, the pieces add up to the height), then retract into that point: one snap, one dot.
Then the flood: 10,000 seeded snaps rain in as dots; every triangle (gold) lands in the middle, every failure in a
corner, where one piece is longer than half the height.
Second, bigger reveal in a new representation (folding): the three corners fold in along the half-height lines and
cover the middle exactly: four equal triangles, one of them the triangles. Exactly 1 in 4.

One authoritative model: build/studio/stick_model.py. Verified in docs/studio/verification/studio-snap-v1.md.
Environment: a walnut breadboard at night under a warm pendant, flour dust and crumbs, golden grissini; a sheet of
baking paper for the chart. All procedural.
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
import stick_model as SM  # noqa: E402

ID = "studio-snap-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (250, 244, 232), (255, 200, 90), (222, 214, 204)
MINT = (130, 230, 196)
RED = (240, 96, 84)
BAND = [(236, 104, 130), (70, 200, 206), (250, 186, 70)]     # piece a (left), b (middle), c (right)
SAFFRON = (236, 150, 34)
FAILC = (128, 108, 92)
L = 760.0                                    # stick length on screen = the paper triangle's height
CX, BASE = 520.0, 1330.0                     # paper triangle: centre x, base y (apex at BASE - L)
SY = 780.0                                   # act 1: the whole stick
BY = 1180.0                                  # act 1: the base of the assembled triangle
TOPY = 486.0                                 # act 2: snaps happen on this strip above the paper
STW = 28.0                                   # breadstick thickness (px)
OK = SM.snaps()[3]
PF = SM.snaps()[4]
N_OK = int(OK.sum()) + sum(SM.TRIAL_OK)          # flood triangles + the 3 opening triangles
N_ALL = len(OK) + len(SM.TRIALS)
assert N_ALL == 10000

beats = [R.Beat(say="Snap a breadstick twice at random. Can the pieces make a triangle?",
                show="Snap a breadstick twice at random. Can the pieces make a *triangle?*"),
         R.Beat(say="Sometimes. One piece over half? It fails.",
                show="Sometimes. One piece over *half?* It fails."),
         R.Beat(say="Its pieces add up to the height. One snap, one dot.",
                show="Its pieces add up to the *height.* One snap, one *dot.*"),
         R.Beat(say="Snap it ten thousand times. Every triangle lands in the middle.",
                show="Snap it *10,000* times. Every triangle lands in the *middle.*"),
         R.Beat(say="Fold the corners in. Exactly one in four.", show="Fold the corners in. Exactly *1 in 4.*"),
         R.Beat(say="Send this to someone who guessed fifty fifty.",
                show="Send this to someone who guessed fifty fifty.")]

LATE = []


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    # act 1 trials on the board: snap times and speed (seconds per unit of the trial script)
    T["tr0"] = .12
    T["sp0"] = 1.6
    T["tr1"] = T["tr0"] + T["sp0"] * 1.2
    T["sp1"] = 1.0
    T["tr2"] = T["tr1"] + T["sp1"] * 1.25
    T["sp2"] = 1.25
    T["fly3"] = max(T["tr2"] + T["sp2"] + 1.45, q[2] - .15)    # trial 3's pieces fly onto the paper's height
    T["sig0"] = T["fly3"] - .65
    T["pap1"] = T["sig0"] + .55                                  # paper in place
    T["dot3"] = T["fly3"] + 2.5                                  # retracted into its dot
    T["tr3"] = T["dot3"] - .25                                   # trial 4 snaps on the strip
    T["tr4"] = T["tr3"] + .4
    T["fl0"] = T["tr4"] + .62
    T["fl1"] = max(T["fl0"] + 2.6, word_t(tl, 3, "middle") + .1)
    T["mid"] = T["fl0"] + 1.3                                    # half lines appear
    T["fold"] = max(word_t(tl, 4, "Fold") - .05, T["fl1"] + .35)
    T["fold_in"] = T["fold"] + 2 * .14 + .95                              # all three flaps down
    T["unfold"] = max(word_t(tl, 4, "1") - .4, T["fold_in"] + .12)
    T["quart"] = T["unfold"] + .75                               # flaps back, the 1/4 shows
    T["cta"] = max(q[5], T["quart"] + .5)
    return T


# ---------------------------------------------------------------- model on screen
def tri_screen(p):
    """model point (height-1 triangle, y up, centred at x = 0) -> screen"""
    p = np.asarray(p, float)
    return np.stack([CX + p[..., 0] * L, BASE - p[..., 1] * L], -1)


V_SCR = tri_screen(np.array([SM.VA, SM.VB, SM.VC]))


def trial_pieces(i):
    u, v = SM.TRIALS[i]
    return SM.pieces(u, v)


def flat_layout(i, y, x0=None):
    """the three pieces of trial i end to end (the unbroken stick), as (centre, angle) with lengths"""
    a, b, c = trial_pieces(i)
    x0 = CX - L / 2 if x0 is None else x0
    lens = [a * L, b * L, c * L]
    out, x = [], x0
    for ln in lens:
        out.append(((x + ln / 2, y), 0.0, ln))
        x += ln
    return out


def assembled(i):
    """trial i assembled on the board: longest piece as the base, the others swung up (or flat on the base)"""
    lens = [p * L for p in trial_pieces(i)]
    m = int(np.argmax(lens))
    others = [j for j in range(3) if j != m]
    lj, rj = others[0], others[1]
    c0, p, q = lens[m], lens[lj], lens[rj]
    xl, xr = CX - c0 / 2, CX + c0 / 2
    if SM.TRIAL_OK[i]:
        al = math.acos((c0 * c0 + p * p - q * q) / (2 * c0 * p))
        be = math.acos((c0 * c0 + q * q - p * p) / (2 * c0 * q))
        angL, angR = al, math.pi - be
    else:
        angL, angR = 0.0, math.pi
    return m, lj, rj, (xl, xr), (angL, angR), lens


def seg_from(c, ang, ln):
    dx, dy = math.cos(ang) * ln / 2, -math.sin(ang) * ln / 2
    return (c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy)


def trial_state(i, tau):
    """segments [(p0, p1, piece_index)] of trial i at script time tau (0 = snap): separate 0-.2, move .2-.55,
    swing .55-1.0, result after 1.0"""
    lay = flat_layout(i, SY)
    lens = [x[2] for x in lay]
    if tau < 0:
        return [(*seg_from(c, a, ln), j) for j, (c, a, ln) in enumerate(lay)], None
    ks = M.prog(tau, 0, .2, M.PRECISE)
    sep = []
    for j, (c, a, ln) in enumerate(lay):
        dx = (j - 1) * 22 * ks
        dy = (-10, 8, -6)[j] * ks
        sep.append(((c[0] + dx, c[1] + dy), (.05, -.04, .06)[j] * ks, ln))
    if tau < .2:
        return [(*seg_from(c, a, ln), j) for j, (c, a, ln) in enumerate(sep)], None
    m, lj, rj, (xl, xr), (angL, angR), _ = assembled(i)
    flat = {m: ((CX, BY), 0.0, lens[m]), lj: ((xl - lens[lj] / 2, BY), math.pi, lens[lj]),
            rj: ((xr + lens[rj] / 2, BY), 0.0, lens[rj])}
    km = M.prog(tau, .2, .35, M.CONTROL)
    segs = []
    kw = M.prog(tau, .55, .45, M.CONTROL)
    for j in range(3):
        (c0, a0, ln), (c1, a1, _) = sep[j], flat[j]
        if j == m or kw <= 0:
            c = M.arc(c0, c1, km, lift=60 if j != m else 20)
            a = a0 + (a1 - a0) * km if j != lj else a0 + (math.pi - a0) * km
            segs.append((*seg_from(c, a, ln), j))
        else:
            pivot = (xl, BY) if j == lj else (xr, BY)
            if j == lj:
                ang = math.pi + (angL - math.pi) * kw          # from pointing left to its final angle
            else:
                ang = 0.0 + (angR - 0.0) * kw
            tip = (pivot[0] + math.cos(ang) * ln, pivot[1] - math.sin(ang) * ln)
            segs.append((pivot, tip, j))
    return segs, (m, lj, rj, kw)


def trial_times(T):
    return [(T["tr0"], T["sp0"]), (T["tr1"], T["sp1"]), (T["tr2"], T["sp2"])]


def tally_slot(i):
    return (150 + i * 64, 1392)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def board():
    """walnut breadboard seen from above, warm pendant light, flour dust and a few crumbs"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    warp = _noise((H, W), 11, 80) * 14 + _noise((H, W), 12, 8) * 2
    rng0 = np.random.default_rng(15)
    prof = cv2.GaussianBlur(rng0.standard_normal((1, W)).astype(np.float32), (0, 0), 2.2)[0]
    prof = prof / (np.abs(prof).max() + 1e-6)
    xi = np.clip(xx + warp, 0, W - 1).astype(np.int32)
    ring = np.clip(.5 + .9 * prof[xi], 0, 1)
    fine = _noise((H, W), 13, 1.2)
    streak = cv2.GaussianBlur(np.random.default_rng(14).standard_normal((H // 8, W)).astype(np.float32), (0, 0),
                              sigmaX=1.0, sigmaY=14)
    streak = cv2.resize(streak, (W, H)) / (np.abs(streak).max() + 1e-6)
    v = .55 + .25 * ring ** 3 + .06 * fine + .12 * streak
    base = np.array((92, 58, 36), np.float32)
    img = base[None, None] * v[..., None]
    # board seams (planks of an end-grain-free long board): two thin dark joints
    for x in (182, 902):
        img[:, x - 2:x + 2] *= .55
    # warm pendant light from upper left, falling off to the corners
    li = np.clip(1.25 - .55 * np.hypot((xx - 420) / 820, (yy - 760) / 1100) ** 2, .32, 1.25)
    img *= li[..., None]
    img *= np.array((1.06, 1.0, .9), np.float32)[None, None]
    # flour dust: soft patches and specks
    dust = np.clip(_noise((H, W), 21, 30) * 1.4 - .35, 0, 1) * .18
    rng = np.random.default_rng(22)
    specks = np.zeros((H, W), np.float32)
    for _ in range(2600):
        x, y = rng.integers(0, W), rng.integers(0, H)
        cv2.circle(specks, (int(x), int(y)), int(rng.integers(1, 3)), float(rng.uniform(.25, .8)), -1, cv2.LINE_AA)
    flour = np.clip(dust + specks * .5, 0, .85)
    img = img * (1 - flour[..., None]) + np.array((236, 228, 214), np.float32)[None, None] * flour[..., None]
    # crumbs near the edges
    for _ in range(70):
        x, y = rng.uniform(40, W - 40), rng.choice([rng.uniform(250, 420), rng.uniform(1640, 1880)])
        r = rng.uniform(3, 8)
        G.circle(img, (x + 2, y + 3), r, (40, 26, 18))
        G.circle(img, (x, y), r, (196, 140, 76))
        G.circle(img, (x - r * .3, y - r * .3), r * .4, (236, 190, 120))
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def paper_tex():
    """baking paper: warm translucent parchment with fine crinkles"""
    n1 = _noise((H, W), 31, 3)
    n2 = _noise((H, W), 32, 18)
    cr = np.abs(_noise((H, W), 33, 2.2))
    v = .92 + .04 * n1 + .05 * n2 - .08 * (cr < .03)
    col = np.array((232, 214, 182), np.float32)
    return np.clip(col[None, None] * v[..., None], 0, 255)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 520) / 760, (yy - 900) / 1050) ** 2, .4, 1.0)
    return v[..., None]


# ---------------------------------------------------------------- drawing helpers
def stick(img, light, p0, p1, j, w=STW, alpha=1.0, glow=0.0):
    """a golden breadstick segment with a coloured paper band in the middle (piece j)"""
    if math.dist(p0, p1) < 2:
        return
    lay = img.copy() if alpha < 1 else img
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    G.line(lay, (p0[0] + 4, p0[1] + 6), (p1[0] + 4, p1[1] + 6), (34, 22, 14), w + 4)          # contact shadow
    G.line(lay, p0, p1, (150, 92, 40), w)
    G.line(lay, (p0[0] - nx * w * .12, p0[1] - ny * w * .12), (p1[0] - nx * w * .12, p1[1] - ny * w * .12),
           (214, 152, 76), w * .62)
    G.line(lay, (p0[0] - nx * w * .24, p0[1] - ny * w * .24), (p1[0] - nx * w * .24, p1[1] - ny * w * .24),
           (250, 214, 150), max(2, w * .16))
    # baked speckles along the stick
    k = int(n / 18)
    for s in range(1, k):
        f = s / k
        off = ((s * 37) % 7 - 3) / 7 * w * .3
        G.circle(lay, (p0[0] + dx * f + nx * off, p0[1] + dy * f + ny * off), 1.6, (120, 70, 30))
    # band
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    bl = min(16, n * .2)
    G.line(lay, (mx - dx / n * bl / 2, my - dy / n * bl / 2), (mx + dx / n * bl / 2, my + dy / n * bl / 2), BAND[j], w + 3)
    if alpha < 1:
        img[:] = G.mix(img, lay, alpha)
    if glow > 0:
        G.line(light, p0, p1, tuple(int(v * glow * .55) for v in (255, 190, 90)), w + 18)


def crumbs(img, t, ts, center, seed):
    k = (t - ts) / .5
    if not (0 <= k <= 1):
        return
    rng = np.random.default_rng(seed)
    for _ in range(10):
        vx, vy = rng.uniform(-160, 160), rng.uniform(-260, -60)
        x = center[0] + vx * k
        y = center[1] + vy * k + 600 * k * k
        G.circle(img, (x, y), rng.uniform(2, 4.5) * (1 - .5 * k), (226, 176, 104))


def paper_k(t, T):
    return M.prog(t, T["sig0"], T["pap1"] - T["sig0"], M.CONTROL)


def paper_xform(t, T):
    """the paper slides in from the top strip, turning into place: returns a function model->screen"""
    k = paper_k(t, T)
    if k >= 1:
        return tri_screen
    s = .25 + .75 * k
    rot = (1 - k) * -.5
    cy0 = BASE - L / 3
    dy = (1 - k) * -560

    def f(p):
        q = tri_screen(p)
        x, y = q[..., 0] - CX, q[..., 1] - cy0
        cr, sr = math.cos(rot), math.sin(rot)
        return np.stack([CX + s * (x * cr - y * sr), cy0 + dy + s * (x * sr + y * cr)], -1)
    return f


def fill_poly(img, pts, tex, alpha=1.0, shade=1.0):
    pts = np.asarray(pts, np.float32)
    x0, y0 = np.floor(pts.min(0)).astype(int) - 2
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(m, [np.round((pts - [x0, y0]) * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
    a = (m.astype(np.float32) / 255 * alpha)[..., None]
    roi = img[y0:y1, x0:x1].astype(np.float32)
    src = tex[y0:y1, x0:x1] * shade if isinstance(tex, np.ndarray) and tex.ndim == 3 else np.array(tex, np.float32)
    img[y0:y1, x0:x1] = np.clip(roi * (1 - a) + src * a, 0, 255).astype(np.uint8)


def paper_shadow(img, pts, strength=.45):
    pts = np.asarray(pts, np.float32) + [10, 16]
    lay = np.zeros((H // 4, W // 4), np.float32)
    cv2.fillPoly(lay, [np.round(pts / 4).astype(np.int32)], 1.0)
    lay = cv2.GaussianBlur(lay, (0, 0), 4)
    big = cv2.resize(lay, (W, H))
    img[:] = (img.astype(np.float32) * (1 - strength * big[..., None])).astype(np.uint8)


# ---------------------------------------------------------------- fold state
FOLD_STAG = .14
FOLD_DUR = .95


def fold_k(t, T, corner):
    """0 flat, 1 folded onto the middle (down), back to 0 after unfold"""
    kin = M.prog(t, T["fold"] + corner * FOLD_STAG, FOLD_DUR, M.CONTROL)
    kout = M.prog(t, T["unfold"] + (2 - corner) * .08, .62, M.CONTROL)
    return kin * (1 - kout)


def corner_tris():
    V = [SM.VA, SM.VB, SM.VC]
    out = []
    for c in range(3):
        m1 = (V[(c + 1) % 3] + V[c]) / 2
        m2 = (V[(c + 2) % 3] + V[c]) / 2
        out.append(np.array([V[c], m1, m2]))
    return out


MID_TRI = np.array([(SM.VA + SM.VB) / 2, (SM.VB + SM.VC) / 2, (SM.VC + SM.VA) / 2])


# ---------------------------------------------------------------- dots
def landed_dots(t, T):
    """indices of the flood snaps that have landed, with the age of each (for a pop)"""
    n = len(OK)
    if t < T["fl0"]:
        return 0
    k = min(1.0, (t - T["fl0"]) / (T["fl1"] - T["fl0"]))
    return int(round(n * (k ** 2.1)))                             # accelerating flood


def flood_time(i, T):
    n = len(OK)
    return T["fl0"] + (T["fl1"] - T["fl0"]) * ((i + 1) / n) ** (1 / 2.1)


def trial_dots(t, T):
    """(model point, ok, t_landed) for the five opening trials once they are dots on the paper"""
    out = []
    land = [T["sig0"] + .35, T["sig0"] + .5, T["dot3"], T["tr3"] + .62, T["tr4"] + .62]
    for i in range(5):
        if t >= land[i]:
            a, b, c = trial_pieces(i)
            out.append((SM.point(a, b, c), SM.TRIAL_OK[i], land[i]))
    return out


def counts(t, T):
    td = trial_dots(t, T)
    n_f = landed_dots(t, T)
    ok_f = int(OK[:n_f].sum())
    return len(td) + n_f, sum(1 for _, o, _ in td if o) + ok_f, n_f


# ---------------------------------------------------------------- act 1: trials on the board
def act1(img, light, t, T):
    if t >= T["fly3"] + .7:
        return
    out_k = M.prog(t, T["sig0"], .3)                               # tally icons leave as the paper arrives
    for i, (ts, sp) in enumerate(trial_times(T)):
        nxt = trial_times(T)[i + 1][0] if i < 2 else None
        tau = (t - ts) / sp
        if tau < -0.0001 and i > 0:
            continue
        if i == 0 and t < ts:
            segs, _ = trial_state(0, -1)
            for p0, p1, j in segs:
                stick(img, light, p0, p1, j)
            continue
        # the shape shrinks to its tally slot when the next trial snaps
        if nxt is not None and t >= nxt:
            ks = M.prog(t, nxt, .35, M.CONTROL)
            if ks >= 1:
                draw_tally(img, light, i, out_k, t, T)
                continue
            segs, _ = trial_state(i, 2.0)
            slot = tally_slot(i)
            cxy = (CX, BY - 120)
            sc = 1 - .9 * ks
            for p0, p1, j in segs:
                q0 = (slot[0] + (p0[0] - cxy[0]) * sc + (cxy[0] - slot[0]) * (1 - ks),
                      slot[1] + (p0[1] - cxy[1]) * sc + (cxy[1] - slot[1]) * (1 - ks))
                q1 = (slot[0] + (p1[0] - cxy[0]) * sc + (cxy[0] - slot[0]) * (1 - ks),
                      slot[1] + (p1[1] - cxy[1]) * sc + (cxy[1] - slot[1]) * (1 - ks))
                stick(img, light, q0, q1, j, w=max(5, STW * sc))
            continue
        if i == 2 and t >= T["fly3"]:
            continue                                               # trial 3 flies onto the paper (act 2)
        segs, info = trial_state(i, tau)
        done = tau >= 1.0
        okk = SM.TRIAL_OK[i]
        if done and not okk:                                       # the short pieces try again and fall back
            bump = 1.15 * M.pulse(t - (ts + sp), .75, .7)
            if bump > 0:
                m_, lj_, rj_, (xl_, xr_), _, lens_ = assembled(i)
                new = []
                for p0, p1, j in segs:
                    if j == lj_:
                        p1 = (xl_ + math.cos(bump) * lens_[j], BY - math.sin(bump) * lens_[j])
                        p0 = (xl_, BY)
                    elif j == rj_:
                        p1 = (xr_ - math.cos(bump) * lens_[j], BY - math.sin(bump) * lens_[j])
                        p0 = (xr_, BY)
                    new.append((p0, p1, j))
                segs = new
        gl = M.prog(tau, 1.0, .15) * (1 - M.prog(tau, 1.6, .6)) if okk else 0
        for p0, p1, j in segs:
            stick(img, light, p0, p1, j, glow=gl)
        if 0 <= t - ts < .5:
            u, v = SM.TRIALS[i]
            for k_, uu in enumerate((u, v)):
                crumbs(img, t, ts, (CX - L / 2 + uu * L, SY), seed=40 + i * 3 + k_)
        if done:
            m, lj, rj, (xl, xr), _, lens = assembled(i)
            fade = 1 - M.prog(t, T["sig0"], .25)                   # board labels leave as the paper arrives
            kk = M.prog(tau, 1.0, .18) * fade
            if okk:
                apex = segs[lj][1]
                LATE.append(("TRIANGLE", CX, apex[1] - 54, 40, GOLD, kk, f"tr_ok{i}", None))
            else:
                gx0, gx1 = xl + lens[lj], xr - lens[rj]
                G.line(img, (gx0, BY - 34), (gx1, BY - 34), tuple(int(v * kk) for v in RED), 5)
                for gx in (gx0, gx1):
                    G.line(img, (gx, BY - 46), (gx, BY - 22), tuple(int(v * kk) for v in RED), 4)
                LATE.append(("GAP: NO TRIANGLE", CX, BY - 86, 38, RED, kk, f"tr_no{i}", None))
                # the long piece is measured: a half-stick ruler slides out under it, the excess lights up
                dt = t - (ts + sp)
                half = L / 2
                hx0 = CX - lens[m] / 2
                kr = M.prog(dt, .2, .45, M.CONTROL)
                if kr > 0 and fade > 0:
                    G.line(img, (hx0, BY + 40), (hx0 + half * kr, BY + 40), MINT, 5)
                    for gx in (hx0, hx0 + half * kr):
                        G.line(img, (gx, BY + 28), (gx, BY + 52), MINT, 3)
                    LATE.append(("half the stick", hx0 + half / 2, BY + 80, 30, MINT, M.prog(dt, .45, .2) * fade, f"half{i}", None))
                ke = M.prog(dt, .7, .3) * fade
                if ke > 0:
                    pz = .65 + .35 * math.sin(2 * math.pi * (dt - .7) / .7)
                    ex0, ex1 = hx0 + half, CX + lens[m] / 2
                    G.line(light, (ex0, BY), (ex1, BY), tuple(int(v * ke * pz) for v in RED), STW + 22)
                    G.line(img, (ex0, BY + 40), (ex1, BY + 40), tuple(int(v * ke) for v in RED), 5)
                    LATE.append(("over half", (ex0 + ex1) / 2 + 30, BY + 80, 30, RED, ke, f"over{i}", None))


def draw_tally(img, light, i, out_k, t, T):
    """small icon of a finished trial in the tally row; it leaves for its dot when the paper arrives"""
    if out_k >= 1:
        return
    slot = tally_slot(i)
    okk = SM.TRIAL_OK[i]
    a = 1 - out_k
    if okk:
        pts = [(slot[0], slot[1] - 22), (slot[0] - 22, slot[1] + 16), (slot[0] + 22, slot[1] + 16)]
        G.polyline(img, pts, tuple(int(v * a) for v in GOLD), 5, closed=True)
    else:
        G.line(img, (slot[0] - 24, slot[1] + 10), (slot[0] + 24, slot[1] + 10), tuple(int(v * a) for v in RED), 5)
        G.line(img, (slot[0] - 24, slot[1] - 4), (slot[0] - 6, slot[1] - 4), tuple(int(v * a) for v in RED), 5)


# ---------------------------------------------------------------- act 2 and 3: the paper
def piece_to_perp(i, k, src_segs, xf):
    """the three pieces of trial i moving from their segments (screen) to the perpendiculars from P (screen)"""
    a, b, c = trial_pieces(i)
    P, feet = SM.feet(a, b, c)
    Ps = xf(P)
    out = []
    for j in range(3):
        f = xf(feet[j])
        p0, p1, _ = next(s for s in src_segs if s[2] == j)
        # keep the piece's orientation choice: whichever end is nearer goes to P
        e0 = M.lerp(tuple(p0), tuple(Ps), k)
        e1 = M.lerp(tuple(p1), tuple(f), k)
        lift = 90 * 4 * k * (1 - k) * (1 + .3 * j)
        out.append(((e0[0], e0[1] - lift), (e1[0], e1[1] - lift), j))
    return out, Ps


def act2_pieces(img, light, t, T, xf):
    """trial 3 flies from the board; trials 4 and 5 snap on the strip and fly; each retracts into its dot"""
    st = {}
    # trial 3
    if T["fly3"] <= t < T["dot3"]:
        segs, _ = trial_state(2, 3.0)
        a, b, c = trial_pieces(2)
        P, feet = SM.feet(a, b, c)
        Ps = xf(P)
        apex = xf(SM.VA)
        lens = [a, b, c]
        stack, y0 = [], 0.0                                       # end to end down the paper's height
        for j in range(3):
            stack.append((xf(SM.VA - np.array([0, y0])), xf(SM.VA - np.array([0, y0 + lens[j]])), j))
            y0 += lens[j]
        kA = M.prog(t, T["fly3"], .6, M.CONTROL)
        kC = M.prog(t, T["fly3"] + 1.05, .8, M.CONTROL)
        kr = M.prog(t, T["fly3"] + 2.2, .3, M.CONTROL)
        for j in range(3):
            s0 = next(x for x in segs if x[2] == j)
            q0 = M.lerp(tuple(s0[0]), tuple(stack[j][0]), kA)
            q1 = M.lerp(tuple(s0[1]), tuple(stack[j][1]), kA)
            lift = 70 * 4 * kA * (1 - kA) * (1 + .4 * j)
            q0, q1 = (q0[0], q0[1] - lift), (q1[0], q1[1] - lift)
            if kC > 0:
                f = xf(feet[j])
                lift = 60 * 4 * kC * (1 - kC)
                q0 = M.lerp(tuple(stack[j][0]), tuple(Ps), kC)
                q1 = M.lerp(tuple(stack[j][1]), tuple(f), kC)
                q0, q1 = (q0[0] + lift * (j - 1), q0[1]), (q1[0] + lift * (j - 1), q1[1])
            q1 = M.lerp(q1, tuple(Ps), kr)
            stick(img, light, q0, q1, j)
        kl = M.prog(t, T["fly3"] + .55, .15) * (1 - M.prog(t, T["fly3"] + 1.05, .2))
        if kl > 0:
            base_mid = xf(np.array([0.0, 0.0]))
            G.line(img, (apex[0] + 40, apex[1]), (base_mid[0] + 40, base_mid[1]), MINT, 3)
            for yy in (apex[1], base_mid[1]):
                G.line(img, (apex[0] + 30, yy), (apex[0] + 50, yy), MINT, 3)
            LATE.append(("3 pieces = the height", apex[0] + 60, (apex[1] + base_mid[1]) / 2, 34, IVORY, kl, "hgt",
                         ("rect", (40, 26, 16)), 1.0, "lm"))
        kf = M.prog(t, T["fly3"] + 1.85, .15) * (1 - kr)
        if kf > 0:
            for j in range(3):
                G.circle(img, tuple(xf(feet[j])), 8, tuple(int(v * kf) for v in BAND[j]))
        if kC >= 1 and kr <= 0:
            st["perp"] = (2, Ps)
    for i, ts in ((3, T["tr3"]), (4, T["tr4"])):
        if ts - .25 <= t < ts + .62:
            lay = flat_layout(i, TOPY)
            if t < ts:
                a_ = M.prog(t, ts - .25, .2)
                for j, (c, ang, ln) in enumerate(lay):
                    p0, p1 = seg_from(c, ang, ln)
                    stick(img, light, p0, p1, j, alpha=a_)
                continue
            segs = []
            ks = M.prog(t, ts, .1)
            for j, (c, ang, ln) in enumerate(lay):
                p0, p1 = seg_from((c[0] + (j - 1) * 18 * ks, c[1]), ang, ln)
                segs.append((p0, p1, j))
            k = M.prog(t, ts + .08, .34, M.CONTROL)
            kr = M.prog(t, ts + .45, .17, M.CONTROL)
            cur, Ps = piece_to_perp(i, k, segs, xf)
            for p0, p1, j in cur:
                stick(img, light, p0, M.lerp(p1, tuple(Ps), kr), j, w=STW * (1 - .2 * k))
            u, v = SM.TRIALS[i]
            for k_, uu in enumerate((u, v)):
                crumbs(img, t, ts, (CX - L / 2 + uu * L, TOPY), seed=60 + i * 3 + k_)
            if k >= 1 and kr <= 0:
                st["perp"] = (i, Ps)
    return st


def draw_paper(img, light, t, T):
    if t < T["sig0"]:
        return None
    xf = paper_xform(t, T)
    tri = xf(np.array([SM.VA, SM.VB, SM.VC]))
    folds = [fold_k(t, T, c) for c in range(3)]
    paper_shadow(img, tri, .5)
    fill_poly(img, tri, paper_tex())
    # the three sides tinted with the piece colours (bottom: a, right: b, left: c), and half-height lines
    sides = [(tri[1], tri[2], 0), (tri[2], tri[0], 1), (tri[0], tri[1], 2)]
    for p0, p1, j in sides:
        G.line(img, p0, p1, tuple(int(v * .8) for v in BAND[j]), 6)
    G.polyline(img, tri, (120, 86, 52), 2, closed=True)
    kmid = M.prog(t, T["mid"], .5)
    if kmid > 0:
        mids = xf(MID_TRI)
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):
            G.dashed(img, mids[a_], mids[b_], (120, 84, 50), 3, 16, 10, kmid)
    # dots: opening trials and the flood, drawn per corner so the flaps can carry theirs
    n_f = landed_dots(t, T)
    td = trial_dots(t, T)
    P_all = np.concatenate([np.array([p for p, _, _ in td]).reshape(-1, 2), PF[:n_f]], 0)
    ok_all = np.concatenate([np.array([o for _, o, _ in td], bool), OK[:n_f]])
    tl_all = np.concatenate([np.array([tt for _, _, tt in td]), np.array([flood_time(i, T) for i in range(n_f)])
                             if n_f < 400 else _flood_times(T)[:n_f]])
    reg = SM.region(P_all) if len(P_all) else np.zeros(0, int)
    big = len(P_all) > 60
    nd = len(P_all)
    r_dot = 9.0 if nd <= 5 else (max(5.0, 9.0 - 4.0 * (nd - 5) / 195) if nd < 200 else max(3.2, 5.0 - 1.8 * (nd - 200) / 2300))
    # middle region and flat flaps
    mid_mask = reg == 0
    draw_dots(img, light, xf(P_all[mid_mask]), ok_all[mid_mask], tl_all[mid_mask], t, r_dot)
    for c in range(3):
        msk = reg == c + 1
        if folds[c] <= 0:
            draw_dots(img, light, xf(P_all[msk]), ok_all[msk], tl_all[msk], t, r_dot)
    # folding flaps: drawn on top, in the order they fold
    for c in range(3):
        k = folds[c]
        if k <= 0:
            continue
        ct = corner_tris()[c]
        flap = SM.fold_points(ct, c, k)
        # the board shows where the flap has lifted from
        fill_poly(img, xf(ct), board(), 1.0)
        G.polyline(img, xf(ct), (120, 86, 52), 2, closed=True)
        cs = math.cos(math.pi * k)
        shade = .62 + .38 * abs(cs)
        paper_shadow(img, xf(flap), .35 * math.sin(math.pi * min(k, .999)) + .1)
        if cs >= 0:
            fill_poly(img, xf(flap), paper_tex(), 1.0, shade)
            msk = reg == c + 1
            if msk.any():
                draw_dots(img, light, xf(SM.fold_points(P_all[msk], c, k)), ok_all[msk], tl_all[msk], t, r_dot,
                          squash=cs)
        else:
            fill_poly(img, xf(flap), paper_tex(), .24, shade * .95)
        G.polyline(img, xf(flap), (120, 86, 52), 2, closed=True)
    kout = max(-math.cos(math.pi * k) for k in folds)
    if kout > 0:                                                  # the folded corners match the middle's outline
        G.polyline(img, xf(MID_TRI), tuple(int(v * min(1, kout * 1.5)) for v in GOLD), 5, closed=True)
    return dict(xf=xf, n=len(P_all), ok=int(ok_all.sum()), folds=folds)


@functools.lru_cache(4)
def _flood_times_cached(fl0, fl1):
    n = len(OK)
    i = np.arange(n)
    return fl0 + (fl1 - fl0) * ((i + 1) / n) ** (1 / 2.1)


def _flood_times(T):
    return _flood_times_cached(T["fl0"], T["fl1"])


def draw_dots(img, light, pts, ok, tl, t, r, squash=1.0):
    if len(pts) == 0:
        return
    age = np.clip((t - tl) / .18, 0, 1)
    pop = 1 + .8 * (1 - age) * (age > 0)
    for (x, y), o, pp in zip(pts, ok, pop):
        rr = r * pp
        if o:
            if r > 8:
                G.circle(light, (x, y), rr * 2.0, (90, 54, 10))
            G.circle(img, (x, y), rr, SAFFRON)
            if r > 5:
                G.circle(img, (x - rr * .3, y - rr * .3), rr * .38, (255, 224, 150))
        else:
            G.circle(img, (x, y), rr * .92, FAILC)


# ---------------------------------------------------------------- HUD
def fmt(n):
    return f"{n:,}"


def hud_rows(t, T):
    n, k, n_f = counts(t, T)
    res = sum(1 for i, (ts, sp) in enumerate(trial_times(T)) if t >= ts + sp * 1.0)
    if res == 0:
        return [("A TRIANGLE: 50/50?", 64, GOLD, 900), ("2 random snaps, 3 pieces", 38, LIGHT, 800)], "q"
    if t < T["sig0"]:
        okc = sum(1 for i in range(res) if SM.TRIAL_OK[i])
        return [(f"TRIANGLES: {okc} OF {res}", 58, MINT, 900), ("the 2 short pieces must reach", 38, LIGHT, 800)], f"t{res}"
    if t < T["tr3"] + .62:
        return [("1 SNAP = 1 DOT", 60, GOLD, 900), ("pieces = distances to the 3 sides", 38, LIGHT, 800)], "d0"
    if t < T["fl0"]:
        return [(f"TRIANGLES: {k} OF {n}", 58, MINT, 900), ("pieces = distances to the 3 sides", 38, LIGHT, 800)], "d"
    if t < T["fl1"]:
        return [(f"TRIANGLES: {fmt(k)} OF {fmt(n)}", 54, MINT, 900), ("gold = triangle, grey = no", 38, LIGHT, 800)], "f"
    if t < T["fold"]:
        return [(f"TRIANGLES: {fmt(k)} OF {fmt(n)}", 54, GOLD, 900), ("all of them in the middle", 38, LIGHT, 800)], "fe"
    if t < T["unfold"] + .3:
        return [("4 EQUAL TRIANGLES", 60, IVORY, 900), ("the corners cover the middle", 38, LIGHT, 800)], "fo"
    return [("EXACTLY 1 IN 4", 66, GOLD, 900), (f"this run: {fmt(k)} of {fmt(n)}", 38, LIGHT, 800)], "q4"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 258, 954, 420), 28, (24, 14, 8))
    img[:] = G.mix(img, lay, .8)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


def paper_labels(img, t, T, info):
    """corner labels (over half), the middle's 1/4"""
    if info is None:
        return
    xf = info["xf"]
    kc = M.prog(t, T["fl1"] - .2, .3) * (1 - M.prog(t, T["fold"], .2))
    kc2 = M.prog(t, T["quart"] - .1, .3)
    for c in range(3):
        ctr = xf(corner_tris()[c].mean(0))
        a = max(kc, kc2 * .9)
        if a > 0:
            dy = 26 if c == 0 else 0
            LATE.append(("1 piece", ctr[0], ctr[1] - 24 + dy, 30, IVORY, a, f"cl{c}a", ("rect", (40, 26, 16))))
            LATE.append(("over half", ctr[0], ctr[1] + 22 + dy, 30, IVORY, a, f"cl{c}b", ("rect", (40, 26, 16))))
    k4 = M.prog(t, T["quart"] - .15, .3)
    if k4 > 0:
        m = xf(MID_TRI.mean(0))
        sc = 1 + .3 * (1 - M.prog(t, T["quart"] - .15, .35, M.CONTROL))
        LATE.append(("1/4", m[0], m[1] - 18, 92, IVORY, k4, "q4", (60, 34, 8), sc))


# ---------------------------------------------------------------- frame
def cam_matrix(t, T):
    """final push: a slow zoom and a slight turn about the paper's centre (identity before the 1/4 lands)"""
    if t <= T["quart"] - .1:
        return None
    k = min(1.0, (t - T["quart"] + .1) / max(.5, T["end"] - T["quart"] + .1))
    k = .5 * k * k if k < .2 else .02 + (k - .2) * (1 - .02) / .8          # gentle start, then constant speed
    return cv2.getRotationMatrix2D((CX, BASE - L / 3), -3.0 * k, 1 + .07 * k)


def cam_pt(Mx, x, y):
    if Mx is None:
        return x, y
    return Mx[0, 0] * x + Mx[0, 1] * y + Mx[0, 2], Mx[1, 0] * x + Mx[1, 1] * y + Mx[1, 2]


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = board().copy()
    light = np.zeros((H, W, 3), np.uint8)
    LATE.clear()
    info = draw_paper(img, light, t, T)
    act1(img, light, t, T)
    st = act2_pieces(img, light, t, T, info["xf"] if info else tri_screen)
    Mx = cam_matrix(t, T)
    if Mx is not None:
        img = cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        light = cv2.warpAffine(light, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    G.glow(img, light, 20, 1.0)
    paper_labels(img, t, T, info)
    for item in LATE:
        txt, x, y, px, col, a, tag, pill = item[:8]
        sc = item[8] if len(item) > 8 else 1.0
        anc = item[9] if len(item) > 9 else "mm"
        if a <= 0:
            continue
        if tag == "q4" or tag.startswith("cl"):
            x, y = cam_pt(Mx, x, y)
        if pill and pill[0] == "rect":
            tw = Ty.measure(txt, px, 900)[0]
            lay = img.copy()
            xl_ = x - tw / 2 if anc == "mm" else x
            G.rrect(lay, (xl_ - 14, y - px * .62, xl_ + tw + 14, y + px * .62), 12, pill[1])
            img[:] = G.mix(img, lay, .78 * a)
        elif pill:
            G.circle(img, (x, y), px * .78 * sc, pill)
        Ty.put(img, txt, x, y, px, 900, col, anc, a, scale=sc, tag=tag)
    lay = img.copy()
    G.rrect(lay, (60, 1452, 964, 1626), 30, (20, 12, 6))
    img[:] = G.mix(img, lay, .64)
    hud(img, t, T)
    n, k, n_f = counts(t, T)
    frame.state = dict(n=n, k=k, info=info, st=st)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed fifty-fifty."), 1466, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=54)
    Ty.put(img, "@805scorelab", SX, 1600, 26, 700, (214, 200, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    st = getattr(frame, "state", {})
    info = st.get("info")
    if rows.startswith("TRIANGLES: ") and info is not None:
        nums = rows.split("TRIANGLES: ")[1].split(" ")
        out.append(("triangles counter = gold dots on the paper", nums[0].replace(",", ""), str(info["ok"])))
        out.append(("snaps counter = dots on the paper", nums[2].replace(",", ""), str(info["n"])))
    if rows.startswith("EXACTLY 1 IN 4"):
        out.append(("final count = model", st.get("k"), N_OK))
        out.append(("final snaps = 10,000", st.get("n"), N_ALL))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _snap2(g=.5):
    """a crisp breadstick snap: a short crack plus a dry crunch tail"""
    t = np.arange(int(.22 * S.SR)) / S.SR
    rng = np.random.default_rng(5)
    crack = S._bp(rng.standard_normal(len(t)), 1800, 9000) * np.exp(-t * 70)
    crunch = S._bp(rng.standard_normal(len(t)), 600, 3000) * np.exp(-t * 18) * (rng.random(len(t)) > .7)
    return S._norm(crack + .5 * crunch, g).astype(np.float32)


def _whoosh(dur=.5, g=.3, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g).astype(np.float32)


def _patter(dur, g=.22):
    """the flood: dry ticks that accelerate like rain on paper"""
    n = int(dur * S.SR)
    x = np.zeros(n, np.float32)
    rng = np.random.default_rng(12)
    k = 0
    tick = S._bp(rng.standard_normal(int(.012 * S.SR)), 2000, 7000) * np.exp(-np.arange(int(.012 * S.SR)) / S.SR * 400)
    for i in range(700):
        tt = dur * ((i + 1) / 700) ** (1 / 2.1)
        p = int(tt * S.SR) - len(tick)
        if 0 <= p < n - len(tick):
            x[p:p + len(tick)] += tick * rng.uniform(.4, 1.0)
            k += 1
    env = np.linspace(.6, 1.0, n)
    return S._norm(x * env, g).astype(np.float32)


def _paper(dur=.6, g=.22):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(17)
    x = S._bp(rng.standard_normal(len(t)), 900, 6000) * (rng.random(len(t)) > .55)
    return S._norm(x * np.sin(np.pi * t / dur) ** 1.2, g).astype(np.float32)


def events(T):
    ev = []
    reg("sn_snap", lambda: _snap2(.55))
    reg("sn_snap2", lambda: _snap2(.4))
    reg("sn_ding", lambda: (S.glass(1568.0, 1.2) * .4).astype(np.float32))
    reg("sn_ding2", lambda: (S.glass(2093.0, 1.0) * .3).astype(np.float32))
    reg("sn_thud", lambda: (S.thud() * .55).astype(np.float32))
    reg("sn_tap", lambda: (S.wood(520.0) * .35).astype(np.float32))
    reg("sn_sw", lambda: _whoosh(.6, .24))
    reg("sn_sw2", lambda: _whoosh(.35, .18, 600, 4500))
    reg("sn_pat", lambda: _patter(T["fl1"] - T["fl0"]))
    reg("sn_paper", lambda: _paper(.7))
    reg("sn_paper2", lambda: _paper(.55, .18))
    reg("sn_slam", lambda: (S.thud() * .8).astype(np.float32))
    reg("sn_shim", lambda: (S.glass(2637.0, 1.6) * .32).astype(np.float32))
    for i, (ts, sp) in enumerate(trial_times(T)):
        ev += [("sn_snap", ts), ("sn_tap", ts + sp * .55)]
        ev.append(("sn_ding", ts + sp * 1.0) if SM.TRIAL_OK[i] else ("sn_thud", ts + sp * 1.0))
    ev += [("sn_paper", T["sig0"]), ("sn_sw", T["fly3"]), ("sn_ding2" if SM.TRIAL_OK[2] else "sn_thud", T["dot3"])]
    ev += [("sn_snap2", T["tr3"]), ("sn_sw2", T["tr3"] + .08), ("sn_thud", T["tr3"] + .62),
           ("sn_snap2", T["tr4"]), ("sn_sw2", T["tr4"] + .08), ("sn_ding2", T["tr4"] + .62)]
    ev += [("sn_pat", T["fl0"]), ("sn_shim", T["fl1"])]
    for c in range(3):
        ev.append(("sn_paper2", T["fold"] + c * FOLD_STAG))
    ev += [("sn_paper", T["unfold"]), ("sn_slam", T["quart"] - .15), ("sn_shim", T["quart"] - .13),
           ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .4, T["cta"] + 1.35)


def stills(T, end):
    return [0, .3, .9, T["tr0"] + T["sp0"] * .8, T["tr0"] + T["sp0"] * 1.1, T["tr1"] + .2, T["tr1"] + T["sp1"] * 1.1,
            T["tr2"] + T["sp2"] * .7, T["tr2"] + T["sp2"] * 1.1, T["sig0"] + .3, T["fly3"] + .8, T["fly3"] + 1.5, T["fly3"] + 2.0, T["dot3"] + .05,
            T["tr3"] + .3, T["tr4"] + .35, T["fl0"] + .6, T["fl0"] + 1.6, T["fl1"] + .2, T["fold"] + .5,
            T["fold_in"] + .1, T["unfold"] + .35, T["quart"] + .3, T["cta"] + .5, end - .05]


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
              [b["heard"] for b in tl])
        import time
        sel = [float(a) for a in sys.argv[2:]] or stills(T, end)
        for t in sel:
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), [d for d in display(t, T) if d[1] != d[2]])
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["fl0"], T["quart"] + .3, .7), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8107,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
