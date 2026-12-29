"""805 Score Lab: the roller that drills a square hole (studio-drill-v1). Pillar B, geometry in motion.

Question: these brass rollers are not round (Reuleaux triangles: three arcs, three corners). Can they roll a slab
perfectly flat? (The obvious answer, no, is wrong.)
Act 1: a black granite slab with a spirit level rides on two Reuleaux rollers across a cast-iron surface plate. A dashed
circle of the same width shows the corners poking out. Light trails: the hero roller's centre draws a coral wave (it
bobs between 0.42 and 0.58 widths), the slab draws a dead-straight gold line (its height is always exactly 1 width).
Signature: the counted object acts out the reason. The hero roller lifts out, grows, and two steel jaws clamp it top
and bottom: it spins a full turn and the gap never changes (constant width; angle counter 0 to 360 degrees).
Second, bigger reveal in a new representation: two side jaws close the square, an anodized plate rises behind it, and
the roller becomes a drill. Turning inside the square it touches all four sides at every angle; the cut region grows
on the plate, counted live, to 98.8% of the square after 120 degrees (exact 2 sqrt 3 + pi / 6 - 3). The bit lifts out:
a square hole with only four tiny uncut corners (a round drill of the same width cuts 78.5%).

One authoritative model: build/studio/reuleaux_model.py. Verified in docs/studio/verification/studio-drill-v1.md.
Environment: a precision workshop at night: deep green tool-chest drawers with chrome pulls, a warm task lamp, a
hand-scraped cast-iron surface plate, turned brass rollers with lightening holes, a black granite slab, ground steel
jaws and a blue anodized aluminium plate that machines to bright metal. All procedural.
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
import reuleaux_model as RM  # noqa: E402

ID = "studio-drill-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
CORAL, STEEL = (255, 128, 104), (150, 160, 172)
BRASS = np.array((198, 150, 76), np.float32)
STEEL_BIT = np.array((150, 160, 174), np.float32)
W1 = 430.0                         # act 1 roller width (px)
GY = 1300.0                        # act 1 ground (surface plate top)
RX = (290.0, 790.0)                # act 1 nominal roller centres
SLAB_T = 72.0
SLAB_X0, SLAB_LEN = -720.0, 1720.0
LEVEL = (870.0, 1130.0)             # spirit level on the slab (slab-relative x)
SQ = 520.0                         # act 2/3 square side
SQX0, SQY1 = 280.0, 1160.0         # square left, bottom
SQX1, SQY0 = SQX0 + SQ, SQY1 - SQ
SQC = (540.0, 900.0)
RATE1 = 30.0                       # act 1 rolling speed (degrees per second)
CUT_N = 600

beats = [R.Beat(say="Not round. Can it roll a slab perfectly flat?",
                show="*Not round.* Can it roll a slab *perfectly flat?*"),
         R.Beat(say="Its center bobs, yet the slab stays dead level.",
                show="Its center *bobs,* yet the slab stays *dead level.*", think=.3),
         R.Beat(say="Why? Between two jaws, the gap never changes.",
                show="Why? Between two jaws, the gap *never changes.*", think=.3),
         R.Beat(say="In a square, it drills a square hole.",
                show="In a square, it drills a *square hole.*", think=.8),
         R.Beat(say="Ninety eight point eight percent cut. Only four tiny corners survive.",
                show="*98.8%* cut. Only *four tiny corners* survive."),
         R.Beat(say="Send this to someone who thinks only circles roll.",
                show="Send this to someone who thinks only circles roll.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["re"] = q[2] - .05                                   # act 1 ends on "Why?"
    T["a2"] = T["re"] + .6                                 # hero roller in place
    T["jaws"] = max(T["a2"] - .05, word_t(tl, 2, "jaws") - .3)
    T["jc"] = T["jaws"] + .3                               # jaws closed
    T["cut0"] = word_t(tl, 3, "drills")
    T["side"] = T["cut0"] - .55                            # side jaws and plate arrive
    T["cut1"] = q[4] - .08                                 # 120 degrees cut: the model completes
    T["lift"] = word_t(tl, 4, "Only") - .1
    T["corn"] = word_t(tl, 4, "four")
    T["cta"] = q[5]
    T["circle"] = word_t(tl, 4, "survive") + .1
    T["swap"] = T["cta"] + 1.3
    # hero rotation (clockwise degrees): act 1 constant speed; transition to a multiple of 120; 360 in the jaws
    a_re = RATE1 * (T["re"] + .3)
    T["A_re"] = a_re
    T["A_s0"] = math.ceil((a_re + RATE1 * (T["jc"] - T["re"]) + 40) / 120.0) * 120.0
    T["A_c0"] = T["A_s0"] + 360.0
    T["A_c1"] = T["A_c0"] + 120.0
    return T


def hero_angle(t, T):
    if t <= T["re"]:
        return RATE1 * (t + .3)
    if t <= T["jc"]:                                   # ease into the jaw spin
        u = (t - T["re"]) / (T["jc"] - T["re"])
        return T["A_re"] + (T["A_s0"] - T["A_re"]) * (u * u * (3 - 2 * u) * .6 + u * .4)
    if t <= T["cut0"]:
        return T["A_s0"] + 360.0 * (t - T["jc"]) / (T["cut0"] - T["jc"])
    if t <= T["cut1"]:
        return T["A_c0"] + 120.0 * (t - T["cut0"]) / (T["cut1"] - T["cut0"])
    # the drill keeps turning in its finished hole; it slows under the CTA
    d = t - T["cut1"]
    return T["A_c1"] + 150.0 * d + 40.0 * d * d / (1 + d)


def cut_angle(t, T):
    return min(120.0, max(0.0, hero_angle(t, T) - T["A_c0"])) if t >= T["cut0"] else 0.0


def cut_pct(t, T):
    if t < T["cut0"]:
        return 0.0
    return round(100 * RM.cut_fraction(cut_angle(t, T), CUT_N), 1)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def wall():
    """workshop at night: deep green tool-chest drawers with chrome pulls under a warm task lamp"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-((xx - 700) / 620) ** 2 - ((yy - 380) / 700) ** 2)
    base = np.array((30, 46, 44), np.float32)
    img = base[None, None] * (.55 + .9 * lamp[..., None])
    img += (_noise((H, W), 5, 1.2) * 3 + _noise((H, W), 6, 30) * 6)[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    for r in range(16):                       # drawer fronts
        y0 = 120 + r * 118
        k = .55 + .9 * math.exp(-((y0 - 380) / 760) ** 2)
        for x0, x1 in ((40, 530), (550, 1040)):
            col = tuple(int(c * k) for c in (38, 60, 57))
            G.rrect(img, (x0, y0, x1, y0 + 108), 6, col)
            G.line(img, (x0 + 6, y0 + 3), (x1 - 6, y0 + 3), tuple(int(c * k) for c in (70, 100, 96)), 2)
            G.line(img, (x0 + 6, y0 + 106), (x1 - 6, y0 + 106), tuple(int(c * k * .5) for c in (38, 60, 57)), 2)
            cxm = (x0 + x1) / 2
            G.rrect(img, (cxm - 90, y0 + 46, cxm + 90, y0 + 60), 7, tuple(int(c * k) for c in (150, 160, 166)))
            G.line(img, (cxm - 84, y0 + 49), (cxm + 84, y0 + 49), tuple(int(min(255, c * k * 1.3)) for c in (220, 226, 232)), 2)
            G.rrect(img, (cxm - 26, y0 + 18, cxm + 26, y0 + 34), 3, tuple(int(c * k) for c in (120, 104, 70)))
    img = cv2.GaussianBlur(img, (0, 0), 2.2)            # the wall sits out of focus behind the subject
    return img


@functools.lru_cache(1)
def plate_tex():
    """hand-scraped cast-iron surface plate: a tile 2W wide of the top band and front face (float)"""
    tw, th = 2 * W, 190
    rng = np.random.default_rng(21)
    img = np.zeros((th, tw, 3), np.float32)
    img[:] = (52, 54, 58)
    top = 70
    fl = np.zeros((top, tw), np.float32)
    for _ in range(1500):                     # scraped crescents ("flaking")
        x, y = rng.uniform(0, tw), rng.uniform(0, top)
        s = rng.uniform(6, 12) * (.6 + .6 * y / top)
        ang = rng.choice((30, 120))
        cv2.ellipse(fl, (int(x), int(y)), (int(s), max(1, int(s * .35 * (.4 + y / top)))), ang, 200, 340,
                    float(rng.uniform(.4, 1)), 2, cv2.LINE_AA)
    fl = cv2.GaussianBlur(fl, (0, 0), .7)
    yy = np.arange(top, dtype=np.float32)[:, None]
    sheen = .75 + .5 * np.exp(-((yy - 10) / 18) ** 2)
    img[:top] = (np.array((66, 70, 76), np.float32)[None, None] * sheen[..., None]
                 + fl[..., None] * np.array((40, 42, 46), np.float32))
    img[top:top + 3] = (120, 124, 130)
    face = np.array((30, 31, 35), np.float32)
    img[top + 3:] = face + _noise((th - top - 3, tw), 9, 1.0)[..., None] * 4
    for x in range(0, tw, 48):                # an engraved brass scale on the front face: shows the plate sliding by
        ln = 34 if x % 240 == 0 else 18
        cv2.line(img, (x, top + 12), (x, top + 12 + ln), (150, 118, 66), 3 if x % 240 == 0 else 2, cv2.LINE_AA)
    return img


@functools.lru_cache(1)
def granite():
    rng = np.random.default_rng(31)
    w, h = int(SLAB_LEN), int(SLAB_T)
    img = np.zeros((h, w, 3), np.float32)
    img[:] = (22, 22, 26)
    for _ in range(3800):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        c = [(70, 70, 76), (110, 108, 112), (40, 40, 46), (150, 146, 150)][rng.integers(0, 4)]
        cv2.circle(img, (int(x), int(y)), int(rng.uniform(1, 3)), c, -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), .6)
    img[:4] = (180, 184, 196)                 # polished top edge catches the lamp
    img[4:9] *= 1.5
    img[-6:] *= .5
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 930) / 1050) ** 2, .4, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- the roller (per pixel)
LDIR = (-.55, .83)                 # key light from the upper left (y up)


