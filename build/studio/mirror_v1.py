"""805 Score Lab: The Laser in the Mirror Box (studio-mirror-v1). Pillar E, mathematics of the physical world.

Question: a laser enters a 3 x 5 box with mirror walls at its bottom-left corner, at 45 degrees. Which open corner
does it escape from: A, B or C?
Act 1 (counted objects in motion): the beam zigzags; every bounce flashes and ticks the counter; the unit squares it
crosses light up (15 of 15, each once); it leaves through B after 6 bounces.
Signature (the mathematics is the spectacle): every mirror is a window onto a flipped copy of the box. The copies flip
out one wall at a time, like pages turning on the mirror's hinge, carrying the rest of the beam with them, until the
zigzag is one straight 45-degree line through 7 copies; the other 8 copies flip in to complete a 15 x 15 square.
Second, bigger reveal in a new representation (arithmetic): a pulse runs the straight line, each wall it crosses
flashes (4 side walls + 2 top walls = 6 bounces), the rulers tick 3, 6, 9, 12, 15 and 5, 10, 15: the first corner is
15 = lcm(3, 5), 5 copies across and 3 up, both odd, so the far corner. Under the CTA the square folds back into the box,
the lid slides down to make a 3 x 4 box and a second beam leaves through A (12: 4 across, even).

One authoritative model: build/studio/mirror_model.py. Drawing, counters, HUD and sound read the same state; display()
checks every frame that each counter equals the events drawn. Verified in docs/studio/verification/studio-mirror-v1.md.
Environment: a darkened optics lab: black anodised breadboard with its tapped-hole grid, smoked-glass floor tiles,
chrome mirror walls with bevelled edges, a ruby laser head, haze that makes the beam visible. All procedural.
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
import mirror_model as MM  # noqa: E402

ID = "studio-mirror-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT, ROSE, CYAN = (246, 240, 228), (246, 196, 92), (214, 214, 220), (255, 110, 96), (120, 220, 255)
RED, CORE = (255, 46, 34), (255, 236, 226)
A, B, NN = MM.A, MM.B, MM.N
WALLS, ROOMS = MM.WALLS, MM.ROOMS
U0, CY = 176.0, 905.0
RW, RH = 760.0, 880.0
S_STOP = 11.4                   # act 1 stops after 5 bounces: the exit is shown only by the straight line

# rooms off the beam's path: (room, parent room, axis, wall coordinate, wave)
OFF = [((2, 0), (2, 1), "H", 5, 0), ((3, 0), (3, 1), "H", 5, 0), ((4, 1), (4, 2), "H", 10, 0),
       ((0, 1), (1, 1), "V", 3, 0), ((1, 2), (1, 1), "H", 10, 0), ((2, 2), (2, 1), "H", 10, 0),
       ((4, 0), (4, 1), "H", 5, 1), ((0, 2), (0, 1), "H", 10, 1)]
assert len(set(ROOMS) | {o[0] for o in OFF}) == 15
ENTRY = [0] + [s for s, _, _ in WALLS]
EXIT = [s for s, _, _ in WALLS] + [NN]


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="A laser hits a mirror box at a forty-five degree angle. Which corner?",
                show="A laser hits a mirror box at a *45 degree* angle. Which *corner?*"),
         R.Beat(say="Every mirror shows a flipped copy of the box.",
                show="Every mirror shows a *flipped copy* of the box."),
         R.Beat(say="Unfold them, and the path is one straight line.",
                show="Unfold them, and the path is *one straight line.*"),
         R.Beat(say="First corner at fifteen: five boxes across, three up. Both odd: the far corner.",
                show="First corner at *15:* *5 boxes* across, *3 up.* Both *odd:* the *far corner.*"),
         R.Beat(say="Send this to someone who would pick the wrong corner.",
                show="Send this to someone who would pick the wrong corner.")]

FL = .5                         # one flip


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["fire"] = .45
    T["exit"] = max(T["fire"] + 2.3, min(T["fire"] + 3.6, word_t(tl, 1, "flipped") - 1.15))   # stops after 5 bounces
    T["uf0"] = max(T["exit"] + .5, word_t(tl, 1, "flipped") - .15)
    T["fs"] = max(.34, min(.6, (word_t(tl, 2, "one") - T["uf0"] - FL) / 5))
    T["uf1"] = T["uf0"] + 5 * T["fs"] + FL
    T["ex0"] = T["uf1"] + .02
    T["ex1"] = T["ex0"] + .3 + .35
    T["p1"] = max(word_t(tl, 3, "15") + .05, T["ex1"] + 1.2)
    T["p0"] = T["p1"] - 1.2
    T["across"] = max(word_t(tl, 3, "5") - .05, T["p1"] + .3)
    T["up"] = max(word_t(tl, 3, "3") - .05, T["across"] + .65)
    T["odd"] = max(word_t(tl, 3, "odd") - .05, T["up"] + .45)
    T["cta"] = q[4]
    T["rf0"] = max(T["cta"] + .05, T["odd"] + .6)
    T["rf1"] = T["rf0"] + .5
    T["r0"] = T["rf1"] + .02                    # back in the real box the beam finishes its run, out through B
    T["r1"] = T["r0"] + .5
    T["lid"] = T["r1"] + .55                    # the old path fades first, then the lid slides
    T["f2"] = T["lid"] + .3
    T["h2"] = T["f2"] + .8                      # the second beam stops after its last bounce: A, B or C?
    T["g2"] = T["h2"] + .9
    T["x2"] = T["g2"] + .3
    assert T["uf0"] > T["exit"] + .4 and T["p0"] >= T["ex1"] - .01 and T["rf0"] > T["p1"] + .5, T
    return T


# ---------------------------------------------------------------- unfolding state
def wall_u(i, t, T):
    """progress of unfolding wall i (1-based): 0 folded, 1 open"""
    if t >= T["rf0"]:
        f = 6 * (1 - M.prog(t, T["rf0"] + .2, T["rf1"] - T["rf0"] - .2, M.CONTROL))
        return min(1.0, max(0.0, f - (i - 1)))
    return M.prog(t, T["uf0"] + (i - 1) * T["fs"], FL, M.CONTROL)


def off_u(wave, t, T):
    if t >= T["rf0"]:
        return 1 - M.prog(t, T["rf0"], .22, M.CONTROL)
    return M.prog(t, T["ex0"] + wave * .3, .35, M.CONTROL)


def compose(m, t, T):
    """affine map (ax, bx, ay, by) of path room m: x' = ax x + bx"""
    ax, bx, ay, by = 1.0, 0.0, 1.0, 0.0
    for i in range(m, 0, -1):                     # R_m' first, R_1' last
        s, kind, c = WALLS[i - 1]
        k = -math.cos(math.pi * wall_u(i, t, T))
        if kind == "V":
            ax, bx = k * ax, k * bx + c * (1 - k)
        else:
            ay, by = k * ay, k * by + c * (1 - k)
    return ax, bx, ay, by


