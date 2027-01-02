"""805 Score Lab: four skaters chase each other (studio-chase-v1). Pillar B, geometry in motion.

Question: four skaters start at the corners of a 10 m square rink and each skates straight at the next one. How far
does each one skate? (The wrong guess on screen: "forever?")
Act 1 (signature): the skaters carve four spiral grooves into the ice from frame 0. The gaps between them are drawn as
taut lines: always a square, shrinking and turning. Right-angle marks at every skater show the reason: each moves at
right angles to her chaser's line, so her motion never lengthens the gap and every gap closes at full speed. HUD:
skated + gap = 10.00 m on every frame, with a split bar.
Meet: the four lights reach the centre together after exactly 10 m; a x100 loupe shows the spirals still turning.
Second, bigger reveal in a new representation: each groove lifts off the ice as a gold ribbon and uncurls (arc length
kept) from its own corner along the side toward the next corner: the four 10 m trails rebuild the square.

One authoritative model: build/studio/chase_model.py. Verified in docs/studio/verification/studio-chase-v1.md.
Environment: an outdoor ice rink at night seen from a drone: scratched blue-white ice, timber boards, string lights,
snow banks. All procedural.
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
import chase_model as CM  # noqa: E402

ID = "studio-chase-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 204, 96), (206, 216, 230)
ICE_HI = (226, 240, 250)
PX = 74.0                               # px per metre (the 10 m square is 740 px)
O = (540.0, 962.0)                      # rink centre on screen
COLS = [(240, 112, 96), (72, 200, 196), (168, 136, 236), (120, 196, 110)]
NAMES = ["coral", "teal", "violet", "green"]
PRE = 0.45                              # seconds of skating before frame 0

beats = [R.Beat(say="Four skaters each chase the next one. How far does each one skate?",
                show="Four skaters each *chase* the next one. *How far* does each one skate?"),
         R.Beat(say="Each moves at right angles to her chaser, so every gap closes at full speed.",
                show="Each moves at *right angles* to her chaser, so every gap closes at *full speed.*"),
         R.Beat(say="They circle the center forever, yet each skates exactly ten meters.",
                show="They circle the center *forever,* yet each skates exactly *10 meters.*", think=.3),
         R.Beat(say="Unroll the four trails, and they rebuild the square.",
                show="Unroll the four trails, and they *rebuild the square.*", think=.35),
         R.Beat(say="Send this to someone who guessed forever.",
                show="Send this to someone who guessed forever.")]


# ---------------------------------------------------------------- timing and the one clock
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["right"] = word_t(tl, 1, "right") - .1
    T["gap"] = word_t(tl, 1, "gap") - .1
    T["fore"] = word_t(tl, 2, "forever") - .05
    T["meet"] = word_t(tl, 2, "10") + .05
    T["loupe"] = T["meet"] + .1
    T["unroll"] = q[3] - .05
    T["built"] = T["unroll"] + .12 * 3 + 1.5
    T["cta"] = q[4]
    T["v"] = CM.S / (T["meet"] + PRE)          # constant skating speed, metres per film second
    return T


def skated(t, T):
    return min(CM.S, max(0.0, (t + PRE) * T["v"]))


def scr(p):
    return (O[0] + PX * p[0], O[1] - PX * p[1])


def lam(t, T, k):
    return M.prog(t, T["unroll"] + .12 * k, 1.5, M.NATURAL)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def rink():
    """drone view of the rink: scratched ice inside timber boards, snow banks and string lights outside"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    # outside: snow under night light, blue shadowed
    snow = np.array((150, 164, 190), np.float32)
    img[:] = snow * (.42 + .1 * _noise((H, W), 2, 30)[..., None] + .05 * _noise((H, W), 3, 3)[..., None])
    half = CM.S / 2 * PX + 46                     # ice runs 46 px past the start corners
    x0, x1, y0, y1 = O[0] - half, O[0] + half, O[1] - half, O[1] + half
    inside = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
    # ice: deep blue-grey with a floodlight pool, cloudy frozen texture
    lamp = np.exp(-((xx - 700) / 700) ** 2 - ((yy - 760) / 800) ** 2)
    ice = np.array((54, 86, 116), np.float32)[None, None] * (.75 + .55 * lamp[..., None])
    ice += (_noise((H, W), 5, 60) * 14 + _noise((H, W), 6, 12) * 7 + _noise((H, W), 7, 1.2) * 4)[..., None]
    img[inside] = ice[inside]
    img = np.clip(img, 0, 255).astype(np.uint8)
    # old skate scratches: faint long arcs
    rng = np.random.default_rng(805)
    lay = np.zeros_like(img)
    for _ in range(260):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.uniform(120, 900)
        a0 = rng.uniform(0, 360)
        span = rng.uniform(8, 40)
        c = int(rng.uniform(14, 34))
        cv2.ellipse(lay, (int(cx), int(cy)), (int(r), int(r * rng.uniform(.6, 1))), rng.uniform(0, 180), a0, a0 + span,
                    (c, c + 4, c + 8), 1, cv2.LINE_AA)
    m = inside[..., None]
    img = np.where(m, cv2.add(img, lay), img)
    # boards: timber frame with a cap rail
    for (a, b) in (((x0 - 34, y0 - 34), (x1 + 34, y0)), ((x0 - 34, y1), (x1 + 34, y1 + 34)),
                   ((x0 - 34, y0), (x0, y1)), ((x1, y0), (x1 + 34, y1))):
        cv2.rectangle(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (96, 66, 42), -1)
    wood = (_noise((H, W), 9, 2) * 14)[..., None]
    board = np.zeros((H, W), bool)
    board[int(y0 - 34):int(y1 + 34), int(x0 - 34):int(x1 + 34)] = True
    board &= ~inside
    f = img.astype(np.float32)
    f[board] += wood[board]
    img = np.clip(f, 0, 255).astype(np.uint8)
    for d in (0, 34):
        cv2.rectangle(img, (int(x0 - d), int(y0 - d)), (int(x1 + d), int(y1 + d)), (150, 112, 70), 2, cv2.LINE_AA)
    # inner shadow of the boards on the ice
    sh = np.zeros((H, W), np.float32)
    cv2.rectangle(sh, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, 26)
    sh = cv2.GaussianBlur(sh, (0, 0), 14)
    img = np.clip(img.astype(np.float32) * (1 - .35 * sh[..., None] * m), 0, 255).astype(np.uint8)
    # blue ice marking: a thin painted line 10 m square between the start corners (faint)
    return img


