"""805 Score Lab: The Ball That Bounces Forever (studio-bounce-v1). Pillar F, infinity and scale.

Question: an ideal ball rolls off a 4.9 m ledge; every bounce reaches a quarter of the height before. It bounces
forever. When does it stop? (The obvious answer, never, is wrong: it stops at exactly 3 seconds.)
Act 1: the ball falls (1 s) and bounces; it moves sideways at a constant speed, so its glowing trace is a time axis.
Each bounce is a quarter as high and half as long (ruler segments 1 s, 1 s, 1/2, 1/4).
Signature (the mathematics is the spectacle): the camera follows the ball into the shrinking bounces, zooming time x2
and height x4 per bounce, so every bounce looks like the last one: the ball keeps bouncing on screen while the clock
creeps 2.99, 2.999, 2.9999 and never reaches the gold 3 s line.
Pull back: infinitely many bounces buzz out, the ball lands still at exactly 3.000 s and rolls on.
Second, bigger reveal in a new representation: the bounce arcs peel off the floor and become areas: the fall fills
one 1-second tile, the first bounce a second tile, and all the remaining bounces (1/2, 1/4, 1/8, ...) fill the third
tile exactly. 1 + 1 + 1 = 3.

One authoritative model: build/studio/bounce_model.py. Verified in docs/studio/verification/studio-bounce-v1.md.
Environment: a squash court at night under one spotlight; slate-blue plaster front wall with ball marks, the red out
line, service line and tin board at their real heights (4.57 m, 1.78 m, 0.48 m), side walls with the sloping red
line, glossy maple floor boards that mirror the ball, a dark gallery ledge. All procedural.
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
import bounce_model as B  # noqa: E402

ID = "studio-bounce-v1"
W, H = G.W, G.H
SX = 512.0
OX, GY = 110.0, 1300.0            # screen x of the ledge edge (t = 0); floor line
SXP, SYP = 280.0, 740.0           # px per model second (sideways), px per drop height
XC = OX + 3 * SXP                 # the 3-second point on screen (950)
BR = 30.0                         # ball radius (px)
PXM = SYP / B.H0                  # px per metre on the front wall
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
CORAL, AQUA, AQUA2 = (255, 132, 112), (112, 222, 232), (64, 170, 196)
RED = (176, 44, 50)
RY = 1374.0                       # time ruler
TS, TY0 = 240.0, 640.0            # tiles (act 3)
TX0 = (100.0, 400.0, 700.0)
KMAX = 18                         # tile pieces docked (bounces 2..KMAX)

beats = [R.Beat(say="This ball bounces forever. When does it stop?",
                show="This ball bounces *forever.* When does it *stop?*"),
         R.Beat(say="Each bounce is a quarter as high, so it takes half as long.",
                show="Each bounce is a *quarter* as high, so it takes *half* as long."),
         R.Beat(say="Still bouncing, and the clock never hits three.",
                show="Still bouncing, and the clock *never* hits three."),
         R.Beat(say="Infinitely many bounces, yet it stops at three seconds.",
                show="*Infinitely* many bounces, yet it stops at *three seconds.*"),
         R.Beat(say="One second to fall. One for the first bounce. One for all the rest.",
                show="One second to fall. One for the first bounce. *One for all the rest.*", think=1.15),
         R.Beat(say="Send this to someone who said never.",
                show="Send this to someone who said never.")]

ZA, ZB, ZC = 3.3, 4.6, 1.6         # zoom ramps in over bounce progress ZA..ZB to z = Z - ZC


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["drop"] = .12
    T["sf"] = 1.3                                                    # brisk slow motion; the zoom starts by 3.6 s
    T["P"] = T["sf"] / 4                                              # film seconds per bounce from bounce 3 on
    T["stop"] = word_t(tl, 3, "three") + .02
    T["pb"] = T["stop"] - 1.05
    T["line"] = max(word_t(tl, 2, "still") - .1, 0)                    # the gold 3 s line appears
    T["A"] = word_t(tl, 4, "fall") + .12                              # tile docks
    T["B"] = word_t(tl, 4, "bounce") + .12
    T["C0"] = word_t(tl, 4, "one", 2) + .1
    T["C1"] = word_t(tl, 4, "rest") + .1
    T["lift"] = q[4] - .2
    T["eq"] = T["C1"] + .12
    T["cta"] = max(q[5], T["eq"] + 1.6)
    T["Zpb"] = Z_of(T["pb"], T)
    return T


FLY = .6


def Z_of(t, T):
    """bounce progress at film time t before the pull-back"""
    tau = (t - T["drop"]) / T["sf"]
    if tau < 2.5:
        return B.progress(max(0.0, tau))
    t3 = T["drop"] + 2.5 * T["sf"]
    return 3.0 + (t - t3) / T["P"]


def zoom_of(Z):
    w = min(1.0, max(0.0, (Z - ZA) / (ZB - ZA)))
    w = w * w * (3 - 2 * w)
    return w * max(0.0, Z - ZC)


def state(t, T):
    """camera zoom z and ball state: dict(z, Z (None after the stop), tau (after the stop), phase)"""
    if t < T["drop"]:
        return dict(z=0.0, Z=0.0, roll=(t - T["drop"]) / T["sf"], phase="ledge")
    if t < T["pb"]:
        Z = Z_of(t, T)
        return dict(z=zoom_of(Z), Z=Z, phase="fly")
    if t < T["stop"]:
        u = (t - T["pb"]) / (T["stop"] - T["pb"])
        Ze = T["Zpb"]
        z = zoom_of(Ze) * (1 - M.prog(u, 0, 1, M.CONTROL))
        return dict(z=z, Z=Ze + 44 * u ** 3, phase="pull")
    return dict(z=0.0, Z=None, tau=3.0 + (t - T["stop"]) / T["sf"], phase="roll")


# ---------------------------------------------------------------- camera: graph zoom about (3 s, floor)
def scr_gap(gap, y, z):
    """screen point of the trace at 3 - gap seconds and height y (drop heights), zoom z (time x2^z, height x4^z)"""
    return XC - SXP * gap * 2.0 ** z, GY - SYP * y * 4.0 ** z


def arc_pts(n, z, f1=1.0, npts=56):
    """screen polyline of the ball's centre over bounce n (0 = the fall) up to fraction f1"""
    out = []
    for f in np.linspace(0, f1, max(2, int(npts * f1) + 2)):
        if n == 0:
            gap, y = 3 - f, 1 - f * f
        else:
            gap = 2.0 ** (2 - n) - f * 2.0 ** (1 - n)
            y = B.PEAK(n) * 4 * f * (1 - f)
        x, yy = scr_gap(gap, y, z)
        out.append((x, yy - BR))
    return out