def draw_roller(img, cx, cy, th, wpx, alpha=1.0, disc=False):
    base = STEEL_BIT if disc else BRASS
    """turned brass Reuleaux roller, centroid (cx, cy) on screen, body rotation th (radians, ccw), width wpx"""
    Rp = (.5 if disc else RM.R) * wpx
    x0, x1 = int(max(0, cx - Rp - 3)), int(min(W, cx + Rp + 4))
    y0, y1 = int(max(0, cy - Rp - 3)), int(min(H, cy + Rp + 4))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx + .5 - cx, -(yy + .5 - cy)
    c, s = math.cos(-th), math.sin(-th)
    bx, by = c * dx - s * dy, s * dx + c * dy
    dist = [np.hypot(bx - vx * wpx, by - vy * wpx) for vx, vy in RM.V]
    m = np.minimum(np.minimum(wpx - dist[0], wpx - dist[1]), wpx - dist[2])
    if disc:
        m = wpx / 2 - np.hypot(bx, by)
    a = np.clip(m + .5, 0, 1) * alpha
    if not a.any():
        return
    k = np.argmax(np.stack(dist), 0)                       # the arc of the farthest vertex is the nearest edge
    vxs = np.array([v[0] for v in RM.V], np.float32)[k] * wpx
    vys = np.array([v[1] for v in RM.V], np.float32)[k] * wpx
    nx, ny = bx - vxs, by - vys
    if disc:
        nx, ny = bx, by
    nn = np.hypot(nx, ny) + 1e-6
    cth, sth = math.cos(th), math.sin(th)
    wnx, wny = (cth * nx - sth * ny) / nn, (sth * nx + cth * ny) / nn
    r = np.hypot(dx, dy) / wpx
    ang = np.arctan2(dy, dx)
    rings = .5 + .5 * np.sin(r * 330 + 3 * np.sin(r * 41))
    hl = np.abs(np.cos(ang - 2.2)) ** 5
    shade = .62 + .1 * rings + .55 * hl - .18 * r
    edge = np.clip(1 - m / (.028 * wpx), 0, 1)
    shade = shade * (1 + .55 * (wnx * LDIR[0] + wny * LDIR[1]) * edge) * (1 - .45 * np.clip(1 - m / 1.6, 0, 1))
    col = base[None, None] * shade[..., None]
    # three lightening holes toward the corners and a centre punch mark (they show the turning)
    for vx, vy in ([] if disc else RM.V):
        hx, hy = vx * .45 * wpx, vy * .45 * wpx
        dh = np.hypot(bx - hx, by - hy) - .075 * wpx
        inner = np.clip(.5 - dh, 0, 1)
        lip = np.clip(1 - np.abs(dh + 2) / 3, 0, 1)
        rim_l = np.clip(((bx - hx) * (c * LDIR[0] + s * LDIR[1]) + (by - hy) * (-s * LDIR[0] + c * LDIR[1])) / (.075 * wpx), -1, 1)
        hole = np.array((34, 24, 16), np.float32) * (1.4 - .6 * rim_l[..., None])
        col = col * (1 - inner[..., None]) + hole * inner[..., None]
        col += (lip * 60)[..., None] * np.array((1, .8, .5), np.float32)
    dc = np.hypot(bx, by)
    punch = np.clip(1 - np.abs(dc - .045 * wpx) / 1.6, 0, 1)
    col *= (1 - .5 * punch)[..., None]
    sl = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = np.clip(sl * (1 - a[..., None]) + col * a[..., None], 0, 255).astype(np.uint8)


