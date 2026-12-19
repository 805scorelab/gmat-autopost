"""V7.1 motion test 3 (opening + signature): "Move one student. Both class averages go up."
World: warm ivory workshop; lacquered forest-green beams on fulcrums; ivory bevelled score blocks. Hero mechanism:
each fulcrum sits at the class average, so the average is a physical balance point. Signature: the 60 block leaves A
(A tips, its fulcrum slides 70 -> 75, it levels), then lands on B (B tips, its fulcrum slides 45 -> 50, it levels).
Maths: concepts_v71.py #7. Not queued."""
import math
import sys
import pathlib
from fractions import Fraction as Fr

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v71-test-averages"
A0, B0, MOVE = [60, 70, 80], [40, 50], 60
A1, B1 = [70, 80], [40, 50, 60]
mean = lambda xs: Fr(sum(xs), len(xs))
assert (mean(A0), mean(B0), mean(A1), mean(B1)) == (70, 45, 75, 50)
IVORY, FOREST, DEEP, MINT, INK, AMBER = G.IVORY, G.FOREST, G.DEEP, G.MINT, G.INK, G.AMBER
BEAM = (10, 74, 50)
YA, YB = 720, 1250                                  # beam top lines
BW, BT, BS = 860, 24, 96                            # beam length and thickness, block size


def X(v):
    return 140 + (v - 30) / 60 * 800


beats = [R.Beat(say="Move one student to the other class. Each class average goes up.",
                show="Move one student to the other class. Each class average goes *up.*"),
         R.Beat(say="Sixty was below the average of class A, so A goes up to seventy five.",
                show="60 was *below* the average of class A, so A goes up to *75.*"),
         R.Beat(say="But above the average of class B, so B goes up to fifty.",
                show="But *above* the average of class B, so B goes up to *50.*")]


def times(tl):
    T = dict(b1=tl[1]["start"], a_up=word_t(tl, 1, "up"), n75=word_t(tl, 1, "75"), b2=tl[2]["start"],
             b_up=word_t(tl, 2, "up"), n50=word_t(tl, 2, "50"), up0=word_t(tl, 0, "up"))
    T["lift"] = -0.12
    T["slideA"] = T["a_up"] - .35
    T["drop"] = T["b2"] - .1
    T["land"] = T["drop"] + .55
    T["slideB"] = T["b_up"] - .35
    return T


BLOCKS = {}


def blk():
    if not BLOCKS:
        BLOCKS["b"] = G.block(BS, BS, (247, 244, 233), bevel=9, radius=14, top_light=.12)
        BLOCKS["beam"] = G.block(BW, BT, BEAM, bevel=6, radius=10, top_light=.35)
    return BLOCKS


def beam_state(t, T, which):
    """fulcrum value and beam angle (deg, + = clockwise = right end down) for beam A or B"""
    if which == "A":
        tilt_on = M.spring(t, T["lift"] + .15, 0, 1, freq=1.3, damp=3.2) if t > T["lift"] + .15 else 0
        slide = M.prog(t, T["slideA"], .7, M.CONTROL)
        f = 70 + 5 * slide
        settle = M.spring(t, T["slideA"] + .5, 1, 0, freq=1.6, damp=4.5) if t > T["slideA"] + .5 else 1
        ang = 7.5 * tilt_on * max(0, settle) if t < T["slideA"] + .5 else 7.5 * settle
        return f, ang
    tilt_on = M.spring(t, T["land"], 0, 1, freq=1.4, damp=3.4) if t > T["land"] else 0
    slide = M.prog(t, T["slideB"], .7, M.CONTROL)
    f = 45 + 5 * slide
    settle = M.spring(t, T["slideB"] + .5, 1, 0, freq=1.6, damp=4.5) if t > T["slideB"] + .5 else 1
    ang = 8.5 * tilt_on * settle if t < T["slideB"] + .5 else 8.5 * settle
    return f, ang


