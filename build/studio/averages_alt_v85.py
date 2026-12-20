"""Averages-alt v85 (complete production; independent of the chalkboard v84): a kinetic brass mobile.
A brass rail is the score axis (30 to 90). Each student is a weighted sphere hanging at its score; class A hangs on the
upper tier, class B on the lower tier (membership is the tier and the collar colour). Strings from each class's spheres
converge on that class's bob, which hangs exactly at the class mean (its centre of mass along the axis). A single gold
needle, fixed at 60, is the combined average of all five; it never moves. The 60 sphere keeps its place on the axis and
its identity; only its tier and collar change from A to B. Both bobs swing right: A 70 -> 75, B 45 -> 50.
Data model: one list of (score, class); every drawn position comes from it. Not queued."""
import functools
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
from fractions import Fraction as Fr

ID = "studio-v85-averages-alt"
SCORES = [60, 70, 80, 40, 50]
BEFORE = ["A", "A", "A", "B", "B"]
AFTER = ["B", "A", "A", "B", "B"]
MOVER = 0


def mean(cls, memb):
    v = [s for s, m in zip(SCORES, memb) if m == cls]
    return Fr(sum(v), len(v))


assert (mean("A", BEFORE), mean("B", BEFORE), mean("A", AFTER), mean("B", AFTER)) == (70, 45, 75, 50)
assert sum(SCORES) == 300 and Fr(sum(SCORES), 5) == 60
assert mean("B", BEFORE) < SCORES[MOVER] < mean("A", BEFORE)
COMB = 60
X0, X1, S0, S1 = 140, 940, 30, 90
RAIL_Y = 610
TIER = {"A": 830, "B": 1090}
BOB = {"A": 975, "B": 1235}
COL = {"A": (78, 196, 150), "B": (238, 132, 110)}
IVORY, GOLD, BRASS = G.IVORY, (246, 204, 98), (196, 160, 92)
BG = (16, 18, 26)


def X(s):
    return X0 + (s - S0) * (X1 - X0) / (S1 - S0)


beats = [R.Beat(say="Each class average went up. But nobody improved their score.",
                show="Each class average went *up.* But nobody improved their *score.*", think=0.1),
         R.Beat(say="One student switched classes. The combined average is still sixty.",
                show="One student *switched classes.* The combined average is still *60.*"),
         R.Beat(say="Any score strictly between the two class means does this, from the higher class to the lower.",
                show="Any score *strictly between* the two class means does this, from the higher class to the lower."),
         R.Beat(say="Send this to someone who thinks averages tell the whole story.",
                show="Send this to someone who thinks averages tell the whole story.")]
CTA = ("Send this to someone who thinks", "averages tell the whole story.")


def times(tl):
    T = dict(up=word_t(tl, 0, "up"), nobody=word_t(tl, 0, "nobody"), b1=tl[1]["start"], switched=word_t(tl, 1, "switched"),
             still=word_t(tl, 1, "still"), b2=tl[2]["start"], strictly=word_t(tl, 2, "strictly"), cta=tl[3]["start"])
    T["move"] = 0.55                       # the transfer happens in the hook: membership shown first, then the switch
    T["move_end"] = T["move"] + 1.1
    return T


def state(t, T):
    """membership weight of the mover in B (0..1) and the bobs' drawn positions (spring toward the live means)"""
    k = M.prog(t, T["move"], T["move_end"] - T["move"], M.CONTROL)
    bob = {}
    for c in "AB":
        m0, m1 = float(mean(c, BEFORE)), float(mean(c, AFTER))
        bob[c] = M.spring(t, T["move_end"] - .25, m0, m1, freq=1.6, damp=3.2) if t > T["move_end"] - .25 else m0
    return k, bob


