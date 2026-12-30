"""805 Score Lab: Which bead hits the ring first? (studio-chords-v1). Pillar E, mathematics of the physical world.

Galileo's equal-time chords (Two New Sciences, 1638, Theorem VI). Nine straight wires run from the top of a vertical
brass ring to the ring, steep to shallow. Nine glass beads are let go together at the top. The obvious answer (the
steep one) is wrong: all nine land on the ring at the same instant, 0.45 s.
Signature (the mathematics is the spectacle): in slow motion the beads fan out and, at every moment, sit on one
growing gold circle hanging from the top point; on the replay the circle stamps its earlier sizes as nested rings
until it becomes the ring itself.
Second, bigger reveal in a new representation: the camera swings into 3-D, 40 more wires sprout in every direction,
and 49 beads blow one growing sphere that lands on the sphere of wires all at once.

One authoritative model: build/studio/galileo_model.py. Verified in docs/studio/verification/studio-chords-v1.md.
Environment: a natural philosopher's instrument workshop at night: dark walnut panelling, a warm lamp behind the
apparatus, a brass ring on a turned stand, steel piano-wire spokes, aqua glass beads. All procedural.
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
import galileo_model as Gm  # noqa: E402

ID = "studio-chords-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
BRASS = (214, 168, 84)
BEAD = (120, 214, 206)
PY = 520.0                                   # screen y of the top point P

beats = [R.Beat(say="Which bead hits the ring first?",
                show="Which *bead* hits the ring *first?*", think=.15),
         R.Beat(say="Let go.", show="Let go.", think=1.15),
         R.Beat(say="All nine land at once.", show="All *9* land at *once.*"),
         R.Beat(say="Steep wires are longer, shallow ones slower.",
                show="*Steep* wires are longer, *shallow* ones slower.", think=.45),
         R.Beat(say="The beads ride one growing circle.", show="The beads ride one growing *circle.*", think=.55),
         R.Beat(say="Wires in every direction?", show="Wires in *every* direction?", think=.45),
         R.Beat(say="One perfect sphere.", show="One perfect *sphere.*", think=.2),
         R.Beat(say="Send this to someone who picked the steep one.",
                show="Send this to someone who picked the steep one.")]

W2 = Gm.wires2d()
W3 = Gm.wires3d()
EXTRA = [w for w in W3 if w not in W2]          # the 40 wires that sprout in 3-D


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["wire0"] = .04
    T["tr1"] = word_t(tl, 1, "let") - .02
    T["ta1"] = max(word_t(tl, 2, "all") - .04, T["tr1"] + 1.6)
    T["tw0"] = T["ta1"] + .42                                 # rewind up the wires
    T["steep"] = word_t(tl, 3, "steep")
    T["shallow"] = word_t(tl, 3, "shallow")
    T["tw1"] = max(T["steep"] - .12, T["tw0"] + .6)
    T["td0"] = T["tw1"] + .06                                  # duel: the steepest and the shallowest wires race
    T["tp0"] = max(q[4] - .05, T["td0"] + 2.5)                # replay with the circle
    T["td1"] = T["tp0"] - .5
    T["tp1"] = max(word_t(tl, 4, "circle") + .25, T["tp0"] + 2.0)
    T["to0"] = max(q[5] - .2, T["tp1"] + .4)                  # orbit into 3-D
    T["odur"] = 1.25
    T["tr3"] = T["to0"] + 1.2
    T["ta3"] = max(word_t(tl, 6, "sphere") + .1, T["tr3"] + 1.6)
    T["cta"] = max(q[7], T["ta3"] + .85)
    return T


DUEL = (0, -80, 80)


def bead_tau(a, t, T):
    """per-bead physical time: during the duel only the vertical and the two 80 degree beads move"""
    if T["td0"] <= t < T["tp0"]:
        if a not in DUEL:
            return 0.0
        if t < T["td1"]:
            return min(Gm.TSTAR, (t - T["td0"]) / (T["td1"] - T["td0"]) * Gm.TSTAR)
        k = M.prog(t, T["td1"] + .18, T["tp0"] - T["td1"] - .2, M.CONTROL)
        return Gm.TSTAR * math.sqrt(max(0.0, 1 - k))
    return tau_at(t, T)


def tau_at(t, T):
    """physical time of the beads on screen and which set is shown"""
    if t < T["tr1"]:
        return 0.0
    if t < T["tw0"]:
        return min(Gm.TSTAR, (t - T["tr1"]) / (T["ta1"] - T["tr1"]) * Gm.TSTAR)
    if t < T["tp0"]:
        k = M.prog(t, T["tw0"], T["tw1"] - T["tw0"], M.CONTROL)
        return Gm.TSTAR * math.sqrt(max(0.0, 1 - k))           # beads glide back up (s ~ tau^2 falls smoothly)
    if t < T["to0"]:
        return min(Gm.TSTAR, (t - T["tp0"]) / (T["tp1"] - T["tp0"]) * Gm.TSTAR)
    if t < T["tr3"]:
        k = M.prog(t, T["to0"], .7, M.CONTROL)
        return Gm.TSTAR * math.sqrt(max(0.0, 1 - k))
    return min(Gm.TSTAR, (t - T["tr3"]) / (T["ta3"] - T["tr3"]) * Gm.TSTAR)


def phase(t, T):
    for name, key in (("cta", "cta"), ("land3", "ta3"), ("slide3", "tr3"), ("orbit", "to0"), ("land2", "tp1"),
                      ("replay", "tp0"), ("rewind", "tw0"), ("land1", "ta1"), ("slide1", "tr1")):
        if t >= T[key]:
            return name
    return "q"


def wire_grow(i, t, T):
    return M.prog(t, T["wire0"] + .11 * i, .3, M.CONTROL)


def extra_grow(j, t, T):
    return M.prog(t, T["to0"] + .25 + .55 * j / len(EXTRA), .3, M.CONTROL)


# ---------------------------------------------------------------- camera / projection
class Cam:
    def __init__(self, s, ph, el, cx, cy):
        self.s, self.cx, self.cy = s, cx, cy
        self.cp, self.sp = math.cos(ph), math.sin(ph)
        self.ce, self.se = math.cos(el), math.sin(el)

    def p(self, x, y, z):
        xr = x * self.cp - y * self.sp
        d = x * self.sp + y * self.cp
        return (self.cx + self.s * xr, self.cy - self.s * (z * self.ce + d * self.se))

    def near(self, x, y, z):
        d = x * self.sp + y * self.cp
        return -d * self.ce + z * self.se


def cam(t, T):
    k = M.prog(t, T["to0"], T["odur"], M.CONTROL)
    push = M.prog(t, 0, 2.2, M.NATURAL)
    s = 790 + 30 * push - 40 * k
    ph = math.radians(38) * k + math.radians(16) * M.prog(t, T["ta3"], 1.2, M.NATURAL) + math.radians(26) * max(0.0, t - T["ta3"] - .6) / 2.5
    el = math.radians(24) * k
    return Cam(s, ph, el, 540.0, PY + 10 * k), k


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def workshop():
    """dark walnut panelling with a warm lamp glow behind the apparatus and two far lamp bokeh"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.empty((H, W, 3), np.float32)
    img[:] = (34, 21, 13)
    bw = 148
    board = (xx // bw).astype(int)
    u = (xx % bw) / bw
    grain = np.sin(yy / 9.0 + _noise((H, W), 3, 14) * 14 + board * 1.7) * .5 + _noise((H, W), 4, 2.5) * .5
    img *= (1 + .16 * grain)[..., None]
    img *= (1 + .10 * np.sin(board * 2.3))[..., None]
    seam = np.exp(-((u * bw) ** 2) / 4) + np.exp(-(((1 - u) * bw) ** 2) / 4)
    img *= (1 - .55 * seam)[..., None]
    # dado rail
    rail = np.exp(-((yy - 1420) / 10) ** 2)
    img += rail[..., None] * np.array((30, 20, 10), np.float32)
    img[yy > 1426] *= .62
    # warm lamp glow behind the ring
    g = np.exp(-((xx - 560) ** 2 + (yy - 900) ** 2) / (2 * 430 ** 2))
    img = img * (.5 + .9 * g[..., None]) + g[..., None] * np.array((60, 36, 14), np.float32)
    bok = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(17)
    for _ in range(14):
        x, y = rng.choice([rng.uniform(-30, 150), rng.uniform(930, W + 30)]), rng.uniform(300, 1500)
        r = rng.uniform(14, 40)
        a = rng.uniform(.10, .26)
        cv2.circle(bok, (int(x), int(y)), int(r), tuple(v * a for v in (255, 190, 110)), -1, cv2.LINE_AA)
    img += cv2.GaussianBlur(bok, (0, 0), 3)
    v = np.clip(1.15 - .55 * np.hypot((xx - 540) / 760, (yy - 900) / 1000) ** 2, .35, 1.0)
    img *= v[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- apparatus
R0 = Gm.D / 2


def ring_pts(C, n=220):
    return [C.p(R0 * math.sin(b), 0.0, -R0 + R0 * math.cos(b)) for b in np.linspace(0, 2 * math.pi, n)]


def circle_pts(C, r, n=160, ph=0.0):
    c, s_ = math.cos(ph), math.sin(ph)
    return [C.p(r * math.sin(b) * c, r * math.sin(b) * s_, -r + r * math.cos(b)) for b in np.linspace(0, 2 * math.pi, n)]


def latitude_pts(C, a_deg, tau, n=90):
    s = Gm.s_at(a_deg, tau)
    a = math.radians(a_deg)
    rr, z = s * math.sin(a), -s * math.cos(a)
    return [C.p(rr * math.cos(b), rr * math.sin(b), z) for b in np.linspace(0, 2 * math.pi, n)]


def draw_stand(img, C):
    """a turned brass post under the ring, down past the dado rail"""
    x, y = C.p(0, 0, -Gm.D)
    G.poly(img, [(x - 13, y + 8), (x + 13, y + 8), (x + 18, H), (x - 18, H)], (70, 50, 26))
    G.poly(img, [(x - 6, y + 8), (x + 1, y + 8), (x + 2, H), (x - 6, H)], (150, 112, 56))
    G.circle(img, (x, y + 14), 16, (120, 88, 40))
    G.circle(img, (x - 4, y + 10), 6, (230, 196, 120))


def draw_ring(img, light, C, flash=0.0):
    pts = ring_pts(C)
    G.polyline(img, pts, (52, 36, 18), 20, closed=True)
    G.polyline(img, pts, BRASS, 13, closed=True)
    # upper-left highlight and a darker lower-right
    n = len(pts)
    hl = [pts[i] for i in range(n) if 0.55 < (i / n) < 0.95]
    G.polyline(img, hl, (255, 232, 170), 4)
    dk = [pts[i] for i in range(n) if 0.1 < (i / n) < 0.45]
    G.polyline(img, dk, (150, 108, 46), 5)
    if flash > 0:
        G.polyline(light, pts, tuple(int(v * flash) for v in GOLD), 26, closed=True)


def draw_clamp(img, C, k=1.0):
    x, y = C.p(0, 0, 0)
    G.rrect(img, (x - 26, y - 46, x + 26, y - 8), 10, (60, 42, 20))
    G.rrect(img, (x - 22, y - 44, x + 22, y - 12), 8, (176, 132, 62))
    G.line(img, (x - 16, y - 38), (x + 10, y - 38), (250, 222, 160), 3)


def wire_seg(img, C, a, ph, g, col, w):
    e = Gm.end(a, ph)
    p0 = C.p(0, 0, 0)
    p1 = C.p(e[0] * g, e[1] * g, e[2] * g)
    G.line(img, p0, p1, col, w)
    return p1


def draw_wires(img, light, t, T, C, k3):
    hi = {}
    hs = M.pulse(t, T["steep"] - .1, 1.0)
    hh = M.pulse(t, T["shallow"] - .1, 1.0)
    for i, (a, ph) in enumerate(W2):
        g = wire_grow(i, t, T)
        if g <= 0:
            continue
        twang = math.exp(-max(0.0, t - (T["wire0"] + .11 * i + .3)) * 9) * (g >= 1)
        p1 = wire_seg(img, C, a, ph, g, (90, 94, 102), 3.4)
        p1 = wire_seg(img, C, a, ph, g, (226, 230, 236), 1.6)
        if twang > .02 and g >= 1:
            # a plucked wire shivers: a faint offset copy
            e = Gm.end(a, ph)
            off = 3.0 * twang * math.sin(t * 90)
            p0 = C.p(0, 0, 0)
            G.line(light, (p0[0] + off, p0[1]), (p1[0] + off, p1[1]), (90, 90, 100), 2)
        if g >= 1:
            G.circle(img, p1, 6.5, (110, 80, 36))
            G.circle(img, p1, 4.5, (236, 200, 120))
        h = hs if a == 0 else (hh if abs(a) == 80 else 0)
        if h > 0:
            G.line(light, C.p(0, 0, 0), p1, tuple(int(v * .9 * h) for v in GOLD), 10)
            hi[a] = h
    if k3 > 0:
        for j, (a, ph) in enumerate(EXTRA):
            g = extra_grow(j, t, T)
            if g <= 0:
                continue
            e = Gm.end(a, ph)
            nr = C.near(*e)
            sh = .62 + .38 * max(-1, min(1, nr / R0 * 1.2))
            col = tuple(int(v * sh) for v in (196, 202, 210))
            p1 = wire_seg(img, C, a, ph, g, col, 1.6)
            if g >= 1:
                G.circle(img, p1, 4.5, tuple(int(v * sh) for v in (236, 200, 120)))
            if g < 1:
                G.circle(light, p1, 9, (120, 100, 60))
    return hi


@functools.lru_cache(8)
def bead_sprite(r):
    return G.sphere(r, BEAD, spec=.75, shine=40, rim=.45, rim_col=(200, 255, 245), ambient=.3)


def beads(img, light, t, T, C, k3):
    """every bead at the model position for the physical time on screen; returns the drawn count"""
    tau = tau_at(t, T)
    ph_ = phase(t, T)
    wires = list(W2) if t < T["to0"] + .25 + .55 else list(W3)
    if t >= T["to0"]:
        wires = list(W2) + [w for j, w in enumerate(EXTRA) if extra_grow(j, t, T) >= 1]
    items = []
    for a, ph in wires:
        p = Gm.pos(a, ph, bead_tau(a, t, T))
        items.append((C.near(*p), a, ph, p))
    items.sort()
    pre = ph_ == "q"
    for i, (nr, a, ph, p) in enumerate(items):
        x, y = C.p(*p)
        if pre:
            # held in the clamp: a tight cluster that quivers until the release
            j = W2.index((a, ph))
            ang = 2 * math.pi * j / 9 + .35
            rr = 0 if j == 0 else 15
            x += rr * math.cos(ang) + 1.2 * math.sin(t * 23 + j)
            y += 6 + rr * .5 * math.sin(ang)
        sc = 1.0 + .16 * max(-1, min(1, nr / R0)) * k3
        rad = int(round((18 - 3 * k3) * sc))
        duel = T["td0"] <= t < T["tp0"] and a not in DUEL
        G.over_center(img, bead_sprite(rad), x, y, alpha=.45 if duel else 1.0)
        if T["td1"] <= t < T["td1"] + .25 and a in DUEL and t < T["tp0"]:
            f = 1 - (t - T["td1"]) / .25
            G.circle(light, (x, y), 30 + 30 * (1 - f), tuple(int(v * f) for v in (190, 255, 240)))
        if t > T["ta3"] + .6:
            # a slow glint runs down the sphere, top to bottom, over and over
            wv = ((t - T["ta3"] - .6) * .7) % 1.3
            f = max(0.0, 1 - abs(wv - (-p[2] / Gm.D)) / .12)
            if f > 0:
                G.circle(light, (x, y), 26, tuple(int(v * .8 * f) for v in (200, 255, 240)))
        landed = tau >= Gm.TSTAR - 1e-9 and ph_ in ("land1", "land2", "land3", "cta")
        if landed:
            land_t = {"land1": T["ta1"], "land2": T["tp1"], "land3": T["ta3"], "cta": T["ta3"]}[ph_]
            f = max(0.0, 1 - (t - land_t) / .5)
            if f > 0:
                gr = (30 + 30 * (1 - f)) if k3 < .5 else (14 + 8 * (1 - f))
                G.circle(light, (x, y), gr, tuple(int(v * f * (1 if k3 < .5 else .45)) for v in (190, 255, 240)))
    return len(items), tau


def circle_of_beads(img, light, t, T, C, k3):
    """the gold circle (sphere) through the beads, and the replay's stamped earlier circles"""
    ph_ = phase(t, T)
    tau = tau_at(t, T)
    out = None
    if ph_ in ("replay", "land2") or (ph_ == "orbit" and t < T["to0"] + .5):
        fade = 1 - M.prog(t, T["to0"], .5)
        base = img.copy()
        # stamped rings at tau_k = k tau*/8
        for kk in range(1, 9):
            tk = Gm.TSTAR * kk / 8
            if tau >= tk - 1e-9 or ph_ != "replay":
                age = M.prog(t, T["tp0"] + (T["tp1"] - T["tp0"]) * kk / 8, .25)
                col = tuple(int(v * (.30 + .25 * (1 - age))) for v in GOLD)
                G.polyline(img, circle_pts(C, Gm.circle_diam(tk) / 2), col, 2, closed=True)
        if fade < 1:
            img[:] = G.mix(base, img, fade)
        if ph_ == "replay" and tau > 0:
            r = Gm.circle_diam(tau) / 2
            pts = circle_pts(C, r)
            G.polyline(img, pts, GOLD, 3.5, closed=True)
            G.polyline(light, pts, tuple(int(v * .7) for v in GOLD), 12, closed=True)
            out = r
    if ph_ in ("slide1",) and tau > .02:
        # first slide: the circle shows only as a faint hint (the replay makes it explicit)
        pass
    if ph_ in ("slide3", "land3", "cta"):
        r = Gm.circle_diam(tau) / 2
        cx, cy = C.p(0, 0, -r)
        rad = r * C.s
        if rad > 4:
            G.sphere_view(img, cx, cy, rad, (230, 180, 90), alpha=.16, spec=.5, rim=.5, rim_col=(255, 220, 150))
            G.circle(img, (cx, cy), rad, GOLD, 3)
            for a in (20, 40, 60, 80):
                G.polyline(img, latitude_pts(C, a, tau), tuple(int(v * .7) for v in GOLD), 2, closed=True)
            G.polyline(img, circle_pts(C, r), GOLD, 3, closed=True)
            G.circle(light, (cx, cy), rad, tuple(int(v * .45) for v in GOLD), 10)
        out = r
    return out


def duel_bars(img, light, t, T):
    """steep vs shallow: length and pull shrink by the same factor (cos 80 = 0.17)"""
    k = M.prog(t, T["td0"] - .25, .3, M.OUT_BACK) * (1 - M.prog(t, T["tp0"] - .15, .2))
    if k <= 0:
        return []
    k1 = min(1.0, k)
    lay = img.copy()
    G.rrect(lay, (84, 1168, 466, 1330), 22, (12, 9, 8))
    G.rrect(lay, (576, 1168, 954, 1330), 22, (12, 9, 8))
    img[:] = G.mix(img, lay, .8 * k1)
    out = []
    for col_i, (title, vals, unit) in enumerate((("LENGTH", (1.00, 0.17), "m"), ("PULL", (9.81, 1.70), "m/s\u00b2"))):
        x0 = 102 + col_i * 492
        Ty.put(img, title, x0, 1194, 30, 900, LIGHT, "lm", k1, tag=f"bt{col_i}")
        for r_i, (lab, v) in enumerate(zip(("steep", "shallow"), vals)):
            y = 1240 + r_i * 52
            full = 94
            Ty.put(img, lab, x0, y, 27, 700, LIGHT, "lm", k1, tag=f"bl{col_i}{r_i}")
            bx = x0 + 116
            g = M.prog(t, T["td0"] - .1 + .15 * r_i, .45, M.CONTROL)
            w = full * v / vals[0] * g
            G.rrect(img, (bx, y - 12, bx + full, y + 12), 8, (40, 32, 24))
            if w > 2:
                G.rrect(img, (bx, y - 12, bx + w, y + 12), 8, (214, 220, 228) if r_i == 0 else GOLD)
            vs = f"{v:.2f} {unit}"
            Ty.put(img, vs, bx + full + 10, y, 27, 800, IVORY, "lm", k1, tag=f"bv{col_i}{r_i}")
            out.append(vs)
    return out


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def clock(tau):
    return f"t = {tau:.2f} s"


def hud_rows(t, T):
    ph_ = phase(t, T)
    tau = tau_at(t, T)
    if ph_ == "q":
        return [("WHICH BEAD HITS THE RING FIRST?", 56, GOLD), ("9 wires from the top, 9 beads let go together", 34, LIGHT)], "q"
    if ph_ == "slide1":
        return [(clock(tau), 66, IVORY), ("slow motion", 34, LIGHT)], "clock"
    if ph_ == "land1" or (ph_ == "rewind" and t < T["steep"] - .1):
        return [("ALL 9 AT 0.45 s", 66, GOLD), ("steep or shallow, the same time", 36, LIGHT)], "land1"
    if ph_ == "rewind":
        if T["td1"] <= t:
            return [("STEEP = SHALLOW: 0.45 s", 58, GOLD), ("longer and faster, or shorter and slower", 36, LIGHT)], "duel"
        if t < T["shallow"] - .1:
            return [("STEEP: 1.00 m LONG", 58, IVORY), ("but pulled hard: 9.81 m/s\u00b2", 36, LIGHT)], "steep"
        return [("SHALLOW: 0.17 m LONG", 58, IVORY), ("but pulled gently: 1.70 m/s\u00b2", 36, LIGHT)], "shallow"
    if ph_ == "replay":
        return [("ONE GROWING CIRCLE", 62, GOLD), (clock(tau), 40, LIGHT)], "circle"
    if ph_ == "land2":
        return [("THE CIRCLE BECOMES THE RING", 54, GOLD), ("at t = 0.45 s, for every wire", 36, LIGHT)], "land2"
    if ph_ == "orbit" and extra_grow(0, t, T) <= 0:
        return [("THE CIRCLE BECOMES THE RING", 54, GOLD), ("at t = 0.45 s, for every wire", 36, LIGHT)], "land2"
    if ph_ == "orbit":
        return [("49 WIRES, EVERY DIRECTION", 56, IVORY), ("all from the same top point", 36, LIGHT)], "orbit"
    if ph_ == "slide3":
        return [("ONE GROWING SPHERE", 62, GOLD), (clock(tau), 40, LIGHT)], "sphere"
    return [("ALL 49 LAND AT 0.45 s", 60, GOLD), ("on one sphere, every direction", 36, LIGHT)], "end"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "clock", "circle", "sphere") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 452), 28, (12, 9, 8))
    img[:] = G.mix(img, lay, .78)
    y = 302
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = f"h{i}"
        if txt.startswith("t = "):
            tag = "clock"
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .64 + 24
    ph_ = phase(t, T)
    rule = ("ring 1 m across, no friction, g = 9.81 m/s\u00b2" if ph_ in ("q", "slide1", "land1", "rewind") else
            "time = \u221a(2D/g): no angle in it" if ph_ in ("replay", "land2") else
            "Galileo, Two New Sciences, 1638")
    Ty.put(img, rule, SX, 428, 28, 700, (196, 180, 160), "mm", .95, tag="rule")
    hud.state = (rows, key, rule)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    C, k3 = cam(t, T)
    img = workshop().copy()
    light = np.zeros_like(img)
    draw_stand(img, C)
    fl = max(M.pulse(t, T["ta1"], .6), .5 * M.pulse(t, T["td1"], .4), M.pulse(t, T["tp1"], .6), M.pulse(t, T["ta3"], .7))
    draw_ring(img, light, C, fl)
    hi = draw_wires(img, light, t, T, C, k3)
    r = circle_of_beads(img, light, t, T, C, k3)
    draw_clamp(img, C)
    n, tau = beads(img, light, t, T, C, k3)
    duel_bars(img, light, t, T)
    glow_only(img, light, 18, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 8, 8))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.state = dict(n=n, tau=tau, r=r, k3=k3)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who picked the steep one."), 1462, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=36, px2=46, gap=48)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    return img


