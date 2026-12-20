"""Averages-alt v86 (V8.6 directive, production D). Built on the v85 brass mobile, with the numerical system rebuilt
(V9.5 sections 2 to 5) and the craft and pacing developed.

Three layers, kept apart:
  A. authoritative data: SCORES and the membership list, which changes at ONE discrete event (the 60 lands in class B,
     T["event"]). Every displayed average is computed from the membership in force at that moment (`truth`).
  B. graphical representation: each class weight hangs on the score axis at its class mean. Between the two valid
     states it travels on a monotone ease (no spring, no overshoot), and while it travels its label is not shown as a
     current value: the authoritative value appears at the authoritative position.
  C. decoration: sway, glints, glow. Never feeds a number.
v85 defect: bob[c] came from motion.spring (overshoot) and the label printed round(bob[c]) -> 45, 48, 52, 49, 50 and
70, 77, 75. Not queued."""
import functools
import math
import sys
import pathlib
from fractions import Fraction as Fr

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v86-averages-alt"
SCORES = [60, 70, 80, 40, 50]
BEFORE = ("A", "A", "A", "B", "B")
AFTER = ("B", "A", "A", "B", "B")
MOVER = 0


def mean(cls, memb):
    v = [s for s, m in zip(SCORES, memb) if m == cls]
    assert v, "both classes must stay nonempty"
    return Fr(sum(v), len(v))


def truth(t, T):
    """layer A: the membership in force at time t, and every average computed from it"""
    memb = AFTER if t >= T["event"] else BEFORE
    return memb, {"A": mean("A", memb), "B": mean("B", memb), "all": Fr(sum(SCORES), len(SCORES))}


# --- authoritative states and invariants ---
assert (mean("A", BEFORE), mean("B", BEFORE)) == (70, 45) and (mean("A", AFTER), mean("B", AFTER)) == (75, 50)
assert sum(SCORES) == 300 and Fr(sum(SCORES), 5) == 60
assert mean("B", BEFORE) < SCORES[MOVER] < mean("A", BEFORE)                       # strictly between
assert sorted(SCORES) == sorted(s for s, m in zip(SCORES, AFTER))                     # nobody's score changes
COMB = 60
X0, X1, S0, S1 = 150, 930, 30, 90
RAIL_Y = 640
TIER = {"A": 850, "B": 1100}
BOB = {"A": 990, "B": 1240}
COL = {"A": (78, 196, 150), "B": (238, 132, 110)}
IVORY, GOLD, BRASS = G.IVORY, (246, 204, 98), (196, 160, 92)
BG = (16, 18, 26)


def X(s):
    return X0 + (s - S0) * (X1 - X0) / (S1 - S0)


beats = [R.Beat(say="Each class average went up. But nobody improved their score.",
                show="Each class average went *up.* But nobody improved their *score.*", think=0.1),
         R.Beat(say="One student switched classes. The combined average is still sixty.",
                show="One student *switched classes.* The combined average is still *60.*"),
         R.Beat(say="It works for any score strictly between the two class means.",
                show="It works for any score *strictly between* the two class means."),
         R.Beat(say="Send this to someone who thinks averages tell the whole story.",
                show="Send this to someone who thinks averages tell the whole story.")]
CTA = ("Send this to someone who thinks", "averages tell the whole story.")


def times(tl):
    T = dict(up=word_t(tl, 0, "up"), nobody=word_t(tl, 0, "nobody"), b1=tl[1]["start"], switched=word_t(tl, 1, "switched"),
             still=word_t(tl, 1, "still"), b2=tl[2]["start"], strictly=word_t(tl, 2, "strictly"), cta=tl[3]["start"])
    T["lift"] = 0.45                        # the 60 leaves class A ...
    T["event"] = T["lift"] + 1.0            # ... and lands in class B: the single discrete membership change
    T["glide"] = .65                        # weights travel to the new means (graphics only)
    return T


def mover_path(t, T):
    """layer B: the 60's drop from tier A to tier B; x stays at 60 (its score never changes)"""
    k = M.prog(t, T["lift"], T["event"] - T["lift"], M.CONTROL)
    return k, M.lerp(TIER["A"], TIER["B"], k) - 80 * math.sin(math.pi * k)


def bob_pos(c, t, T):
    """layer B: graphical weight position; monotone between the two valid means, never past them"""
    m0, m1 = float(mean(c, BEFORE)), float(mean(c, AFTER))
    k = M.prog(t, T["event"], T["glide"], M.CONTROL)
    assert 0.0 <= k <= 1.0
    return M.lerp(m0, m1, k), k


@functools.lru_cache(8)
def ball(c, r=44):
    return G.sphere(r, c, rim_col=(255, 240, 210), spec=.55)