@functools.lru_cache(1)
def bulbs():
    """string lights along the boards: positions and colours"""
    half = CM.S / 2 * PX + 63
    pts = []
    rng = np.random.default_rng(12)
    warm = [(255, 208, 140), (255, 180, 110), (255, 226, 170)]
    for side in range(4):
        for i in range(19):
            u = -1 + 2 * (i + .5) / 19
            sag = 10 * math.sin(math.pi * ((i * 3) % 7) / 7)
            if side == 0:
                p = (O[0] + u * half, O[1] - half - sag)
            elif side == 1:
                p = (O[0] + u * half, O[1] + half + sag)
            elif side == 2:
                p = (O[0] - half - sag, O[1] + u * half)
            else:
                p = (O[0] + half + sag, O[1] + u * half)
            pts.append((p, warm[rng.integers(0, 3)], rng.uniform(0, 6.28)))
    return pts


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 940) / 1000) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def string_lights(img, light, t):
    for p, c, ph in bulbs():
        rx, ry = O[0] + (p[0] - O[0]) * .9, O[1] + (p[1] - O[1]) * .9     # soft reflection on the ice
        G.circle(light, (rx, ry), 10, tuple(int(x * .12) for x in c))
        k = .8 + .2 * math.sin(2.1 * t + ph)
        G.circle(img, p, 4.5, tuple(int(x * k) for x in c))
        G.circle(light, p, 16, tuple(int(x * .45 * k) for x in c))


# ---------------------------------------------------------------- objects
def groove(img, light, pts, col, w=3.0, a=1.0):
    """a trail carved in the ice: a bright scored line with a faint tint of the skater's colour"""
    if len(pts) < 2:
        return
    pts = np.asarray(pts, np.float32)
    lay = img.copy()
    G.polyline(lay, pts + 1.5, (30, 46, 64), w + 2)
    G.polyline(lay, pts, ICE_HI, w)
    G.polyline(lay, pts, tuple(int(.5 * c + .5 * ICE_HI[i]) for i, c in enumerate(col)), max(1.0, w - 2))
    img[:] = G.mix(img, lay, a)
    G.polyline(light, pts, tuple(int(c * .22 * a) for c in ICE_HI), w + 6)