def expected_beads(t, T):
    if t < T["to0"]:
        return 9
    return 9 + sum(1 for j in range(len(EXTRA)) if extra_grow(j, t, T) >= 1)


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    if not fs:
        return out
    rows, key, rule = getattr(hud, "state", ([], "", ""))
    out.append(("beads drawn = wires", fs["n"], expected_beads(t, T)))
    for txt, _, _ in rows:
        if txt.startswith("t = "):
            out.append(("HUD clock = model", txt, clock(tau_at(t, T))))
    if phase(t, T) in ("land1", "land2", "land3", "cta"):
        out.append(("landing claimed only when every bead has landed", round(tau_at(t, T), 6), round(Gm.TSTAR, 6)))
    if fs["r"] is not None:
        out.append(("circle radius = g tau^2 / 4", round(fs["r"], 9), round(Gm.circle_diam(tau_at(t, T)) / 2, 9)))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _hiss(dur, g=.18):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000))
    x = S._bp(rng.standard_normal(len(t)), 2500, 9000)
    env = (t / dur) ** 1.6 * np.minimum(1, (dur - t) / .03)
    return S._norm(x * env, g)


def _chord(freqs, dur=1.8, g=.5):
    parts = [S.glass(f, dur) for f in freqs]
    n = max(len(p) for p in parts)
    out = np.zeros(n, np.float32)
    for p in parts:
        out[:len(p)] += p
    return S._norm(out, g)