def rot(px, py, cx, cy, ang):
    a = math.radians(ang)
    dx, dy = px - cx, py - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


def draw_beam(img, t, T, which, scores, y, label, side):
    B = blk()
    f, ang = beam_state(t, T, which)
    fx = X(f)
    pivot = (fx, y + BT)
    # number line
    ny = y + BT + 118
    G.line(img, (X(30), ny), (X(90), ny), (150, 150, 135), 3)
    for v in range(30, 91, 10):
        G.line(img, (X(v), ny - 10), (X(v), ny + 10), (150, 150, 135), 3)
        if 30 < v < 90:
            Ty.put(img, str(v), X(v), ny + 40, 30, 700, (120, 122, 110), "mm", tag=f"nl{which}{v}")
    # the reason: how far 60 sits from this class's average, bracketed on the number line
    if which == "A":
        g = M.prog(t, T["b1"] + .25, .45) * (1 - M.prog(t, T["slideA"] + .2, .3))
        seg, txt, col = (60, 70), "\u221210", (190, 70, 55)
    else:
        g = M.prog(t, T["b2"] + .1, .45) * (1 - M.prog(t, T["slideB"] + .2, .3))
        seg, txt, col = (45, 60), "+15", DEEP
    if g > 0:
        xa, xb = X(seg[0]), X(seg[0]) + (X(seg[1]) - X(seg[0])) * min(1, g * 1.3)
        G.line(img, (xa, ny), (xb, ny), col, 9)
        for xx in (xa, xb):
            G.line(img, (xx, ny - 16), (xx, ny + 16), col, 5)
        Ty.put(img, txt, (X(seg[0]) + X(seg[1])) / 2, ny + 80, 44, 900, col, "mm", g, tag=f"gap{which}")
    # fulcrum (slides along the number line; its apex is the average)
    G.shadow(img, fx, ny - 4, 70, 12, .25)
    G.poly(img, [(fx, y + BT + 4), (fx - 52, ny - 2), (fx + 52, ny - 2)], DEEP)
    G.poly(img, [(fx, y + BT + 4), (fx - 52, ny - 2), (fx - 10, ny - 2)], (0, 92, 60))
    G.circle(img, (fx, y + BT + 6), 7, MINT)
    # beam: a rotated sprite about the pivot
    cx_beam = 540
    bx, by = rot(cx_beam, y + BT / 2, fx, pivot[1], ang)
    G.shadow(img, cx_beam, ny + 6, 420, 10, .10)
    G.over_center(img, B["beam"], bx, by, rot=-ang)
    for v in scores:
        px, py = rot(X(v), y - BS / 2, fx, pivot[1], ang)
        G.shadow(img, px + 4, py + BS / 2 + 4, 44, 8, .25)
        spr = G.transform(B["b"], 1.0, -ang)
        G.over_center(img, spr, px, py)
        Ty.put(img, str(v), px, py, 46, 900, FOREST, "mm")
    # the average, counting with the fulcrum
    lx, anc = (140, "lm") if side == "l" else (940, "rm")
    Ty.put(img, label, lx, y - 190, 34, 800, (110, 115, 100), anc, tag=f"lab{which}")
    up = (f - (70 if which == "A" else 45)) / 5
    col = tuple(int(M.lerp(a, b, up)) for a, b in zip(INK, DEEP))
    Ty.put(img, f"avg {f:.0f}", lx, y - 135, 70, 900, col, anc, tag=f"avg{which}")
    if up > .98:
        dx = Ty.measure(f"avg {f:.0f}", 70, 900)[0]
        ax = lx + dx + 24 if side == "l" else lx - dx - 24
        Ty.put(img, "+5", ax, y - 135, 46, 900, DEEP, "lm" if side == "l" else "rm", M.prog(t, T["slideA" if which == "A" else "slideB"] + .7, .3), tag=f"up{which}")
    return f