def ribbon(img, light, pts, a=1.0, w=6.0, lift=0.0):
    if len(pts) < 2:
        return
    pts = np.asarray(pts, np.float32)
    if lift > 0:
        sh = img.copy()
        G.polyline(sh, pts + (10 * lift, 14 * lift), (14, 22, 34), w + 4)
        img[:] = G.mix(img, sh, .45 * a)
        pts = pts - (3 * lift, 5 * lift)
    lay = img.copy()
    G.polyline(lay, pts, (120, 84, 30), w + 3)
    G.polyline(lay, pts, GOLD, w)
    G.polyline(lay, pts - .8, (255, 236, 180), max(1.0, w - 4))
    img[:] = G.mix(img, lay, a)
    G.polyline(light, pts, tuple(int(c * .55 * a) for c in GOLD), w + 8)


def skater(img, light, p, h, col, t, k, size=1.0, a=1.0):
    """top view of a skater at screen p heading along unit h: shadow, blades, coat, arms, scarf, hat"""
    if a <= 0 or size <= 0:
        return
    lay = img.copy()
    hx, hy = h[0], -h[1]                          # screen heading
    nx, ny = -hy, hx                              # screen normal (to her left)
    sc = PX * size
    ph = 2 * math.pi * 1.6 * t + k * 1.7          # stroke phase
    sw = math.sin(ph)

    def P(f, s):                                  # f forward, s sideways, in metres
        return (p[0] + (hx * f + nx * s) * sc, p[1] + (hy * f + ny * s) * sc)
    # shadow, cast down-right by the floodlight
    sp = (p[0] + .16 * sc, p[1] + .22 * sc)
    cv2.ellipse(lay, (int(sp[0]), int(sp[1])), (int(.36 * sc), int(.22 * sc)),
                math.degrees(math.atan2(ny, nx)), 0, 360, (22, 34, 48), -1, cv2.LINE_AA)
    # blades: the pushing leg swings out behind
    for side, ext in ((1, max(0, sw)), (-1, max(0, -sw))):
        a0 = P(.18 - .32 * ext, side * (.1 + .14 * ext))
        a1 = P(-.16 - .32 * ext, side * (.1 + .2 * ext))
        G.line(lay, a0, a1, (214, 222, 232), 3)
        G.line(lay, P(.05 - .3 * ext, side * (.1 + .16 * ext)), P(0, side * .09), (40, 40, 52), 7)
    # scarf trailing behind
    tail = [P(-.02, .04), P(-.22, .07 + .04 * sw), P(-.42, .03 - .05 * sw)]
    G.polyline(lay, tail, col, 7)
    # arms swinging opposite the legs
    for side in (1, -1):
        s0 = P(0, side * .24)
        s1 = P(.16 * sw * side, side * .42)
        G.line(lay, s0, s1, (40, 44, 60), 9)
        G.circle(lay, s1, 5, (230, 196, 170))
    # coat
    ang = math.degrees(math.atan2(ny, nx))
    cv2.ellipse(lay, (int(p[0]), int(p[1])), (int(.27 * sc), int(.16 * sc)), ang, 0, 360, (44, 50, 70), -1, cv2.LINE_AA)
    cv2.ellipse(lay, (int(p[0]), int(p[1])), (int(.27 * sc), int(.16 * sc)), ang, 0, 360, col, 3, cv2.LINE_AA)
    # head with a knit hat and pom
    G.circle(lay, P(.03, 0), .11 * sc, col)
    G.circle(lay, P(.01, -.02), .06 * sc, tuple(min(255, int(c * 1.25)) for c in col))
    G.circle(lay, P(.03, 0), .035 * sc, (248, 244, 236))
    img[:] = G.mix(img, lay, a)
    G.circle(light, p, .5 * sc, tuple(int(c * .22 * a) for c in col))


def lightdot(img, light, p, col, r=9, a=1.0):
    if a <= 0:
        return
    lay = img.copy()
    G.circle(lay, p, r + 3, (30, 30, 40))
    G.circle(lay, p, r, col)
    G.circle(lay, p, r * .45, (255, 250, 240))
    img[:] = G.mix(img, lay, a)
    G.circle(light, p, r * 3, tuple(int(c * .6 * a) for c in col))


def arrow(img, p, d, L, col, w=4):
    q = (p[0] + d[0] * L, p[1] + d[1] * L)
    G.line(img, p, q, col, w)
    a = math.atan2(d[1], d[0])
    for s in (1, -1):
        G.line(img, q, (q[0] - 16 * math.cos(a + s * .45), q[1] - 16 * math.sin(a + s * .45)), col, w)