def room_maps(t, T):
    """[(room, (ax, bx, ay, by), flip progress or None, is_path)]"""
    out = {}
    for m, rm in enumerate(ROOMS):
        out[rm] = (compose(m, t, T), wall_u(m, t, T) if m else 1.0, True, m)
    for rm, par, axis, c, wave in OFF:
        u = off_u(wave, t, T)
        if u <= .001 or par not in out:
            continue
        ax, bx, ay, by = out[par][0]
        k = -math.cos(math.pi * u)
        if axis == "V":                            # reflect about x = c first, then the parent's map
            mx = (k, c * (1 - k))
            amap = (ax * mx[0], ax * mx[1] + bx, ay, by)
        else:
            my = (k, c * (1 - k))
            amap = (ax, bx, ay * my[0], ay * my[1] + by)
        out[rm] = (amap, u, False, None)
    return out


def rect_of(rm, amap):
    c, r = rm
    ax, bx, ay, by = amap
    xs = sorted((ax * A * c + bx, ax * A * (c + 1) + bx))
    ys = sorted((ay * B * r + by, ay * B * (r + 1) + by))
    return xs[0], ys[0], xs[1], ys[1]


def stage_bbox(k):
    xs = [A * c for c, r in ROOMS[:k + 1]] + [A * (c + 1) for c, r in ROOMS[:k + 1]]
    ys = [B * r for c, r in ROOMS[:k + 1]] + [B * (r + 1) for c, r in ROOMS[:k + 1]]
    return min(xs), min(ys), max(xs), max(ys)


def fit(bb):
    x0, y0, x1, y1 = bb
    U = min(RW / (x1 - x0), RH / (y1 - y0), U0)
    return U, (x0 + x1) / 2, (y0 + y1) / 2


def cam(t, T):
    """(U, px, py): world point (px, py) sits at (540, CY); a slow push-in while the viewer is asked to guess"""
    U, px, py = cam0(t, T)
    z = 1 + .04 * M.prog(t, T["exit"], T["uf0"] - T["exit"], M.NATURAL) * (1 - M.prog(t, T["uf0"], .4))
    z += .06 * M.prog(t, T["h2"], T["g2"] - T["h2"], M.NATURAL) * (1 - M.prog(t, T["g2"], .3))
    return U * z, px, py


def cam0(t, T):
    if t >= T["lid"]:
        hgt = B - (B - MM.B2) * M.prog(t, T["lid"], .3, M.CONTROL)
        U, px, py = fit((0, 0, A, hgt))
        return U, px, py
    if T["p1"] <= t < T["rf0"]:
        U, px, py = fit(stage_bbox(6))
        k = M.prog(t, T["p1"], T["rf0"] - T["p1"], M.NATURAL) * (1 - M.prog(t, T["rf0"] - .3, .3))
        return U * (1 + .03 * k), px, py
    if t >= T["rf0"]:
        f = 6 * (1 - M.prog(t, T["rf0"] + .2, T["rf1"] - T["rf0"] - .2, M.CONTROL))
    else:
        f = sum(M.prog(t, T["uf0"] + i * T["fs"], FL, M.NATURAL) for i in range(6))
    k = min(5, int(f))
    u = f - k
    (U1, x1, y1), (U2, x2, y2) = fit(stage_bbox(k)), fit(stage_bbox(k + 1))
    e = u * u * (3 - 2 * u)
    U = math.exp(math.log(U1) + (math.log(U2) - math.log(U1)) * e)
    return U, x1 + (x2 - x1) * e, y1 + (y2 - y1) * e


def scr(p, C):
    U, px, py = C
    return 540 + U * (p[0] - px), CY - U * (p[1] - py)


# ---------------------------------------------------------------- beam state
def head_s(t, T):
    """unfolded beam head (0..15) in acts 1-4"""
    if t >= T["rf0"]:
        return S_STOP + (NN - S_STOP) * M.prog(t, T["r0"], T["r1"] - T["r0"], None)
    if t >= T["p0"]:
        return max(S_STOP, pulse_s(t, T))
    return S_STOP * M.prog(t, T["fire"], T["exit"] - T["fire"], None)


