"""805 Score Lab: one shot, half the glass (studio-cone-v1). Pillar E, mathematics of the physical world.

Question: eight equal shots fill this cone glass. Pour in one shot: how high does it reach? (The guess: an eighth of
the way up.)
Act 1: on frame 0 the first shot glass is already lifting off the zinc bar; a dashed line marks the guess, one eighth
of the height. The shot tips and pours; the ruby level races past the guess and stops exactly on the half-height line.
Signature: the seven other shots pour in one after another, each raising the level less (63, 72, 79, 85, 91, 96,
100% of the height, from the model); at the fourth shot a second dashed line lands: half full is 79% of the way up.
Second, bigger reveal in a new representation: the camera tilts down, the glass slides aside and the first shot's
liquid lifts out as a ruby crystal cone. Twice as wide: 2 shots; twice as deep: 4; twice as tall: 8. The shot glasses
on the bar light up as the count grows, and the stretched crystal docks exactly onto the full glass.

One authoritative model: build/studio/cone_model.py. Verified in docs/studio/verification/studio-cone-v1.md.
Environment: a zinc bar at night: teal tiled back wall with warm out-of-focus bottle lights, a pewter bar top with a
soft reflection, a cut-crystal cone glass and eight heavy shot glasses. All procedural.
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
import cone_model as CM  # noqa: E402

ID = "studio-cone-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
ROSE = (236, 170, 160)
LQ, LQD, LQS, LQH = (190, 24, 52), (96, 8, 26), (232, 78, 98), (255, 196, 204)
GLASS = (214, 232, 238)
BOWL_PX, R_PX, STEM_PX = 480.0, 480.0 * CM.RB, 150.0
RIM_Y = 650.0
BAR_Y = 1290.0
SHOT_Y = 1402.0
SHOT_X = [540 + (k - 3.5) * 112 for k in range(8)]
POUR_ANG = 116.0
WEIGHTS = [1.0, 1.0, 1.5, .85, .85, .85, .85]     # shots 2..8; the fourth shot (half full) pours slower
HF_PAUSE = .45

beats = [R.Beat(say="One shot in this cone glass. How high does it reach?",
                show="One shot in this *cone glass.* How high does it *reach?*"),
         R.Beat(say="Halfway up. Way past your guess.",
                show="*Halfway up.* Way past your guess.", think=.15),
         R.Beat(say="It takes seven more shots to fill the top half.",
                show="It takes *seven more shots* to fill the *top half.*", think=1.1),
         R.Beat(say="Why? Twice as wide holds two shots. Twice as deep, four. Twice as tall, eight.",
                show="Why? Twice as *wide* holds *2 shots.* Twice as *deep,* 4. Twice as *tall,* 8.", think=.9),
         R.Beat(say="Send this to whoever pours you half a glass.",
                show="Send this to whoever pours you half a glass.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["guess"] = .45
    T["p1"] = 1.05                                   # shot 1 starts pouring
    T["half"] = word_t(tl, 1, "halfway") - .05        # the level lands on the half line
    a, b = T["half"] + .45, q[3] - .45
    T["cyc"] = (b - a - .22 - HF_PAUSE) / sum(WEIGHTS)
    T["s2"] = a
    T["full"] = shot_times(T, 7)[2]
    T["hf"] = shot_times(T, 3)[2]                     # fourth shot poured: half full
    T["seven"] = word_t(tl, 2, "seven") - .1
    T["why"] = q[3] - .12
    T["copy"] = q[3] + .2
    T["wide"] = word_t(tl, 3, "wide") - .12
    T["deep"] = word_t(tl, 3, "deep") - .12
    T["tall"] = word_t(tl, 3, "tall") - .12
    T["dock"] = T["tall"] + .7
    T["cta"] = q[4]
    return T


def shot_times(T, k):
    """(lift start, pour start, pour end, back down) of shot k (0-based)"""
    if k == 0:
        return (-.25, T["p1"], T["half"], T["half"] + .42)
    t0 = T["s2"] + sum(WEIGHTS[:k - 1]) * T["cyc"] + (HF_PAUSE if k > 4 else 0.0)
    c = WEIGHTS[k - 1] * T["cyc"]
    lift = .2
    return (t0, t0 + lift, t0 + c, t0 + c + .24)


def poured(t, T):
    """shots in the glass at time t (continuous while a shot pours)"""
    n = 0.0
    for k in range(8):
        _, p0, p1, _ = shot_times(T, k)
        if t >= p1:
            n += 1
        elif t > p0:
            x = (t - p0) / (p1 - p0)
            n += x if k else M.prog(t, p0, p1 - p0, (.3, .1, .45, 1))
    return n


def level(t, T):
    return CM.level(poured(t, T))


def shots_done(t, T):
    return sum(1 for k in range(8) if t >= shot_times(T, k)[2])


# ---------------------------------------------------------------- camera / glass pose
def pose(t, T):
    """glass centre x, scale, rim ellipse ratio (camera tilt)"""
    k = M.prog(t, T["why"], .65, M.CONTROL)
    k2 = M.prog(t, T["dock"] + .6, .7, M.CONTROL)      # back to the centre for the final picture
    kd = M.prog(t, T["dock"] + 1.2, 4.5, (.3, 0, .6, 1))
    s = 1.0 + (.72 - 1.0) * k + (.88 - .72) * k2 + .1 * kd
    kt = M.prog(t, T["why"] + .65, T["dock"] - T["why"] - .65, None)   # slow continuous tilt through act 3
    return 540 + (300 - 540) * k + (540 - 300) * k2, s, .2 + (.42 - .2) * k + .1 * kt + (.27 - .52) * k2


def glass_geo(cx, s, e):
    rim = (cx, RIM_Y)
    apex = (cx, RIM_Y + BOWL_PX * s)
    return rim, apex, R_PX * s, e


def ell(c, rx, ry, a0=0.0, a1=360.0, n=72):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + rx * np.cos(a), c[1] + ry * np.sin(a)], 1)


def hull(apex, c, rx, ry):
    pts = np.vstack([ell(c, rx, ry), [apex]]).astype(np.float32)
    return cv2.convexHull(pts).reshape(-1, 2)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def bar():
    """teal tiled back wall with warm out-of-focus bottle lights, pewter bar top with a soft reflection"""
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    img[:] = (18, 52, 56)
    for r in range(0, int(BAR_Y), 64):                 # subway tiles, offset rows
        off = 0 if (r // 64) % 2 else 56
        for c in range(-off, W, 112):
            tone = rng.uniform(.82, 1.12)
            img[r + 3:r + 61, max(0, c + 3):max(0, min(W, c + 109))] = np.array((26, 74, 78)) * tone
    lamp = np.exp(-((xx - 560) / 700) ** 2 - ((yy - 520) / 700) ** 2)
    img *= (.35 + .75 * lamp)[..., None]
    for i in range(46):                                # bottle lights on two shelves
        sy = 560 if i % 2 else 960
        x = rng.uniform(-40, W + 40)
        col = np.array([(255, 170, 80), (255, 210, 130), (240, 120, 70), (120, 200, 170)][rng.integers(0, 4)], np.float32)
        r_ = rng.uniform(26, 62)
        g = np.exp(-(((xx - x) / r_) ** 2 + ((yy - sy + rng.uniform(-90, 90)) / (r_ * 1.5)) ** 2))
        img += g[..., None] * col * rng.uniform(.18, .42)
    for sy in (660, 1060):                             # shelf edges
        img[sy:sy + 10] = img[sy:sy + 10] * .5 + np.array((120, 96, 60)) * .4
    img = cv2.GaussianBlur(np.clip(img, 0, 255).astype(np.uint8), (0, 0), 6)
    # pewter bar top
    top = np.zeros((H - int(BAR_Y), W, 3), np.float32)
    gy = np.linspace(0, 1, H - int(BAR_Y))[:, None]
    top[:] = (112, 118, 122)
    top *= (1.0 - .55 * gy)[..., None]
    top += (_noise(top.shape[:2], 7, 1.0) * 5 + _noise(top.shape[:2], 8, 20) * 9)[..., None]
    img[int(BAR_Y):] = np.clip(top, 0, 255).astype(np.uint8)
    img[int(BAR_Y):int(BAR_Y) + 3] = (190, 196, 200)
    img[int(BAR_Y) + 3:int(BAR_Y) + 14] = (60, 64, 68)
    return img


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- the cone glass
def fillpoly(img, pts, col, alpha=1.0):
    pts = np.round(np.asarray(pts) * 4).astype(np.int32)
    if alpha >= 1:
        cv2.fillPoly(img, [pts], col, cv2.LINE_AA, shift=2)
        return
    x0, y0 = np.maximum(pts.min(0) // 4 - 2, 0)
    x1, y1 = np.minimum(pts.max(0) // 4 + 3, (W, H))
    if x1 <= x0 or y1 <= y0:
        return
    roi = img[y0:y1, x0:x1]
    lay = roi.copy()
    cv2.fillPoly(lay, [pts - np.array([x0 * 4, y0 * 4])], col, cv2.LINE_AA, shift=2)
    img[y0:y1, x0:x1] = cv2.addWeighted(roi, 1 - alpha, lay, alpha, 0)


def liquid_cone(img, light, apex, c, rx, ry, alpha=1.0, crystal=False, phase=0.0):
    """a ruby liquid cone (apex down) with surface ellipse centre c"""
    if rx < 1:
        return
    hp = hull(apex, c, rx, ry)
    fillpoly(img, hp, LQD, alpha)
    inner = hull((apex[0], apex[1] - 4), (c[0] - rx * .12, c[1]), rx * .62, ry * .62)
    fillpoly(img, inner, LQ, alpha * .9)
    core = hull((apex[0] - 2, apex[1] - 14), (c[0] - rx * .28, c[1] + ry * .1), rx * .22, ry * .3)
    fillpoly(img, core, (222, 60, 84), alpha * .55)
    fillpoly(img, ell(c, rx, ry), LQS, alpha)
    fillpoly(img, ell((c[0] - rx * .18, c[1] - ry * .12), rx * .55, ry * .45), (244, 120, 136), alpha * .6)
    G.polyline(img, ell(c, rx, ry, 0, 360, 80), LQH if not crystal else (255, 226, 200), 2, closed=True)
    if crystal:
        for p in hp[::1]:
            pass
        G.line(img, apex, (c[0] - rx, c[1]), (255, 210, 214), 3)
        G.line(img, apex, (c[0] + rx, c[1]), (255, 180, 190), 2)
        for j in range(8):                            # facets turning slowly: the crystal spins
            a = phase + j * math.pi / 4
            if math.sin(a) > .05:
                G.line(img, apex, (c[0] + rx * math.cos(a), c[1] + ry * math.sin(a)), (255, 200, 206), 1.5)
    G.polyline(light, ell(c, rx, ry, 190, 350, 30), (90, 30, 40), 6)


def glass_back(img, rim, apex, R, e, foot=True):
    """glass tint, stem and foot, the back half of the rim"""
    fillpoly(img, hull(apex, rim, R, R * e), (190, 214, 222), .07)
    if foot:
        s = R / R_PX
        sy0, sy1 = apex[1], apex[1] + STEM_PX * s
        fx = rim[0]
        fillpoly(img, ell((fx, sy1), 118 * s, 118 * s * e * 1.1), (150, 168, 176), .55)
        G.polyline(img, ell((fx, sy1), 118 * s, 118 * s * e * 1.1, 0, 180, 40), (226, 236, 240), 2)
        G.polyline(img, ell((fx, sy1), 118 * s, 118 * s * e * 1.1, 180, 360, 40), (150, 170, 178), 1.5)
        stem = [(fx - 9 * s, sy0 - 4), (fx + 9 * s, sy0 - 4), (fx + 7 * s, sy1), (fx - 7 * s, sy1)]
        fillpoly(img, stem, (170, 190, 198), .6)
        G.line(img, (fx - 4 * s, sy0 + 6), (fx - 3 * s, sy1 - 6), (240, 248, 250), 2)
        G.shadow(img, fx, sy1 + 6, 150 * s, 18 * s, .35)
    G.polyline(img, ell(rim, R, R * e, 180, 360, 60), (170, 196, 206), 2)


def glass_front(img, light, rim, apex, R, e):
    hp = hull(apex, rim, R, R * e)
    left = (rim[0] - R, rim[1])
    right = (rim[0] + R, rim[1])
    G.line(img, apex, left, (226, 240, 244), 3)
    G.line(img, apex, right, (170, 196, 206), 2.5)
    G.polyline(img, ell(rim, R, R * e, 0, 180, 60), (236, 246, 250), 3)
    lay = img.copy()                                  # specular streaks down the bowl
    G.line(lay, (apex[0] - 10, apex[1] - 40), (rim[0] - R * .78, rim[1] + 10), (255, 255, 255), 6)
    G.line(lay, (apex[0] + 14, apex[1] - 70), (rim[0] + R * .58, rim[1] + 16), (255, 255, 255), 3)
    img[:] = G.mix(img, lay, .28)
    G.line(light, left, (rim[0] - R * .5, rim[1] + R * e), (40, 50, 56), 4)
    _ = hp


def surface(rim, apex, R, e, f):
    c = (apex[0] + (rim[0] - apex[0]) * f, apex[1] + (rim[1] - apex[1]) * f)
    return c, R * f, R * e * f


# ---------------------------------------------------------------- shot glasses
SHOT_OUT = np.array([(-34, 0), (34, 0), (42, -112), (-42, -112)], np.float32)
SHOT_IN = np.array([(-27, -24), (27, -24), (36.5, -108), (-36.5, -108)], np.float32)


def rot(pts, a, base):
    r = math.radians(a)
    c, s = math.cos(r), math.sin(r)
    P = np.asarray(pts, np.float32)
    return np.stack([base[0] + P[:, 0] * c + P[:, 1] * s, base[1] - P[:, 0] * s + P[:, 1] * c], 1)


def _area(p):
    x, y = p[:, 0], p[:, 1]
    return .5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _clip_below(p, ys):
    """keep the part of polygon p with screen y >= ys"""
    out = []
    n = len(p)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        ina, inb = a[1] >= ys, b[1] >= ys
        if ina:
            out.append(a)
        if ina != inb:
            u = (ys - a[1]) / (b[1] - a[1])
            out.append(a + (b - a) * u)
    return np.array(out, np.float32) if len(out) >= 3 else None


def shot_liquid(inner, q):
    """liquid polygon filling fraction q of the (rotated) inner polygon, surface level"""
    if q <= .002:
        return None
    full = _area(inner)
    lo, hi = float(inner[:, 1].min()), float(inner[:, 1].max())
    for _ in range(22):
        mid = (lo + hi) / 2
        c = _clip_below(inner, mid)
        a = _area(c) if c is not None else 0
        lo, hi = (lo, mid) if a < q * full else (mid, hi)
    return _clip_below(inner, (lo + hi) / 2)


def shot_pose(t, T, k, cx, s):
    """base point, tilt, liquid fraction of shot k"""
    l0, p0, p1, d1 = shot_times(T, k)
    rest = (SHOT_X[k], SHOT_Y)
    pour_base = (cx + 178 * s, RIM_Y - 92)
    if t <= l0:
        return rest, 0.0, 1.0, 0.0
    if t < p0:                                        # lift on an arc, tipping in the second half
        u = M.prog(t, l0, p0 - l0, M.CONTROL)
        p = M.arc(rest, pour_base, u, 120)
        return p, POUR_ANG * M.prog(t, l0 + (p0 - l0) * .35, (p0 - l0) * .65, M.NATURAL), 1.0, 0.0
    if t < p1:
        u = (t - p0) / (p1 - p0)
        qv = 1 - (u if k else M.prog(t, p0, p1 - p0, (.3, .1, .45, 1)))
        return pour_base, POUR_ANG + 10 * u, qv, 1.0
    if t < d1:
        u = M.prog(t, p1, d1 - p1, M.CONTROL)
        p = M.arc(pour_base, rest, u, 60)
        return p, (POUR_ANG + 10) * (1 - M.prog(t, p1, (d1 - p1) * .7, M.NATURAL)), 0.0, 0.0
    return rest, 0.0, 0.0, 0.0


def draw_shot(img, light, base, ang, q, lit=0.0):
    out = rot(SHOT_OUT, ang, base)
    inn = rot(SHOT_IN, ang, base)
    fillpoly(img, out, (170, 194, 204), .22)
    fillpoly(img, rot(np.array([(-34, 0), (34, 0), (36, -24), (-36, -24)], np.float32), ang, base), (196, 214, 222), .45)
    liq = shot_liquid(inn, q)
    if liq is not None:
        fillpoly(img, liq, LQ)
        ys = float(liq[:, 1].min())
        top = liq[np.abs(liq[:, 1] - ys) < 1.5]
        if len(top) >= 2:
            G.line(img, top[np.argmin(top[:, 0])], top[np.argmax(top[:, 0])], LQH, 2)
    if lit > 0:
        fillpoly(img, inn, (255, 206, 100), .32 * lit)
        G.polyline(light, out, tuple(int(c * .5 * lit) for c in GOLD), 7, closed=True)
    G.polyline(img, out, (226, 240, 246) if lit <= 0 else GOLD, 2 if lit <= 0 else 3, closed=True)
    G.line(img, out[0] + (out[3] - out[0]) * .15 + (4, 0), out[0] + (out[3] - out[0]) * .85 + (4, 0), (255, 255, 255), 2)


def lip(base, ang):
    return tuple(rot(np.array([(-42, -112)], np.float32), ang, base)[0])


# ---------------------------------------------------------------- overlays on the glass
def level_line(img, rim, apex, R, e, f, label, col, k, tag, side="l", dashed=True):
    if k <= 0:
        return
    c, rx, _ = surface(rim, apex, R, e, f)
    y = c[1]
    x0 = 80.0 if side == "l" else c[0] + rx + 8
    x1 = c[0] + rx + 14 if side == "l" else 940
    lay = img.copy()
    if dashed:
        G.dashed(lay, (x0, y), (x1, y), col, 3, 14, 9, k)
    else:
        G.line(lay, (x0, y), (x1, y), col, 3)
    img[:] = G.mix(img, lay, .9 * k)
    Ty.put(img, label, x0 if side == "l" else 955, y - 26, 30, 900, col, "lm" if side == "l" else "rm", k, tag=tag)


def crystal(t, T, cx_g, s):
    """the ruby crystal cone: position and stretch of act 3"""
    kc = M.prog(t, T["copy"], .55, M.CONTROL)
    sx = 1 + M.prog(t, T["wide"], .9, M.CONTROL)
    sz = 1 + M.prog(t, T["deep"], .9, M.CONTROL)
    sy = 1 + M.prog(t, T["tall"], .6, M.CONTROL)
    kd = M.prog(t, T["dock"], .55, M.CONTROL)
    x = cx_g + (760 - cx_g) * kc * (1 - kd)
    return x, sx, sz, sy, kc, kd


def vol_shots(t, T):
    """shots held by the crystal, counted when each stretch completes (1, 2, 4, 8)"""
    _, sx, sz, sy, _, _ = crystal(t, T, 0, 1)
    return int(round(CM.stretch_volume(math.floor(sx + 1e-9), math.floor(sz + 1e-9), math.floor(sy + 1e-9))))


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def count_line(t, T):
    n = shots_done(t, T)
    return f"{n} of 8 shots poured in" if n != 1 else "1 of 8 shots poured in"


def hud_rows(t, T):
    if T["dock"] + .5 <= t < T["dock"] + 1.4:
        return [("= 8 SHOTS: THE FULL GLASS", 60, GOLD), ("twice as wide, deep and tall: 2 x 2 x 2 = 8", 38, IVORY)], "eq8"
    if t >= T["dock"] + 1.4:
        return [("HALF THE HEIGHT HOLDS 1/8", 58, GOLD), ("half full sits at 79% of the height", 40, IVORY)], "end"
    if t >= T["why"]:
        return [("WHY? HALF IN EVERY DIRECTION", 56, IVORY), ("1/2 x 1/2 x 1/2 = 1/8", 44, GOLD)], "why"
    if t >= T["full"]:
        return [("8 SHOTS: FULL TO THE RIM", 60, IVORY), (count_line(t, T), 38, GOLD)], "full"
    if T["hf"] <= t < T["hf"] + 1.0:
        return [("HALF FULL? 79% OF THE HEIGHT", 56, GOLD), (count_line(t, T), 38, IVORY)], "hfull"
    if t >= T["seven"]:
        return [("7 MORE SHOTS FOR THE TOP HALF", 56, IVORY), (count_line(t, T), 38, GOLD)], "seven"
    if t >= T["half"]:
        return [("ONE SHOT = HALF THE HEIGHT", 60, GOLD), (count_line(t, T), 38, IVORY)], "half"
    return [("ONE SHOT. HOW HIGH?", 62, IVORY), ("8 equal shots fill this cone glass", 40, GOLD)], "q"


def rule(t, T):
    return "" if t >= T["why"] else "ideal cone glass, solid stem"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 474 if rule(t, T) else 420), 28, (8, 14, 16))
    img[:] = G.mix(img, lay, .8)
    y = 306
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 30
    r = rule(t, T)
    if r:
        Ty.put(img, r, SX, 442, 32, 700, (176, 190, 196), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    kz = M.prog(t, T["dock"] + .6, 4.0, (.25, 0, .6, 1))
    if kz > 0:                                        # the final picture keeps moving: the room drifts closer
        z = 1 + .09 * kz
        Mz = cv2.getRotationMatrix2D((540 + 60 * kz, BAR_Y), 0, z)
        img = cv2.warpAffine(bar(), Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    else:
        img = bar().copy()
    light = np.zeros_like(img)
    cx, s, e = pose(t, T)
    rim, apex, R, _ = glass_geo(cx, s, e)
    f = level(t, T)
    glass_back(img, rim, apex, R, e)
    # liquid in the glass (hidden under the docking crystal at the end)
    c, rx, ry = surface(rim, apex, R, e, f)
    liquid_cone(img, light, apex, c, rx, ry)
    # ripples where the stream lands
    pouring = [k for k in range(8) if shot_times(T, k)[1] < t < shot_times(T, k)[2]]
    if pouring and f > .03:
        for i in range(3):
            ph = (t * 2.6 + i / 3) % 1
            G.polyline(img, ell((c[0] + 10, c[1]), rx * .15 + rx * .5 * ph, ry * .15 + ry * .5 * ph, 0, 360, 48),
                       tuple(int(255 - 60 * ph) for _ in range(3)), 1.5, closed=True)
    glass_front(img, light, rim, apex, R, e)
    # level lines: the guess, half the height, half full
    kg = M.prog(t, T["guess"], .35) * (1 - M.prog(t, T["half"] + .5, .4))
    level_line(img, rim, apex, R, e, 1 / 8, "your guess: 1/8 up?", ROSE, kg, "lblguess")
    kh = M.prog(t, T["p1"] - .2, .4) * (1 - M.prog(t, T["why"] - .1, .3) * (1 - M.prog(t, T["dock"] + 1.15, .4)))
    level_line(img, rim, apex, R, e, .5, "half the height", IVORY, kh, "lblhalf")
    kf = M.prog(t, T["hf"], .35) * (1 - M.prog(t, T["why"] - .1, .3) * (1 - M.prog(t, T["dock"] + 1.15, .4)))
    level_line(img, rim, apex, R, e, CM.HALF_FULL_H, "half full: 79%", GOLD, kf, "lblhf")
    kp = M.prog(t, T["hf"], .12) * (1 - M.prog(t, T["hf"] + .25, .6))
    if kp > 0:
        c3, rx3, ry3 = surface(rim, apex, R, e, CM.HALF_FULL_H)
        G.polyline(light, ell(c3, rx3 * (1 + .15 * kp), ry3 * (1 + .15 * kp)), tuple(int(v * kp) for v in GOLD), 12, closed=True)
    if t < T["why"] - .05 and f > .02:                # live level marker on the right
        kl = 1 - M.prog(t, T["why"] - .3, .25)
        G.line(img, (c[0] + rx + 10, c[1]), (930, c[1]), GOLD, 2)
        Ty.put(img, f"{100 * f:.0f}%", 940, c[1] + 30, 36, 900, GOLD, "rm", kl, tag="lvl")
    # shot glasses
    lit = []
    if t >= T["why"]:
        nlit = vol_shots(t, T) if t >= T["copy"] + .3 else 0
        for k in range(8):
            order_t = {0: T["copy"] + .3, 1: T["wide"] + .3, 2: T["deep"] + .22, 3: T["deep"] + .36}.get(
                k, T["tall"] + .16 + .1 * (k - 4))
            lit.append(M.prog(t, order_t, .25) if k < nlit or t >= order_t + .25 else 0.0)
    for k in sorted(range(8), key=lambda k: 1 if shot_times(T, k)[0] < t < shot_times(T, k)[3] else 0):
        base, ang, qv, pr = shot_pose(t, T, k, cx, s)
        if pr > 0 and qv > .01:                       # the stream
            L = lip(base, ang)
            tgt = (c[0] + 10, c[1])
            pts = np.array([(L[0] + (tgt[0] - L[0]) * u ** 1.0 - 14 * math.sin(math.pi * u), L[1] + (tgt[1] - L[1]) * u)
                            for u in np.linspace(0, 1, 24)])
            wv = 7 + 4 * min(1.0, qv * 3)
            G.polyline(img, pts, LQD, wv + 2)
            G.polyline(img, pts, LQ, wv)
            G.polyline(img, pts + (-2, 0), LQH, 1.5)
        lk = lit[k] if lit else 0.0
        if lk > 0 and t > T["dock"] + .6:
            lk *= .7 + .3 * math.cos(2 * math.pi * ((t - T["dock"]) * .9 - k / 8))
        draw_shot(img, light, base, ang, qv, lk)
    # act 3: the crystal
    if T["copy"] <= t < T["dock"] + .6:
        x, sx, sz, sy, kc, kd = crystal(t, T, cx, s)
        a_ = (x, apex[1])
        h0 = BOWL_PX * s * .5
        cc = (x, a_[1] - h0 * sy)
        # target outline, dashed, at the crystal's place
        kt = M.prog(t, T["copy"] + .35, .3) * (1 - M.prog(t, T["dock"] - .1, .25))
        if kt > 0:
            lay = img.copy()
            P = ell((760, rim[1]), R, R * e, 0, 360, 60)
            for i in range(0, 60, 2):
                G.line(lay, P[i], P[i + 1], IVORY, 2)
            G.dashed(lay, (760, apex[1]), (760 - R, rim[1]), IVORY, 2, 12, 9)
            G.dashed(lay, (760, apex[1]), (760 + R, rim[1]), IVORY, 2, 12, 9)
            img[:] = G.mix(img, lay, .55 * kt)
        liquid_cone(img, light, a_, cc, R * .5 * sx, R * e * .5 * sz, alpha=.92, crystal=True, phase=1.1 * (t - T["copy"]))
        G.polyline(light, hull(a_, cc, R * .5 * sx, R * e * .5 * sz), (120, 30, 50), 8, closed=True)
        if kd < 1:                                    # stretch arrows and the count
            kl = kc * (1 - kd)
            n = vol_shots(t, T)
            Ty.put(img, f"{n} shot{'s' if n > 1 else ''}", x, a_[1] + 64, 48, 900, GOLD, "mm", kl, tag="vol")
            for name, t0, p0, p1 in (("x2", T["wide"], (cc[0] - R * .5 * sx, cc[1] - 0), (cc[0] + R * .5 * sx, cc[1])),):
                pass
            for key, t0 in (("wide", T["wide"]), ("deep", T["deep"]), ("tall", T["tall"])):
                nxt = {"wide": T["deep"], "deep": T["tall"], "tall": T["dock"]}[key]
                ka = M.prog(t, t0 - .05, .2) * (1 - M.prog(t, nxt - .2, .2)) * kl
                if ka <= 0:
                    continue
                lay = img.copy()
                rxc, ryc = R * .5 * sx, R * e * .5 * sz
                if key == "wide":                       # across the rim, left to right
                    a0, a1 = (cc[0] - rxc + 8, cc[1]), (cc[0] + rxc - 8, cc[1])
                    lab, txt, anc = (cc[0], cc[1] - ryc - 34), "width x2", "mm"
                elif key == "deep":                     # across the rim, back to front, on its surface
                    a0, a1 = (cc[0], cc[1] - ryc + 4), (cc[0], cc[1] + ryc - 4)
                    lab, txt, anc = (cc[0], cc[1] - ryc - 34), "depth x2", "mm"
                else:                                   # down the cone's own axis
                    a0, a1 = (x, cc[1] + ryc + 6), (x, a_[1] - 10)
                    lab, txt, anc = (x + 18, (cc[1] + a_[1]) / 2 + 10), "height x2", "lm"
                G.line(lay, a0, a1, GOLD, 4)
                for p, q_ in ((a0, a1), (a1, a0)):
                    d = np.array(q_) - np.array(p)
                    d = d / (np.linalg.norm(d) + 1e-6)
                    nrm = np.array((-d[1], d[0]))
                    G.poly(lay, [p, tuple(np.array(p) + d * 18 + nrm * 9), tuple(np.array(p) + d * 18 - nrm * 9)], GOLD)
                img[:] = G.mix(img, lay, ka)
                Ty.put(img, txt, lab[0], lab[1], 38, 900, GOLD, anc, ka, tag=f"x2{key}")
        if kd >= 1:
            kf2 = 1 - M.prog(t, T["dock"] + .55, .5)
            G.polyline(light, hull(a_, cc, R * sx * .5, R * e * .5 * sz), tuple(int(c_ * kf2) for c_ in (255, 210, 120)), 10, closed=True)
    k18 = M.prog(t, T["dock"] + 1.3, .45)             # the final picture: the bottom half is one eighth
    if k18 > 0:
        c2, rx2, ry2 = surface(rim, apex, R, e, .5)
        lay = img.copy()
        fillpoly(lay, hull(apex, c2, rx2, ry2), (255, 150, 120), .35)
        G.polyline(lay, hull(apex, c2, rx2, ry2), GOLD, 3, closed=True)
        img[:] = G.mix(img, lay, k18)
        hp2 = hull(apex, c2, rx2, ry2)
        gi = int(((t - T["dock"]) * 30) % len(hp2))
        for j in range(6):
            G.circle(light, tuple(hp2[(gi + j) % len(hp2)]), 10 - j, (255, 220, 150))
        Ty.put(img, "1/8", apex[0], apex[1] - (apex[1] - c2[1]) * .42, 46, 900, IVORY, "mm", k18, tag="e18")
    kfl = M.prog(t, T["dock"] + .56, .1) * (1 - M.prog(t, T["dock"] + 1.3, .5))
    if kfl > 0:
        G.polyline(light, hull(apex, rim, R, R * e), tuple(int(c_ * kfl) for c_ in (255, 210, 120)), 12, closed=True)
    f_ = img.astype(np.float32) * vignette()
    img = np.clip(f_, 0, 255).astype(np.uint8)
    glow_only(img, light, 18, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (8, 10, 12))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to whoever", "pours you half a glass."), 1454, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    if key in ("half", "seven", "full", "hfull"):
        n = shots_done(t, T)
        out.append(("HUD count = model", rows[1][0], f"{n} of 8 shots poured in"))
    if key in ("half",) and t >= T["half"]:
        out.append(("level after one shot = 50%", f"{100 * CM.level(1):.1f}", "50.0"))
    if key == "full":
        out.append(("8 shots fill the rim", f"{CM.level(8):.6f}", "1.000000"))
    if t >= T["hf"] and key in ("seven", "full", "hfull"):
        out.append(("half full height", f"{100 * CM.HALF_FULL_H:.0f}", "79"))
    if T["copy"] + .3 <= t < T["dock"]:
        _, sx, sz, sy, _, _ = crystal(t, T, 0, 1)
        if abs(sx - round(sx)) < 1e-9 and abs(sz - round(sz)) < 1e-9 and abs(sy - round(sy)) < 1e-9:
            out.append(("crystal count = stretch volume", str(vol_shots(t, T)), str(int(round(sx * sz * sy)))))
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


def _pour(dur, g=.18, seed=1):
    """liquid pouring: band-limited noise with a bubbling modulation, pitch rising as the glass fills"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(seed)
    x = S._bp(rng.standard_normal(len(t)), 500, 3800)
    bub = .6 + .4 * np.sin(2 * np.pi * (11 + 6 * t / max(dur, .1)) * t + rng.uniform(0, 6))
    gl = np.sin(2 * np.pi * (320 + 260 * t / max(dur, .1)) * t) * .12 * (np.sin(2 * np.pi * 7 * t) > .3)
    env = np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .08)
    return S._norm((x * bub + gl) * env, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    for k in range(8):
        l0, p0, p1, d1 = shot_times(T, k)
        reg(f"cn_pour{k}", lambda p0=p0, p1=p1, k=k: _pour(p1 - p0 + .05, .22 if k == 0 else .17, k + 3))
        ev.append((f"cn_pour{k}", p0))
        reg("cn_clink", lambda: _tick(2350.0, .16, .25, 18))
        ev.append(("cn_clink", d1 - .02))
    reg("cn_half", lambda: (S.glass(1318.5, 1.5) * .34).astype(np.float32))
    reg("cn_thud", lambda: (S.thud() * .55).astype(np.float32))
    ev += [("cn_half", T["half"]), ("cn_thud", T["half"])]
    reg("cn_hf", lambda: _tick(880.0, .2, .5, 7))
    ev.append(("cn_hf", T["hf"]))
    reg("cn_full", lambda: (S.glass(1760.0, 1.4) * .26).astype(np.float32))
    ev.append(("cn_full", T["full"]))
    reg("cn_sw", lambda: _whoosh(.6, .2, 250, 2400))
    ev.append(("cn_sw", T["why"]))
    reg("cn_lift", lambda: (S.riser(.6) * .25).astype(np.float32))
    ev.append(("cn_lift", T["copy"]))
    for i, key in enumerate(("wide", "deep", "tall")):
        reg(f"cn_st{i}", lambda i=i: (S.stretch(.5, 220 * 1.26 ** i, 440 * 1.26 ** i) * .3).astype(np.float32))
        ev.append((f"cn_st{i}", T[key]))
    scale = [523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5]
    times_lit = [T["copy"] + .3, T["wide"] + .3, T["deep"] + .22, T["deep"] + .36] + [T["tall"] + .16 + .1 * j for j in range(4)]
    for j in range(8):
        reg(f"cn_p{j}", lambda j=j: (S.pluck(scale[j], .8) * .3).astype(np.float32))
        ev.append((f"cn_p{j}", times_lit[j]))
    reg("cn_dock", lambda: (S.glass(1046.5, 1.8) * .36).astype(np.float32))
    ev += [("cn_dock", T["dock"] + .5), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.4)


def stills(T, end):
    q = T["q"]
    return [0, .5, 1.2, 2.0, T["half"] - .2, T["half"] + .3, T["s2"] + .4, T["hf"] + .2, T["full"] + .2,
            T["why"] + .3, T["copy"] + .4, T["wide"] + .4, T["deep"] + .4, T["tall"] + .4, T["dock"] + .3,
            T["dock"] + .7, T["cta"] + .3, T["cta"] + 1.2, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q",)},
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
                              dips=lambda T: [(T["half"], T["half"] + .8, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8311,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