def gaps(img, light, t, T, P, s):
    """the taut square of gaps, right-angle marks and heading arrows (act 1)"""
    k = 1.0
    ko = 1 - M.prog(t, T["meet"] - .35, .3)
    if k * ko <= 0:
        return
    lay = img.copy()
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        hot = i == 0 and t >= T["gap"]
        G.dashed(lay, a, b, GOLD if hot else (232, 236, 240), 4 if hot else 3, 16, 10, 1.0)
    img[:] = G.mix(img, lay, .85 * k * ko)
    kr = M.prog(t, T["right"], .35) * ko
    if kr > 0:
        lay = img.copy()
        d = math.dist(P[0], P[1])
        m = min(40.0, d * .2)
        for i in range(4):
            c, prev, nxt = P[i], P[(i - 1) % 4], P[(i + 1) % 4]
            u = ((prev[0] - c[0]) / (math.dist(prev, c) or 1), (prev[1] - c[1]) / (math.dist(prev, c) or 1))
            v = ((nxt[0] - c[0]) / (math.dist(nxt, c) or 1), (nxt[1] - c[1]) / (math.dist(nxt, c) or 1))
            q1 = (c[0] + u[0] * m, c[1] + u[1] * m)
            q2 = (c[0] + (u[0] + v[0]) * m, c[1] + (u[1] + v[1]) * m)
            q3 = (c[0] + v[0] * m, c[1] + v[1] * m)
            G.polyline(lay, [q1, q2, q3], (20, 24, 30), 8)
            G.polyline(lay, [q1, q2, q3], IVORY, 4)
            arrow(lay, c, v, min(70.0, d * .4), COLS[i], 5)
        img[:] = G.mix(img, lay, kr)
    if t >= T["gap"]:
        a, b = P[0], P[1]
        kg = M.prog(t, T["gap"], .3) * ko * M.prog(CM.gap(s), .9, .5)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = (b[1] - a[1]), -(b[0] - a[0])
        nn = math.hypot(nx, ny) or 1
        Ty.put(img, f"gap {CM.gap(s):.2f} m", mx - nx / nn * 44, my - ny / nn * 44, 34, 900, GOLD, "mm", kg,
               tag="lblgap")


def replay(img, light, t, T):
    """after the square is rebuilt the four skaters set off again from the corners (the loop)"""
    t0 = T["built"] + .2
    if t < t0:
        return
    s2 = min(CM.S - 1e-3, (t - t0) * T["v"] * 1.6)
    ka = M.prog(t, t0, .3)
    for i in range(4):
        pts = [scr(q) for q in CM.path(i, s2)] + [scr(CM.pos(i, s2))]
        groove(img, light, pts, COLS[i], a=.85 * ka)
    for i in range(4):
        skater(img, light, scr(CM.pos(i, s2)), CM.heading(i, s2), COLS[i], t, i, size=1.35, a=ka)


def loupe(img, light, t, T):
    """a x100 magnifier on the centre after the meet: the four spirals keep turning"""
    k = M.prog(t, T["loupe"], .4, M.PRECISE)
    ko = 1 - M.prog(t, T["unroll"] - .1, .35)
    if k * ko <= 0:
        return
    c = (O[0] + 190, O[1] - 190)
    r = 150 * (.3 + .7 * k)
    lay = img.copy()
    G.line(lay, O, (c[0] - r * .7, c[1] + r * .7), IVORY, 2)
    G.circle(lay, O, 12, (255, 255, 255), 2)
    disc = np.zeros_like(img)
    disc[:] = (40, 66, 92)
    zpx = PX * 100 * (r / 150)
    for i in range(4):
        pts = [(c[0] + zpx * x, c[1] - zpx * y) for x, y in CM.path(i, CM.S - 1e-6, CM.S - 0.3, 500)]
        G.polyline(disc, pts, ICE_HI, 3)
        G.polyline(disc, pts, COLS[i], 1.5)
    mask = np.zeros(img.shape[:2], np.uint8)
    cv2.circle(mask, (int(c[0]), int(c[1])), int(r), 255, -1, cv2.LINE_AA)
    m = (mask.astype(np.float32) / 255)[..., None]
    lay = (lay * (1 - m) + disc * m).astype(np.uint8)
    G.ring(lay, c, r + 3, (30, 30, 36), 8)
    G.ring(lay, c, r, (214, 222, 232), 4)
    G.rrect(lay, (c[0] - 170, c[1] - r - 62, c[0] + 170, c[1] - r - 10), 18, (10, 14, 20))
    img[:] = G.mix(img, lay, k * ko)
    Ty.put(img, "x100: still turning", c[0], c[1] - r - 36, 34, 900, IVORY, "mm", k * ko, tag="lblloupe")


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    if t >= T["built"] - .3:
        return [("4 TRAILS = THE 4 SIDES", 60, GOLD), ("each trail is exactly one side: 10 m", 38, IVORY)], "built"
    if t >= T["unroll"]:
        return [("UNROLL THE TRAILS", 60, IVORY), ("each one keeps its length as it straightens", 36, GOLD)], "unroll"
    if t >= T["meet"]:
        return [("EACH SKATED EXACTLY 10 m", 60, GOLD), ("infinitely many turns, finite length", 38, IVORY)], "meet"
    if t >= T["right"]:
        return [("RIGHT ANGLES AT EVERY SKATER", 56, IVORY), ("so each gap closes at full skating speed", 38, GOLD)], "right"
    return [("HOW FAR DOES EACH SKATE?", 60, IVORY), ("your guess: forever?", 40, GOLD)], "q"