def arc_box(n, z):
    """screen x range and peak screen height of bounce n"""
    if n == 0:
        a, b = 3.0, 2.0
        hp = 1.0
    else:
        a, b = 2.0 ** (2 - n), 2.0 ** (1 - n)
        hp = B.PEAK(n)
    return XC - SXP * a * 2 ** z, XC - SXP * b * 2 ** z, SYP * hp * 4.0 ** z


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


WL, WR = 58.0, 1022.0              # front wall corners (side walls beyond)


def wall_y(m):
    return GY - m * PXM


@functools.lru_cache(1)
def backdrop():
    """squash court at night: front wall under one spotlight, side walls, red lines at their real heights"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((52, 60, 76), np.float32)
    spot = np.exp(-((xx - 560) / 620) ** 2 - ((yy - 820) / 760) ** 2)
    img = base[None, None] * (.55 + .75 * spot[..., None])
    img += (np.array((40, 34, 22), np.float32) * spot[..., None] ** 2)            # warm centre of the spot
    pl = _noise((H, W), 4, 2.5) * 5 + _noise((H, W), 5, 18) * 7                   # plaster
    img += pl[..., None]
    # ball marks: soft dark smudges where real rallies hit the wall
    rng = np.random.default_rng(31)
    marks = np.zeros((H, W), np.float32)
    for _ in range(90):
        cx, cy = rng.uniform(80, 1000), rng.uniform(620, 1220)
        r = rng.uniform(5, 13)
        cv2.ellipse(marks, (int(cx), int(cy)), (int(r * 1.3), int(r)), rng.uniform(0, 180), 0, 360, rng.uniform(.3, 1), -1)
    marks = cv2.GaussianBlur(marks, (0, 0), 3.5)
    img *= (1 - .32 * np.clip(marks, 0, 1))[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    # front-wall lines at their real heights (WSF court): out line 4.57 m, service line 1.78 m, tin 0.48 m
    for m, w in ((4.57, 9), (1.78, 9)):
        y = wall_y(m)
        G.line(img, (WL, y), (WR, y), (70, 22, 26), w + 4)
        G.line(img, (WL, y), (WR, y), RED, w)
        G.line(img, (WL, y - w * .3), (WR, y - w * .3), (210, 90, 92), 1.5)
    yt = wall_y(.48)
    G.rrect(img, (WL, yt, WR, GY), 2, (40, 36, 44))                               # the tin board
    G.line(img, (WL, yt), (WR, yt), (70, 22, 26), 13)
    G.line(img, (WL, yt), (WR, yt), RED, 9)
    for x in np.arange(WL + 30, WR, 64):
        G.line(img, (x, yt + 12), (x, GY - 4), (52, 48, 58), 2)
    # side walls (darker, receding), each with the sloping red side line
    for side in (-1, 1):
        xe = WL if side < 0 else WR
        xo = 0 if side < 0 else W
        lay = img.copy()
        G.poly(lay, [(xe, 0), (xo, 0), (xo, H), (xe, GY)], (30, 34, 46))
        img[:] = G.mix(img, lay, .85)
        G.line(img, (xe, 0), (xe, GY), (22, 24, 32), 4)
    img = cv2.GaussianBlur(img, (0, 0), .6)
    # dimension: the ledge height on the left wall edge
    return img


@functools.lru_cache(1)
def floor():
    """glossy maple boards in perspective below the floor line (static, float)"""
    hgt = H - int(GY)
    yy, xx = np.mgrid[0:hgt, 0:W].astype(np.float32)
    d = yy + 70.0
    u = (xx - 540) / d * 3.2                        # boards run toward the front wall
    fu = u - np.floor(u)
    seam = np.clip(np.minimum(fu, 1 - fu) * d / 3.2 / 1.4, 0, 1)
    bid = np.floor(u).astype(np.int64)
    var = (((bid * 2654435761) % 997) / 997.0).astype(np.float32)
    grain = _noise((hgt, W), 22, 1.2) * .5 + np.sin(u * 40 + _noise((hgt, W), 23, 6) * 6) * .25
    base = np.stack([150 + 26 * var, 104 + 18 * var, 62 + 12 * var], -1) * (1 + .06 * grain[..., None])
    img = base * (.55 + .45 * seam[..., None])
    depth = yy / hgt
    img *= (.42 + .5 * (1 - depth) ** .7 * 0 + .5 * depth ** .3)[..., None] * .95
    # the red short line (parallel to the front wall) and the half-court line toward the camera
    ys = int(.42 * hgt)
    img[ys - 5:ys + 5] = img[ys - 5:ys + 5] * .3 + np.array(RED, np.float32) * .7
    half = (np.abs(xx - 540) < 5 * (d / 330)) & (yy > ys)
    img[half] = img[half] * .3 + np.array(RED, np.float32) * .7
    # overhead lights reflected as soft streaks
    for cx in (330, 770):
        st = np.exp(-((xx - cx) / 60) ** 2) * np.exp(-((yy - 140) / 160) ** 2)
        img += st[..., None] * np.array((60, 56, 46), np.float32)
    return img.astype(np.float32)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 940) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


@functools.lru_cache(1)
def beam():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    half = 60 + (yy - 120) * .34
    b = np.clip(1 - np.abs(xx - 560) / np.maximum(half, 1), 0, 1) ** 1.6 * (yy > 120) * np.exp(-(yy - 120) / 1500)
    return (b[..., None] * np.array((34, 32, 26), np.float32)).astype(np.uint8)


MOTES = [(np.random.default_rng(k).uniform(-1, 1), np.random.default_rng(k + 99).uniform(160, 1250),
          np.random.default_rng(k + 7).uniform(.6, 2.0), np.random.default_rng(k + 3).uniform(0, 6.28)) for k in range(46)]


def lamp(img, light, t):
    """the court's overhead spotlight, its beam and dust drifting through it"""
    cv2.add(light, beam(), dst=light)
    G.rrect(img, (500, 92, 620, 122), 8, (30, 32, 38))
    G.line(img, (510, 121), (610, 121), (255, 244, 214), 5)
    G.circle(light, (560, 124), 46, (150, 140, 110))
    for u, y0, r, ph in MOTES:
        y = 160 + (y0 - 160 + 18 * t) % 1100
        half = 60 + (y - 120) * .34
        x = 560 + u * half * .9 + 8 * math.sin(.7 * t + ph)
        a = .5 + .5 * math.sin(1.3 * t + ph)
        G.circle(light, (x, y), r, tuple(int(c * a) for c in (120, 112, 90)))