@functools.lru_cache(1)
def backdrop():
    img = G.ground("radial", (34, 38, 52), BG, cy=.45)
    # a quiet back wall: vertical walnut slats behind the mobile
    for x in range(0, G.W, 54):
        img[560:1330, x:x + 50] = (img[560:1330, x:x + 50] * .9 + np.array((10, 8, 6))).clip(0, 255).astype(np.uint8)
    return img


def plumb(img, x, y, col, r=30):
    """a brass-and-enamel plumb weight: the class's centre of mass"""
    G.line(img, (x, y - r - 8), (x, y - r - 20), BRASS, 3)
    pts = [(x, y - r), (x + r * .72, y - r * .2), (x, y + r * 1.05), (x - r * .72, y - r * .2)]
    G.poly(img, pts, tuple(int(v * .7) for v in col))
    G.poly(img, [(x, y - r + 6), (x + r * .5, y - r * .2), (x, y + r * .7)], col)
    G.circle(img, (x, y - r - 6), 6, BRASS)


def frame(t, T, tl, end):
    img = backdrop().copy()
    memb, tr = truth(t, T)
    k_move, y_mov = mover_path(t, T)
    # principle band: scores strictly between the two ORIGINAL class means (45 and 70)
    sb = M.prog(t, T["strictly"] - .15, .7, M.CONTROL) * (1 - M.prog(t, T["cta"] - .3, .3))
    if sb > 0:
        band = np.zeros_like(img)
        G.rrect(band, (X(45), RAIL_Y + 30, X(45) + (X(70) - X(45)) * sb, 1325), 14, (54, 46, 20))
        img[:] = cv2.add(img, band)
        Ty.put(img, "strictly between", X(45) + 10, RAIL_Y + 60, 24, 850, GOLD, "lm", sb, tag="sb1")
        Ty.put(img, "45 and 70", X(45) + 10, RAIL_Y + 92, 24, 850, GOLD, "lm", sb, tag="sb2")
    # engraved brass rail
    G.rrect(img, (X0 - 34, RAIL_Y - 11, X1 + 34, RAIL_Y + 11), 11, BRASS)
    G.rrect(img, (X0 - 34, RAIL_Y - 11, X1 + 34, RAIL_Y - 5), 5, (238, 210, 146))
    G.rrect(img, (X0 - 34, RAIL_Y + 7, X1 + 34, RAIL_Y + 11), 3, (140, 110, 60))
    for s in range(30, 91, 5):
        big = s % 10 == 0
        G.line(img, (X(s), RAIL_Y + 12), (X(s), RAIL_Y + (28 if big else 20)), (150, 126, 80), 3 if big else 2)
        if big:
            Ty.put(img, str(s), X(s), RAIL_Y - 36, 28, 700, (176, 166, 144), "mm", tag=f"tk{s}")
    for c in "AB":
        y = TIER[c]
        G.line(img, (X0 - 24, y - 64), (X1 + 24, y - 64), tuple(int(v * .38) for v in COL[c]), 2)
        Ty.put(img, f"Class {c}", X0 - 24, y - 86, 30, 900, COL[c], "lm", tag=f"cl{c}")
    # persistent reference: where each class mean was (appears once the means have moved)
    ref = M.prog(t, T["event"] + T["glide"], .4)
    if ref > 0:
        for c, old in (("A", 70), ("B", 45)):
            G.ring(img, (X(old), BOB[c]), 26, tuple(int(v * .55 * ref) for v in COL[c]), 2)
            Ty.put(img, f"was {old}", X(old) + (-34 if c == "A" else 34), BOB[c] - 44, 26, 800, tuple(int(v * .8) for v in COL[c]), "mm", ref, tag=f"was{c}")
    # the invariant: combined average needle, fixed at 60; becomes the hero at the end
    hero = M.prog(t, T["cta"] - .9, .6)
    glow = M.pulse(t, T["still"] + .05, .9) + hero * (.55 + .2 * math.sin(t * 3))
    if glow > 0:
        light = np.zeros_like(img)
        G.line(light, (X(COMB), RAIL_Y), (X(COMB), 1325), (120, 96, 30), 16)
        G.glow(img, light, sigma=14, gain=1.6 * glow)
    G.line(img, (X(COMB), RAIL_Y - 8), (X(COMB), 1325), GOLD, 4)
    G.poly(img, [(X(COMB) - 15, RAIL_Y - 4), (X(COMB) + 15, RAIL_Y - 4), (X(COMB), RAIL_Y + 20)], GOLD)
    # spheres and their threads (layer B from layer A; sway is layer C)
    pos = []
    for i, s in enumerate(SCORES):
        if i == MOVER:
            y = y_mov
            col = tuple(int(M.lerp(a, b, k_move)) for a, b in zip(COL["A"], COL["B"]))
        else:
            y, col = TIER[BEFORE[i]], COL[BEFORE[i]]
        pos.append((X(s) + 4 * math.sin(t * 1.7 + i), y, col, memb[i], s))
    bobs = {c: bob_pos(c, t, T) for c in "AB"}
    for c in "AB":
        bx = X(bobs[c][0])
        for x, y, col, cls, s in pos:
            if cls == c:
                G.line(img, (x, y + 44), (bx, BOB[c] - 52), tuple(int(v * .62) for v in col), 2)
    for x, y, col, cls, s in pos:
        G.line(img, (x, RAIL_Y + 11), (x, y - 44), (126, 116, 98), 2)
        G.circle(img, (x, RAIL_Y + 13), 5, BRASS)                      # hook on the rail
        G.over_center(img, ball(col), x, y)
        Ty.put(img, str(s), x, y + 1, 36, 900, (12, 16, 20), "mm", tag=f"s{s}")
    for c in "AB":
        bv, kb = bobs[c]
        plumb(img, X(bv), BOB[c], COL[c])
        # label: the authoritative value at the authoritative position; hidden while the weight travels
        val = tr[c]
        assert val.denominator == 1
        la = 1.0 if kb in (0.0, 1.0) else 0.0
        if t < T["event"]:
            la = 1.0
        if c == "A" and T["lift"] + .3 < t < T["event"]:              # the falling 60 passes through this label
            la = 0.0
        if la > 0:
            Ty.put(img, f"{c} average {int(val)}", X(float(val)), BOB[c] + 62, 34, 900, COL[c], "mm", la, tag=f"av{c}")
    Ty.put(img, f"all five: {int(tr['all'])}", X(COMB), 1356, 36 + 8 * hero, 900, GOLD, "mm", tag="comb")
    # headline, the claim and the principle
    Ty.put(img, "Both class averages went up.", 540, 262, 56, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Nobody improved their score.", 540, 334, 50, 850, GOLD, "mm", tag="h2")
    tk = M.prog(t, T["still"] - .1, .4) * (1 - M.prog(t, T["strictly"] - .45, .3))
    if tk > 0:
        Ty.put(img, "Same 5 scores, total 300.  300 ÷ 5 = 60, before and after.", 540, 414, 31, 800, (205, 205, 214), "mm", tk, tag="tot")
    pk = M.prog(t, T["strictly"] + .05, .4)
    if pk > 0:
        Ty.put(img, "Move a score strictly between the two class means", 540, 404, 30, 800, (220, 214, 196), "mm", pk, tag="p1")
        Ty.put(img, "from the higher class to the lower (both nonempty):", 540, 444, 30, 800, (220, 214, 196), "mm", pk, tag="p2")
        Ty.put(img, "both class averages rise; the combined average stays.", 540, 484, 30, 800, GOLD, "mm", pk, tag="p3")
    Ty.cta_block(img, CTA, 1418, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=40, px2=47, gap=54)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1450, ink=IVORY, accent=GOLD, px=36, maxw=860)
        cap.hide = [(T["cta"] - .4, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 150, 170), "mm")
    frame.shown = {c: (tr[c] if (t < T["event"] or bobs[c][1] in (0.0, 1.0)) and not (c == "A" and T["lift"] + .3 < t < T["event"]) else None) for c in "AB"}
    frame.bobs = bobs
    return img