def hud(img, t, T, s):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    showbar = t < T["unroll"]
    lay = img.copy()
    G.rrect(lay, (70, 250, 954, 492 if showbar else 420), 28, (8, 12, 18))
    img[:] = G.mix(img, lay, .8)
    y = 300
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 30
    if showbar:
        g = CM.gap(s)
        txt = f"skated {s:.2f} m  +  gap {g:.2f} m  =  10.00 m"
        Ty.put(img, txt, SX, 422, _fit(txt, 36, 800, 860), 800, (200, 208, 218), "mm", tag="rule")
        x0, x1, yb = 130.0, 894.0, 461
        xs = x0 + (x1 - x0) * s / CM.S
        G.rrect(img, (x0, yb - 9, x1, yb + 9), 9, (226, 232, 240))
        if xs > x0 + 2:
            G.rrect(img, (x0, yb - 9, xs, yb + 9), 9, GOLD)
    hud.state = (rows, key, s)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = rink().copy()
    light = np.zeros_like(img)
    string_lights(img, light, t)
    s = skated(t, T)
    P = [scr(CM.pos(i, s)) for i in range(4)]
    # faint painted start square, the reference the finale fills
    kref = .35 + .4 * M.prog(t, T["unroll"], .5)
    lay = img.copy()
    c = [scr(CM.pos(i, 0)) for i in range(4)]
    G.polyline(lay, c, (150, 190, 226), 2, closed=True)
    img[:] = G.mix(img, lay, kref)
    for i in range(4):
        G.circle(img, c[i], 6, (150, 190, 226))
    # grooves (act 1) and ribbons (act 2)
    for i in range(4):
        li = lam(t, T, i)
        if li <= 0:
            pre = [scr(CM.pos(i, 0))]
            pts = pre + [scr(q) for q in CM.path(i, s)] + [P[i]]
            groove(img, light, pts, COLS[i])
        else:
            groove(img, light, [scr(q) for q in CM.path(i, CM.S - 1e-6)], COLS[i], a=max(0.0, 1 - 3 * li) * .6)
            pts = [scr(q) for q in CM.uncurl(i, li)]
            lift = math.sin(math.pi * li)
            ribbon(img, light, pts, a=min(1.0, li * 6), lift=lift)
    # skaters shrink into their lights as the square closes; lights pulse at the meet and fade as the trails lift
    gp = CM.gap(s)
    fig = M.prog(-gp, -1.6, .9)                   # 0 while the gap > 1.6 m, 1 once it is under 0.7 m
    kmeet = M.pulse(t, T["meet"], .5)
    kout = 1 - M.prog(t, T["unroll"], .4)
    for i in range(4):
        h = CM.heading(i, min(s, CM.S - 1e-3))
        skater(img, light, P[i], h, COLS[i], t, i, size=1.35 - .8 * fig, a=1 - fig)
        lightdot(img, light, P[i], COLS[i], 9 + 6 * kmeet, a=fig * kout)
    gaps(img, light, t, T, P, s)
    replay(img, light, t, T)
    if t >= T["meet"] and t < T["unroll"] + .4:
        G.circle(light, O, 28 * (1 + kmeet), tuple(int(c * .4 * kout) for c in GOLD))
    loupe(img, light, t, T)
    # side labels once the square is rebuilt
    kb = M.prog(t, T["built"] - .3, .35)
    if kb > 0:
        half = CM.S / 2 * PX
        for j, (x, y) in enumerate(((O[0], O[1] + half + 0), (O[0] + half, O[1]), (O[0], O[1] - half), (O[0] - half, O[1]))):
            dx, dy = ((0, -40), (-66, 0), (0, 40), (66, 0))[j]
            Ty.put(img, "10 m", x + dx, y + dy, 38, 900, GOLD, "mm", kb, tag=f"side{j}")
        per = (t - T["built"]) * .45 % 1.0           # a glint running round the four gold sides
        for g in range(4):
            u = (per + g / 4) % 1.0
            side, f = int(u * 4), (u * 4) % 1.0
            a, b = scr(CM.pos(side, 0)), scr(CM.pos((side + 1) % 4, 0))
            q = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            G.circle(light, q, 26, tuple(int(c * .8 * kb) for c in GOLD))
            G.circle(img, q, 5, (255, 246, 214))
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    kz = M.prog(t, T["built"] - .2, T["end"] - T["built"] + .2, M.NATURAL)
    if kz > 0:                                    # a slow drone push-in over the rebuilt square
        img = G.camera(img, 1 + .035 * kz, O[0], O[1] - 20 * kz)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (8, 10, 14))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T, s)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed forever."), 1462, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key, s = getattr(hud, "state", ([], "", 0.0))
    if t < T["unroll"]:
        sm = skated(t, T)
        out.append(("skated = model", f"{s:.2f}", f"{sm:.2f}"))
        P = [CM.pos(i, sm) for i in range(4)]
        out.append(("gap drawn = 10 - skated", f"{math.dist(P[0], P[1]):.2f}", f"{CM.S - sm:.2f}"))
    if key == "built":
        for i in range(4):
            e = CM.uncurl(i, 1.0)[-1]
            out.append((f"trail {i} ends at next corner", f"{math.dist(e, CM.pos((i + 1) % 4, 0)):.3f}", "0.000"))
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