def quarter_guide(img, t, T):
    """at the first bounce's peak: a guide at its height, a quarter of the drop"""
    tp = T["drop"] + 1.5 * T["sf"]
    k = M.prog(t, tp - .25, .25) * (1 - M.prog(t, T["drop"] + 2.5 * T["sf"] + .3, .3))
    if k <= 0:
        return
    y = GY - SYP / 4 - BR
    xp = OX + 1.5 * SXP
    lay = img.copy()
    G.dashed(lay, (90, y), (xp - 30, y), GOLD, 3, 14, 9, min(1.0, k * 1.5))
    G.line(lay, (72, y), (92, y), GOLD, 3)
    img[:] = G.mix(img, lay, k)
    Ty.put(img, "1/4 as high", 120, y - 34, 34, 900, GOLD, "lm", k, tag="qtr")


def stamp(img, light, t, T):
    """the payoff in the scene: 3.000 s at the gold line where the ball lands still"""
    k = M.prog(t, T["stop"], .22, M.OUT_BACK) * (1 - M.prog(t, T["lift"], .3))
    if k <= 0:
        return
    pz = M.pulse(t, T["stop"], .6)
    for j in range(3):
        ph = min(1.0, max(0.0, (t - T["stop"]) / .7 - j * .15))
        if 0 < ph < 1:
            G.ellipse_arc(light, (XC, GY - 2), (20 + 160 * ph, 6 + 30 * ph), 0, 0, 360,
                          tuple(int(c * (1 - ph)) for c in (255, 210, 110)), 4)
    G.line(light, (XC - 290, 1150), (XC - 40, 1150), tuple(int(c * (.12 + .25 * pz)) for c in (255, 200, 90)), 30)
    Ty.put(img, "3.000 s", XC - 30, 1150, 72, 900, GOLD, "rm", min(1.0, k), scale=.85 + .15 * min(1.0, k), tag="stamp")


def draw_ledge(img, k=1.0):
    """the dark gallery ledge the ball rolls off (its top at 4.9 m); slides away as the zoom starts"""
    if k <= 0:
        return
    y = GY - SYP
    lay = img.copy()
    G.rrect(lay, (-20, y, OX, y + 30), 4, (44, 30, 24))
    G.line(lay, (-20, y + 1), (OX - 2, y + 1), (200, 150, 100), 3)
    G.line(lay, (-20, y + 30), (OX, y + 30), (16, 12, 10), 3)
    img[:] = G.mix(img, lay, k)


def dimension(img, k):
    """4.9 m from the floor to the ledge, at the left"""
    if k <= 0:
        return
    x = 82
    lay = img.copy()
    G.line(lay, (x, GY - SYP + 36), (x, GY - 4), IVORY, 2)
    for y in (GY - SYP + 36, GY - 4):
        G.line(lay, (x - 9, y), (x + 9, y), IVORY, 2)
    img[:] = G.mix(img, lay, .7 * k)
    Ty.put(img, "4.9 m", x + 14, GY - SYP * .5 + 40, 34, 850, IVORY, "lm", k, tag="dim")