def mover(t, T):
    """the 60 block: lifts off A, hovers between the beams during the A explanation, drops onto B"""
    fA, angA = beam_state(t, T, "A")
    start = (X(60), YA - BS / 2)
    hover = (X(60), 1012)                              # clear of A's number line and B's labels
    end = (X(60), YB - BS / 2)
    if t < T["drop"]:
        k = M.prog(t, T["lift"], 1.5, M.NATURAL)
        p = M.arc(start, hover, k, lift=150)
        bob = 6 * math.sin((t - T["lift"]) * 2.4) * k
        return p[0], p[1] + bob, 4 * math.sin(t * 1.7) * k
    k = M.prog(t, T["drop"], .55, (0.5, 0, 0.9, 0.6))
    p = M.lerp(hover, end, k)
    return p[0], p[1], 4 * math.sin(T["drop"] * 1.7) * (1 - k)


def frame(t, T, tl, end):
    img = G.frame_from("radial", (250, 248, 240), (226, 222, 206), cy=.42, grain=3, vignette=.22)
    landed = t >= T["land"]
    draw_beam(img, t, T, "A", A1, YA, "CLASS A", "l")
    fB = draw_beam(img, t, T, "B", B1 if landed else B0, YB, "CLASS B", "r")
    if not landed:
        x, y, r = mover(t, T)
        G.shadow(img, x + 6, y + BS / 2 + 30, 50, 10, .18)
        spr = G.transform(blk()["b"], 1.06, r)
        G.over_center(img, spr, x, y)
        Ty.put(img, "60", x, y, 48, 900, AMBER if t > T["b1"] else FOREST, "mm")
        if T["b1"] - .2 < t < T["drop"]:                       # where 60 sits relative to each average
            a = M.prog(t, T["b1"] - .2, .3)
            Ty.put(img, "below A's 70", x - 74, y - 22, 34, 800, (170, 80, 60), "rm", a * (1 - M.prog(t, T["b2"] - .3, .3)), tag="rel")
            Ty.put(img, "above B's 45", x - 74, y + 26, 34, 800, DEEP, "rm", M.prog(t, T["b2"] - .45, .3), tag="rel2")
    hk = M.prog(t, T["b1"] - .2, .4)
    Ty.put(img, "Move 1 student.", 540, 255, 80, 900, INK, "mm", tag="head")
    Ty.put(img, "Both averages go up.", 540, 350, 56, 750, DEEP, "mm", tag="head2")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1700, ink=INK, accent=DEEP, px=52)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1845, 30, 700, (120, 122, 110), "mm")
    frame.fB = fB
    return img


S.register("k_creak", lambda: S.stretch(.45, 140, 200) * .7)
S.register("k_slide", lambda: S.stretch(.6, 300, 600) * .6)
S.register("k_wood", lambda: S.wood(360))
S.register("k_wood2", lambda: S.wood(300))
S.register("k_thud", S.thud)
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    return [("jump", 0.0), ("k_creak", .1), ("k_slide", T["slideA"]), ("k_wood", T["slideA"] + .55),
            ("k_thud", T["land"]), ("k_wood2", T["land"] + .02), ("k_creak", T["land"] + .08),
            ("pen", T["b1"] + .25), ("pen", T["b2"] + .1), ("k_slide", T["slideB"]), ("k_wood", T["slideB"] + .55), ("k_glass", T["slideB"] + .8)]


def display(t, T):
    out = []
    if t > T["slideA"] + .8:
        out.append(("avgA", 75, int(mean(A1))))
    if t > T["slideB"] + .8:
        out.append(("avgB", round(frame.fB), int(mean(B1))))
    return out


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["land"] - .1, T["land"] + .6, .4)],
                              lead=0.0, gap=.2, tail=1.0, display=display,
                              stills=lambda T, e: [0, .4, 1.2, T["b1"], T["slideA"] + .2, T["slideA"] + .9, T["drop"] + .3,
                                                   T["land"] + .15, T["slideB"] + .1, T["slideB"] + .5, T["slideB"] + 1.0, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words")})