def _skate(dur, g=.16):
    """blades on ice: rhythmic scrapes (1.6 strokes a second each, four skaters) over a soft hiss"""
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(5)
    hiss = S._bp(rng.standard_normal(len(t)), 2500, 9000) * .25
    scr_ = S._bp(rng.standard_normal(len(t)), 900, 5000)
    env = np.zeros(len(t))
    for k in range(4):
        ph = (1.6 * t + k * 1.7 / (2 * np.pi)) % 1.0
        env += np.exp(-ph * 7) * .5
    x = hiss + scr_ * env
    e = np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .3)
    return S._norm(x * e, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    reg("ch_skate", lambda: _skate(T["meet"] + .1))
    ev.append(("ch_skate", 0.0))
    reg("ch_tk", lambda: _tick(1046.5, .2))
    ev.append(("ch_tk", T["right"] + .05))
    reg("ch_tk2", lambda: _tick(784.0, .18))
    ev.append(("ch_tk2", T["gap"] + .05))
    reg("ch_thud", lambda: (S.thud() * .6).astype(np.float32))
    reg("ch_glass", lambda: (S.glass(1568.0, 1.4) * .3).astype(np.float32))
    ev += [("ch_thud", T["meet"]), ("ch_glass", T["meet"] + .02)]
    reg("ch_lens", lambda: _tick(1318.5, .16, .4, 10))
    ev.append(("ch_lens", T["loupe"] + .2))
    reg("ch_sw", lambda: _whoosh(.7, .22, 250, 2600))
    ev.append(("ch_sw", T["unroll"]))
    scale = [523.3, 587.3, 659.3, 784.0]
    for k in range(4):
        reg(f"ch_p{k}", lambda k=k: (S.pluck(scale[k], .9) * .35).astype(np.float32))
        ev.append((f"ch_p{k}", T["unroll"] + .12 * k + 1.45))
    reg("ch_shim", lambda: (S.glass(2093.0, 1.6) * .22).astype(np.float32))
    ev += [("ch_shim", T["built"] - .25), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.4)


def stills(T, end):
    q = T["q"]
    return [0, .5, 1.5, 2.6, q[1] - .2, T["right"] + .3, T["gap"] + .3, q[2], T["fore"] + .3, T["meet"] - .4,
            T["meet"] - .1, T["meet"] + .2, T["loupe"] + .5, T["unroll"] + .3, T["unroll"] + .8, T["unroll"] + 1.3,
            T["built"], T["cta"] + .3, T["cta"] + 1.2, end - .05]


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
                              dips=lambda T: [(T["meet"], T["meet"] + .8, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8221,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