# ---------------------------------------------------------------- ball
@functools.lru_cache(64)
def ball_sprite(rot_q):
    """black squash ball with two yellow dots, rotated by rot_q x 6 degrees (RGBA)"""
    s = int(2 * BR + 8)
    img = np.zeros((s, s, 3), np.uint8)
    G.sphere_view(img, s / 2, s / 2, BR, (34, 34, 38), spec=.55, shine=30, rim=.35, rim_col=(120, 150, 200), ambient=.25)
    ang = math.radians(rot_q * 6)
    for da in (0.0, .42):
        cx = s / 2 + .52 * BR * math.cos(ang + da)
        cy = s / 2 + .52 * BR * math.sin(ang + da)
        G.circle(img, (cx, cy), 3.6, (250, 214, 40))
    a = np.zeros((s, s), np.uint8)
    cv2.circle(a, (int(s / 2 * 16), int(s / 2 * 16)), int(BR * 16), 255, -1, cv2.LINE_AA, 4)
    return np.dstack([img, a])


def draw_ball(img, light, p, spin, alpha=1.0):
    rq = int(round(math.degrees(spin) / 6)) % 60
    G.over_center(img, ball_sprite(rq), p[0], p[1], alpha)


def ball_pos(st, z):
    """screen centre of the ball and its height above the floor (px)"""
    if st["phase"] == "ledge":
        return (OX + SXP * st["roll"], GY - SYP - BR), SYP
    if st["phase"] == "roll":
        return (XC + SXP * (st["tau"] - 3), GY - BR), 0.0
    Z = st["Z"]
    gap, y = B.gap_to_3(Z), B.height_Z(Z)
    x, yy = scr_gap(gap, y, z)
    return (x, yy - BR), GY - yy


# ---------------------------------------------------------------- trace and impacts
def col_of(n):
    return CORAL if n == 0 else GOLD if n == 1 else (AQUA if n % 2 == 0 else AQUA2)


def draw_trace(img, light, st, z, alpha=1.0, skip=()):
    """the glowing trace of every bounce so far (visible ones only)"""
    if st["phase"] == "ledge":
        return
    Zc = 1e9 if st["phase"] == "roll" else st["Z"]
    nmax = int(min(60, math.floor(Zc)))
    for n in range(0, nmax + 1):
        if n in skip:
            continue
        x0, x1, hp = arc_box(n, z)
        if x1 < -40 or x0 > W + 40 or x1 - x0 < 1.5:
            continue
        f1 = 1.0 if n < math.floor(Zc) else Zc - n
        if f1 <= 0:
            continue
        pts = arc_pts(n, z, f1)
        c = col_of(n)
        G.polyline(light, pts, tuple(int(v * .45 * alpha) for v in c), 18)
        lay = img.copy()
        G.polyline(lay, pts, c, 5)
        G.polyline(lay, pts, (255, 250, 236), 1.6)
        img[:] = G.mix(img, lay, alpha)


def impact_rings(img, light, t, T, st, z):
    """a ring on the floor at each impact, fading over 0.35 s"""
    if st["phase"] not in ("fly", "pull"):
        return
    Z = st["Z"]
    for n in range(max(1, int(Z) - 2), int(Z) + 1):
        ph = Z - n
        dt = ph * (T["P"] if n >= 3 else T["sf"] * B.D(n)) if st["phase"] == "fly" else 1.0
        if dt > .35 or ph < 0:
            continue
        k = dt / .35
        x, _ = scr_gap(2.0 ** (2 - n), 0, z)
        G.ellipse_arc(light, (x, GY - 2), (14 + 60 * k, 4 + 12 * k), 0, 0, 360,
                      tuple(int(v * (1 - k)) for v in (255, 220, 150)), 3)
        G.ellipse_arc(img, (x, GY - 2), (14 + 60 * k, 4 + 12 * k), 0, 0, 360,
                      tuple(int(200 + 55 * (1 - k)) for _ in range(3)), 2)


def zoom_grid(img, st, z, k):
    """during the zoom: faint vertical lines at each impact so the halving spacing reads as a graph"""
    if k <= 0 or st["phase"] not in ("fly", "pull"):
        return
    lay = img.copy()
    for n in range(1, int(st["Z"]) + 2):
        x, _ = scr_gap(2.0 ** (2 - n), 0, z)
        if 60 < x < XC - 6:
            G.line(lay, (x, 560), (x, GY), (150, 170, 200), 1.5)
    img[:] = G.mix(img, lay, .28 * k)


def three_line(img, light, t, T, k):
    """the gold 3-second line the ball never crosses during the zoom"""
    if k <= 0:
        return
    pz = M.pulse(t, T["stop"], .5)
    lay = img.copy()
    G.dashed(lay, (XC, GY), (XC, 610), GOLD, 4, 16, 10, M.prog(t, T["line"], .4))
    img[:] = G.mix(img, lay, k)
    G.line(light, (XC, GY), (XC, 610), tuple(int(c * (.25 + .6 * pz) * k) for c in (255, 200, 90)), 12)