def bounces(t, T):
    s = head_s(t, T)
    return sum(1 for w in WALLS if s >= w[0])


def squares(t, T):
    s = head_s(t, T)
    return min(NN, int(s + 1e-9))


def pulse_s(t, T):
    return NN * M.prog(t, T["p0"], T["p1"] - T["p0"], M.NATURAL)


def walls_crossed(t, T):
    if t < T["p0"]:
        return 0
    s = pulse_s(t, T)
    return sum(1 for w in WALLS if s >= w[0])


def head2(t, T):
    n2 = MM.lcm(MM.A2, MM.B2)
    if t < T["g2"]:
        return S2_STOP * M.prog(t, T["f2"], T["h2"] - T["f2"], None)
    return S2_STOP + (n2 - S2_STOP) * M.prog(t, T["g2"], T["x2"] - T["g2"], None)


S2_STOP = 9.6


def t_at2(s, T):
    if s <= S2_STOP:
        return T["f2"] + (T["h2"] - T["f2"]) * s / S2_STOP
    return T["g2"] + (T["x2"] - T["g2"]) * (s - S2_STOP) / (12 - S2_STOP)


def folded_poly(a, b, s_to):
    pts = [(0.0, 0.0)]
    for s, _, _ in MM.walls(a, b):
        if s >= s_to:
            break
        pts.append(MM.folded_point(s, a, b))
    pts.append(MM.folded_point(s_to, a, b))
    return pts


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def lab():
    """black anodised breadboard with tapped holes, a warm practical light far off, haze"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array((20, 22, 27), np.float32)
    img *= (1 + .05 * _noise((H, W), 4, 1.2))[..., None]                 # bead-blasted anodising
    brushed = _noise((H, W // 8), 5, 0.8)
    img += cv2.resize(brushed, (W, H))[..., None] * 3
    pitch = 54
    gx, gy = (xx - 27) % pitch - pitch / 2, (yy - 20) % pitch - pitch / 2
    d = np.hypot(gx, gy)
    hole = np.clip((7.5 - d) / 1.2, 0, 1)
    rim = np.clip(1 - np.abs(d - 8.6) / 1.4, 0, 1) * np.clip(-(gx + gy) / 10, 0, 1)
    img *= (1 - .75 * hole)[..., None]
    img += (rim * 20)[..., None]
    # warm lamp far off at the top left, a cool monitor glow at the right
    lamp = np.exp(-(((xx - 120) / 520) ** 2 + ((yy - 120) / 420) ** 2))
    mon = np.exp(-(((xx - 1080) / 380) ** 2 + ((yy - 1500) / 600) ** 2))
    img += lamp[..., None] * np.array((60, 40, 22), np.float32)
    img += mon[..., None] * np.array((8, 22, 34), np.float32)
    vig = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 900) / 1050) ** 2, .35, 1)
    img *= vig[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def haze():
    h = _noise((H // 4, W // 4), 9, 9) * .5 + _noise((H // 4, W // 4), 10, 3) * .5
    h = cv2.resize(h, (W, H))
    return (0.65 + 0.35 * h).astype(np.float32)


FLOOR, FLOOR_M = (24, 30, 40), (30, 36, 54)


def draw_room(img, light, rm, rect, C, flip, is_main, alpha=1.0):
    x0, y0, x1, y1 = rect
    p0, p1 = scr((x0, y1), C), scr((x1, y0), C)
    X0, Y0, X1, Y1 = p0[0], p0[1], p1[0], p1[1]
    wdt = X1 - X0
    full_w = C[0] * A
    full_h = C[0] * B
    face = min(1.0, max(.02, (X1 - X0) / full_w)) * min(1.0, max(.02, (Y1 - Y0) / full_h))
    mirrored = (rm[0] + rm[1]) % 2 == 1
    base = np.array(FLOOR_M if mirrored else FLOOR, np.float32) * (.5 + .5 * face)
    if flip is not None and 0 < flip < 1:          # mid-flip: the copy catches the light like a turning pane
        sheen = math.sin(math.pi * flip) ** 2
        base = base + np.array((40, 46, 60), np.float32) * sheen
    col = tuple(int(v) for v in np.clip(base, 0, 255))
    lay = img if alpha >= 1 else img.copy()
    G.rrect(lay, (X0, Y0, X1, Y1), 2, col)
    if wdt > 6 and Y1 - Y0 > 6:
        U = C[0]
        gl = tuple(int(v * (.6 + .4 * face)) for v in (58, 66, 82))
        for i in range(1, A):
            gx = X0 + (X1 - X0) * i / A
            G.line(lay, (gx, Y0), (gx, Y1), gl, 1)
        for j in range(1, B):
            gy = Y0 + (Y1 - Y0) * j / B
            G.line(lay, (X0, gy), (X1, gy), gl, 1)
        # smoked-glass sheen
        if U > 90:
            G.line(lay, (X0 + 10, Y0 + 10), (X0 + 10 + (X1 - X0) * .25, Y0 + 10), (60, 68, 86), 2)
    mir = (170, 178, 192) if not is_main else (214, 220, 232)
    w = 2 if not is_main else max(4, int(round(12 * C[0] / U0)))
    G.polyline(lay, [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], mir, w, closed=True)
    if is_main and w >= 6:
        G.polyline(lay, [(X0 - w / 2 + 1, Y0 - w / 2 + 1), (X1 + w / 2 - 1, Y0 - w / 2 + 1)], (250, 252, 255), 2)
        G.polyline(lay, [(X0 - w / 2 + 1, Y1 + w / 2 - 1), (X1 + w / 2 - 1, Y1 + w / 2 - 1)], (96, 100, 112), 2)
    if alpha < 1:
        img[:] = G.mix(img, lay, alpha)


def lit_cells(img, light, rm, amap, C, s_head, alpha=1.0):
    """unit squares of this copy that the beam has crossed (cell i of the unfolded diagonal lies in room (i//A, i//B))"""
    ax, bx, ay, by = amap
    for i in range(NN):
        if (i // A, i // B) != rm or s_head < i + 1 - 1e-9:
            continue
        xs = sorted((ax * i + bx, ax * (i + 1) + bx))
        ys = sorted((ay * i + by, ay * (i + 1) + by))
        p0, p1 = scr((xs[0], ys[1]), C), scr((xs[1], ys[0]), C)
        if p1[0] - p0[0] < 2:
            continue
        lay = img.copy()
        G.rrect(lay, (p0[0] + 2, p0[1] + 2, p1[0] - 2, p1[1] - 2), 3, (150, 40, 34))
        img[:] = G.mix(img, lay, .32 * alpha)


def beam_room(img, light, m, amap, C, s_lo, s_hi, alpha=1.0, w=4, la=None):
    a, b = max(ENTRY[m], s_lo), min(EXIT[m], s_hi)
    if b <= a:
        return
    ax, bx, ay, by = amap
    p0 = scr((ax * a + bx, ay * a + by), C)
    p1 = scr((ax * b + bx, ay * b + by), C)
    G.line(light, p0, p1, tuple(int(v * (alpha if la is None else la)) for v in RED), w * 3.2)
    G.line(img, p0, p1, tuple(int(v * alpha) for v in CORE), w)


def photons(light, pts, t, alpha=1.0, step=60.0):
    """bright motes travelling along the beam (it is never still)"""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(L)
    if tot < 1:
        return
    off = (t * 900) % step
    d = off
    while d < tot:
        acc = 0
        for i, l in enumerate(L):
            if acc + l >= d:
                k = (d - acc) / max(l, 1e-6)
                x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k
                y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
                G.circle(light, (x, y), 5, tuple(int(v * alpha) for v in (255, 170, 150)))
                break
            acc += l
        d += step


def emitter(img, light, C, t, T):
    U = C[0]
    sc = max(.42, U / U0)
    x, y = scr((0, 0), C)
    d = 70 * sc
    cx, cy = x - d * .72, y + d * .72
    ang = math.radians(45)
    L, Wd = 92 * sc, 40 * sc
    ux, uy = math.cos(ang), -math.sin(ang)
    nx, ny = -uy, ux
    pts = [(cx - ux * L / 2 + nx * Wd / 2, cy - uy * L / 2 + ny * Wd / 2), (cx + ux * L / 2 + nx * Wd / 2, cy + uy * L / 2 + ny * Wd / 2),
           (cx + ux * L / 2 - nx * Wd / 2, cy + uy * L / 2 - ny * Wd / 2), (cx - ux * L / 2 - nx * Wd / 2, cy - uy * L / 2 - ny * Wd / 2)]
    G.poly(img, pts, (34, 36, 42))
    G.polyline(img, pts, (120, 124, 136), max(1, 2 * sc), closed=True)
    for f in (.15, .3):
        a = (cx + ux * L * (f - .5), cy + uy * L * (f - .5))
        G.line(img, (a[0] + nx * Wd / 2, a[1] + ny * Wd / 2), (a[0] - nx * Wd / 2, a[1] - ny * Wd / 2), (90, 94, 104), max(1, 2 * sc))
    tip = (cx + ux * L / 2, cy + uy * L / 2)
    G.circle(img, tip, 9 * sc, (150, 20, 18))
    ch = .5 + .5 * math.sin(t * 9) if t < T["fire"] else 1.0
    G.circle(light, tip, 16 * sc, tuple(int(v * (.35 + .4 * ch)) for v in RED))
    if t < T["fire"]:
        G.line(light, tip, (x, y), tuple(int(v * .4 * (t / T["fire"])) for v in RED), 3)
    else:
        G.line(light, tip, (x, y), tuple(int(v * .8) for v in RED), 10)
        G.line(img, tip, (x, y), CORE, 3)


def corner_ports(img, light, C, hgt, t, T, lab_alpha=1.0):
    U = C[0]
    r = max(6, 15 * U / U0)
    for (px, py) in ((0, 0), (0, hgt), (A, hgt), (A, 0)):
        x, y = scr((px, py), C)
        G.circle(img, (x, y), r + 3, (130, 136, 150))
        G.circle(img, (x, y), r, (6, 6, 8))
    if lab_alpha <= .01:
        return
    win = (T["p1"] <= t < T["lid"])
    for name, (px, py), dx, dy in (("A", (0, hgt), -36, -22), ("B", (A, hgt), 36, -22), ("C", (A, 0), 34, 34)):
        x, y = scr((px, py), C)
        hot = (name == "B" and win) or (name == "A" and t >= T["x2"])
        col = GOLD if hot else LIGHT
        sc = 1.0 + (.25 * M.pulse(t, T["r1"], .5) if name == "B" else 0) + (.25 * M.pulse(t, T["x2"], .5) if name == "A" else 0)
        Ty.put(img, name, x + dx, y + dy, 44, 900, col, "mm", lab_alpha, sc, tag=f"port{name}")


def burst(light, p, t, t0, col=GOLD, n=14, r0=20, r1=150):
    k = M.prog(t, t0, .6, M.PRECISE)
    if k <= 0 or k >= 1:
        return
    a = 1 - k
    for i in range(n):
        ang = 2 * math.pi * i / n + .3
        ra, rb = r0 + (r1 - r0) * k * .4, r0 + (r1 - r0) * k
        G.line(light, (p[0] + ra * math.cos(ang), p[1] + ra * math.sin(ang)),
               (p[0] + rb * math.cos(ang), p[1] + rb * math.sin(ang)), tuple(int(v * a) for v in col), 4)
    G.circle(light, p, 30 + 40 * k, tuple(int(v * .5 * a) for v in col), 3)


# ---------------------------------------------------------------- HUD
def hud_rows(t, T):
    if t < T["fire"] + .25:
        return [("WHICH CORNER: A, B OR C?", 54, GOLD, 900), ("laser at 45 degrees, mirror walls", 38, LIGHT, 800)], "q"
    if t < T["exit"]:
        n, c = bounces(t, T), squares(t, T)
        return [(f"BOUNCES: {n}", 60, IVORY, 900), (f"squares crossed: {c} of 15", 38, LIGHT, 800)], "b"
    if t < T["uf0"]:
        return [("WHERE WILL IT LEAVE?", 56, GOLD, 900), (f"{bounces(t, T)} bounces so far: A, B or C?", 38, LIGHT, 800)], "x"
    if t < T["uf1"]:
        n = sum(1 for i in range(1, 7) if wall_u(i, t, T) >= 1)
        return [("UNFOLD THE MIRRORS", 58, GOLD, 900), (f"mirrors unfolded: {n} of 6", 38, LIGHT, 800)], "u"
    if t < T["p0"]:
        return [("ONE STRAIGHT LINE", 60, GOLD, 900), ("45 degrees through flipped copies", 38, LIGHT, 800)], "s"
    if t < T["p1"]:
        n = walls_crossed(t, T)
        return [(f"WALLS CROSSED: {n}", 58, IVORY, 900), ("each wall crossed is one bounce", 38, LIGHT, 800)], "w"
    if t < T["across"]:
        return [("FIRST CORNER AT 15", 60, GOLD, 900), ("4 vertical + 2 horizontal = 6 bounces", 36, LIGHT, 800)], "c"
    if t < T["odd"]:
        return [("15 = LCM(3, 5)", 60, GOLD, 900), ("5 boxes across, 3 boxes up", 38, LIGHT, 800)], "l"
    if t < T["rf1"]:
        return [("5 AND 3 ARE ODD", 60, GOLD, 900), ("odd across, odd up: the far corner, B", 38, LIGHT, 800)], "o"
    if t < T["lid"]:
        return [("OUT THROUGH B", 60, GOLD, 900), (f"{bounces(t, T)} bounces, {squares(t, T)} of 15 squares crossed", 36, LIGHT, 800)], "r"
    if t < T["h2"]:
        return [("NOW A 3 x 4 BOX", 58, GOLD, 900), ("same laser, same 45 degrees", 38, LIGHT, 800)], "n"
    if t < T["x2"]:
        return [("A, B OR C?", 60, GOLD, 900), ("12 = LCM(3, 4): 4 across, 3 up", 38, LIGHT, 800)], "n2"
    return [("3 x 4 BOX: CORNER A", 58, GOLD, 900), ("4 across even: left. 3 up odd: top", 36, LIGHT, 800)], "a"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 404), 28, (12, 12, 16))
    img[:] = G.mix(img, lay, .84)
    y = 308
    for i, (s, px, col, wt) in enumerate(rows):
        Ty.put(img, s, SX, y + 10 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 32
    hud.state = rows


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1506, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = lab().copy()
    light = np.zeros((H, W, 3), np.uint8)
    C = cam(t, T)
    U = C[0]
    act5 = t >= T["lid"]
    hgt = B - (B - MM.B2) * M.prog(t, T["lid"], .3, M.CONTROL) if act5 else B
    if not act5:
        maps = room_maps(t, T)
        # order: path rooms whose map is settled first, the room mid-flip (and everything folded onto it) last
        flipping = [m for m in range(1, 7) if 0 < wall_u(m, t, T) < 1]
        top = flipping[0] if flipping else 99
        sh = head_s(t, T)
        beam_alpha = 1 - M.prog(t, T["r1"] + .28, .25)
        ext = [(rm, v) for rm, v in maps.items() if not v[2]]
        for rm, (amap, u, _, _) in ext:
            draw_room(img, light, rm, rect_of(rm, amap), C, u, False)
        for m, rm in enumerate(ROOMS):
            if m > top:
                break
            amap, u, _, _ = maps[rm]
            if m == top:
                # the copy lifts as it turns: a soft shadow under it
                x0, y0, x1, y1 = rect_of(rm, amap)
                lift = math.sin(math.pi * u)
                if lift > .05:
                    p0, p1 = scr((x0, y1), C), scr((x1, y0), C)
                    sh_ = img.copy()
                    G.rrect(sh_, (p0[0] + 14 * lift, p0[1] + 18 * lift, p1[0] + 14 * lift, p1[1] + 18 * lift), 4, (0, 0, 0))
                    img[:] = G.mix(img, sh_, .45 * lift)
            if m == top:
                for mm in range(top):
                    lit_cells(img, light, ROOMS[mm], maps[ROOMS[mm]][0], C, sh)
                for mm in range(top):
                    beam_room(img, light, mm, maps[ROOMS[mm]][0], C, 0, sh, beam_alpha, max(2, 4 * U / U0 + 1))
            draw_room(img, light, rm, rect_of(rm, amap), C, u if m else None, m == 0)
        lo = top if top < 99 else 0
        base = img.copy() if beam_alpha < 1 else None
        for m in range(lo, 7):
            lit_cells(img, light, ROOMS[m], maps[ROOMS[m]][0], C, sh)
        for m in range(lo, 7):
            beam_room(img, light, m, maps[ROOMS[m]][0], C, 0, sh, 1.0 if base is not None else beam_alpha,
                      max(2, 4 * U / U0 + 1), beam_alpha)
        if base is not None:                       # fade by blending layers (never by darkening the strokes)
            img[:] = G.mix(base, img, beam_alpha)
        # the mirror being unfolded glows like a window opening
        for i in flipping:
            s, kind, c = WALLS[i - 1]
            amap = maps[ROOMS[i - 1]][0]
            ax, bx, ay, by = amap
            rm = ROOMS[i - 1]
            if kind == "V":
                xw = ax * c + bx
                ys = sorted((ay * B * rm[1] + by, ay * B * (rm[1] + 1) + by))
                pa, pb = scr((xw, ys[0]), C), scr((xw, ys[1]), C)
            else:
                yw = ay * c + by
                xs = sorted((ax * A * rm[0] + bx, ax * A * (rm[0] + 1) + bx))
                pa, pb = scr((xs[0], yw), C), scr((xs[1], yw), C)
            g = math.sin(math.pi * wall_u(i, t, T))
            G.line(light, pa, pb, tuple(int(v * .7 * g) for v in CYAN), 8)
        # photons along the visible beam (path rooms at their current maps)
        if t >= T["fire"]:
            pts = []
            for m in range(7):
                a, b = ENTRY[m], min(EXIT[m], sh)
                if b <= a:
                    break
                ax, bx, ay, by = maps[ROOMS[m]][0]
                if not pts:
                    pts.append(scr((ax * a + bx, ay * a + by), C))
                pts.append(scr((ax * b + bx, ay * b + by), C))
            fade = 1 - M.prog(t, T["rf0"], .3)
            photons(light, pts, t, .8 * fade * beam_alpha)
            # bounce flashes in act 1
            if t < T["uf0"]:
                for (s, kind, c), (bx_, by_) in zip(WALLS, MM.bounce_points(A, B)):
                    if s > S_STOP:
                        continue
                    tb = T["fire"] + (T["exit"] - T["fire"]) * s / S_STOP
                    p = scr((bx_, by_), C)
                    kf = M.prog(t, tb, .45, M.PRECISE)
                    if 0 < kf < 1:
                        G.circle(light, p, 18 + 50 * kf, tuple(int(v * (1 - kf)) for v in (255, 200, 170)), 4)
                        G.circle(light, p, 22, tuple(int(v * .8 * (1 - kf)) for v in (255, 120, 90)))
            # the beam head
            if T["fire"] <= t < T["uf0"]:
                m = sum(1 for w in WALLS if sh >= w[0])
                ax, bx, ay, by = maps[ROOMS[m]][0]
                G.circle(light, scr((ax * sh + bx, ay * sh + by), C), 20, (255, 210, 190))
        # act 4: the pulse along the straight line, walls flash, rulers tick
        if T["p0"] - .05 <= t < T["rf0"] + .2:
            ka = 1 - M.prog(t, T["rf0"], .2)
            ps = pulse_s(t, T)
            for s, kind, c in WALLS:
                if ps >= s:
                    g = .35 + .65 * max(0.0, 1 - (ps - s) / 2.5)
                    colw = GOLD if kind == "V" else CYAN
                    if kind == "V":
                        G.line(light, scr((c, 0), C), scr((c, NN), C), tuple(int(v * .55 * g * ka) for v in colw), 5)
                    else:
                        G.line(light, scr((0, c), C), scr((NN, c), C), tuple(int(v * .55 * g * ka) for v in colw), 5)
            if t < T["p1"] + .2:
                G.circle(light, scr((ps, ps), C), 26, tuple(int(v * ka) for v in (255, 230, 200)))
            else:                                      # the light keeps running the line, corner to corner
                for ph in (0.0, .5):
                    q2 = ((t - T["p1"] - .2) / 1.2 + ph) % 1
                    G.circle(light, scr((NN * q2, NN * q2), C), 20, tuple(int(v * .7 * ka * math.sin(math.pi * q2)) for v in (255, 220, 190)))
            burst(light, scr((NN, NN), C), t, T["p1"], GOLD, 16, 24, 190)
            # rulers: 3, 6, 9, 12, 15 under the square; 5, 10, 15 beside it
            for k in range(1, 6):
                if ps >= 3 * k - 1e-6:
                    x, y = scr((3 * k, 0), C)
                    kk = M.prog(t, T["p0"] + (T["p1"] - T["p0"]) * M_inv(3 * k / NN), .2) * ka
                    G.line(light, (x, y + 4), (x, y + 18), tuple(int(v * kk) for v in GOLD), 3)
                    Ty.put(img, str(3 * k), x, y + 44, 34, 900, GOLD, "mm", kk, tag=f"rx{k}")
            for k in range(1, 4):
                if ps >= 5 * k - 1e-6:
                    x, y = scr((0, 5 * k), C)
                    kk = M.prog(t, T["p0"] + (T["p1"] - T["p0"]) * M_inv(5 * k / NN), .2) * ka
                    G.line(light, (x - 18, y), (x - 4, y), tuple(int(v * kk) for v in CYAN), 3)
                    Ty.put(img, str(5 * k), x - 28, y, 34, 900, CYAN, "rm", kk, tag=f"ry{k}")
            # counting copies: across the bottom row, then up the right column
            for i in range(5):
                k = M.prog(t, T["across"] + i * .12, .2) * ka
                if k > 0:
                    x, y = scr((A * i + A / 2, B / 2), C)
                    Ty.put(img, str(i + 1), x, y, 52, 900, GOLD, "mm", k, 1 + .3 * (1 - k), tag=f"ca{i}")
            for j in range(3):
                k = M.prog(t, T["up"] + j * .14, .2) * ka
                if k > 0 and j > 0:
                    x, y = scr((A * 4 + A / 2, B * j + B / 2), C)
                    Ty.put(img, str(j + 1), x, y, 52, 900, CYAN, "mm", k, 1 + .3 * (1 - k), tag=f"cu{j}")
                elif k > 0:
                    x, y = scr((A * 4 + A / 2, B / 2 - 1.1), C)
                    Ty.put(img, "1", x, y, 40, 900, CYAN, "mm", k, 1 + .3 * (1 - k), tag="cu0")
            # the far corner, B, at (15, 15)
            kb = M.prog(t, T["p1"], .25) * ka
            if kb > 0:
                x, y = scr((NN, NN), C)
                Ty.put(img, "B", x - 40, y - 40, 44, 900, IVORY, "mm", kb, tag="Bgrid")
                pz = .6 + .4 * math.sin(2 * math.pi * (t - T["p1"]) / .7)
                G.circle(light, (x, y), 30, tuple(int(v * .5 * pz * kb) for v in GOLD), 4)
        # the real box: the last run, the 6th bounce and the exit through B
        if T["r0"] <= t < T["lid"]:
            s6 = WALLS[-1][0]
            t6 = T["r0"] + (T["r1"] - T["r0"]) * (s6 - S_STOP) / (NN - S_STOP)
            kf = M.prog(t, t6, .45, M.PRECISE)
            if 0 < kf < 1:
                p = scr(MM.bounce_points(A, B)[-1], C)
                G.circle(light, p, 18 + 50 * kf, tuple(int(v * (1 - kf)) for v in (255, 200, 170)), 4)
            if t < T["r1"]:
                hs = head_s(t, T)
                G.circle(light, scr(MM.folded_point(hs, A, B), C), 20, (255, 210, 190))
        burst(light, scr((A, B), C), t, T["r1"], GOLD)
        emitter(img, light, C, t, T)
        lab_a = 1 - M.prog(t, T["uf0"], .25) + M.prog(t, T["rf1"] + .02, .25)
        p0 = scr((0, 0), C)
        corner_ports(img, light, C, B, t, T, min(1.0, max(0.0, lab_a)))
    else:
        # act 5: the 3 x 5 box shrinks to 3 x 4; the old beam fades, a new one fires
        ka = 0.0
        rect = (0, 0, A, hgt)
        x0, y0 = scr((0, hgt), C)
        x1, y1 = scr((A, 0), C)
        G.rrect(img, (x0, y0, x1, y1), 2, FLOOR)
        for i in range(1, A):
            gx = x0 + (x1 - x0) * i / A
            G.line(img, (gx, y0), (gx, y1), (58, 66, 82), 1)
        for j in range(1, int(math.ceil(hgt))):
            gy = y1 - C[0] * j
            if gy > y0 + 2:
                G.line(img, (x0, gy), (x1, gy), (58, 66, 82), 1)
        if ka > 0:
            pts = [scr(p, C) for p in folded_poly(A, B, NN)]
            pts = [(x, min(max(y, y0), y1)) for x, y in pts]
            G.polyline(light, pts, tuple(int(v * ka) for v in RED), 10)
            G.polyline(img, pts, tuple(int(v * ka) for v in CORE), 3)
        h2 = head2(t, T)
        if h2 > 0:
            pts = [scr(p, C) for p in folded_poly(MM.A2, MM.B2, h2)]
            G.polyline(light, pts, RED, 12)
            G.polyline(img, pts, CORE, 4)
            photons(light, pts, t, .8)
            if t < T["x2"]:
                pz = .6 + .4 * math.sin(2 * math.pi * t / .5) if T["h2"] <= t < T["g2"] else 1.0
                G.circle(light, pts[-1], 22, tuple(int(v * pz) for v in (255, 210, 190)))
            for s, kind, c in MM.walls(MM.A2, MM.B2):
                tb = t_at2(s, T)
                if s > h2:
                    continue
                kf = M.prog(t, tb, .4, M.PRECISE)
                if 0 < kf < 1:
                    p = scr(MM.folded_point(s, MM.A2, MM.B2), C)
                    G.circle(light, p, 18 + 46 * kf, tuple(int(v * (1 - kf)) for v in (255, 200, 170)), 4)
        burst(light, scr((0, MM.B2), C), t, T["x2"], GOLD)
        w = max(4, int(round(12 * C[0] / U0)))
        G.polyline(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (214, 220, 232), w, closed=True)
        G.polyline(img, [(x0 - w / 2 + 1, y0 - w / 2 + 1), (x1 + w / 2 - 1, y0 - w / 2 + 1)], (250, 252, 255), 2)
        emitter(img, light, C, t, T)
        corner_ports(img, light, C, hgt, t, T, 1.0)
    # haze lifts the beam glow into the air
    hz = haze()
    light = np.clip(light.astype(np.float32) * hz[..., None], 0, 255).astype(np.uint8)
    G.glow(img, light, sigma=18, gain=1.15)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who would pick the wrong corner."), 1440, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=38, px2=44, gap=56)
    Ty.put(img, "@805scorelab", SX, 1590, 26, 700, (190, 190, 200), "mm", tag="handle")
    return img


def M_inv(frac):
    """time fraction at which the NATURAL-eased pulse reaches a distance fraction (bisection)"""
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if M.prog(mid, 0, 1, M.NATURAL) < frac:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def display(t, T):
    out = []
    rows = " ".join(r[0] for r in getattr(hud, "state", []))
    if rows.startswith("BOUNCES"):
        out.append(("bounce counter = bounces drawn", f"BOUNCES: {bounces(t, T)}" in rows, True))
        out.append(("square counter = squares lit", f"squares crossed: {squares(t, T)} of 15" in rows, True))
    if rows.startswith("OUT THROUGH B"):
        out.append(("replay counters = beam", f"{bounces(t, T)} bounces, {squares(t, T)} of 15 squares crossed" in rows, True))
    if rows.startswith("WALLS CROSSED"):
        out.append(("wall counter = walls passed", f"WALLS CROSSED: {walls_crossed(t, T)}" in rows, True))
    if "mirrors unfolded" in rows:
        n = sum(1 for i in range(1, 7) if wall_u(i, t, T) >= 1)
        out.append(("unfold counter = walls open", f"mirrors unfolded: {n} of 6" in rows, True))
    if rows.startswith("CORNER B"):
        out.append(("exit corner from the model", MM.exit_corner(A, B) == MM.CORNERS["B"], True))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _ping(f, g=.3, dur=.7):
    return (S.glass(f, dur) * g).astype(np.float32)


def _flip(dur=.45, g=.26):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000))
    x = S._bp(rng.standard_normal(len(t)), 900, 5200)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(500, 1400, len(t))) / S.SR) * .25
    return S._norm((x * .7 + tone) * env, g)