def contact_shadow(img, x, y, rx, k=.55):
    G.shadow(img, x, y, rx, rx * .16, k)


# ---------------------------------------------------------------- act 1 kinematics (screen)
def cam(t, T):
    return W1 / 2 * math.radians(RATE1 * (t + .3))


def roller1(i, t, T):
    """screen centroid and rotation of act-1 roller i at time t (continues the rolling kinematics past act 1)"""
    a = math.radians(RATE1 * (t + .3))
    st = RM.roll(a, W1)
    x = RX[i] + st["c"][0] - cam(t, T)
    y = GY - st["c"][1]
    return x, y, st["theta"], st


def slab_x(t, T):
    return SLAB_X0 + W1 * math.radians(RATE1 * (t + .3)) - cam(t, T)


def tr_k(t, T):
    return M.prog(t, T["re"], T["a2"] - T["re"], M.CONTROL)


def hero_pose(t, T):
    """(cx, cy, theta, wpx) of the hero roller"""
    A = hero_angle(t, T)
    th = -math.radians(A)
    if t < T["re"]:
        x, y, _, _ = roller1(0, t, T)
        return x, y, th, W1
    sqx, sqy = RM.in_square(th)
    wpx = SQ
    tx, ty = SQC[0], SQY1 - sqy * SQ
    ks = M.prog(t, T["side"], .35, M.CONTROL)
    tx = tx + (SQX0 + sqx * SQ - tx) * ks
    if t < T["a2"]:
        k = tr_k(t, T)
        x1, y1, _, _ = roller1(0, T["re"], T)
        return x1 + (tx - x1) * k, y1 + (ty - y1) * k, th, W1 + (wpx - W1) * k
    dy = 0.0
    if t >= T["lift"]:                         # the bit lifts out of its hole, and drops back for the CTA
        dy = -1550 * M.prog(t, T["lift"], .6, (.5, 0, .9, .4))
        if t >= T["swap"]:                      # it returns for the last beat, replacing the round bit
            dy = -1550 * (1 - M.prog(t, T["swap"] + .15, .5, M.PRECISE))
    return tx, ty + dy, th, wpx