# ---------------------------------------------------------------- time ruler
def ruler(img, light, t, T, st, z):
    """time strip on the floor: segments per flight (fall, bounce 1, the rest), filled up to the clock"""
    lay = img.copy()
    G.rrect(lay, (60, RY - 58, 1020, RY + 52), 18, (12, 14, 22))
    img[:] = G.mix(img, lay, .72)
    G.line(img, (66, RY), (1014, RY), (120, 126, 140), 3)
    if st["phase"] == "ledge":
        Zc = 0.0
    elif st["phase"] == "roll":
        Zc = 1e9
    else:
        Zc = st["Z"]
    nmax = int(min(60, math.floor(Zc)))
    labels = []
    for n in range(0, nmax + 1):
        if n == 0:
            ga, gb = 3.0, 2.0
        else:
            ga, gb = 2.0 ** (2 - n), 2.0 ** (1 - n)
        f1 = 1.0 if n < math.floor(Zc) else Zc - n
        a = XC - SXP * ga * 2 ** z
        b = XC - SXP * (ga - (ga - gb) * f1) * 2 ** z
        if b < 60 or a > 1020 or b - a < .6:
            continue
        a, b = max(66, a), min(1014, b)
        c = col_of(n)
        G.line(img, (a + 1.5, RY), (b - 1.5, RY), c, 12)
        G.line(light, (a, RY), (b, RY), tuple(int(v * .35) for v in c), 18)
        if f1 >= 1:
            labels.append((n, a, b))
    # tick marks at the impacts
    for n in range(0, min(nmax + 2, 61)):
        g = 3.0 if n == 0 else 2.0 ** (2 - n)
        x = XC - SXP * g * 2 ** z
        if 66 < x < 1014:
            G.line(img, (x, RY - 14), (x, RY + 14), IVORY, 2)
    # integer seconds above the strip (the 3 appears with the gold line)
    for s_, lab in ((0, "0"), (1, "1 s"), (2, "2 s")):
        x = XC - SXP * (3 - s_) * 2 ** z
        if 70 < x < 1000:
            Ty.put(img, lab, x, RY - 36, 30, 800, LIGHT, "mm", 1.0, tag=f"sec{s_}")
    k3 = M.prog(t, T["line"], .3)
    if k3 > 0:
        Ty.put(img, "3 s", XC, RY - 36, 32, 900, GOLD, "mm", k3, tag="sec3")
    # durations under completed segments, where they fit
    last_r = -1e9
    for n, a, b in labels:
        s_ = "1 s" if n <= 1 else f"1/{2 ** (n - 1)} s"
        if n == 0:
            s_ = "fall 1 s"
        wpx = Ty.measure(s_, 28, 800)[0]
        cx = (a + b) / 2
        if b - a > wpx + 16 and cx - wpx / 2 > last_r + 10 and 66 + wpx / 2 < cx < 1014 - wpx / 2:
            Ty.put(img, s_, cx, RY + 32, 28, 800, col_of(n), "mm", 1.0, tag=f"dur{n}")
            last_r = cx + wpx / 2


# ---------------------------------------------------------------- act 3: the arcs become area
def piece_rect(n):
    """tile and rectangle (x0, y0, x1, y1) on screen of bounce n's area (n = 0 fall, 1 first bounce, >= 2 the rest)"""
    if n <= 1:
        x0 = TX0[n]
        return (x0, TY0, x0 + TS, TY0 + TS)
    u0, v0, u1, v1 = 0.0, 0.0, 1.0, 1.0
    for k in range(n - 1):
        if k % 2 == 0:
            um = (u0 + u1) / 2
            piece = (u0, v0, um, v1)
            u0 = um
        else:
            vm = (v0 + v1) / 2
            piece = (u0, v0, u1, vm)
            v0 = vm
    x0 = TX0[2]
    return (x0 + TS * piece[0], TY0 + TS * piece[1], x0 + TS * piece[2], TY0 + TS * piece[3])


def piece_times(T):
    """(launch, dock) per piece"""
    out = {0: (T["A"] - FLY, T["A"]), 1: (T["B"] - FLY, T["B"])}
    n_c = KMAX - 1
    for j, n in enumerate(range(2, KMAX + 1)):
        u = j / (n_c - 1)
        dock = T["C0"] + (T["C1"] - T["C0"]) * (1 - (1 - u) ** 1.6)
        out[n] = (dock - FLY * (1 - .5 * u), dock)
    return out


def region(n, npts=28):
    """bounce n's duration: its segment on the time ruler (screen, zoom 0) as top and bottom points"""
    ga, gb = (3.0, 2.0) if n == 0 else (2.0 ** (2 - n), 2.0 ** (1 - n))
    a, b = XC - SXP * ga, XC - SXP * gb
    return rect_pts((a, RY - 6, b, RY + 6), npts)


def rect_pts(r, npts=28):
    x0, y0, x1, y1 = r
    top = [(x0 + (x1 - x0) * i / (npts - 1), y0) for i in range(npts)]
    bot = [(x0 + (x1 - x0) * i / (npts - 1), y1) for i in range(npts)]
    return top, bot