@functools.lru_cache(8)
def ball(c, r=42):
    return G.sphere(r, c, rim_col=(255, 240, 210), spec=.5)


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    bg = getattr(frame, "bg", None)
    if bg is None:
        frame.bg = bg = G.ground("radial", (30, 34, 46), BG, cy=.42)
    img[:] = bg
    k, bob = state(t, T)
    # strictly-between band (principle)
    sb = M.prog(t, T["strictly"] - .1, .5)
    if sb > 0:
        band = np.zeros_like(img)
        G.rrect(band, (X(45), RAIL_Y + 30, X(45) + (X(70) - X(45)) * M.prog(t, T["strictly"] - .1, .7, M.CONTROL), 1300), 14, (52, 46, 22))
        img[:] = np.clip(img.astype(np.int16) + (band * sb).astype(np.int16), 0, 255).astype(np.uint8)
        Ty.put(img, "strictly between", X(45) + 10, RAIL_Y + 58, 24, 850, GOLD, "lm", sb, tag="sb1")
        Ty.put(img, "45 and 70", X(45) + 10, RAIL_Y + 90, 24, 850, GOLD, "lm", sb, tag="sb2")
    # rail with ticks
    G.rrect(img, (X0 - 30, RAIL_Y - 9, X1 + 30, RAIL_Y + 9), 9, BRASS)
    G.rrect(img, (X0 - 30, RAIL_Y - 9, X1 + 30, RAIL_Y - 4), 4, (236, 206, 140))
    for s in range(30, 91, 10):
        G.line(img, (X(s), RAIL_Y + 10), (X(s), RAIL_Y + 24), (150, 128, 84), 3)
        Ty.put(img, str(s), X(s), RAIL_Y - 34, 28, 700, (170, 160, 140), "mm", tag=f"tk{s}")
    # tiers (membership)
    for c in "AB":
        y = TIER[c]
        G.line(img, (X0 - 20, y - 60), (X1 + 20, y - 60), tuple(int(v * .35) for v in COL[c]), 2)
        Ty.put(img, f"Class {c}", X0 - 20, y - 80, 30, 900, COL[c], "lm", tag=f"cl{c}")
    # the mover's path, traced again while the narration names the switch
    tk2 = M.prog(t, T["switched"] - .15, .7, M.CONTROL) * (1 - M.prog(t, T["strictly"] - .3, .3))
    if tk2 > 0:
        n = int(24 * tk2)
        for j in range(n):
            u = j / 23
            yv = M.lerp(TIER["A"], TIER["B"], u) - 70 * math.sin(math.pi * u)
            G.circle(img, (X(60) - 34 + 0 * u, yv), 4, (214, 190, 150))
        Ty.put(img, "A → B", X(60) - 58, (TIER["A"] + TIER["B"]) / 2 - 30, 30, 900, (230, 214, 180), "rm", tk2, tag="ab")
    # the combined-average needle: fixed, gold, full height
    gl = M.pulse(t, T["still"] + .1, .9) if hasattr(M, "pulse") else 0
    if gl > 0:
        light = np.zeros_like(img)
        G.line(light, (X(COMB), RAIL_Y), (X(COMB), 1308), (120, 96, 30), 14)
        G.glow(img, light, sigma=14, gain=2.0 * gl)
    G.line(img, (X(COMB), RAIL_Y - 8), (X(COMB), 1308), GOLD, 4)
    G.poly(img, [(X(COMB) - 14, RAIL_Y - 4), (X(COMB) + 14, RAIL_Y - 4), (X(COMB), RAIL_Y + 18)], GOLD)
    # spheres, strings and bobs, all from the data model
    pos = []
    for i, s in enumerate(SCORES):
        if i == MOVER:
            y = M.lerp(TIER["A"], TIER["B"], k) - 70 * math.sin(math.pi * k)
            c = tuple(int(M.lerp(a, b, k)) for a, b in zip(COL["A"], COL["B"]))
            cls = "B" if k >= .5 else "A"
        else:
            cls = BEFORE[i]
            y = TIER[cls]
            c = COL[cls]
        sway = 5 * math.sin(t * 1.9 + i)
        pos.append((X(s) + sway, y, c, cls, s))
    for c in "AB":
        bx, by = X(bob[c]), BOB[c]
        for (x, y, col, cls, s), i in zip(pos, range(5)):
            if cls == c:
                w = 1.0 if i != MOVER else (1 - abs(k - .5) * 2) * 0 + (k if c == "B" else 1 - k) * 2 - .0
                G.line(img, (x, y + 38), (bx, by - 26), tuple(int(v * .6 * min(1, max(.15, w))) for v in col), 2)
    for (x, y, col, cls, s) in pos:                                       # thread up to the rail, then the ball
        G.line(img, (x, RAIL_Y + 9), (x, y - 42), (120, 112, 96), 2)
        G.over_center(img, ball(col), x, y)
        Ty.put(img, str(s), x, y + 1, 36, 900, (12, 16, 20), "mm", tag=f"s{s}")
    for c in "AB":
        bx, by = X(bob[c]), BOB[c]
        G.circle(img, (bx, by), 28, COL[c])
        G.circle(img, (bx, by), 15, BG)
        val = round(bob[c]) if t > T["move_end"] + .8 else round(bob[c])
        if c == "A":
            Ty.put(img, f"A average {val}", bx + 42, by + 2, 36, 900, COL[c], "lm", tag="avA")
        else:
            Ty.put(img, f"B average {val}", bx - 42, by + 2, 36, 900, COL[c], "rm", tag="avB")
    Ty.put(img, "all five: 60", X(COMB), 1340, 36, 900, GOLD, "mm", tag="comb")
    up = M.prog(t, T["move_end"] + .3, .4)
    if up > 0:
        Ty.put(img, "70 → 75", X(bob["A"]) + 42, BOB["A"] + 46, 30, 850, COL["A"], "lm", up, tag="upA")
        Ty.put(img, "45 → 50", X(bob["B"]) - 42, BOB["B"] + 46, 30, 850, COL["B"], "rm", up, tag="upB")
    # headline (opening B), the claim of the principle, total
    Ty.put(img, "Both class averages went up.", 540, 262, 56, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Nobody improved their score.", 540, 334, 50, 850, GOLD, "mm", tag="h2")
    tk = M.prog(t, T["still"] - .1, .4) * (1 - M.prog(t, T["strictly"] - .4, .3))
    if tk > 0:
        Ty.put(img, "Same 5 scores, total 300.  300 ÷ 5 = 60 throughout.", 540, 410, 32, 800, (200, 200, 210), "mm", tk, tag="tot")
    pk = M.prog(t, T["strictly"] + .05, .4)
    if pk > 0:
        Ty.put(img, "Move a score strictly between the two class means", 540, 404, 30, 800, (220, 214, 196), "mm", pk, tag="p1")
        Ty.put(img, "from the higher class to the lower (both nonempty):", 540, 444, 30, 800, (220, 214, 196), "mm", pk, tag="p2")
        Ty.put(img, "both class averages rise; the combined average stays.", 540, 484, 30, 800, GOLD, "mm", pk, tag="p3")
    Ty.cta_block(img, CTA, 1405, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=54, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1440, ink=IVORY, accent=GOLD, px=36, maxw=860)
        cap.hide = [(T["cta"] - .4, end + 1), (T["strictly"] - .3, T["cta"])]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 150, 170), "mm")
    frame.bob = bob
    return img