# ---------------------------------------------------------------- act 3 plate
@functools.lru_cache(1)
def plate_imgs():
    n = int(SQ) + 2 * 60
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    blue = np.array((26, 56, 112), np.float32)
    brushed = cv2.GaussianBlur(np.random.default_rng(4).standard_normal((n, n)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=.6)
    brushed /= np.abs(brushed).max()
    lamp = np.exp(-((xx - n * .7) / (n * .8)) ** 2 - ((yy - n * .2) / (n * .9)) ** 2)
    unc = blue[None, None] * (.75 + .45 * lamp[..., None]) + brushed[..., None] * 9
    r = np.hypot(xx - n / 2, yy - n / 2)
    ang = np.arctan2(yy - n / 2, xx - n / 2)
    marks = .5 + .5 * np.sin(r * .9 + ang * 3)
    cut = np.array((176, 184, 196), np.float32)[None, None] * (.72 + .14 * marks[..., None] + .3 * lamp[..., None])
    cut += (np.abs(np.cos(ang - .6)) ** 8 * 50)[..., None]
    return np.clip(unc, 0, 255).astype(np.uint8), np.clip(cut, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def first_cut_screen():
    fc = RM.first_cut(CUT_N, 480, 120.0, -1)[::-1]          # rows top-down
    return cv2.resize(fc.astype(np.float32), (int(SQ), int(SQ)), interpolation=cv2.INTER_NEAREST)


@functools.lru_cache(1)
def corner_contours():
    fc = first_cut_screen()
    m = np.isinf(fc).astype(np.uint8) * 255
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return [c.reshape(-1, 2).astype(np.float32) + (SQX0, SQY0) for c in cs if len(c) > 4]


def draw_plate(img, t, T, dy):
    unc, cut = plate_imgs()
    pad = 60
    X0, Y0 = int(SQX0) - pad, int(SQY0) - pad + int(dy)
    n = unc.shape[0]
    tile = unc.copy()
    ca = cut_angle(t, T)
    if t >= T["cut0"]:
        fc = first_cut_screen()
        mk = (fc <= ca + 1e-9).astype(np.float32)
        mk = cv2.GaussianBlur(mk, (0, 0), .7)
        groove = np.clip(cv2.GaussianBlur(mk, (0, 0), 2.0) - mk, 0, 1) * 3
        sub = tile[pad:pad + int(SQ), pad:pad + int(SQ)].astype(np.float32)
        cs = cut[pad:pad + int(SQ), pad:pad + int(SQ)].astype(np.float32)
        sub = sub * (1 - mk[..., None]) + cs * mk[..., None]
        sub *= (1 - .6 * np.clip(groove, 0, 1))[..., None]
        tile[pad:pad + int(SQ), pad:pad + int(SQ)] = np.clip(sub, 0, 255).astype(np.uint8)
    y0c, y1c = max(0, Y0), min(int(SQY1) + 60, Y0 + n)
    if y1c > y0c:
        img[y0c:y1c, X0:X0 + n] = tile[y0c - Y0:y1c - Y0]


def draw_jaws(img, t, T):
    """ground steel jaws: top/bottom close on the roller, the side pair closes the square"""
    kj = M.prog(t, T["jaws"], .3, M.PRECISE)
    ks = M.prog(t, T["side"], .35, M.PRECISE)
    if kj <= 0:
        return
    for (x0, y0, x1, y1), (ox, oy), k in (((150, SQY0 - 62, 930, SQY0), (0, -560), kj),
                                         ((150, SQY1, 930, SQY1 + 62), (0, 560), kj),
                                         ((SQX0 - 62, SQY0, SQX0, SQY1), (-520, 0), ks),
                                         ((SQX1, SQY0, SQX1 + 62, SQY1), (520, 0), ks)):
        if k <= 0:
            continue
        dx, dy = ox * (1 - k), oy * (1 - k)
        b = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
        G.rrect(img, (b[0] + 6, b[1] + 8, b[2] + 6, b[3] + 8), 4, (10, 14, 16))
        G.rrect(img, b, 4, (112, 120, 132))
        horiz = (x1 - x0) > (y1 - y0)
        steps = 14
        for j in range(steps):                    # ground finish: fine bands
            u0, u1 = j / steps, (j + 1) / steps
            v = 104 + int(22 * math.sin(j * 1.7))
            if horiz:
                G.rrect(img, (b[0] + 2, b[1] + 2 + (b[3] - b[1] - 4) * u0, b[2] - 2, b[1] + 2 + (b[3] - b[1] - 4) * u1), 0, (v, v + 8, v + 18))
            else:
                G.rrect(img, (b[0] + 2 + (b[2] - b[0] - 4) * u0, b[1] + 2, b[0] + 2 + (b[2] - b[0] - 4) * u1, b[3] - 2), 0, (v, v + 8, v + 18))
        # the working face: a bright ground edge
        if horiz:
            fy = b[3] - 2 if y0 < SQC[1] else b[1] + 1
            G.line(img, (b[0] + 3, fy), (b[2] - 3, fy), (226, 232, 240), 3)
        else:
            fx = b[2] - 2 if x0 < SQC[0] else b[0] + 1
            G.line(img, (fx, b[1] + 3), (fx, b[3] - 3), (226, 232, 240), 3)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    if t >= T["circle"]:
        return [("98.8% vs 78.5%", 64, GOLD), ("gold: what only this bit cuts", 38, LIGHT)], "vs"
    if t >= T["cut1"]:
        return [("98.8% CUT", 64, GOLD), ("only 4 tiny corners stay uncut", 38, LIGHT)], "end"
    if t >= T["cut0"] - .15:
        return [("IT DRILLS A SQUARE", 58, IVORY), (f"cut: {cut_pct(t, T):.1f}% of the square", 40, GOLD)], "cut"
    if t >= T["re"] + .3:
        turned = int(min(360.0, max(0.0, hero_angle(t, T) - T["A_s0"])) if t >= T["jc"] else 0)
        return [("SAME WIDTH EVERY WAY", 58, IVORY), (f"turned {turned}\u00b0: the gap stays 1 width", 38, GOLD)], "jaws"
    if t >= T["q"][1]:
        return [("THE SLAB STAYS FLAT", 58, IVORY), ("its height never changes: 1 roller width", 36, GOLD)], "flat"
    return [("NOT A CIRCLE", 64, GOLD), ("can it roll a slab perfectly flat?", 40, LIGHT)], "q"


def rule(t, T):
    if t >= T["circle"]:
        return "a round drill of the same width cuts 78.5%"
    if t >= T["cut0"] - .15:
        return "it touches all 4 sides at every angle"
    if t >= T["a2"]:
        return "constant width: any two parallel jaws fit it"
    if t >= T["q"][1]:
        return "light trails: gold = slab, coral = roller center"
    return "dashed: a true circle of the same width"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (10, 14, 18))
    img[:] = G.mix(img, lay, .8)
    y = 306
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = "val" if i == 1 else "h0"
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .7 + 30
    Ty.put(img, rule(t, T), SX, 440, _fit(rule(t, T), 34, 700, 860), 700, (170, 184, 196), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- scene
def trail_pts(t, T, i=0, n=160):
    """world history of roller i's centroid, mapped with today's camera"""
    t0 = 0.0
    ts = np.linspace(t0, min(t, T["re"]), n)
    c = cam(min(t, T["re"]), T)
    out = []
    for u in ts:
        a = math.radians(RATE1 * (u + .3))
        st = RM.roll(a, W1)
        out.append((RX[i] + st["c"][0] - c, GY - st["c"][1]))
    return out


def act1(img, light, t, T):
    """slab on two rollers over the surface plate, with light trails (also drawn, sliding away, in the transition)"""
    k = tr_k(t, T) if t >= T["re"] else 0.0
    drop = 520 * k * k                         # the floor and trails fall away
    lift = 0.0                                 # the slab slides out to the left
    # surface plate
    tex = plate_tex()
    off = int(cam(min(t, T["a2"]), T)) % W
    y0 = int(GY + drop)
    if y0 < H:
        band = tex[:, off:off + W]
        hh = min(band.shape[0], H - y0)
        img[y0:y0 + hh] = np.clip(band[:hh], 0, 255).astype(np.uint8)
    # rollers (the hero is drawn by the caller once the transition starts)
    for i in (1, 0):
        x, y, th, st = roller1(i, min(t, T["re"]) if i == 0 else t, T)
        if i == 1 and t >= T["re"]:
            x += 900 * k * k
            y += drop
        if i == 0 and t >= T["re"]:
            continue
        contact_shadow(img, x + (st["top"][0] - st["c"][0]) * 0, y + (st["c"][1]) + drop * 0, W1 * .42)
        draw_roller(img, x, y, th, W1)
    # slab and spirit level
    sx = slab_x(min(t, T["a2"]), T) - 1700 * k * k
    gy = GY - W1 + lift
    gr = granite()
    xa, xb = int(max(0, sx)), int(min(W, sx + SLAB_LEN))
    ya, yb = int(gy - SLAB_T), int(gy)
    if xb > xa and yb > 0:
        G.shadow(img, (xa + xb) / 2, yb + 4, (xb - xa) / 2, 10, .45)
        src = gr[:, xa - int(sx): xb - int(sx)]
        ys = max(0, ya)
        if yb > ys:
            img[ys:yb, xa:xb] = src[ys - ya:yb - ya]
    lx0, lx1 = sx + LEVEL[0], sx + LEVEL[1]
    ly1 = gy - SLAB_T
    ly0 = ly1 - 46
    if ly1 > 0:
        G.rrect(img, (lx0, ly0, lx1, ly1), 8, (150, 112, 52))
        G.line(img, (lx0 + 8, ly0 + 4), (lx1 - 8, ly0 + 4), (232, 196, 120), 3)
        vx0, vx1 = (lx0 + lx1) / 2 - 70, (lx0 + lx1) / 2 + 70
        G.rrect(img, (vx0, ly0 + 12, vx1, ly1 - 12), 10, (120, 196, 120))
        bc = (lx0 + lx1) / 2
        G.rrect(img, (bc - 26, ly0 + 15, bc + 26, ly1 - 15), 8, (226, 250, 210))
        for mx in (bc - 32, bc + 32):
            G.line(img, (mx, ly0 + 12), (mx, ly1 - 12), (40, 60, 40), 2)
    # light trails (only during act 1 and sliding away with the floor)
    if t < T["a2"]:
        fade = 1 - k
        led = ((lx0 + lx1) / 2, ly0 - 10)
        st_x = SLAB_X0 + LEVEL[0] + (LEVEL[1] - LEVEL[0]) / 2 + W1 * math.radians(RATE1 * .3) - cam(min(t, T["re"]), T)
        G.line(light, (max(-20, st_x), led[1]), led, tuple(int(c * .9 * fade) for c in GOLD), 4)
        lay = img.copy()
        G.line(lay, (max(-20, st_x), led[1]), led, GOLD, 3)
        G.circle(light, led, 9, tuple(int(c * fade) for c in GOLD))
        G.circle(img, led, 6, (255, 240, 200))
        pts = [(px, py + drop) for px, py in trail_pts(t, T, 0)]
        G.polyline(light, pts, tuple(int(c * .9 * fade) for c in CORAL), 4)
        G.polyline(lay, pts, CORAL, 3)
        img[:] = G.mix(img, lay, fade)
        if t < T["re"]:
            G.circle(light, pts[-1], 10, CORAL)
            G.circle(img, pts[-1], 6, (255, 220, 210))


def ghost_circle(img, t, T):
    """the hook: a dashed true circle of the same width around the hero roller"""
    k = M.prog(t, -.2, .3) * (1 - M.prog(t, T["q"][1] - .1, .3))
    if k <= 0:
        return
    x, y, th, _ = roller1(0, t, T)
    lay = img.copy()
    n = 48
    for j in range(0, n, 2):
        a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        G.line(lay, (x + W1 / 2 * math.cos(a0), y + W1 / 2 * math.sin(a0)),
               (x + W1 / 2 * math.cos(a1), y + W1 / 2 * math.sin(a1)), IVORY, 3)
    img[:] = G.mix(img, lay, k)


def gap_bracket(img, t, T):
    k = M.prog(t, T["jc"], .3) * (1 - M.prog(t, T["side"] - .35, .3))
    if k <= 0:
        return
    x = 900 + 200 * (1 - k)
    col = GOLD
    G.line(img, (x, SQY0 + 4), (x, SQY1 - 4), col, 3)
    for yv, d in ((SQY0 + 4, 1), (SQY1 - 4, -1)):
        G.line(img, (x - 14, yv), (x + 14, yv), col, 3)
        G.poly(img, [(x, yv), (x - 9, yv + 16 * d), (x + 9, yv + 16 * d)], col)


def sparks(light, img, t, T, cx, cy, th):
    """bright chips thrown from the three cutting corners while the plate is cut"""
    if not (T["cut0"] <= t < T["cut1"] + .25):
        return
    rng = np.random.default_rng(int(t * 30) + 7)
    for vx, vy in RM.V:
        X, Y = RM.rot((vx * SQ, vy * SQ), th)
        px, py = cx + X, cy - Y
        tang = math.atan2(-Y, X) - math.pi / 2
        for _ in range(4):
            a = tang + rng.uniform(-.5, .5)
            L = rng.uniform(10, 34)
            d0 = rng.uniform(4, 30)
            p0 = (px + math.cos(a) * d0, py + math.sin(a) * d0)
            p1 = (p0[0] + math.cos(a) * L, p0[1] + math.sin(a) * L)
            G.line(light, p0, p1, (255, 220, 160), 3)
            G.line(img, p0, p1, (255, 236, 200), 2)


def corners(img, light, t, T):
    if t < T["corn"] - .1:
        return
    for j, c in enumerate(corner_contours()):
        kj = M.prog(t, T["corn"] - .1 + .08 * j, .25)
        if kj <= 0:
            continue
        pul = .7 + .3 * math.sin(8 * (t - T["corn"]) + j)
        lay = img.copy()
        G.polyline(lay, c, GOLD, 3, closed=True)
        img[:] = G.mix(img, lay, kj)
        G.polyline(light, c, tuple(int(v * kj * pul) for v in GOLD), 5, closed=True)


@functools.lru_cache(1)
def extra_mask():
    """cut by the Reuleaux bit but outside the round bit's disc (screen square coordinates)"""
    fc = first_cut_screen()
    yy, xx = np.mgrid[0:int(SQ), 0:int(SQ)].astype(np.float32)
    disc = np.hypot(xx + .5 - SQ / 2, yy + .5 - SQ / 2) <= SQ / 2
    m = (np.isfinite(fc) & ~disc).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), .8)


