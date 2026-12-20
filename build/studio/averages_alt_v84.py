"""Averages alternative v84 (complete, independent production): "Both class averages went up. Nobody improved."
World: a green chalkboard; chalk-drawn score line and class outlines; five paper cut-out students standing at their
scores. Invariant (hero): the whole score line rests on a gold fulcrum at the combined average 60 and never moves.
Signature: the 60 student hops from class A to class B and lands on the SAME spot (score unchanged); the chalk class
outlines redraw; flag A slides 70 -> 75, flag B 45 -> 50; the fulcrum stays locked at 60 (sum 300 unchanged).
Maths: concepts_v71.py #7 plus asserts. Not queued."""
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

ID = "studio-v84-averages-alt"
SCORES = [40, 50, 60, 70, 80]
A0, B0, A1, B1 = [60, 70, 80], [40, 50], [70, 80], [40, 50, 60]
mean = lambda xs: Fr(sum(xs), len(xs))
assert (mean(A0), mean(B0), mean(A1), mean(B1)) == (70, 45, 75, 50)
assert mean(SCORES) == 60 and sum(SCORES) == 300 and mean(B0) < 60 < mean(A0)
CHALK, AMBERC, MINTC, GOLD = (236, 236, 222), (246, 196, 96), (170, 240, 196), (246, 206, 110)
YL = 1000


def X(v):
    return 120 + (v - 30) / 60 * 840


beats = [R.Beat(say="Each class average went up. But nobody improved their score.",
                show="Each class average went *up.* But nobody improved their *score.*"),
         R.Beat(say="One student switched classes. The whole group is still sixty.",
                show="One student switched classes. The whole group is still *60.*"),
         R.Beat(say="Both groups gained, but the total stayed the same.",
                show="Both groups gained, but the total stayed the *same.*"),
         R.Beat(say="Send this to someone who always trusts the averages.",
                show="Send this to someone who always trusts the averages.")]
CTA = ("Send this to someone who", "always trusts the averages.")


@functools.lru_cache(1)
def board():
    rng = np.random.default_rng(9)
    img = G.frame_from("radial", (30, 72, 54), (12, 36, 26), cy=.45, grain=6, vignette=.4)
    smear = cv2.resize(rng.random((24, 14)).astype(np.float32), (G.W, G.H), interpolation=cv2.INTER_CUBIC)
    smear = cv2.GaussianBlur(smear, (0, 0), 30)
    img = np.clip(img.astype(np.float32) + (smear[..., None] - .5) * 26, 0, 255).astype(np.uint8)
    for _ in range(14):                                         # old erased strokes
        x, y = rng.uniform(0, G.W), rng.uniform(0, G.H)
        G.line(img, (x, y), (x + rng.uniform(-260, 260), y + rng.uniform(-40, 40)), (44, 86, 66), int(rng.integers(8, 30)))
    return cv2.GaussianBlur(img, (0, 0), 1.2)