def draw_tiles(img, light, t, T):
    """tile outlines, pieces in flight and docked; returns (docked area in seconds, launched set)"""
    if t < T["lift"]:
        return None, set()
    kf = M.prog(t, T["lift"], .35)
    for i in range(3):
        x0 = TX0[i]
        lay = img.copy()
        G.rrect(lay, (x0 - 6, TY0 - 6, x0 + TS + 6, TY0 + TS + 6), 10, (10, 12, 20))
        img[:] = G.mix(img, lay, .78 * kf)
        G.dashed(img, (x0, TY0), (x0 + TS, TY0), LIGHT, 2, 10, 8, kf)
        G.dashed(img, (x0, TY0 + TS), (x0 + TS, TY0 + TS), LIGHT, 2, 10, 8, kf)
        G.dashed(img, (x0, TY0), (x0, TY0 + TS), LIGHT, 2, 10, 8, kf)
        G.dashed(img, (x0 + TS, TY0), (x0 + TS, TY0 + TS), LIGHT, 2, 10, 8, kf)
    for x in (TX0[1] - 30, TX0[2] - 30):
        Ty.put(img, "+", x, TY0 + TS / 2, 56, 900, IVORY, "mm", kf, tag=f"plus{int(x)}")
    area = 0.0
    launched = set()
    pt = piece_times(T)
    for n in sorted(pt):
        t0, t1 = pt[n]
        if t < t0:
            continue
        launched.add(n)
        k = M.prog(t, t0, t1 - t0, M.CONTROL)
        src = region(n)
        dst = rect_pts(piece_rect(n))
        top = [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 120 * math.sin(math.pi * k) * (1 if n < 2 else .5))
               for a, b in zip(src[0], dst[0])]
        bot = [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 120 * math.sin(math.pi * k) * (1 if n < 2 else .5))
               for a, b in zip(src[1], dst[1])]
        poly = top + bot[::-1]
        c = col_of(n)
        lay = img.copy()
        G.poly(lay, poly, tuple(int(v * .78) for v in c))
        G.polyline(lay, poly, (255, 250, 236), 2, closed=True)
        img[:] = G.mix(img, lay, .55 + .4 * k)
        if k >= 1:
            area += B.D(n) if n >= 1 else 1.0
            pz = M.pulse(t, t1, .35)
            if pz > 0:
                x0, y0, x1, y1 = piece_rect(n)
                G.rrect(light, (x0, y0, x1, y1), 4, tuple(int(v * .6 * pz) for v in c))
    for i in range(3):
        x0 = TX0[i]
        Ty.put(img, ("fall", "bounce 1", "all the rest")[i], x0 + TS / 2, TY0 + TS + 40, 34, 850,
               (CORAL, GOLD, AQUA)[i], "mm", kf, tag=f"tl{i}")
        Ty.put(img, "1 second", x0 + TS / 2, TY0 - 34, 32, 800, LIGHT, "mm", kf, tag=f"ts{i}")
    # labels inside docked pieces
    for n, s_, px in ((0, "1", 70), (1, "1", 70), (2, "1/2", 48), (3, "1/4", 40), (4, "1/8", 32)):
        if n in pt and t >= pt[n][1]:
            x0, y0, x1, y1 = piece_rect(n)
            kl = M.prog(t, pt[n][1], .08)
            Ty.put(img, s_, (x0 + x1) / 2, (y0 + y1) / 2, px, 900, (14, 18, 28), "mm", kl, tag=f"pl{n}")
    return area, launched


def equals(img, light, t, T):
    k = M.prog(t, T["eq"], .3, M.OUT_BACK)
    if k <= 0:
        return
    pz = M.pulse(t, T["eq"], .5)
    lay = img.copy()
    G.rrect(lay, (210, 950, 814, 1070), 30, (10, 14, 26))
    img[:] = G.mix(img, lay, .85 * min(1.0, k))
    G.ellipse_arc(light, (SX, 1010), (230 * (1 + .2 * pz), 40), 0, 0, 360, tuple(int(c * (.15 + .3 * pz)) for c in (255, 200, 90)), 10)
    Ty.put(img, "= 3 seconds", SX, 1010, 84, 900, GOLD, "mm", min(1.0, k), scale=.8 + .2 * min(1.0, k), tag="eq")


def corner_sparkle(img, light, t, T):
    """under the CTA ever smaller pieces keep docking toward the third tile's corner"""
    if t < T["cta"]:
        return
    cx, cy = TX0[2] + TS, TY0 + TS
    for j in range(4):
        ph = ((t - T["cta"]) * 1.4 + j / 4) % 1
        r = 26 * (1 - ph) ** 2 + 2
        x0, y0 = cx - 2 * r, cy - 2 * r
        G.rrect(light, (x0, y0, cx, cy), 2, tuple(int(v * (1 - ph) * .7) for v in AQUA))
        G.line(img, (x0, cy - 1), (cx, cy - 1), tuple(int(v * (1 - ph)) for v in (240, 252, 255)), 2)


def tile_sweep(light, t, T):
    """a glare band sweeps across the three tiles after they fill (repeats under the CTA)"""
    if t < T["eq"]:
        return
    ph = ((t - T["eq"]) / 1.3) % 1
    x = 40 + 1000 * ph
    pts = [(x, TY0 - 10), (x + 90, TY0 - 10), (x - 30, TY0 + TS + 10), (x - 120, TY0 + TS + 10)]
    lay = np.zeros_like(light)
    G.poly(lay, pts, (90, 84, 64))
    m = np.zeros(light.shape[:2], np.uint8)
    for x0 in TX0:
        m[int(TY0):int(TY0 + TS), int(x0):int(x0 + TS)] = 1
    cv2.add(light, lay * m[..., None], dst=light)


def camera(img, t, T):
    """a slow push-in on the court in the opening and under the CTA (scene only; HUD and captions stay put)"""
    s = 1 + .07 * (1 - M.prog(t, 0, 1.7, M.NATURAL)) + .035 * M.prog(t, T["cta"], 2.2, M.NATURAL)
    if abs(s - 1) < 1e-4:
        return img
    cx, cy = 540.0, 980.0
    A = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- reflection
def reflection(img, light):
    gy = int(GY)
    hgt = H - gy
    src = img[gy - hgt:gy][::-1].astype(np.float32)
    lsrc = light[gy - hgt:gy][::-1].astype(np.float32)
    rows = np.arange(hgt, dtype=np.float32)
    fade = np.clip(1 - rows / 320, 0, 1) ** 1.5
    src = cv2.GaussianBlur(src, (0, 0), 2.5)
    out = floor() + src * (.42 * fade)[:, None, None]
    img[gy:] = np.clip(out, 0, 255).astype(np.uint8)
    light[gy:] = np.clip(light[gy:].astype(np.float32) + lsrc * (.45 * fade)[:, None, None], 0, 255).astype(np.uint8)
    G.line(img, (0, gy), (W, gy), (90, 70, 56), 2)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def bounce_no(st):
    if st["phase"] in ("ledge",):
        return 0
    if st["phase"] == "roll":
        return None
    return int(math.floor(st["Z"]))