def round_ghost(img, light, t, T):
    """the comparison: a round drill of the same width cuts only its disc (78.5%); gold = what only this bit cut"""
    k = M.prog(t, T["circle"], .35)
    if k <= 0:
        return
    m = extra_mask() * k * (.55 + .2 * math.sin(6 * (t - T["circle"])))
    x0, y0 = int(SQX0), int(SQY0)
    sub = img[y0:y0 + int(SQ), x0:x0 + int(SQ)].astype(np.float32)
    gold = np.array(GOLD, np.float32)
    img[y0:y0 + int(SQ), x0:x0 + int(SQ)] = np.clip(sub * (1 - m[..., None]) + gold * m[..., None], 0, 255).astype(np.uint8)
    lay = img.copy()
    n = 64
    r = SQ / 2 * (1.2 - .2 * k)
    for j in range(0, n, 2):
        a0, a1 = 2 * math.pi * j / n + t * .4, 2 * math.pi * (j + 1) / n + t * .4
        G.line(lay, (SQC[0] + r * math.cos(a0), SQC[1] + r * math.sin(a0)),
               (SQC[0] + r * math.cos(a1), SQC[1] + r * math.sin(a1)), IVORY, 3)
    img[:] = G.mix(img, lay, k)


def round_bit(img, t, T):
    """under the CTA a round brass bit of the same width drops into the hole and turns: it fills only the disc"""
    if t < T["cta"] - .1:
        return
    dy = -1100 * (1 - M.prog(t, T["cta"] - .1, .55, M.PRECISE))
    dx = 900 * M.prog(t, T["swap"], .5, (.5, 0, .9, .4))
    if dx < 880:
        draw_roller(img, SQC[0] + dx, SQC[1] + dy, -math.radians(140 * (t - T["cta"])), SQ * .996, disc=True)


