"""805 Score Lab: One Lap, Two Turns (studio-gears-v1). Pillar B, geometry in motion: the coin rotation paradox, told
with watch gears.

Question: roll a gear once around an identical fixed gear. How many turns does it make? Two.
Signature mechanism (the mathematics is the spectacle): the fixed gear's toothed rim is a flexible track of length
2 pi R. It unrolls into a straight rack: the gear rolls its length and turns exactly once. Then the rack curls back into
the circle with the gear riding on its end: the end tangent sweeps curvature x length = 2 pi, so the gear turns exactly
once more. Rolling + the lap = 2. Then a fixed gear 3 times bigger: 4 turns, not 3 (turns = R/r + 1). The red hand's
tip draws the cardioid and then the 3-cusped epicycloid.

One authoritative model: a gear of pitch radius r on a track of curvature k at arc length s from the anchor;
orientation psi = s/r + k s (clockwise from straight up), centre = track point + r x outward normal. Every drawn angle,
tick, chime and counter value comes from it. Environment: the inside of a watch movement: a graphite plate with
perlage, a steel wheel with circular graining, a brass wheel with sunray finish and crossed spokes, ruby jewels and a
ruby hand. All art is procedural and original.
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

ID = "studio-gears-v1"
W, H = G.W, G.H
SX = 512.0                                   # centre of the safe column (x 65-960)
IVORY, GOLD, RUBY, STEEL_T = (244, 241, 230), (236, 196, 120), (226, 70, 80), (176, 188, 200)

# ---------------------------------------------------------------- the model
NM, NF, NB = 15, 15, 45                      # teeth: moving, fixed (equal), big fixed
r = 135.0                                    # pitch radius of the brass gear (world px)
PITCH = 2 * math.pi * r / NM                 # one module for every wheel and the track
RF, RB = PITCH * NF / (2 * math.pi), PITCH * NB / (2 * math.pi)
L = 2 * math.pi * RF                          # length of the flexible track (the fixed rim)
ADD, DED, BAND = 0.30 * PITCH, 0.38 * PITCH, 26.0
assert abs(RF - r) < 1e-9 and abs(RB - 3 * r) < 1e-9


def track_pt(s, k):
    """point, tangent angle and outward normal of a track of curvature k, anchored at (0, 0) heading +x, curving
    clockwise on screen (y down)"""
    if abs(k) < 1e-9:
        return np.array([s, 0.0]), 0.0, np.array([0.0, -1.0])
    a = k * s
    return np.array([math.sin(a) / k, (1 - math.cos(a)) / k]), a, np.array([math.sin(a), -math.cos(a)])


def gear_on(s, k):
    """centre and orientation psi (clockwise from up) of the brass gear at arc length s on a track of curvature k"""
    p, a, n = track_pt(s, k)
    return p + r * n, s / r + k * s


def lap_pose(theta, Rfix):
    """gear rolled theta (clockwise from the top) around a fixed gear of radius Rfix centred at (0, Rfix)"""
    c, psi = gear_on(theta * Rfix, 1 / Rfix)
    return c, psi


# module-level checks of the claims (the verification record recomputes them independently)
assert abs(gear_on(L, 1 / RF)[1] / (2 * math.pi) - 2) < 1e-12                 # one lap, two turns
assert abs(gear_on(math.pi * RF, 1 / RF)[1] / (2 * math.pi) - 1) < 1e-12      # halfway: one turn
assert abs(gear_on(L, 0.0)[1] / (2 * math.pi) - 1) < 1e-12                    # straight track: once
assert abs(lap_pose(2 * math.pi, RB)[1] / (2 * math.pi) - 4) < 1e-12          # 3x bigger: four
_c, _p = lap_pose(math.pi, RF)                                                  # halfway: the tip touches (cusp)
_tip = _c + r * np.array([math.sin(_p), -math.cos(_p)])
assert abs(math.hypot(_tip[0], _tip[1] - RF) - RF) < 1e-9


# ---------------------------------------------------------------- beats
beats = [R.Beat(say="One lap around an identical gear. How many turns?",
                show="One lap around an identical gear. How many *turns?*", think=.3),
         R.Beat(say="Halfway around, it has already turned once.",
                show="Halfway around, it has already turned *once.*"),
         R.Beat(say="One lap, two turns.", show="One lap, *two turns.*", think=.3),
         R.Beat(say="On a straight track of the same length, it turns just once.",
                show="On a straight track of the same length, it turns just *once.*", think=.2),
         R.Beat(say="Curving the track into a circle adds one more turn.",
                show="Curving the track into a circle adds *one more turn.*", think=.25),
         R.Beat(say="Around a gear three times bigger?", show="Around a gear *3 times* bigger?", think=2.3),
         R.Beat(say="Four turns, not three.", show="*Four turns,* not three.", think=0),
         R.Beat(say="Send this to someone who would say one.", show="Send this to someone who would say one.")]


def times(tl):
    q = [b["start"] for b in tl]
    e = [b["end"] for b in tl]
    T = {}
    T["A0"], T["A1"] = .3, q[2] - .08                         # lap 1 starts under the question
    T["turn1"] = (T["A0"] + T["A1"]) / 2                      # symmetric ease: turn 1 exactly at mid
    T["U0"] = max(T["A1"] + .55, q[3] - .35)                  # unroll
    T["U1"] = T["U0"] + .95
    T["S0"] = T["U1"] + .05                                  # straight roll
    T["S1"] = max(T["S0"] + 1.5, word_t(tl, 3, "once") + .12)
    T["K0"] = q[4] - .1                                      # curl
    T["K1"] = max(T["K0"] + 1.9, word_t(tl, 4, "turn") + .2)
    T["X0"] = q[5] - .3                                      # the rim grows into the big gear
    T["X1"] = T["X0"] + 1.3
    T["B0"] = T["X1"]                                        # lap around the big gear
    T["B1"] = q[6] - .08
    T["cta"] = q[7]
    T["q"], T["e"] = q, e
    return T


# ---------------------------------------------------------------- environment: the movement plate
@functools.lru_cache(1)
def perlage():
    """overlapping circular-grain spots (perlage) on a graphite plate, 1.2 x the frame (for a slow parallax);
    each spot is brushed in circles, so it reflects a bow tie toward the key light"""
    w, h = int(W * 1.2), int(H * 1.2)
    rng = np.random.default_rng(805)
    val = np.full((h, w), .5, np.float32)
    rad, step = 50, 62
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1].astype(np.float32)
    rr = np.hypot(xx, yy)
    th = np.arctan2(yy, xx)
    disk = rr <= rad
    for row, cy in enumerate(range(-rad, h + rad, int(step * .8))):
        for cx in range(-rad + (step // 2 if row % 2 else 0), w + rad, step):
            ph = rng.uniform(0, 6.28)
            spot = (.5 + .30 * np.abs(np.sin(th - .9)) ** 3 * np.clip(rr / rad, 0, 1) ** .6
                    + .05 * np.sin(rr * 1.9 + ph) + .03 * rng.standard_normal(rr.shape))
            spot -= .10 * np.clip((rr - rad + 5) / 5, 0, 1)                     # the shaded edge of the spot
            y0, x0 = cy - rad, cx - rad
            Y0, X0, Y1, X1 = max(0, y0), max(0, x0), min(h, y0 + 2 * rad + 1), min(w, x0 + 2 * rad + 1)
            if Y0 >= Y1 or X0 >= X1:
                continue
            sub = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
            m = disk[sub]
            val[Y0:Y1, X0:X1][m] = spot[sub][m]
    val = cv2.GaussianBlur(val, (0, 0), .7)
    yv, xv = np.mgrid[0:h, 0:w].astype(np.float32)
    key = np.exp(-(((xv - w * .3) / (w * .7)) ** 2 + ((yv - h * .28) / (h * .45)) ** 2))
    vig = 1 - .45 * np.clip(((xv / w - .5) * 1.6) ** 2 + ((yv / h - .5) * 1.25) ** 2, 0, 1)
    lum = (.55 + .45 * key) * vig
    lo = np.array((13, 17, 23), np.float32)
    hi = np.array((52, 62, 76), np.float32)
    col = lo + (hi - lo) * (val * lum)[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)


def plate(t, sc):
    """the plate behind the wheels: perlage with a slow drift and a slight parallax with the camera scale"""
    src = perlage()
    z = .86 * (sc ** .25)
    dx, dy = 22 * math.sin(t * .45), 16 * math.cos(t * .37)
    Mx = np.float32([[z, 0, W / 2 - z * src.shape[1] / 2 + dx], [0, z, H / 2 - z * src.shape[0] / 2 + dy]])
    return cv2.warpAffine(src, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- wheels
def tooth_outline():
    """one tooth in (tangential, normal) units of the pitch, centred on 0: cycloid-like watch tooth, rounded tip"""
    pts = [(-.5, -DED / PITCH), (-.33, -DED / PITCH), (-.29, -.75 * DED / PITCH), (-.255, -.3 * DED / PITCH),
           (-.235, 0)]
    for a in np.linspace(math.pi, 0, 9):                       # ogival addendum
        x = -.235 + .235 * (1 - math.cos(math.pi - a)) if False else None
    pts += [(-.205, .42 * (ADD / PITCH)), (-.18, .68 * (ADD / PITCH))]
    for ang in np.linspace(math.pi, 0, 11)[1:-1]:          # rounded watch-tooth tip
        pts.append((.18 * math.cos(ang), (.68 + .32 * math.sin(ang)) * (ADD / PITCH)))
    pts += [(.18, .68 * (ADD / PITCH)), (.205, .42 * (ADD / PITCH))]
    pts += [(.235, 0), (.255, -.3 * DED / PITCH), (.29, -.75 * DED / PITCH), (.33, -DED / PITCH)]
    return np.array(pts, np.float64)


TOOTH = tooth_outline()


def rim_outline(N, Rp, phase=0.0):
    """outer contour of a wheel of N teeth on pitch radius Rp in its body frame (y down, angle clockwise from up);
    a tooth centred at body angle phase"""
    out = []
    for j in range(N):
        a0 = phase + 2 * math.pi * j / N
        for tx, ny in TOOTH:
            a = a0 + tx * 2 * math.pi / N
            rr = Rp + ny * PITCH
            out.append((rr * math.sin(a), -rr * math.cos(a)))
    return np.array(out)


def band_outline(k, s0=0.0, s1=None):
    """outer (toothed) and inner edges of the flexible track for curvature k, from arc s0 to s1 (teeth centred on
    s = 0, PITCH, 2 PITCH, ...)"""
    s1 = L if s1 is None else s1
    outer, inner = [], []
    for j in range(NF):
        for tx, ny in TOOTH:
            s = (j + tx) * PITCH
            if s < s0 - 1e-6 or s > s1 + 1e-6:
                continue
            p, a, n = track_pt(s, k)
            outer.append(p + n * ny * PITCH)
    for s in np.linspace(s0, s1, 160):
        p, a, n = track_pt(s, k)
        inner.append(p - n * (DED + BAND))
    return np.array(outer), np.array(inner)


def grow_outline(Rn):
    """the flexible rim closed on radius Rn, anchored under the brass wheel at the top (s = 0): it holds
    2 pi Rn / PITCH teeth; the tooth at the seam (the bottom) emerges as the rim lengthens"""
    k, half = 1 / Rn, math.pi * Rn
    outer, inner = [], []
    J = int(math.ceil(half / PITCH)) + 1
    for j in range(-J, J + 1):
        grow = float(np.clip((half - abs(j) * PITCH) / (.5 * PITCH), 0, 1))
        for tx, ny in TOOTH:
            s = (j + tx) * PITCH
            if abs(s) > half:
                continue
            h = ny if ny <= 0 else ny * grow
            if ny > 0 and grow <= 0:
                h = 0.0
            p, a, n = track_pt(s, k)
            outer.append(p + n * h * PITCH)
    for s in np.linspace(-half, half, 240):
        p, a, n = track_pt(s, k)
        inner.append(p - n * (DED + BAND))
    return np.array(outer), np.array(inner)


def draw_growing(img, cam, Rn, x):
    sc = cam.sc
    outer, inner = grow_outline(Rn)
    so, si = cam(outer), cam(inner)
    x0, y0, x1, y1 = roi_of(np.vstack([so, si]))
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    G.poly(mask, so - (x0, y0), 255)
    G.poly(mask, si - (x0, y0), 0)
    C = cam((0, Rn)) - (x0, y0)
    hub_small, hub_big = 1.0, 0.0
    for ha, N in ((1.0, NF),):
        if ha <= 0:
            continue
        hub = np.zeros_like(mask)
        rin = (Rn - DED - BAND + 2) * sc
        G.circle(hub, C, rin, 255)
        G.circle(hub, C, rin - 16 * sc, 0)
        g = (Rn - RF) / (RB - RF)                              # hub and spokes grow with the rim
        G.circle(hub, C, M.lerp(46, 70, g) * sc, 255)
        for j in range(6):
            a = math.pi / 6 + 2 * math.pi * j / 6
            d = np.array([math.sin(a), -math.cos(a)])
            nr = np.array([-d[1], d[0]])
            w0 = M.lerp(9, 15, g) * sc
            P = np.array([C + d * 20 * sc + nr * w0, C + d * rin + nr * w0 * .8, C + d * rin - nr * w0 * .8,
                          C + d * 20 * sc - nr * w0])
            G.poly(hub, P, 255)
        mask = np.maximum(mask, (hub.astype(np.float32) * ha).astype(np.uint8))
    fin = finish_polar(mask.shape, x0, y0, C[0] + x0, C[1] + y0, 0.0, "circ", sc)
    shade_metal(img, mask, x0, y0, (150, 160, 172), fin, 8 * sc + 2, spec=.5, sc=sc)
    ja = max(hub_small, hub_big)
    if ja > 0:
        cx, cy = C[0] + x0, C[1] + y0
        over_sphere(img, cx, cy, 24 * sc, (196, 204, 214), ja)
        over_sphere(img, cx, cy, 13 * sc, (178, 28, 44), ja, spec=.9)


class Cam:
    def __init__(self, sc, wx, wy, sx=SX, sy=930.0):
        self.sc, self.wx, self.wy, self.sx, self.sy = sc, wx, wy, sx, sy

    def __call__(self, p):
        p = np.asarray(p, np.float64)
        return np.stack([self.sx + (p[..., 0] - self.wx) * self.sc, self.sy + (p[..., 1] - self.wy) * self.sc], -1)


def lerp_cam(a, b, k):
    sc = math.exp(M.lerp(math.log(a.sc), math.log(b.sc), k))
    return Cam(sc, M.lerp(a.wx, b.wx, k), M.lerp(a.wy, b.wy, k))


EXT = r + r + ADD                                 # reach of the orbit beyond the fixed pitch circle
CAM_LAP = Cam(1.05, 0.0, RF)                       # fixed gear centre at (SX, 930)
CAM_BIG = Cam(442 / (RB + EXT + 6), 0.0, RB)
CAM_STRAIGHT = Cam(780 / (L + 2 * (r + ADD) + 20), L / 2, -r * .9)


def fit_cam(pts, k_lap):
    """camera that fits the given world points into the stage box (x 82-942, y 505-1355), never closer than scale 1"""
    pts = np.asarray(pts)
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    sc = min(1.0, 850 / max(1, x1 - x0), 840 / max(1, y1 - y0))
    return Cam(sc, (x0 + x1) / 2, (y0 + y1) / 2)


LIGHT = {"off": 0.0}                                          # key light azimuth offset (radians), swept in the finale


def shade_metal(img, mask, x0, y0, base, finish, bevel, spec=.55, shine=26, light=None, shadow=True, sc=1.0):
    """light a flat metal shape: bevel from the distance to its edge, normals from the bevel, Lambert + Blinn
    specular from a fixed key light, a surface finish multiplier; contact shadow on the plate first"""
    h_, w_ = mask.shape
    m = mask.astype(np.float32) / 255
    if shadow:
        sh = cv2.GaussianBlur(m, (0, 0), 9 * sc + 2)
        ox, oy = int(10 * sc + 3), int(16 * sc + 4)
        Y0, X0 = y0 + oy, x0 + ox
        Ya, Xa, Yb, Xb = max(0, Y0), max(0, X0), min(H, Y0 + h_), min(W, X0 + w_)
        if Ya < Yb and Xa < Xb:
            s = sh[Ya - Y0:Yb - Y0, Xa - X0:Xb - X0][..., None] * .62
            img[Ya:Yb, Xa:Xb] = (img[Ya:Yb, Xa:Xb] * (1 - s)).astype(np.uint8)
    d = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5)
    hgt = np.clip(d / max(1.0, bevel), 0, 1)
    hgt = hgt * hgt * (3 - 2 * hgt)
    hgt = cv2.GaussianBlur(hgt.astype(np.float32), (0, 0), .8)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) * (bevel * .35)
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) * (bevel * .35)
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    nx, ny = -gx * nz, -gy * nz
    if light is None:
        a = math.atan2(-.7, -.55) + LIGHT["off"]
        light = (.89 * math.cos(a), .89 * math.sin(a), .45)
    Lv = np.array(light, np.float32)
    Lv /= np.linalg.norm(Lv)
    lam = np.clip(nx * Lv[0] + ny * Lv[1] + nz * Lv[2], 0, 1)
    Hv = Lv + np.array([0, 0, 1], np.float32)
    Hv /= np.linalg.norm(Hv)
    sp = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** shine * spec
    rimlight = np.clip(1 - nz, 0, 1) ** 1.5 * np.clip(-(nx * .6 + ny * .8), 0, 1) * .9
    col = np.array(base, np.float32) * (.25 + .85 * lam)[..., None] * finish[..., None]
    col += (255 * (sp + rimlight * .35))[..., None]
    col = np.clip(col, 0, 255)
    roi = img[y0:y0 + h_, x0:x0 + w_].astype(np.float32)
    a = m[..., None]
    img[y0:y0 + h_, x0:x0 + w_] = (col * a + roi * (1 - a)).astype(np.uint8)


def roi_of(pts, pad=40):
    x0, y0 = np.floor(pts.min(0)).astype(int) - pad
    x1, y1 = np.ceil(pts.max(0)).astype(int) + pad
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def finish_polar(shape, x0, y0, cx, cy, rot, kind, sc):
    """surface finish in a wheel's region: 'sun' radial brushing (rotates with the wheel) with a bow-tie highlight
    fixed to the key light; 'circ' concentric graining with its own bow tie"""
    h_, w_ = shape
    yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
    dx, dy = xx + x0 - cx, yy + y0 - cy
    rr = np.hypot(dx, dy) / sc
    th = np.arctan2(dx, -dy)                                   # clockwise from up, world
    if kind == "sun":
        body = th - rot
        fade = np.clip((rr - 20) / 60, 0, 1)                   # no streaks where they would alias near the centre
        streak = (np.sin(body * 90) * .55 + np.sin(body * 197 + 1.3) * .45) * fade
        bow = np.abs(np.sin(th - (-.9 + LIGHT['off'] + math.pi / 2))) ** 4
        return (.86 + .05 * streak + .26 * bow).astype(np.float32)
    rings = np.sin(rr * 1.1) * .6 + np.sin(rr * .47 + 1.1) * .4
    bow = np.abs(np.cos(th - (-.9 + LIGHT['off'] + math.pi / 2))) ** 4
    return (.84 + .05 * rings + .24 * bow).astype(np.float32)


def draw_brass(img, cam, c, psi, alpha=1.0, hand=True):
    """the brass wheel: 15 teeth, rim, five curved spokes, steel chaton with a ruby jewel, and the ruby hand whose
    tip (on the pitch circle) draws the trace"""
    sc = cam.sc
    phase = math.pi + math.pi / NM                            # gaps meet the fixed teeth (mesh phase, see model)
    outline = rim_outline(NM, r, phase)
    ca, sa = math.cos(psi), math.sin(psi)
    rot = lambda P: np.stack([P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca], 1) + c   # clockwise
    scr = cam(rot(outline))
    x0, y0, x1, y1 = roi_of(scr)
    if x1 <= x0 or y1 <= y0:
        return
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    G.poly(mask, scr - (x0, y0), 255)
    C = cam(c) - (x0, y0)
    rim_in = (r - DED - 20) * sc
    G.circle(mask, C, rim_in, 0)
    G.circle(mask, C, 40 * sc, 255)
    for j in range(5):                                        # five curved spokes (watch crossings)
        a0 = psi + 2 * math.pi * j / 5
        pts = []
        for u in np.linspace(0, 1, 14):
            rad = 30 + u * (r - DED - 12 - 30)
            bend = a0 + .38 * u * u
            wdt = (11 - 3 * u) / max(rad, 1)
            pts.append((rad, bend - wdt))
        for u in np.linspace(1, 0, 14):
            rad = 30 + u * (r - DED - 12 - 30)
            bend = a0 + .38 * u * u
            wdt = (11 - 3 * u) / max(rad, 1)
            pts.append((rad, bend + wdt))
        P = np.array([(c[0] + q * math.sin(b), c[1] - q * math.cos(b)) for q, b in pts])
        G.poly(mask, cam(P) - (x0, y0), 255)
    if alpha < 1:
        mask = (mask.astype(np.float32) * alpha).astype(np.uint8)
    fin = finish_polar(mask.shape, x0, y0, C[0] + x0, C[1] + y0, psi, "sun", sc)
    shade_metal(img, mask, x0, y0, (206, 156, 78), fin, 9 * sc + 2, spec=.6, sc=sc)
    cx, cy = C[0] + x0, C[1] + y0
    # chaton (steel setting) and the ruby jewel, lit from the key light (fixed, does not turn with the wheel)
    G.circle(img, (cx + 2 * sc, cy + 4 * sc), 23 * sc, (20, 24, 30))
    over_sphere(img, cx, cy, 21 * sc, (190, 198, 208), alpha)
    over_sphere(img, cx, cy, 12 * sc, (178, 28, 44), alpha, spec=.9)
    if hand:
        draw_hand(img, cam, c, psi, alpha)


def over_sphere(img, cx, cy, rad, base, alpha=1.0, spec=.5):
    sp = G.sphere(max(2, int(round(rad))), tuple(base), spec=spec, rim=.15, rim_col=(255, 220, 200))
    G.over_center(img, sp, cx, cy, alpha)


def hand_tip(c, psi):
    return c + r * np.array([math.sin(psi), -math.cos(psi)])


def draw_hand(img, cam, c, psi, alpha=1.0):
    """leaf-shaped ruby hand from the jewel to the pitch circle; a bright pearl at the tip (the trace point)"""
    sc = cam.sc
    d = np.array([math.sin(psi), -math.cos(psi)])
    nrm = np.array([-d[1], d[0]])
    prof = [(16, 0), (26, 7.5), (60, 12), (95, 8), (r - 12, 3.2), (r - 4, 0)]
    left = [c + d * u + nrm * w for u, w in prof]
    right = [c + d * u - nrm * w for u, w in prof[::-1]]
    tail = [c - d * 26 + nrm * 6, c - d * 34, c - d * 26 - nrm * 6]
    P = cam(np.array(left + right[1:] + tail))
    x0, y0, x1, y1 = roi_of(P, 30)
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    G.poly(mask, P - (x0, y0), int(255 * alpha))
    fin = np.ones(mask.shape, np.float32)
    shade_metal(img, mask, x0, y0, (196, 36, 50), fin, 4 * sc + 1.5, spec=.7, shine=40, sc=sc * .6)
    tp = cam(hand_tip(c, psi))
    G.circle(img, (tp[0], tp[1]), 7.5 * sc + 1.5, (255, 236, 200))
    G.circle(img, (tp[0], tp[1]), 4.0 * sc + 1, (255, 252, 240))


def draw_fixed(img, cam, Rfix, N, k_frac=1.0, hub_a=1.0, alpha=1.0):
    """the steel wheel. k_frac = curvature / (1/Rfix): 1 is the closed wheel, 0 the straight rack. The rim is the
    flexible track; the inner plate with its spokes is only present on the closed wheel (hub_a)."""
    sc = cam.sc
    if abs(k_frac - 1) < 1e-9 and N != NF:
        outer = rim_outline(N, Rfix, 0.0) + (0, Rfix)
        scr_o = cam(outer)
        x0, y0, x1, y1 = roi_of(scr_o)
        mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
        G.poly(mask, scr_o - (x0, y0), 255)
        C = cam((0, Rfix)) - (x0, y0)
        G.circle(mask, C, (Rfix - DED - BAND) * sc, 0)
    else:
        k = k_frac / Rfix
        outer, inner = band_outline(k)
        closed = abs(k_frac - 1) < 1e-6
        so, si = cam(outer), cam(inner)
        x0, y0, x1, y1 = roi_of(np.vstack([so, si]))
        mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
        if closed:
            G.poly(mask, so - (x0, y0), 255)
            G.poly(mask, si - (x0, y0), 0)
        else:
            G.poly(mask, np.vstack([so, si[::-1]]) - (x0, y0), 255)
        C = cam((0, Rfix)) - (x0, y0)
    if hub_a > 0:                                             # inner plate: six straight spokes, a hub, a jewel
        hub = np.zeros_like(mask)
        rin = (Rfix - DED - BAND + 2) * sc
        G.circle(hub, C, rin, 255)
        G.circle(hub, C, rin - 16 * sc, 0)
        G.circle(hub, C, (46 if N == NF else 70) * sc, 255)
        for j in range(6):
            a = math.pi / 6 + 2 * math.pi * j / 6
            d = np.array([math.sin(a), -math.cos(a)])
            nr = np.array([-d[1], d[0]])
            w0 = (9 if N == NF else 15) * sc
            P = np.array([C + d * 20 * sc + nr * w0, C + d * rin + nr * w0 * .8, C + d * rin - nr * w0 * .8,
                          C + d * 20 * sc - nr * w0])
            G.poly(hub, P, 255)
        mask = np.maximum(mask, (hub.astype(np.float32) * hub_a).astype(np.uint8))
    if alpha < 1:
        mask = (mask.astype(np.float32) * alpha).astype(np.uint8)
    fin = finish_polar(mask.shape, x0, y0, C[0] + x0, C[1] + y0, 0.0, "circ", sc)
    shade_metal(img, mask, x0, y0, (150, 160, 172), fin, 8 * sc + 2, spec=.5, sc=sc)
    if hub_a > 0:
        cx, cy = C[0] + x0, C[1] + y0
        over_sphere(img, cx, cy, 24 * sc, (196, 204, 214), hub_a * alpha)
        over_sphere(img, cx, cy, 13 * sc, (178, 28, 44), hub_a * alpha, spec=.9)


def draw_trace(img, cam, pts, alpha=1.0, col=(255, 214, 140), glint=None):
    """the path of the hand tip: a fine gold line with a soft bloom; glint in [0, 1) runs a light along it"""
    if len(pts) < 2 or alpha <= 0:
        return
    P = cam(np.asarray(pts))
    light = np.zeros_like(img)
    G.polyline(light, P, tuple(int(c * alpha) for c in col), 3)
    if glint is not None:                                     # a soft light travelling along the curve
        n = len(P)
        span = max(8, n // 14)
        i1 = int(glint * n)
        gl = np.zeros_like(light)
        for j in range(6):
            a0, a1 = i1 - span * (j + 1) // 6, i1 - span * j // 6
            seg = np.array([P[i % n] for i in range(a0, a1 + 1)])
            g = (1 - j / 6) ** 1.5
            G.polyline(gl, seg, tuple(int(c * alpha * g) for c in (255, 236, 196)), 5)
        np.maximum(light, gl, out=light)
    G.glow(img, light, sigma=10, gain=.9)


# ---------------------------------------------------------------- state over time
LAP1 = (.45, 0, .55, 1)                                       # symmetric, moving from the first frames


def lap_theta(t, t0, t1, ease=M.CONTROL):
    return 2 * math.pi * M.prog(t, t0, t1 - t0, ease)


def state(t, T):
    """everything the frame draws, from the model: phase, camera, gear pose, track curvature, counters"""
    st = dict(phase="hook", k_frac=1.0, hub=1.0, trace=[], trace_a=1.0, big=0.0)
    if t < T["A1"] + .001 or t < T["U0"]:
        th = lap_theta(t, T["A0"], T["A1"], LAP1) if t >= T["A0"] else 0.0
        c, psi = lap_pose(th, RF)
        st.update(phase="lap1" if t >= T["A0"] else "hook", c=c, psi=psi, cam=CAM_LAP, turns=psi / (2 * math.pi),
                  theta=th)
        st["trace"] = [hand_tip(*lap_pose(a, RF)) for a in np.linspace(0, th, max(2, int(th / .02)))] if th > 0 else []
        if t >= T["A1"]:
            st["phase"] = "lap1_done"
        return st
    if t < T["S0"]:                                           # unroll: the rim straightens, the gear stays at s = 0
        u = M.prog(t, T["U0"], T["U1"] - T["U0"], M.CONTROL)
        kf = 1 - u
        c, psi = gear_on(0.0, kf / RF)
        outer, _ = band_outline(kf / RF)
        cam = lerp_cam(CAM_LAP, fit_cam(np.vstack([outer, [c - (r + ADD, r + ADD)], [c + (r + ADD, r + ADD)]]), 0), u)
        cam = lerp_cam(CAM_LAP, CAM_STRAIGHT, u) if u >= 1 else cam
        hub = 1 - M.prog(t, T["U0"] - .3, .3)
        tr = [hand_tip(*lap_pose(a, RF)) for a in np.linspace(0, 2 * math.pi, 320)]
        st.update(phase="unroll", c=c, psi=psi, cam=cam, k_frac=kf, hub=hub, trace=tr,
                  trace_a=1 - M.prog(t, T["U0"] - .3, .45), turns2=0.0)
        return st
    if t < T["K0"]:                                           # roll along the straight rack
        u = M.prog(t, T["S0"], T["S1"] - T["S0"], M.CONTROL)
        s = L * u
        c, psi = gear_on(s, 0.0)
        st.update(phase="straight", c=c, psi=psi, cam=CAM_STRAIGHT, k_frac=0.0, hub=0.0, turns2=psi / (2 * math.pi),
                  s=s)
        st["trace"] = [hand_tip(*gear_on(a, 0.0)) for a in np.linspace(0, s, max(2, int(s / 3)))] if s > 0 else []
        return st
    if t < T["X0"]:                                           # curl: the rack bends back into the wheel
        u = M.prog(t, T["K0"], T["K1"] - T["K0"], M.CONTROL)
        kf = u
        c, psi = gear_on(L, kf / RF)
        outer, _ = band_outline(kf / RF)
        f = fit_cam(np.vstack([outer, [c - (r + ADD, r + ADD)], [c + (r + ADD, r + ADD)],
                               [(0, -r - ADD - 4)], [(L, 0)] if kf < .05 else [(0, 0)]]), 0)
        f0 = fit_cam(np.vstack([band_outline(0.0)[0], [gear_on(L, 0.0)[0] + (r + ADD, r + ADD)],
                                [gear_on(L, 0.0)[0] - (r + ADD, r + ADD)], [(0, -r - ADD - 4)]]), 0)
        cam = lerp_cam(CAM_STRAIGHT, f, M.prog(u, 0, .15)) if u < .15 else f
        if u > .7:
            cam = lerp_cam(f, CAM_LAP, M.prog(u, .7, .3, M.CONTROL))
        st.update(phase="curl", c=c, psi=psi, cam=cam, k_frac=kf, hub=M.prog(t, T["K1"] - .05, .35),
                  turns2=psi / (2 * math.pi), trace=[], roll_part=1.0, lap_part=kf)
        return st
    # the big wheel
    x = M.prog(t, T["X0"], T["X1"] - T["X0"], M.CONTROL)
    th = lap_theta(t, T["B0"], T["B1"]) if t >= T["B0"] else 0.0
    if x < 1:
        Rn = RF * (1 + 2 * M.prog(t, T["X0"], (T["X1"] - T["X0"]) * .8, M.CONTROL))
        sc = math.exp(M.lerp(math.log(CAM_LAP.sc), math.log(CAM_BIG.sc), M.prog(x, 0, 1, M.NATURAL)))
        sc = min(sc, 442 / (Rn + EXT + 6))
        st.update(phase="change", psi=4 * math.pi, cam=Cam(sc, 0.0, Rn), big=x, turns3=0.0, theta=0.0,
                  c=np.array([0.0, -r]), Rn=Rn)
        return st
    c, psi = lap_pose(th, RB)
    st.update(phase="lap3" if t < T["B1"] else "lap3_done", c=c, psi=psi, cam=CAM_BIG, big=1.0,
              turns3=psi / (2 * math.pi), theta=th)
    st["trace"] = [hand_tip(*lap_pose(a, RB)) for a in np.linspace(0, th, max(2, int(th / .006)))] if th > 0 else []
    return st


# ---------------------------------------------------------------- typography
def dial(img, cx, cy, rad, frac, a=1.0):
    """a thin ring around the counter: ivory track, ruby arc for the fraction of the current turn"""
    if a <= 0:
        return
    x0, y0, x1, y1 = int(cx - rad - 8), int(cy - rad - 8), int(cx + rad + 9), int(cy + rad + 9)
    roi = img[y0:y1, x0:x1]
    lay = roi.copy()
    G.ring(lay, (cx - x0, cy - y0), rad, tuple(int(30 + (c - 30) * .35) for c in IVORY), 3)
    if frac > 1e-4:
        ts = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * frac, max(3, int(120 * frac)))
        P = np.stack([cx - x0 + rad * np.cos(ts), cy - y0 + rad * np.sin(ts)], 1)
        G.polyline(lay, P, RUBY, 6)
    img[y0:y1, x0:x1] = G.mix(roi, lay, a)


def hud(img, t, T, st):
    """top band: the hook, then TURNS with the counter and a dial, the context on the right"""
    q = T["q"]
    hk = 1 - M.prog(t, 1.75, .3)
    if hk > 0:
        Ty.put(img, "One lap around an identical gear.", SX, 300, 46, 800, IVORY, "mm", hk, tag="h1")
        Ty.put(img, "How many turns?", SX, 384, 86, 900, GOLD, "mm", hk, tag="h2")
    a = M.prog(t, 2.05, .3) * (1 - M.prog(t, T["X0"] - .22, .2)) + M.prog(t, T["X1"] + .12, .25) * (t >= T["X1"] + .12)
    a = min(1.0, a)
    hud.shown = None                                          # no counter drawn on this frame
    if st["phase"] == "change":                               # the size readout while the rim grows
        k = M.prog(t, T["X0"], .2) * (1 - M.prog(t, T["X1"] - .08, .18))
        Ty.put(img, f"gear size x{st['Rn'] / RF:.1f}", SX, 352, 54, 850, GOLD, "mm", k, tag="ratio")
    if a <= 0:
        return
    ph = st["phase"]
    if ph in ("lap1", "lap1_done", "hook"):
        n, frac, ctx, key = st["turns"], st["turns"] % 1, "1 lap" if ph == "lap1_done" else "around", "n1"
    elif ph in ("unroll", "straight"):
        n, frac, key = st.get("turns2", 0.0), st.get("turns2", 0.0) % 1, "n2"
        ctx = "straight track" if ph == "straight" else "unrolling"
    elif ph == "curl":
        n, frac, ctx, key = st["turns2"], st["turns2"] % 1, "track curled" if t >= T["K1"] else "curling", "n2"
    else:
        n, frac, ctx, key = st.get("turns3", 0.0), st.get("turns3", 0.0) % 1, "3x bigger gear", "n3"
    cnt = int(math.floor(n + 1e-9))
    if n - cnt < 1e-6 and n > 0:
        frac = 0.0
    hud.shown = (key, cnt)
    cx, cy = SX, 352
    ev = [T["turn1"], T["A1"], T["S1"], T["K1"]] + [T["B0"] + (T["B1"] - T["B0"]) * f for f in (.25, .5, .75, 1)]
    pop = max([M.pulse(t, e, .4) for e in ev] + [0])
    if ph in ("lap1", "lap1_done", "straight", "curl", "lap3", "lap3_done") and n - cnt < 1e-6 and n > 0:
        frac = 0.0
    dial(img, cx, cy, 66, frac if ph not in ("lap1_done", "lap3_done") else 0, a)
    Ty.put(img, str(cnt), cx, cy, 104, 900, IVORY, "mm", a, scale=1 + .14 * pop, tag=key)
    Ty.put(img, "TURNS", cx - 94, cy, 40, 900, GOLD, "rm", a, tag="lab")
    Ty.put(img, ctx, cx + 94, cy, 34, 700, STEEL_T, "lm", a, tag="ctx")
    # results under the counter
    if ph in ("lap1_done",) or (ph == "unroll" and t < T["U0"] + .25):
        k = M.prog(t, T["A1"], .3) * (1 - M.prog(t, T["U0"], .25))
        Ty.put(img, "not 1", SX + 94 + Ty.measure(ctx, 34, 700)[0] + 26, 352, 34, 850, RUBY, "lm", k, tag="res")
    if ph == "curl" or (ph == "change" and t < T["X0"] + .3):
        k1 = M.prog(t, T["K0"] + .15, .3) * (1 - M.prog(t, T["X0"], .15))
        k2 = M.prog(t, T["K1"], .3) * (1 - M.prog(t, T["X0"], .15))
        sum_line(img, "1", k1, k2)
    if ph == "lap3_done":
        k = M.prog(t, T["B1"], .35)
        sum_line(img, "3", k, k)


def sum_line(img, n, k1, k2):
    """'n rolling + 1 lap = total' centred on the safe column, parts placed by measured widths"""
    parts = [(f"{n} rolling", IVORY, 800, k1, "r1"), ("+", STEEL_T, 700, k2, "r2"), ("1 lap", GOLD, 800, k2, "r3"),
             ("=", STEEL_T, 700, k2, "r4"), (str(int(n) + 1), IVORY, 900, k2, "r5")]
    gap = 18
    ws = [Ty.measure(s, 42, w)[0] for s, _, w, _, _ in parts]
    x = SX - (sum(ws) + gap * (len(ws) - 1)) / 2
    for (s, col, w, k, tag), wd in zip(parts, ws):
        Ty.put(img, s, x, 458, 42, w, col, "lm", k, tag=tag)
        x += wd + gap


def expected_count(t, T):
    """the counter the model requires at time t (independent of the drawing code path)"""
    if t < T["U0"]:
        th = lap_theta(t, T["A0"], T["A1"], LAP1) if t >= T["A0"] else 0.0
        return "n1", int(math.floor(th * (RF + r) / r / (2 * math.pi) + 1e-9))
    if t < T["K0"]:
        if t < T["S0"]:
            return "n2", 0
        s = L * M.prog(t, T["S0"], T["S1"] - T["S0"], M.CONTROL)
        return "n2", int(math.floor(s / r / (2 * math.pi) + 1e-9))
    if t < T["X0"]:
        kf = M.prog(t, T["K0"], T["K1"] - T["K0"], M.CONTROL)
        return "n2", int(math.floor((L / r + kf / RF * L) / (2 * math.pi) + 1e-9))
    th = lap_theta(t, T["B0"], T["B1"]) if t >= T["B0"] else 0.0
    return "n3", int(math.floor(th * (RB + r) / r / (2 * math.pi) + 1e-9))


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1466, ink=IVORY, accent=GOLD, px=50, maxw=800, cx=SX)
        frame.cap.hide = [(0, T["q"][1] - .1), (T["cta"] - .05, end + 1)]
        frame.cap_end = end
    st = state(t, T)
    cam = st["cam"]
    if t < T["A0"] + .5:                                      # hook: close on the pair, slow push, then pull back
        hook = Cam(1.26 + .12 * M.prog(t, 0, T["A0"] + .4, M.LINEAR), 0.0, -8.0)
        cam = lerp_cam(hook, cam, M.prog(t, T["A0"] - .35, .85, M.CONTROL))
    LIGHT["off"] = 1.1 * M.prog(t, T["B1"], end - T["B1"], M.NATURAL)
    fin = .065 * M.prog(t, T["B1"], end - T["B1"], M.LINEAR)                  # final push, top edge held
    breath = 1 + .045 * math.sin(math.pi * M.prog(t, T["A1"], T["U0"] + .7 - T["A1"], M.LINEAR)) + fin
    cam = Cam(cam.sc * breath, cam.wx, cam.wy, cam.sx, cam.sy + 430 * fin)
    img = plate(t, cam.sc)
    ph = st["phase"]
    # fixed wheel(s)
    if ph == "change":
        draw_growing(img, cam, st["Rn"], st["big"])
    elif ph in ("lap3", "lap3_done"):
        draw_fixed(img, cam, RB, NB)
    else:
        draw_fixed(img, cam, RF, NF, k_frac=st["k_frac"], hub_a=st["hub"])
    # trace under the brass wheel, over the steel
    if st["trace"]:
        ta = st["trace_a"]
        gl = None
        if ph == "lap3_done":
            ta, gl = 1.0, ((t - T["B1"]) * .32) % 1
        elif ph == "lap1_done":
            gl = ((t - T["A1"]) * .45) % 1
        draw_trace(img, cam, st["trace"], ta, glint=gl)
    if ph == "change":
        draw_brass(img, cam, st["c"], st["psi"])
    else:
        draw_brass(img, cam, st["c"], st["psi"])
    hud(img, t, T, st)
    frame.state = (hud.shown, expected_count(t, T))
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who would say one."), 1418, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=44, px2=58, gap=68)
    Ty.put(img, "@805scorelab", SX, 1566, 26, 700, (150, 164, 178), "mm", tag="handle")
    return img


def display(t, T):
    shown_state, (ekey, exp) = frame.state
    if shown_state is None:                                   # counter not on screen (hook, fades)
        return []
    key, shown = shown_state
    return [("counter key", key, ekey), ("counter shown = model", shown, exp)]


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
def _tick(f=3400.0, g=.55):
    t = np.arange(int(.06 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + .6 * np.sin(2 * np.pi * f * 1.51 * t) * np.exp(-t * 220)
    x += S._bp(np.random.default_rng(int(f)).standard_normal(len(t)), 2500, 9000) * np.exp(-t * 400) * .5
    return S._norm(x, g)


def _chime(f, g=.5):
    return (S.glass(f, 1.8) * g / .5).astype(np.float32)


def _ratchet(dur):
    n = int(dur * S.SR)
    out = np.zeros(n, np.float32)
    k = _tick(2600, .35)
    for i in range(int(dur * 22)):
        j = int(i / 22 * S.SR)
        out[j:j + len(k)] += k[:max(0, n - j)] * (.5 + .5 * i / max(1, dur * 22))
    return out + S.stretch(dur, 160, 420)[:n] * .35


_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def events(T):
    ev = []
    reg("g_tick", lambda: _tick(3400, .5))
    reg("g_tick_b", lambda: _tick(4200, .32))
    for i, f in enumerate((1318.5, 1568.0, 1760.0, 2093.0, 2349.3)):
        reg(f"g_chime{i}", lambda f=f: _chime(f, .5))
    def low():
        g, d = S.glass(659.3, 2.4) * .9, S.thud() * .5
        g[:len(d)] += d
        return g.astype(np.float32)
    reg("g_low", low)
    # lap 1: a tick each time a tooth meshes (every 1/15 of the lap), a chime per completed turn
    for j in range(1, NF + 1):
        th = 2 * math.pi * j / NF
        tt = invert(lambda t: lap_theta(t, T["A0"], T["A1"], LAP1), th, T["A0"], T["A1"])
        ev.append(("g_tick", tt))
    ev += [("g_chime0", T["turn1"]), ("g_low", T["A1"])]
    ev.append((reg("g_unroll", lambda d=T["U1"] - T["U0"]: S.stretch(d, 420, 180)), T["U0"]))
    for j in range(1, NF + 1):                                # the straight rack: one tick per tooth rolled over
        s = PITCH * j
        tt = invert(lambda t: L * M.prog(t, T["S0"], T["S1"] - T["S0"], M.CONTROL), s, T["S0"], T["S1"])
        ev.append(("g_tick", tt))
    ev.append(("g_chime1", T["S1"]))
    ev.append((reg("g_curl", lambda d=T["K1"] - T["K0"]: _ratchet(d) * .7), T["K0"]))
    ev.append(("g_chime2", T["K1"]))
    ev.append(("swell_up", T["X0"] - .1))
    for j in range(1, NB + 1):
        th = 2 * math.pi * j / NB
        tt = invert(lambda t: lap_theta(t, T["B0"], T["B1"]), th, T["B0"], T["B1"])
        ev.append(("g_tick_b", tt))
    for i in range(4):
        th = 2 * math.pi * (i + 1) / 4
        tt = invert(lambda t: lap_theta(t, T["B0"], T["B1"]), th, T["B0"], T["B1"])
        ev.append((f"g_chime{min(4, i + 1)}" if i < 3 else "g_low", tt))
    ev.append(("outro_swell", T["cta"]))
    return ev


def invert(fn, target, t0, t1):
    lo, hi = t0, t1
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fn(mid) < target else (lo, mid)
    return hi


def end_at(T, tl):
    return tl[-1]["end"] + .5


def stills(T, end):
    return [0, .5, 1.5, T["A0"] + 1.0, T["turn1"], T["turn1"] + .6, T["A1"] + .3, T["U0"] + .4, T["S0"] + .2,
            (T["S0"] + T["S1"]) / 2, T["S1"] + .1, T["K0"] + .5, (T["K0"] + T["K1"]) / 2, T["K1"] - .3, T["K1"] + .3,
            T["X0"] + .5, T["B0"] + .8, (T["B0"] + T["B1"]) / 2, T["B1"] + .3, T["cta"] + .6, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["U0"], T["K1"] + .5, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at,
                              tests=lambda T: [(0, 2.5), (T["U0"] - .2, T["K1"] + .5)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