def hud_rows(t, T, st):
    if t >= T["eq"]:
        return [("1 + 1 + 1 = 3 SECONDS", 58, GOLD), ("infinitely many bounces, finite time", 38, LIGHT)], "end"
    if t >= T["lift"]:
        return [("ADD UP THE FLIGHTS", 58, IVORY), ("each duration on the ruler becomes an area", 38, LIGHT)], "tiles"
    if st["phase"] == "roll":
        return [("STOPPED AT 3 SECONDS", 58, GOLD), ("after infinitely many bounces", 38, LIGHT)], "stop"
    n = bounce_no(st)
    if n == 0:
        return [("WHEN DOES IT STOP?", 62, GOLD)], "q"
    clock = B.clock_label(st["Z"])
    head = f"BOUNCE {n}"
    if st["phase"] == "pull":
        return [(head, 58, AQUA), (f"clock {clock} s", 40, IVORY)], "pull"
    return [(head, 58, col_of(n)), (f"clock {clock} s", 40, IVORY)], "fly"


def hud(img, t, T, st):
    rows, key = hud_rows(t, T, st)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "fly", "pull") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474), 28, (10, 14, 26))
    img[:] = G.mix(img, lay, .8)
    y = 306 if len(rows) > 1 else 352
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 30
    Ty.put(img, "ideal ball: first fall 1 s, each bounce 1/4 as high", SX, 440, 32, 700, (170, 184, 204), "mm", .95,
           tag="assume")
    hud.state = rows


def zoom_tag(img, t, T, st):
    k = 0.0
    if st["phase"] in ("fly", "pull"):
        k = min(1.0, max(0.0, (zoom_of(st["Z"]) - .3) / .6)) if st["phase"] == "fly" else max(0.0, 1 - (t - T["pb"]) / .3)
    if k <= 0:
        return
    lay = img.copy()
    G.rrect(lay, (230, 500, 794, 548), 20, (10, 14, 26))
    img[:] = G.mix(img, lay, .7 * k)
    Ty.put(img, "zoom: time x2, height x4 each bounce", SX, 524, 30, 800, AQUA, "mm", k, tag="zoomtag")


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    st = state(t, T)
    z = st["z"]
    img = backdrop().copy()
    light = np.zeros((H, W, 3), np.uint8)
    # spotlight breathing on the wall
    lamp(img, light, t)
    kz = min(1.0, z / .5)
    draw_ledge(img, 1 - kz)
    dimension(img, (1 - kz) * (1 - M.prog(t, T["lift"] - .3, .3)))
    zoom_grid(img, st, z, kz)
    kl = M.prog(t, T["line"], .3) * (1 - M.prog(t, T["lift"], .3))
    three_line(img, light, t, T, kl)
    launched = set(k for k, (t0, _) in piece_times(T).items() if t >= t0)
    tr_alpha = 1.0 - M.prog(t, T["lift"], .5)
    if tr_alpha > 0:
        draw_trace(img, light, st, z, tr_alpha)
    impact_rings(img, light, t, T, st, z)
    quarter_guide(img, t, T)
    bp, hpx = ball_pos(st, z)
    # contact shadow on the floor
    if bp[0] < W + 40:
        sk = max(0.0, 1 - hpx / 500)
        G.shadow(img, bp[0], GY + 2, BR * (1.4 + .6 * sk), 6, .25 + .4 * sk)
    xw = st.get("roll", 0) if st["phase"] == "ledge" else (st.get("tau", 3) if st["phase"] == "roll" else 0)
    spin = (xw * SXP) / BR + (.0 if st["phase"] != "fly" else .9 * st["Z"])
    if st["phase"] == "fly" and st["Z"] < 3:
        spin = (B.time_of(st["Z"]) * SXP) / BR
    if bp[0] < W + 40:
        draw_ball(img, light, bp, spin)
    st_d = dict(ball=bp, hpx=hpx)
    reflection(img, light)
    # act 3 dims the court behind the tiles
    kd = M.prog(t, T["lift"], .5)
    if kd > 0:
        lay = img.copy()
        lay[:] = (10, 14, 24)
        img[:] = G.mix(img, lay, .45 * kd)
    stamp(img, light, t, T)
    area, _ = draw_tiles(img, light, t, T)
    equals(img, light, t, T)
    corner_sparkle(img, light, t, T)
    tile_sweep(light, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.1)
    cv2.add(img, (light * .4).astype(np.uint8), dst=img)
    img = camera(img, t, T)
    ruler(img, light, t, T, st, z)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T, st)
    zoom_tag(img, t, T, st)
    frame.state = dict(st=st, area=area, **st_d)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who said never."), 1460, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=50)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    st = fs.get("st")
    rows = getattr(hud, "state", [])
    if st is None:
        return out
    if rows and rows[0][0].startswith("BOUNCE "):
        n = int(rows[0][0].split()[1])
        out.append(("HUD bounce = model", n, int(math.floor(st["Z"]))))
        out.append(("HUD clock = model", rows[1][0].split()[1], B.clock_label(st["Z"])))
        out.append(("clock below 3", float(rows[1][0].split()[1]) < 3.0, True))
    if st["phase"] in ("fly", "pull"):
        bp = fs["ball"]
        x, y = scr_gap(B.gap_to_3(st["Z"]), B.height_Z(st["Z"]), st["z"])
        out.append(("ball on the model path", (round(bp[0], 6), round(bp[1], 6)), (round(x, 6), round(y - BR, 6))))
    if rows and rows[0][0].startswith("STOPPED"):
        out.append(("stopped at 3", st["phase"], "roll"))
    a = fs.get("area")
    if rows and rows[0][0].startswith("1 + 1 + 1") and a is not None:
        out.append(("tiles full (to 1e-4 s)", abs(a - (3 - 2.0 ** (1 - KMAX))) < 1e-12 and 3 - a < 1e-4, True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _pock(f=520.0, g=.5, seed=1):
    """squash ball on maple: a short hollow knock"""
    t = np.arange(int(.16 * S.SR)) / S.SR
    rng = np.random.default_rng(seed)
    x = .9 * np.sin(2 * np.pi * f * t * (1 - .25 * t)) * np.exp(-t * 55)
    x += .5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 80)
    x += S._bp(rng.standard_normal(len(t)), 800, 4000) * np.exp(-t * 120) * .5
    return S._norm(x, g).astype(np.float32)


def _trill(times, dur, g=.3):
    """the buzz of the last bounces: pocks at the given offsets, quieter and higher as they close up"""
    n = int((dur + .2) * S.SR)
    out = np.zeros(n, np.float32)
    for j, off in enumerate(times):
        p = _pock(560 + 20 * min(j, 30), 1.0, j + 3)
        a = int(off * S.SR)
        if a >= n:
            break
        seg = p[: n - a] * (g * (.9 ** min(j, 40)) + .02)
        out[a:a + len(seg)] += seg
    return out


def _roll(dur=1.2, g=.08):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(9)
    x = S._lp(rng.standard_normal(len(t)), 300) * (1 + .3 * np.sin(2 * np.pi * 7 * t))
    return S._norm(x * np.clip(t / .1, 0, 1) * np.clip((dur - t) / .5, 0, 1), g).astype(np.float32)


def _whoosh(dur=.4, g=.22, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _clink(f, g):
    t = np.arange(int(.5 * S.SR)) / S.SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16))
    return S._norm(x, g).astype(np.float32)