def camera(img, t, T):
    kz = M.prog(t, T["corn"] - .25, .55, M.NATURAL) * (1 - M.prog(t, T["circle"] - .05, .45, M.NATURAL))
    s = 1 + .05 * (1 - M.prog(t, 0, 1.6, M.NATURAL)) + (.8 + .3 * M.prog(t, T["corn"] - .25, 1.6, M.LINEAR)) * kz
    if abs(s - 1) < 1e-4:
        return img
    cx, cy = 540 + (SQX1 - 34 - 540) * kz, 930 + (SQY0 + 34 - 930) * kz
    A = np.float32([[s, 0, 540 - s * cx], [0, s, 930 - 130 * kz - s * cy]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = wall().copy()
    light = np.zeros_like(img)
    if t < T["a2"]:
        act1(img, light, t, T)
    if t >= T["side"] - .1:
        kp = M.prog(t, T["side"] - .1, .5, M.PRECISE)
        draw_plate(img, t, T, 420 * (1 - kp))
    draw_jaws(img, t, T)
    gap_bracket(img, t, T)
    cx, cy, th, wpx = hero_pose(t, T)
    if t < T["re"]:
        st = roller1(0, t, T)[3]
        contact_shadow(img, cx, cy + st["c"][1], W1 * .42)
    if T["side"] <= t < T["cut0"] + .2:          # the bit hovers over the plate, then plunges: its shadow closes in
        ko = 1 - M.prog(t, T["cut0"] - .2, .2, M.LINEAR)
        if ko > 0:
            pts = [(cx + px + 16 * ko, cy - py + 22 * ko) for px, py in RM.outline(th, wpx, 30)]
            lay = img.copy()
            G.poly(lay, pts, (6, 10, 20))
            lay = cv2.GaussianBlur(lay, (0, 0), 6)
            img[:] = G.mix(img, lay, .55 * ko)
    draw_roller(img, cx, cy, th, wpx)
    if t < T["re"]:
        ghost_circle(img, t, T)
        # the hero's centre light sits on its punch mark
    if t >= T["re"] and t < T["a2"]:
        pass
    sparks(light, img, t, T, cx, cy, th)
    corners(img, light, t, T)
    round_ghost(img, light, t, T)
    round_bit(img, t, T)
    if t >= T["swap"]:
        draw_roller(img, cx, cy, th, wpx)
    if T["cut1"] <= t < T["cut1"] + .5:           # the completion flash on the cut metal
        kf = 1 - M.prog(t, T["cut1"], .5)
        G.rrect(light, (SQX0, SQY0, SQX1, SQY1), 6, tuple(int(c * .14 * kf) for c in (255, 236, 200)))
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 20, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    img = camera(img, t, T)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 14))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who", "thinks only circles roll."), 1450, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=38, px2=50, gap=50)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    frame.state = dict(t=t)
    return img


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    if key == "cut":
        out.append(("HUD cut = model", float(rows[1][0].split()[1].rstrip("%")), cut_pct(t, T)))
    if key == "end":
        out.append(("final cut = exact cover", 98.8, round(100 * RM.COVER, 1)))
        out.append(("raster cut = exact (1 decimal)", round(100 * RM.cut_fraction(120.0, CUT_N), 1), round(100 * RM.COVER, 1)))
    if key == "jaws":
        A = hero_angle(t, T)
        th = -math.radians(A)
        out.append(("gap = 1 width", round(RM.width(th, 90.0), 9), 1.0))
    if key in ("q", "flat"):
        a = math.radians(RATE1 * (t + .3))
        out.append(("slab height = 1 width", round(RM.roll(a)["top"][1], 9), 1.0))
    if key == "vs":
        out.append(("round drill share", round(100 * math.pi / 4, 1), 78.5))
        out.append(("bit share", round(100 * RM.COVER, 1), 98.8))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _tick(f, g, dur=.3, d=16):
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * d) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * d * 1.6)
    return S._norm(x, g).astype(np.float32)