S.register("m_lift", lambda: S.stretch(.35, 400, 900) * .45)
S.register("m_land", lambda: S.wood(300) * .7)
S.register("m_bell", lambda: S.glass(1318, 1.6))
S.register("m_tick", lambda: S.wood(520) * .5)


def events(T):
    return [("m_tick", .05), ("m_lift", T["lift"]), ("m_land", T["event"] - .03), ("m_bell", T["still"] + .3),
            ("m_tick", T["strictly"]), ("m_bell", T["cta"] - .9)]


def display(t, T):
    """per-frame assertions: shown labels equal the authoritative state; weights never pass a valid mean"""
    out = [("combined", COMB, float(Fr(sum(SCORES), 5)))]
    shown = getattr(frame, "shown", {})
    exp = {"A": 70 if t < T["event"] else 75, "B": 45 if t < T["event"] else 50}
    for c in "AB":
        if shown.get(c) is not None:
            out.append((f"{c} label", int(shown[c]), exp[c]))
        bv, _ = frame.bobs[c]
        lo, hi = sorted((float(mean(c, BEFORE)), float(mean(c, AFTER))))
        out.append((f"{c} weight inside its two valid means", lo - 1e-9 <= bv <= hi + 1e-9, True))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["cta"], T["end"], .7)],
                              lead=0.0, gap=.06, tail=.4, display=display,
                              tests=lambda T: [(0, T["event"] + 1.6)], tests_only=test,
                              stills=lambda T, e: [0, .6, 1.0, T["event"] + .2, T["event"] + .9, T["still"] + .4,
                                                   T["strictly"] + .6, T["cta"] + .3, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