def _whoosh(dur=.6, g=.2, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    for i, (a, ph) in enumerate(W2):
        f = 196.0 / math.sqrt(Gm.length(a))
        reg(f"cd_tw{i}", lambda f=f: (S.pluck(f, .9, .5) * .32).astype(np.float32))
        ev.append((f"cd_tw{i}", T["wire0"] + .11 * i + .28))
    reg("cd_snap", lambda: (S.snap() * .5).astype(np.float32))
    d1 = T["ta1"] - T["tr1"]
    reg("cd_hiss1", lambda d1=d1: _hiss(d1, .16))
    reg("cd_land", lambda: _chord([1046.5, 1318.5, 1568.0, 2093.0], 1.8, .55))
    reg("cd_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("cd_sw", lambda: _whoosh(.7, .18))
    reg("cd_sw2", lambda: _whoosh(1.2, .2, 200, 2000))
    ev += [("cd_snap", T["tr1"]), ("cd_hiss1", T["tr1"]), ("cd_land", T["ta1"]), ("cd_thud", T["ta1"]),
           ("cd_sw", T["tw0"]), ("cd_snap", T["td0"]), ("cd_duel", T["td1"]), ("cd_sw", T["td1"] + .08),
           ("cd_snap", T["tp0"])]
    reg("cd_duel", lambda: _chord([1174.7, 1568.0], 1.2, .4))
    for kk in range(1, 9):
        reg(f"cd_tk{kk}", lambda kk=kk: (S.wood(300.0 + 40 * kk) * .28).astype(np.float32))
        ev.append((f"cd_tk{kk}", T["tp0"] + (T["tp1"] - T["tp0"]) * math.sqrt(kk / 8)))
    reg("cd_land2", lambda: _chord([784.0, 1174.7, 1568.0], 1.5, .45))
    ev += [("cd_land2", T["tp1"]), ("cd_sw2", T["to0"])]
    for j in range(0, len(EXTRA), 5):
        reg(f"cd_sp{j}", lambda j=j: (S.pluck(330.0 + 12 * j, .5, .7) * .16).astype(np.float32))
        ev.append((f"cd_sp{j}", T["to0"] + .25 + .55 * j / len(EXTRA) + .28))
    d3 = T["ta3"] - T["tr3"]
    reg("cd_hiss3", lambda d3=d3: _hiss(d3, .18))
    reg("cd_rise", lambda d3=d3: (S.riser(d3) * .14).astype(np.float32))
    reg("cd_land3", lambda: _chord([523.3, 784.0, 1046.5, 1318.5, 1568.0, 2093.0], 2.2, .6))
    ev += [("cd_snap", T["tr3"]), ("cd_hiss3", T["tr3"]), ("cd_rise", T["tr3"]), ("cd_land3", T["ta3"]),
           ("cd_thud", T["ta3"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .3, T["cta"] + 2.6)


def stills(T, end):
    return [0, .5, 1.0, T["tr1"] - .1, (T["tr1"] + T["ta1"]) / 2, T["ta1"] - .1, T["ta1"] + .2, T["tw0"] + .3,
            T["steep"] + .3, T["shallow"] + .3, T["td1"] + .1, T["tp0"] - .2, (T["tp0"] + T["tp1"]) / 2, T["tp1"] - .1, T["tp1"] + .25,
            T["to0"] + .5, T["to0"] + 1.0, (T["tr3"] + T["ta3"]) / 2, T["ta3"] - .1, T["ta3"] + .3, T["cta"] + .5,
            end - .05]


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
                              dips=lambda T: [(T["ta1"] - .1, T["ta1"] + .6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8217,
                              stills=stills, allow=("clock",))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