def _clack(seed, g=.6):
    """ground steel meeting brass: a click and a short ring"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.4 * S.SR)) / S.SR
    f = rng.uniform(600, 760)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.8, 1, 18), (.5, 2.41, 26), (.3, 3.9, 40)))
    click = S._bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 300)
    return S._norm(x + click, g).astype(np.float32)


def _whoosh(dur=.4, g=.22, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _roll(dur, g=.16):
    """brass rolling on cast iron: a low rumble"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(5)
    x = S._lp(rng.standard_normal(len(t)), 260) * (1 + .3 * np.sin(2 * np.pi * 1.8 * t))
    env = np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .3)
    return S._norm(x * env, g).astype(np.float32)


def _drill(dur, g=.22):
    """the bit cutting: a rising tone with grit"""
    t = np.arange(int(dur * S.SR)) / S.SR
    f = 140 + 90 * t / dur
    ph = 2 * np.pi * np.cumsum(f) / S.SR
    rng = np.random.default_rng(9)
    grit = S._bp(rng.standard_normal(len(t)), 1800, 6000) * (.6 + .4 * np.sin(3 * ph))
    x = (np.sin(ph) * .6 + .3 * np.sin(2 * ph) + .15 * np.sin(3.02 * ph)) + grit * .35
    env = np.minimum(1, t / .08) * np.minimum(1, (dur - t) / .1)
    return S._norm(x * env, g).astype(np.float32)