S.register("m_lift", lambda: S.stretch(.35, 400, 900) * .45)
S.register("m_land", lambda: S.wood(300) * .7)
S.register("m_bell", lambda: S.glass(1318, 1.6))
S.register("m_tick", lambda: S.wood(520) * .5)


def events(T):
    return [("m_tick", .05), ("m_lift", T["move"]), ("m_land", T["move_end"] - .05), ("m_bell", T["still"] + .3),
            ("m_tick", T["strictly"])]


def display(t, T):
    bob = getattr(frame, "bob", None)
    out = [("combined", COMB, float(Fr(sum(SCORES), 5)))]
    if bob and t > T["move_end"] + 2.0:
        out += [("A mean", round(bob["A"], 1), 75.0), ("B mean", round(bob["B"], 1), 50.0)]
    if bob and t < T["move"]:
        out += [("A mean", bob["A"], 70.0), ("B mean", bob["B"], 45.0)]
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["cta"], T["end"], .7)],
                              lead=0.0, gap=.08, tail=.45, display=display,
                              tests=lambda T: [(0, T["move_end"] + 1.8)], tests_only=test,
                              stills=lambda T, e: [0, .5, .9, 1.4, T["move_end"] + .6, T["move_end"] + 1.6, T["still"] + .4,
                                                   T["strictly"] + .6, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