@functools.lru_cache(1)
def grain_mask():
    rng = np.random.default_rng(4)
    m = rng.uniform(.45, 1.0, (G.H, G.W)).astype(np.float32)
    streak = cv2.resize(rng.random((G.H // 6, G.W // 2)).astype(np.float32), (G.W, G.H))
    return np.clip(m * (.75 + .35 * streak), 0, 1)[..., None]


def chalk_apply(img, layer):
    """chalk: the layer's strokes broken by a dusty grain, added onto the board"""
    c = (layer.astype(np.float32) * grain_mask())
    img[:] = np.clip(img.astype(np.float32) * (1 - (c.max(2, keepdims=True) / 255) * .85) + c, 0, 255).astype(np.uint8)


def chalk_text(layer, s, x, y, px, col, anchor="mm", alpha=1.0, w=800):
    Ty.put(layer, s, x, y, px, w, col, anchor, alpha)


def wobbly_rect(layer, box, col, w=4, seed=0, k=1.0):
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    pts = []
    per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for (a, b), (c, d) in zip(per[:-1], per[1:]):
        for u in np.linspace(0, 1, 18, endpoint=False):
            pts.append((a + (c - a) * u + rng.normal(0, 1.6), b + (d - b) * u + rng.normal(0, 1.6)))
    n = max(2, int(len(pts) * k))
    G.polyline(layer, pts[:n], col, w)


def student(img, x, feet, score, scarf, squash=0.0, rot=0.0, k=1.5):
    """a paper cut-out student: body, head, scarf (class colour), score badge"""
    sx, sy = (1 + .14 * squash) * k, (1 - .16 * squash) * k
    bw, bh = 74 * sx, 120 * sy
    top = feet - bh
    G.shadow(img, x + 8, feet + 4, 44 * k, 9 * k, .35)
    G.rrect(img, (x - bw / 2 + 5, top + 34 * sy + 5, x + bw / 2 + 5, feet + 5), 26 * k, (8, 24, 18))
    G.rrect(img, (x - bw / 2, top + 34 * sy, x + bw / 2, feet), 26 * k, (246, 240, 224))
    G.circle(img, (x + 4, top + 20 * sy + 4), 25 * k, (8, 24, 18))
    G.circle(img, (x, top + 20 * sy), 25 * k, (250, 244, 228))
    G.circle(img, (x - 8 * k, top + 18 * sy), 3 * k, (40, 46, 44))
    G.circle(img, (x + 8 * k, top + 18 * sy), 3 * k, (40, 46, 44))
    G.rrect(img, (x - bw / 2 + 2, top + 40 * sy, x + bw / 2 - 2, top + 56 * sy), 6 * k, scarf)
    G.circle(img, (x, top + 86 * sy), 24 * k, (255, 252, 242))
    G.circle(img, (x, top + 86 * sy), 24 * k, tuple(int(c * .8) for c in scarf), 4)
    Ty.put(img, str(score), x, top + 86 * sy, 30 * k, 900, (12, 40, 28), "mm")
    return top


def times(tl):
    T = dict(up=word_t(tl, 0, "up"), but=word_t(tl, 0, "but"), score=word_t(tl, 0, "score"), b1=tl[1]["start"],
             still=word_t(tl, 1, "still"), b2=tl[2]["start"], same=word_t(tl, 2, "same"), cta=tl[3]["start"])
    T["hop"] = -0.2
    T["land"] = T["hop"] + .9
    T["flags"] = T["land"] - .2
    T["check"] = T["but"] - .05
    T["lock"] = T["still"] - .1
    return T


def frame(t, T, tl, end):
    img = board().copy()
    chalk = np.zeros_like(img)
    # the whole group: score line as a beam on the fulcrum at the combined average (never moves, never tilts)
    G.line(chalk, (X(30) - 20, YL + 4), (X(90) + 20, YL + 4), CHALK, 7)
    for v in range(30, 91, 10):
        G.line(chalk, (X(v), YL - 4), (X(v), YL + 16), CHALK, 3)
        chalk_text(chalk, str(v), X(v), YL + 40, 30, (200, 214, 200))
    lock = M.pulse(t, T["lock"], .6)
    fx = X(60)
    G.polyline(chalk, [(fx, YL + 64), (fx - 110, YL + 250), (fx + 110, YL + 250), (fx, YL + 64)], GOLD, 7)
    G.rrect(chalk, (fx - 20, YL + 150, fx + 20, YL + 180), 5, GOLD)
    G.ellipse_arc(chalk, (fx, YL + 150), (14, 16), 0, 180, 360, GOLD, 5)
    chalk_text(chalk, "Everyone: avg 60", fx, YL + 300, 60 * (1 + .08 * lock), GOLD, w=900)
    wk = M.prog(t, T["b1"] + .15, 1.7)                       # the total, written out in chalk: unchanged
    if wk > 0:
        Ty.type_on(chalk, "40 + 50 + 60 + 70 + 80 = 300,  \u00f7 5 = 60", fx, YL + 368, wk, 36, 800, (232, 220, 176), spread=.9, rise=8)
    # class outlines (chalk) redraw as the student lands
    land_k = M.prog(t, T["land"] - .15, .5)
    a_lo = 60 if land_k < .5 else 70
    b_hi = 50 if land_k < .5 else 60
    redraw = abs(land_k - .5) * 2 if 0 < land_k < 1 else 1.0
    wobbly_rect(chalk, (X(a_lo) - 66, YL - 320, X(80) + 66, YL - 8), AMBERC, 6, seed=1, k=redraw)
    wobbly_rect(chalk, (X(40) - 66, YL - 320, X(b_hi) + 66, YL - 8), MINTC, 6, seed=2, k=redraw)
    chalk_text(chalk, "CLASS A", (X(a_lo) + X(80)) / 2, YL - 356, 46, AMBERC, w=900)
    chalk_text(chalk, "CLASS B", (X(40) + X(b_hi)) / 2, YL - 356, 46, MINTC, w=900)
    # class-average flags on the line: original values until the new balance, then the new averages
    fk = M.prog(t, T["flags"], .6, M.CONTROL)
    for col, v0, v1, lab, dy in ((AMBERC, 70, 75, "A", 0), (MINTC, 45, 50, "B", 0)):
        v = v0 + (v1 - v0) * fk
        x = X(v)
        G.poly(chalk, [(x, YL + 10), (x - 14, YL + 40), (x + 14, YL + 40)], col)
        txt = f"{lab} avg {v1} (+5)" if fk >= 1 else f"{lab} avg was {v0}"
        chalk_text(chalk, txt, x + (40 if lab == "A" else -40), YL + 80 + dy, 36, col, w=900)
    # hop path annotation when the narration names the switch
    ak = M.prog(t, T["b1"] - .1, .5) * (1 - M.prog(t, T["b2"] - .2, .3))
    if ak > 0:
        pts = [M.arc((X(60), YL - 290), (X(60), YL - 290), u, lift=0) for u in (0, 1)]
        G.ellipse_arc(chalk, (X(60) - 40, YL - 400), (90, 50), 0, 200, 340, CHALK, 5)
        G.poly(chalk, [(X(60) + 40, YL - 395), (X(60) + 52, YL - 418), (X(60) + 28, YL - 414)], CHALK)
        chalk_text(chalk, "switched class, same score", X(60), YL - 490, 40, CHALK, alpha=ak, w=800)
    chalk_apply(img, chalk)
    # the students (paper cut-outs), standing at their scores
    for v in SCORES:
        if v == 60:
            continue
        student(img, X(v), YL, v, AMBERC if v >= 70 else MINTC)
    hk = M.prog(t, T["hop"], T["land"] - T["hop"], M.LINEAR)
    lift = 260 * 4 * hk * (1 - hk) if 0 < hk < 1 else 0
    squash = M.pulse(t, T["hop"] - .15, .2) + M.pulse(t, T["land"], .25)
    scarf = AMBERC if hk < .5 else MINTC
    student(img, X(60), YL - lift, 60, scarf, squash=squash, rot=0)
    # "nobody improved": an equals mark lands on each badge in turn
    for i, v in enumerate(SCORES):
        ck = M.prog(t, T["check"] + .09 * i, .25, M.OUT_BACK)
        if ck > 0:
            G.rrect(img, (X(v) - 44, YL - 270, X(v) + 44, YL - 228), 18, (14, 60, 40))
            Ty.put(img, "same", X(v), YL - 249, 30, 900, (220, 244, 228), "mm", min(1, ck))
    # headline (complete at frame 0) and the principle
    pk = M.prog(t, T["b2"] - .1, .4)
    Ty.put(img, "Both class averages went up.", 540, 150, 60, 900, (246, 244, 232), "mm", tag="h1")
    Ty.put(img, "Nobody improved their score.", 540, 226, 50, 850, MINTC, "mm", M.prog(t, T["but"] - .1, .3), tag="h2")
    if pk > 0:
        Ty.put(img, "Moving a score that sits strictly between the two", 540, 1430, 34, 800, (240, 240, 228), "mm", pk, tag="p1")
        Ty.put(img, "class averages can lift both. The total never moves.", 540, 1474, 34, 800, (240, 240, 228), "mm", pk, tag="p2")
    Ty.cta_block(img, CTA, 1580, t, T["cta"] - .05, ink=(240, 240, 228), accent=GOLD, px1=46, px2=58, gap=68)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1745, ink=(240, 240, 228), accent=GOLD, px=48)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1870, 28, 700, (170, 200, 184), "mm")
    frame.fk = fk
    return img


S.register("k_hop", lambda: S.stretch(.3, 300, 700) * .5)
S.register("k_land", lambda: S.wood(300) * .7)
S.register("k_chalk", lambda: (S.stretch(.35, 1800, 2600) * .35).astype(np.float32))
S.register("k_tick", lambda: S.wood(620) * .45)
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    ev = [("k_hop", 0.0), ("k_land", T["land"]), ("k_chalk", T["land"] - .1), ("k_chalk", T["flags"] + .1),
          ("k_glass", T["flags"] + .6)] + [("k_chalk", T["b1"] + .15 + .34 * i) for i in range(5)]
    ev += [("k_tick", T["check"] + .09 * i) for i in range(5)]
    ev += [("lock", T["lock"]), ("k_chalk", T["b1"]), ("pen", T["b2"] - .1)]
    return ev


def display(t, T):
    out = [("combined", float(mean(SCORES)), 60.0)]
    if t >= T["flags"] + .6:
        out += [("A flag", round(75 * frame.fk, 4), 75.0)]
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["cta"], T["end"], .7)],
                              lead=0.0, gap=.12, tail=.7, display=display,
                              tests=lambda T: [(0, 1.8), (T["b1"] - .2, T["b2"] + .4)], tests_only=test,
                              stills=lambda T, e: [0, .25, .5, .8, 1.3, T["check"] + .4, T["b1"] + .4, T["lock"] + .2,
                                                   T["b2"] + .5, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