def events(T):
    ev = []
    reg("dr_roll", lambda: _roll(T["re"] + .2))
    ev.append(("dr_roll", 0.0))
    # a soft tick each time the hero roller passes onto a corner (every 120 degrees of rolling, from 30)
    reg("dr_tk", lambda: _tick(1318.5, .14))
    a = 30.0
    while a < RATE1 * (T["re"] + .3):
        ev.append(("dr_tk", a / RATE1 - .3))
        a += 60.0
    reg("dr_sw", lambda: _whoosh(.5, .2))
    reg("dr_sw2", lambda: _whoosh(.4, .18, 300, 2400))
    ev += [("dr_sw", T["re"]), ("dr_sw2", T["side"] - .1), ("dr_sw", T["lift"])]
    reg("dr_cl1", lambda: _clack(11, .6))
    reg("dr_cl2", lambda: _clack(23, .55))
    ev += [("dr_cl1", T["jc"] - .02), ("dr_cl2", T["side"] + .3), ("dr_cl1", T["cut0"])]
    reg("dr_cut", lambda: _drill(T["cut1"] - T["cut0"] + .1))
    ev.append(("dr_cut", T["cut0"]))
    reg("dr_thud", lambda: (S.thud() * .75).astype(np.float32))
    reg("dr_shim", lambda: (S.glass(1760.0, 1.6) * .3).astype(np.float32))
    ev += [("dr_thud", T["cut1"]), ("dr_shim", T["cut1"] + .02)]
    scale = [659.3, 784.0, 880.0, 1046.5]
    for j in range(4):
        reg(f"dr_c{j}", lambda j=j: _tick(scale[j], .2))
        ev.append((f"dr_c{j}", T["corn"] - .1 + .08 * j))
    reg("dr_land", lambda: _clack(41, .45))
    ev += [("dr_land", T["cta"] + .4), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.6)


def stills(T, end):
    q = T["q"]
    return [0, .5, 1.5, q[1] + .3, q[1] + 1.5, T["re"] - .2, T["re"] + .3, T["a2"] + .1, T["jc"] + .3,
            (T["jc"] + T["cut0"]) / 2, T["side"] + .2, T["cut0"] + .3, (T["cut0"] + T["cut1"]) / 2, T["cut1"] + .1,
            T["lift"] + .3, T["corn"] + .4, T["circle"] + .4, T["cta"] + .2, T["cta"] + .8, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k != "q"},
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
                              dips=lambda T: [(T["cut1"] - .1, T["cut1"] + .7, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8131,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
