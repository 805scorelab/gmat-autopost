"""Alternative opening + signature test (V8.1): "Each class average went up. But nobody improved their score."
Same mechanism family as averages_v81, new story: the transfer happens in the first second, both averages flip
(+5), a glint passes over all five unchanged scores, then a third balance (both classes together) slides in with its
fulcrum locked at 60: the combined average never moved. Maths: combined mean of 40 50 60 70 80 = 60 before and after."""
import math
import sys
import pathlib
from fractions import Fraction as Fr

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import averages_v81 as AV  # noqa: E402
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v81-averages-alt-test"
ALL = AV.A0 + AV.B0
assert AV.mean(ALL) == AV.mean(AV.A1 + AV.B1) == 60 and sorted(ALL) == sorted(AV.A1 + AV.B1)
YA, YB, YC = 500, 930, 1360

beats = [R.Beat(say="Each class average went up. But nobody improved their score.",
                show="Each class average went *up.* But nobody improved their *score.*"),
         R.Beat(say="One student moved. The combined average is still sixty.",
                show="One student moved. The combined average is still *60.*")]


def times(tl):
    T = dict(up=word_t(tl, 0, "up"), but=word_t(tl, 0, "but"), score=word_t(tl, 0, "score"), b1=tl[1]["start"],
             still=word_t(tl, 1, "still"), sixty=word_t(tl, 1, "60"))
    T.update(lift=-.12, land=.75, slideA=.55, slideB=1.0, below=99, above=99, compose=99, pull=-5)
    T["glint"] = T["but"] - .05
    T["comb"] = T["b1"] - .1
    return T


def combined(img, t, T, y, k):
    if k <= 0:
        return
    off = (1 - k) * 600
    A = AV.assets()
    ny = y + AV.BT + 122
    G.shadow(img, 540 + off, ny + 30, 470, 14, .16 * k)
    G.over_center(img, AV.plinth(), 540 + off, ny + 14, alpha=k)
    G.rrect(img, (AV.X(30) - 10 + off, ny - 5, AV.X(90) + 10 + off, ny + 5), 5, (176, 140, 70))
    for v in range(30, 91, 10):
        G.line(img, (AV.X(v) + off, ny - 12), (AV.X(v) + off, ny + 12), (120, 112, 92), 3)
        if 30 < v < 90:
            Ty.put(img, str(v), AV.X(v) + off, ny + 40, 30, 700, (110, 104, 88), "mm", k)
    AV.brass_fulcrum(img, AV.X(60) + off, y + AV.BT + 2, ny - 8)
    lock = M.pulse(t, T["still"], .5)
    G.circle(img, (AV.X(60) + off, y + AV.BT + 8), 15 + 6 * lock, (1, 119, 77))
    G.over_center(img, A["beam"], 540 + off, y + AV.BT / 2, alpha=k)
    for v in ALL:
        G.shadow(img, AV.X(v) + 5 + off, y + 4, 46, 8, .22 * k)
        G.over_center(img, A["tile"], AV.X(v) + off, y - AV.TS / 2, alpha=k)
        Ty.put(img, str(v), AV.X(v) + off, y - AV.TS / 2, 48, 900, G.AMBER if v == 60 else G.FOREST, "mm", k)
    Ty.put(img, "BOTH CLASSES", 140 + off, y - 196, 34, 800, (110, 115, 100), "lm", k, tag="labC")
    b = Ty.put(img, "avg 60", 140 + off, y - 138, 84, 900, G.INK, "lm", k, scale=1 + .06 * lock, tag="avgC")
    Ty.put(img, "unchanged", b[2] + 24, y - 132, 40, 800, G.DEEP, "lm", k * M.prog(t, T["still"] - .1, .3), tag="unch")


def frame(t, T, tl, end):
    img = G.frame_from("linear", (250, 248, 241), (230, 225, 210), grain=3, vignette=.2)
    AV.draw_class(img, t, T, "A", AV.A0 if t < T["lift"] else AV.A1, YA, "l")
    landed = t >= T["land"]
    AV.draw_class(img, t, T, "B", AV.B1 if landed else AV.B0, YB, "r")
    if T["lift"] <= t < T["land"]:
        p0, p1 = (AV.X(60), YA - AV.TS / 2), (AV.X(60), YB - AV.TS / 2)
        k = M.prog(t, T["lift"], T["land"] - T["lift"], (0.5, 0, 0.35, 1))
        p = M.arc(p0, p1, k, lift=-200)
        G.over_center(img, G.transform(AV.assets()["tile"], 1.06, 180 * k), p[0], p[1])
        Ty.put(img, "60", p[0], p[1], 50, 900, G.AMBER, "mm")
    # the glint: every score is the same as before
    g = M.prog(t, T["glint"], .9, M.CONTROL)
    if 0 < g < 1:
        x = M.lerp(60, 1020, g)
        band = np.zeros_like(img)
        G.poly(band, [(x - 40, 0), (x + 10, 0), (x - 140, G.H), (x - 190, G.H)], (34, 30, 18))
        img[:] = np.clip(img.astype(np.int16) + band, 0, 255).astype(np.uint8)
    sk = M.prog(t, T["score"] - .1, .35) * (1 - M.prog(t, T["comb"] - .1, .3))
    if sk > 0:
        Ty.put(img, "every score unchanged", 540, YC - 120, 52, 900, G.DEEP, "mm", sk, tag="same")
        for i, v in enumerate(ALL):
            x = 200 + 170 * i
            G.over_center(img, AV.assets()["tile"], x, YC + 10, alpha=sk)
            Ty.put(img, str(v), x, YC + 10, 46, 900, G.FOREST, "mm", sk)
            Ty.put(img, "=", x, YC + 90, 46, 900, G.DEEP, "mm", sk)
    combined(img, t, T, YC, M.prog(t, T["comb"] + .22, .6, M.PRECISE))
    Ty.put(img, "Each class average went up.", 540, 165, 58, 900, G.INK, "mm", tag="h1")
    Ty.put(img, "Nobody improved.", 540, 240, 50, 800, G.DEEP, "mm", M.prog(t, T["but"] - .1, .3), tag="h2")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1720, ink=G.INK, accent=G.DEEP, px=50)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1855, 30, 700, (120, 122, 110), "mm")
    return img


def events(T):
    return [("k_lift", 0.0), ("k_thud", T["land"]), ("k_wood", T["land"] + .01), ("k_glass", T["slideA"] + .55),
            ("k_glass2", T["slideB"] + .55), ("pen", T["glint"]), ("k_slide", T["comb"]), ("lock", T["still"])]


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, lead=0.15, gap=.15, tail=.8,
                              stills=lambda T, e: [0, .4, .9, 1.6, T["glint"] + .4, T["score"] + .3, T["comb"] + .3,
                                                   T["comb"] + .8, T["still"] + .2, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
