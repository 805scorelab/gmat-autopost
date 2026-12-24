"""805 Score Lab: The Full Hotel (studio-hotel-v1). Pillar F, infinity and scale: Hilbert's infinite hotel.

Question: a hotel with infinitely many rooms, every room taken. Can it still take a new guest?
Signature mechanism (the mathematics is the spectacle, shown as motion of the counted objects): the corridor has the
odd rooms on the left wall and the even rooms on the right, receding to a vanishing point. Every guest is a glowing
lamp in front of its door. One new guest: every lamp hops n -> n+1 at once (a zigzag wave across the corridor that
runs into the distance) and room 1 goes dark; the newcomer takes it.
Second, bigger reveal: an endless coach (a river of blue lamps down the centre of the corridor). Every guest jumps
n -> 2n: the whole hotel lands on the right wall and the entire left wall (every odd room) goes dark; each coach
guest k steps sideways into room 2k-1. New representation: the camera cranes up into a plan view and every lamp slides
onto one line in room order, blue and gold alternating 1, 2, 3, 4, ... : two infinite crowds in one list, every room
full, nobody turned away.

One authoritative model: room(guest, phase) from the three maps (n -> n+1, n -> 2n, k -> 2k-1); door lights, lamps,
HUD and sound events all read it. Verified in docs/studio/verification/studio-hotel-v1.md.
Environment: an Art Deco hotel corridor at night: emerald walls, walnut doors with frosted glass, brass frames,
burgundy carpet with gold diamonds, warm ceiling lamps. All art and sound procedural and original.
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

ID = "studio-hotel-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, SLATE, BLUE = (246, 240, 226), (242, 200, 112), (176, 196, 190), (150, 200, 255)
KP = 140                      # door pairs drawn (rooms 1..280); beyond, lamps converge into the vanishing glow
NR = 2 * KP
D, Z0 = 1.5, 2.6              # pair spacing, z of pair 1
WALL_H, DOOR_H = 2.75, 2.2
LAMP_Y = 1.2


# ---------------------------------------------------------------- the model (exact integer maps)
def shift(n):
    return n + 1


def double(n):
    return 2 * n


def coach(k):
    return 2 * k - 1


_rooms = set(range(1, 2001))
assert {shift(n) for n in _rooms} == set(range(2, 2002))                       # room 1 is the only one freed
_after1 = {1} | {shift(n) for n in _rooms}                                     # newcomer takes room 1
_old = {double(n) for n in _after1}
_new = {coach(k) for k in range(1, 2002)}
assert _old.isdisjoint(_new) and _old | _new == set(range(1, 4003)) and len(_old) == len(_after1)
assert all(m % 2 == 0 for m in _old) and all(m % 2 == 1 for m in _new)


def zpair(k):
    return Z0 + (k - 1) * D


def room_xyz(n):
    k = (n + 1) // 2
    return (-0.8 if n % 2 else 0.8, LAMP_Y, zpair(k))


def line_xyz(n):
    """plan-view line: room n on the centre line in room order"""
    k = (n + 1) // 2
    return (0.0, LAMP_Y, zpair(k) + (-.375 if n % 2 else .375))


beats = [R.Beat(say="An infinite hotel. Every room is full.", show="An *infinite* hotel. Every room is *full.*"),
         R.Beat(say="Then one more guest walks in at the desk.", show="Then one more guest walks in at the *desk.*"),
         R.Beat(say="Everyone moves up one room. Room one is free.", show="Everyone moves up one room. Room one is *free.*"),
         R.Beat(say="Now an endless coach pulls up outside.", show="Now an *endless* coach pulls up outside."),
         R.Beat(say="Everyone doubles their room number. Every odd room empties.",
                show="Everyone *doubles* their room number. Every *odd* room empties."),
         R.Beat(say="Infinitely many new guests, all checked in.", show="*Infinitely many* new guests, all checked in."),
         R.Beat(say="Send this to someone who says full means full.", show="Send this to someone who says full means full.")]


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["new_in"] = q[1] - .15
    T["m1"] = word_t(tl, 2, "moves") - .2
    T["m1d"] = .8
    T["free"] = word_t(tl, 2, "free")
    T["n_go"] = max(T["m1"] + .35, T["free"] - .5)
    T["coach"] = word_t(tl, 3, "endless") - .3
    T["m2"] = word_t(tl, 4, "doubles") - .12
    T["m2d"] = .8
    T["m2end"] = T["m2"] + .85 + .2 + T["m2d"]
    T["odd"] = word_t(tl, 4, "odd")
    T["m3"] = T["odd"] + .45
    T["m3d"] = .5
    T["crane"] = T["m3"] + .55
    T["craned"] = 1.25
    T["merge"] = T["crane"] + T["craned"] - .3
    T["merged"] = .85
    T["cta"] = q[6]
    assert T["m1"] + T["m1d"] <= T["free"] + .2
    assert T["coach"] + 1.6 <= T["m2"] + .3
    assert T["m2end"] + .25 <= T["m3"]
    return T


def m2_dep(r, T):
    """doubling: the first three hops one after another (1 to 2, 2 to 4, 3 to 6), then everyone as a wave"""
    if r <= 3:
        return T["m2"] + .3 * (r - 1), .55
    return T["m2"] + .85 + stag(r, 40, .005), T["m2d"]


def stag(n, cap=30, step=.011):
    return step * min(n - 1, cap)


# ---------------------------------------------------------------- guests: (kind, xyz, settled room or None)
def guests(t, T):
    out = []
    m1, m1d, m2, m2d = T["m1"], T["m1d"], T["m2"], T["m2d"]
    for g in range(1, NR + 1):
        r0, r1, r2 = g, shift(g), double(shift(g))
        a = m1 + stag(g)
        b, bd = m2_dep(r1, T)
        if t < a:
            out.append(("gold", room_xyz(r0), r0, g))
        elif t < a + m1d:
            out.append(("gold", fly(room_xyz(r0), room_xyz(r1), M.prog(t, a, m1d, M.CONTROL), .22), None, g))
        elif t < b:
            out.append(("gold", room_xyz(r1), r1, g))
        elif t < b + bd:
            out.append(("gold", fly(room_xyz(r1), room_xyz(r2), M.prog(t, b, bd, M.CONTROL), .18), None, g))
        else:
            out.append(("gold", room_xyz(r2), r2, g))
    # the newcomer: rises in front of the camera, waits, then takes room 1; doubles to room 2 with everyone
    n0 = T["new_in"]
    if t >= n0:
        cz = cam_at(t, T)[0][2]
        hover = (0.0, 1.0 + .03 * math.sin(6 * (t - n0)), cz + 2.7)
        rise = (0.0, -1.2, cz + 2.2)
        b, bd = m2_dep(1, T)
        if t < n0 + .55:
            out.append(("new", fly(rise, hover, M.prog(t, n0, .55, M.NATURAL), 0), None, 0))
        elif t < T["n_go"]:
            out.append(("new", hover, None, 0))
        elif t < T["free"] + .05:
            k = M.prog(t, T["n_go"], T["free"] + .05 - T["n_go"], M.CONTROL)
            out.append(("new", fly(hover, room_xyz(1), k, .15), None, 0))
        elif t < b:
            out.append(("new", room_xyz(1), 1, 0))
        elif t < b + bd:
            out.append(("new", fly(room_xyz(1), room_xyz(2), M.prog(t, b, bd, M.CONTROL), .18), None, 0))
        else:
            out.append(("new", room_xyz(2), 2, 0))
    # the coach: a river of blue lamps flowing in from behind the camera to the centre line, then a step into 2k-1
    c0 = T["coach"]
    if t >= c0:
        cz0 = cam_at(c0, T)[0][2]
        for k in range(1, KP + 1):
            arr = c0 + .55 + 2.0 * (1 - 1 / math.sqrt(k))
            dep = T["m3"] + stag(k, 60, .012)
            spot = (0.0, .62, zpair(k))
            start = (0.0, -1.3, max(cz0 + 2.2, zpair(k) - 6))
            if t < arr - .6:
                continue
            if t < arr:
                out.append(("blue", fly(start, spot, M.prog(t, arr - .6, .6, M.NATURAL), .3), None, -k))
            elif t < dep:
                out.append(("blue", (0.0, spot[1] + .04 * math.sin(5 * t + k), spot[2]), None, -k))
            elif t < dep + T["m3d"]:
                out.append(("blue", fly(spot, room_xyz(coach(k)), M.prog(t, dep, T["m3d"], M.CONTROL), .12), None, -k))
            else:
                out.append(("blue", room_xyz(coach(k)), coach(k), -k))
    # merge onto one line (plan view)
    mk = M.prog(t, T["merge"], T["merged"], M.CONTROL)
    if mk > 0:
        res = []
        for kind, p, room, gid in out:
            if room is None:
                res.append((kind, p, room, gid))
                continue
            d = stag(room, 40, .006)
            kk = M.prog(t, T["merge"] + d, T["merged"], M.CONTROL)
            res.append((kind, fly(p, line_xyz(room), kk, .25), room, gid))
        out = res
    return out


def fly(a, b, k, lift):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + lift * math.sin(math.pi * k), a[2] + (b[2] - a[2]) * k)


def occupancy(t, T):
    occ = {}
    for kind, _, room, _ in guests_cached(t, T):
        if room is not None:
            occ[room] = kind
    return occ


_GC = {}


def guests_cached(t, T):
    key = round(t, 5)
    if key not in _GC:
        _GC.clear()
        _GC[key] = guests(t, T)
    return _GC[key]


# ---------------------------------------------------------------- camera
F = 760.0


def cam_at(t, T):
    """(position, pitch radians, horizon y)"""
    z = .15 + .09 * t
    c0 = T["crane"]
    k = M.prog(t, c0, T["craned"], M.CONTROL)
    zc = z if t < c0 else .15 + .09 * c0 + .2 * (t - c0)
    y = 1.5 + (2.95 - 1.5) * k
    zc -= .65 * k
    pitch = -math.radians(60) * k
    cy = 900 + 60 * k
    return (0.0, y, zc), pitch, cy


def to_cam(cam, p):
    (cx, cy, cz), pitch, _ = cam
    dx, dy, dz = p[0] - cx, p[1] - cy, p[2] - cz
    s, c = math.sin(pitch), math.cos(pitch)
    zc = dy * s + dz * c
    yc = dy * c - dz * s
    return dx, yc, zc


def proj_c(cam, pc):
    x, y, z = pc
    return 540 + F * x / z, cam[2] - F * y / z


def proj(cam, p):
    pc = to_cam(cam, p)
    if pc[2] < .05:
        return None
    return proj_c(cam, pc) + (pc[2],)


NEAR = .08


def clip(cam, pts):
    cp = [to_cam(cam, p) for p in pts]
    out = []
    for i in range(len(cp)):
        a, b = cp[i], cp[(i + 1) % len(cp)]
        ina, inb = a[2] >= NEAR, b[2] >= NEAR
        if ina:
            out.append(a)
        if ina != inb:
            u = (NEAR - a[2]) / (b[2] - a[2])
            out.append(tuple(a[j] + (b[j] - a[j]) * u for j in range(3)))
    if len(out) < 3:
        return None, 0
    pts2 = [proj_c(cam, q) for q in out]
    xs = [q[0] for q in pts2]
    ys = [q[1] for q in pts2]
    if max(xs) < -50 or min(xs) > W + 50 or max(ys) < -50 or min(ys) > H + 50:
        return None, 0
    pts2 = [(min(max(x, -4000), 5000), min(max(y, -4000), 6000)) for x, y in pts2]
    return pts2, min(q[2] for q in out)


FOG = (30, 22, 20)


def fog(col, d):
    f = math.exp(-d / 26.0)
    return tuple(int(c * f + g * (1 - f)) for c, g in zip(col, FOG))


def quad(img, cam, pts, col, shade=1.0):
    p2, d = clip(cam, pts)
    if p2 is None:
        return None
    G.poly(img, p2, fog(tuple(c * shade for c in col), d))
    return p2


# ---------------------------------------------------------------- art
@functools.lru_cache(1)
def backdrop():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array(FOG, np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


WALL = (22, 86, 70)
WAIN = (14, 58, 48)
CARPET = (96, 22, 34)
CEIL = (34, 30, 30)
BRASS = (206, 164, 86)
WOOD = (92, 52, 32)
GLASS = {"gold": (255, 196, 110), "new": (255, 238, 205), "blue": (150, 200, 255), None: (26, 34, 44)}


def draw_corridor(img, cam, t, T, occ, light, ceil_alpha):
    zfar = zpair(KP) + D
    camz = cam[0][2]
    k0 = max(1, int((camz - Z0) / D) - 2)
    # floor + carpet border per segment (far to near is unnecessary: convex box)
    for k in range(KP, -3, -1):
        za, zb = zpair(k) - D / 2, zpair(k) + D / 2
        if zb < camz - 3:
            continue
        quad(img, cam, [(-1, 0, za), (1, 0, za), (1, 0, zb), (-1, 0, zb)], CARPET, 1.0 if k % 2 else .92)
        p = quad(img, cam, [(0, .001, zpair(k) - .32), (.32, .001, zpair(k)), (0, .001, zpair(k) + .32), (-.32, .001, zpair(k))],
                 (190, 140, 60))
        for sx in (-1, 1):
            quad(img, cam, [(sx * .78, .001, za), (sx * .72, .001, za), (sx * .72, .001, zb), (sx * .78, .001, zb)], (170, 120, 52))
    # walls
    for k in range(KP, -3, -1):
        za, zb = zpair(k) - D / 2, zpair(k) + D / 2
        if zb < camz - 3:
            continue
        for sx in (-1, 1):
            sh = .9 if sx < 0 else 1.0
            quad(img, cam, [(sx, .9, za), (sx, WALL_H, za), (sx, WALL_H, zb), (sx, .9, zb)], WALL, sh)
            quad(img, cam, [(sx, 0, za), (sx, .9, za), (sx, .9, zb), (sx, 0, zb)], WAIN, sh)
            quad(img, cam, [(sx, .88, za), (sx, .93, za), (sx, .93, zb), (sx, .88, zb)], BRASS, sh * .9)
            # sconce between doors
            zs = za + .02
            p = proj(cam, (sx * .97, 1.85, zs))
            if p and p[2] < 40:
                r = max(1.0, F * .05 / p[2])
                G.circle(img, p[:2], r, fog((236, 206, 150), p[2]))
                G.circle(light, p[:2], r * 1.6, fog((60, 44, 24), p[2]))
    # doors (room n: pair k, left odd, right even)
    for k in range(KP, 0, -1):
        zc = zpair(k)
        if zc + .5 < camz - 3:
            continue
        for sx, n in ((-1, 2 * k - 1), (1, 2 * k)):
            sh = .9 if sx < 0 else 1.0
            x = sx * .995
            quad(img, cam, [(x, 0, zc - .5), (x, DOOR_H, zc - .5), (x, DOOR_H, zc + .5), (x, 0, zc + .5)], BRASS, sh)
            x = sx * .99
            quad(img, cam, [(x, 0, zc - .43), (x, DOOR_H - .06, zc - .43), (x, DOOR_H - .06, zc + .43), (x, 0, zc + .43)], WOOD, sh)
            kind = occ.get(n)
            gc = GLASS[kind]
            x = sx * .985
            p2 = quad(img, cam, [(x, 1.15, zc - .3), (x, 1.95, zc - .3), (x, 1.95, zc + .3), (x, 1.15, zc + .3)], gc,
                      1.0 if kind else .9)
            if kind and p2 is not None:
                d = to_cam(cam, (x, 1.5, zc))[2]
                G.poly(light, p2, fog(tuple(int(c * .22) for c in gc), d))
            quad(img, cam, [(x, .72, zc - .17), (x, 1.04, zc - .17), (x, 1.04, zc + .17), (x, .72, zc + .17)], BRASS, sh * .95)
    # ceiling with lamps (fades during the crane)
    if ceil_alpha > 0:
        lay = img.copy()
        for k in range(KP, -3, -1):
            za, zb = zpair(k) - D / 2, zpair(k) + D / 2
            if zb < camz - 3:
                continue
            quad(lay, cam, [(-1, WALL_H, za), (1, WALL_H, za), (1, WALL_H, zb), (-1, WALL_H, zb)], CEIL, 1.0 if k % 2 else .9)
            quad(lay, cam, [(-1, WALL_H - .01, za), (1, WALL_H - .01, za), (1, WALL_H - .01, za + .06), (-1, WALL_H - .01, za + .06)], BRASS, .6)
            p = proj(cam, (0, WALL_H - .02, zpair(k)))
            if p and p[2] < 60:
                r = max(1.0, F * .16 / p[2])
                cv2.ellipse(lay, (int(p[0]), int(p[1])), (int(r * 1.6), max(1, int(r * .45))), 0, 0, 360,
                            fog((214, 186, 132), p[2]), -1, cv2.LINE_AA)
                if ceil_alpha > .5:
                    G.circle(light, p[:2], r * 1.4, fog((40, 30, 18), p[2]))
        img[:] = G.mix(img, lay, ceil_alpha)
    # the vanishing glow: infinity
    p = proj(cam, (0, 1.2, zfar + 40))
    if p:
        G.circle(light, p[:2], 46, (120, 96, 60))
        G.circle(light, p[:2], 14, (200, 170, 120))


def draw_lamps(img, cam, gs, light, t, T):
    items = []
    for kind, p, room, gid in gs:
        q = proj(cam, p)
        if q is None:
            continue
        items.append((q[2], q, kind))
    items.sort(key=lambda x: -x[0])
    for d, q, kind in items:
        r = F * (.085 if kind == "blue" else .12) / d
        if r < .35:
            continue
        col = GLASS[kind]
        core = (255, 246, 228) if kind != "blue" else (232, 244, 255)
        lc = fog(col, d)
        if r >= 1.2:
            G.circle(img, q[:2], r, lc)
            G.circle(img, (q[0] - r * .2, q[1] - r * .25), r * .55, fog(core, d))
            if kind == "new":
                G.circle(img, q[:2], r * 1.35, fog((255, 240, 210), d), max(1.5, r * .12))
        else:
            G.circle(img, q[:2], max(r, .6), lc)
        G.circle(light, q[:2], r * 1.9, tuple(int(c * .3) for c in lc))


def door_numbers(img, cam, t, T):
    a = 1 - M.prog(t, T["merge"], .3)
    if a <= 0:
        return
    for n in range(1, 21):
        k = (n + 1) // 2
        sx = -1 if n % 2 else 1
        p = proj(cam, (sx * .97, .88, zpair(k)))
        if p is None or p[2] < 1.4:
            continue
        px = F * .2 / p[2]
        if px < 24 or not (540 < p[1] < 1370):
            continue
        x = p[0] + (-1 if sx < 0 else 1) * px * .1
        hw = Ty.measure(str(n), min(px, 58), 900)[0] / 2 + 4
        edge = min(1.0, max(0.0, (x - hw - 65) / 30), max(0.0, (960 - x - hw) / 30))   # text stays in the safe area
        Ty.put(img, str(n), x, p[1], min(px, 58), 900, (60, 34, 14), "mm", a * edge, tag=f"rm{n}")


def line_numbers(img, cam, t, T):
    if t < T["merge"]:
        return
    for n in range(1, 9):
        a = M.prog(t, T["merge"] + stag(n, 40, .006) + T["merged"] - .05, .25)
        p = proj(cam, line_xyz(n))
        if a <= 0 or p is None or p[1] < 545:
            continue
        px = F * .2 / p[2]
        if px < 24:
            continue
        x = p[0] + F * .34 / p[2]
        Ty.put(img, str(n), x, p[1], min(px, 52), 900, BLUE if n % 2 else GOLD, "lm", a, tag=f"ln{n}")


# ---------------------------------------------------------------- HUD
LIGHT = (220, 228, 222)


def hud(img, t, T):
    hud.state = []
    m2 = T["m2"]
    if t < T["new_in"]:
        rows = [("INFINITELY MANY ROOMS, ALL FULL", 36, LIGHT, 800), ("Room for one more?", 66, GOLD, 900)]
    elif t < T["m1"]:
        rows = [("EVERY ROOM IS FULL", 40, LIGHT, 900), ("+1 new guest", 58, IVORY, 900)]
    elif t < T["coach"]:
        rows = [("guest in room n moves to n + 1", 40, IVORY, 800)]
        rows.append(("room 1 is free" if t >= T["free"] - .1 else "every guest at once", 46,
                     GOLD if t >= T["free"] - .1 else LIGHT, 900))
    elif t < m2:
        rows = [("still full, and now:", 38, LIGHT, 800), ("infinitely many new guests", 50, BLUE, 900)]
    elif t < T["m3"]:
        hops = [f"{r} \u2192 {2 * r}" for r in (1, 2, 3) if t >= m2_dep(r, T)[0] + .1]
        if t >= T["odd"] - .15:
            second = ("every odd room empty", 46, GOLD, 900)
        elif t >= m2 + .85:
            second = ("everyone at once", 46, LIGHT, 900)
        else:
            second = ("   ".join(hops) if hops else "watch rooms 1, 2, 3", 46, GOLD if hops else LIGHT, 900)
        rows = [("guest in room n moves to 2n", 42, IVORY, 800), second]
    elif t < T["merge"]:
        rows = [("new guest k takes room 2k \u2212 1", 42, BLUE, 800), ("odd rooms: new guests", 46, IVORY, 900)]
    else:
        rows = None
    keys = [T["new_in"], T["m1"], T["free"] - .1, T["coach"], m2, m2 + .1, m2 + .4, m2 + .7, m2 + .85, T["odd"] - .15,
            T["m3"], T["merge"]]
    last = max([k for k in keys if k <= t], default=None)
    k = 1.0 if last is None else M.prog(t, last, .22)
    final = rows is None
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 512 if final else 470), 28, (16, 12, 12))
    img[:] = G.mix(img, lay, .9)
    if not final:
        y = 330
        for i, (s, px, col, wt) in enumerate(rows):
            Ty.put(img, s, SX, y + 14 * (1 - k), px, wt, col, "mm", .6 + .4 * k, tag=f"h{i}")
            y += px * .9 + 46
        return
    # final: room order as one coloured sequence, a legend, the conclusion
    seq = [str(n) for n in range(1, 11)] + ["\u2026"]
    px = 48
    gap = 26
    ws = [Ty.measure(c, px, 900)[0] for c in seq]
    x = SX - (sum(ws) + gap * (len(seq) - 1)) / 2
    for n, (c, w) in enumerate(zip(seq, ws), 1):
        kk = M.prog(t, T["merge"] + .05 * n, .25)
        col = BLUE if n % 2 and n <= 10 else (GOLD if n <= 10 else LIGHT)
        Ty.put(img, c, x, 318 + 12 * (1 - kk), px, 900, col, "lm", max(.05, kk), tag=f"sq{n}")
        x += w + gap
    ka = M.prog(t, T["merge"] + .4, .3)
    w1 = Ty.measure("odd: new guests", 36, 800)[0]
    w2 = Ty.measure("even: earlier guests", 36, 800)[0]
    x0 = SX - (w1 + 50 + w2) / 2
    Ty.put(img, "odd: new guests", x0, 390, 36, 800, BLUE, "lm", ka, tag="lg1")
    Ty.put(img, "even: earlier guests", x0 + w1 + 50, 390, 36, 800, GOLD, "lm", ka, tag="lg2")
    Ty.put(img, "every room full, nobody turned away", SX, 456, 40, 900, IVORY, "mm", M.prog(t, T["merge"] + .7, .3), tag="h2")


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1478, ink=IVORY, accent=GOLD, px=48, maxw=820, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    cam = cam_at(t, T)
    img = backdrop().copy()
    light = np.zeros((H, W, 3), np.uint8)
    gs = guests_cached(t, T)
    occ = {room: kind for kind, _, room, _ in gs if room is not None}
    ceil_a = 1 - M.prog(t, T["crane"], .55)
    draw_corridor(img, cam, t, T, occ, light, ceil_a)
    draw_lamps(img, cam, gs, light, t, T)
    G.glow(img, light, sigma=30, gain=1.0)
    # vignette + legibility shading behind HUD and caption
    img[:] = (img.astype(np.float32) * vignette()[..., None]).astype(np.uint8)
    door_numbers(img, cam, t, T)
    line_numbers(img, cam, t, T)
    hud(img, t, T)
    frame.state = (gs, occ)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone who says", "full means full."), 1420, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=42, px2=58, gap=70)
    Ty.put(img, "@805scorelab", SX, 1570, 26, 700, (170, 178, 170), "mm", tag="handle")
    return img


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .42 * np.hypot((xx - 540) / 820, (yy - 960) / 1250) ** 2, .45, 1.0)
    band = 1 - .38 * np.exp(-((yy - 400) / 170) ** 2) - .35 * np.exp(-((yy - 1490) / 120) ** 2)
    return (v * band).astype(np.float32)


def display(t, T):
    gs, occ = frame.state
    out = []
    settled = [(kind, room) for kind, _, room, _ in gs if room is not None]
    rooms = [r for _, r in settled]
    out.append(("no two guests share a room", len(rooms) == len(set(rooms)), True))
    if T["m3"] + T["m3d"] + stag(KP, 60, .012) + .05 <= t < T["merge"]:
        visible = set(range(1, NR + 1))
        out.append(("rooms 1..280 all occupied after check-in", visible <= set(rooms), True))
        out.append(("odd rooms hold coach guests", all(k == "blue" for k, r in settled if r % 2), True))
    if T["m2end"] + .05 <= t < T["m3"]:
        out.append(("odd rooms empty after doubling", not any(r % 2 for r in rooms), True))
    return out


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _whoosh(dur=.8, g=.4, lo=250, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    return S._norm(x * env, g)


def _bell(f=2093.0, g=.7):
    a = S.glass(f, 1.8)
    b = S.glass(f * 1.5, 1.2)
    n = min(len(a), len(b))
    x = a.copy()
    x[:n] += .5 * b[:n]
    return S._norm(x, g)


def _tick(f, g=.35):
    t = np.arange(int(.09 * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .3 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 120)
    return S._norm(x, g)


def events(T):
    ev = []
    reg("h_bell", lambda: _bell(2093.0, .7))
    reg("h_bell2", lambda: _bell(2637.0, .7))
    reg("h_wh", lambda: _whoosh(.9))
    reg("h_wh2", lambda: _whoosh(1.2, .5, 150, 2000))
    reg("h_rise", lambda: (S.riser(1.0) * .5).astype(np.float32))
    reg("h_thud", lambda: (S.thud() * .55).astype(np.float32))
    reg("h_glass", lambda: (S.glass(1568.0, 1.8) * .8).astype(np.float32))
    for i in range(12):
        reg(f"h_tk{i}", lambda i=i: _tick(880 * 2 ** (i / 12)))
    for i, f in enumerate((523.3, 659.3, 784.0)):
        reg(f"h_pl{i}", lambda f=f: (S.pluck(f, 1.0) * .7).astype(np.float32))
    ev.append(("h_bell", .02))
    ev.append(("h_pl0", T["new_in"] + .45))
    ev.append(("h_wh", T["m1"]))
    for n in range(1, 9):                                   # each near lamp lands on its new door
        ev.append((f"h_tk{n}", T["m1"] + stag(n) + T["m1d"]))
    ev.append(("h_bell2", T["free"] + .05))
    ev.append(("h_rise", T["coach"]))
    c0 = T["coach"]
    for k in (1, 2, 3, 4, 6, 9, 14, 20, 30, 45):
        ev.append((f"h_tk{min(11, int(math.log2(k)) * 2)}", c0 + .55 + 2.0 * (1 - 1 / math.sqrt(k))))
    ev.append(("h_wh2", T["m2"] + .85))
    for r in (1, 2, 3):
        a, d = m2_dep(r, T)
        ev.append((f"h_pl{r - 1}", a + d))
    ev.append(("h_thud", T["m2end"] - .2))
    for k in range(1, 25, 2):
        ev.append((f"h_tk{min(11, k // 2)}", T["m3"] + stag(k, 60, .012) + T["m3d"]))
    ev.append(("h_glass", T["crane"] + .2))
    ev.append(("h_pl2", T["merge"] + T["merged"]))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .5


def stills(T, end):
    return [0, .5, T["new_in"] + .6, T["m1"] + .35, T["m1"] + .7, T["free"] + .1, T["coach"] + .6, T["coach"] + 1.4,
            T["m2"] + .4, T["m2"] + .8, T["odd"] + .1, T["m3"] + .3, T["m3"] + .8, T["crane"] + .6, T["crane"] + 1.1,
            T["merge"] + .5, T["merge"] + 1.0, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["free"] - .1, T["free"] + .8, .6), (T["m2"], T["m2"] + 1.4, .6),
                                              (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7501,
                              tests=lambda T: [(0, 3.0), (T["m2"] - .3, T["m2"] + 2.0)], tests_only=test,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