def _zap(g=.3):
    t = np.arange(int(.35 * S.SR)) / S.SR
    f = np.geomspace(2400, 600, len(t))
    x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-t * 9)
    return S._norm(x, g)


def events(T):
    ev = []
    notes = [880.0, 987.8, 1108.7, 1174.7, 1318.5, 1480.0]
    for i, f in enumerate(notes):
        reg(f"mr_p{i}", lambda f=f: _ping(f, .32))
    reg("mr_zap", lambda: _zap(.32))
    reg("mr_flip", lambda: _flip())
    reg("mr_bell", lambda: _ping(1760.0, .45, 1.8))
    reg("mr_lo", lambda: _ping(659.3, .4, 1.2))
    reg("mr_thud", lambda: (S.thud() * .6).astype(np.float32))
    reg("mr_rise", lambda: (S.riser(.9) * .26).astype(np.float32))
    reg("mr_tick", lambda: (S.wood(900) * .22).astype(np.float32))
    reg("mr_slide", lambda: (S.stretch(.3, 300, 180) * .3).astype(np.float32))
    ev.append(("mr_zap", T["fire"]))
    for i, (s, _, _) in enumerate(WALLS):
        if s <= S_STOP:
            ev.append((f"mr_p{i}", T["fire"] + (T["exit"] - T["fire"]) * s / S_STOP))
    ev += [("mr_lo", T["exit"])]
    for i in range(6):
        ev.append(("mr_flip", T["uf0"] + i * T["fs"]))
    ev += [("mr_flip", T["ex0"]), ("mr_flip", T["ex0"] + .3), ("mr_rise", T["p0"] - .2)]
    for i, (s, _, _) in enumerate(WALLS):
        ev.append((f"mr_p{i}", T["p0"] + (T["p1"] - T["p0"]) * M_inv(s / NN)))
    ev += [("mr_bell", T["p1"]), ("mr_thud", T["p1"])]
    for i in range(5):
        ev.append(("mr_tick", T["across"] + i * .12))
    for j in range(3):
        ev.append(("mr_tick", T["up"] + j * .14))
    s6 = WALLS[-1][0]
    ev += [("mr_p5", T["r0"] + (T["r1"] - T["r0"]) * (s6 - S_STOP) / (NN - S_STOP)), ("mr_bell", T["r1"])]
    ev += [("mr_lo", T["odd"]), ("outro_swell", T["cta"]), ("mr_flip", T["rf0"]), ("mr_slide", T["lid"]),
           ("mr_zap", T["f2"])]
    for i, (s, _, _) in enumerate(MM.walls(MM.A2, MM.B2)):
        ev.append((f"mr_p{i}", t_at2(s, T)))
    ev += [("mr_lo", T["h2"]), ("mr_bell", T["x2"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .45, T["x2"] + .75)


def stills(T, end):
    return [0, .6, 1.6, 2.6, T["exit"] + .1, T["exit"] + .6, T["uf0"] + .3, T["uf0"] + 1.0, T["uf0"] + 1.8,
            T["uf1"] - .1, T["ex0"] + .3, T["p0"] + .5, T["p1"] + .1, T["across"] + .5, T["odd"] + .3,
            T["r1"] + .1, T["lid"] + .15, T["h2"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["uf0"], T["uf1"], .7), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8101,
                              tests=lambda T: [(0, 4.0), (T["uf0"] - .2, T["p1"] + .5), (T["cta"] - .3, T["end"])],
                              tests_only=test, stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