def impact_times(T):
    """film times of the impacts before the pull-back"""
    out = []
    for n in range(1, 200):
        if n < 3:
            tt = T["drop"] + B.S(n) * T["sf"]
        else:
            tt = T["drop"] + 2.5 * T["sf"] + (n - 3) * T["P"]
        if tt >= T["pb"]:
            break
        out.append((n, tt))
    return out


def events(T):
    ev = []
    for n, tt in impact_times(T):
        g = .55 if n <= 2 else .42
        reg(f"bn_p{n}", lambda n=n, g=g: _pock(500 + 12 * n, g, n))
        ev.append((f"bn_p{n}", tt))
    # pull-back: impacts while Z runs from Zpb to Zpb + 44 (u = cube root of the progress)
    Ze = T["Zpb"]
    offs = []
    for n in range(int(Ze) + 1, int(Ze) + 45):
        u = ((n - Ze) / 44) ** (1 / 3)
        offs.append(u * (T["stop"] - T["pb"]))
    dur = T["stop"] - T["pb"]
    reg("bn_trill", lambda: _trill(offs, dur))
    reg("bn_roll", lambda: _roll(1.3))
    reg("bn_sw", lambda: _whoosh(.4, .16))
    reg("bn_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("bn_shim", lambda: (S.glass(2093.0, 1.6) * .34).astype(np.float32))
    reg("bn_ping", lambda: (S.glass(1318.5, 1.2) * .36).astype(np.float32))
    reg("bn_rise", lambda: (S.riser(1.0) * .2).astype(np.float32))
    ev += [("bn_trill", T["pb"]), ("bn_thud", T["stop"]), ("bn_shim", T["stop"] + .02), ("bn_roll", T["stop"]),
           ("bn_ping", T["line"] + .1), ("bn_rise", T["pb"] - .2)]
    notes = [523.3, 659.3] + [784.0 * 2 ** (j / 12) for j in range(0, 2 * (KMAX - 1), 2)]
    for n, (t0, t1) in piece_times(T).items():
        reg(f"bn_k{n}", lambda n=n: _clink(notes[min(n, len(notes) - 1)], .3 if n < 2 else .22))
        if n < 6:
            ev.append(("bn_sw", t0))
        ev.append((f"bn_k{n}", t1))
    ev += [("bn_thud", T["eq"]), ("bn_shim", T["eq"] + .02), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.0)


def stills(T, end):
    return [0, .3, 1.0, T["drop"] + T["sf"] + .05, T["drop"] + 1.5 * T["sf"], T["drop"] + 2.2 * T["sf"],
            T["drop"] + 2.5 * T["sf"] + .2, T["line"] + .3, T["line"] + 1.2, (T["line"] + T["pb"]) / 2, T["pb"] - .2,
            T["pb"] + .5, T["stop"] - .1, T["stop"] + .1, T["stop"] + .6, T["lift"] + .2, T["A"] - .25, T["A"] + .1,
            T["B"] + .1, (T["C0"] + T["C1"]) / 2, T["C1"] + .1, T["eq"] + .3, T["cta"] + .5, end - .05]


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
              [round(b["start"], 2) for b in tl], [b["heard"] for b in tl])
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
                              dips=lambda T: [(T["pb"] - .1, T["stop"] + .6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8111,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
