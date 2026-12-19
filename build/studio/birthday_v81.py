"""Production B (V7.7): "23 people. What are the odds that two of them share a birthday?"
World: forest-green night with candle-gold accents. Hero assets: 23 person icons; a year wheel of 365 day cells in 12
months. Intuition (not proof): pairs, drawn person by person (22 + 21 + ... + 1 = 253) so the network never saturates;
older fans dim, the current fan is lit. Exact calculation: the pairs are not independent, so each person in turn walks
to a free day while the "no shared birthday" bar multiplies by (365 - k)/365, ending at 49.3 %; the complement, 50.7 %,
crosses the coin-flip notch. Assumptions on screen: 365 equally likely birthdays, leap day ignored.
Maths: concepts_v71.py #1 plus asserts below. Not queued."""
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

ID = "studio-v81-birthday"
N, D = 23, 365
P_NO = [Fr(1)]
for k in range(1, N + 1):
    P_NO.append(P_NO[-1] * Fr(D - (k - 1), D))         # P_NO[k]: k people, all different birthdays
PAIRS = N * (N - 1) // 2
assert PAIRS == 253 == sum(range(1, N))
assert round(float(P_NO[N]), 4) == 0.4927 and round(float(1 - P_NO[N]), 4) == 0.5073 and P_NO[22] > Fr(1, 2) > P_NO[23]
DAYS = sorted(np.random.default_rng(23).choice(D, N, replace=False).tolist())       # one illustrative no-match outcome
ORDER_SEAT = np.random.default_rng(5).permutation(N).tolist()                       # who walks to which day
IVORY, MINT, AMBER, GOLD = G.IVORY, G.MINT, G.AMBER, (246, 206, 120)
CXW, CYW = 540, 900
MONTHS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

beats = [R.Beat(say="Twenty three people. Do at least two share a birthday?",
                show="23 people. Do at least two share a *birthday?*", think=0.15),
         R.Beat(say="Count the pairs instead: two hundred fifty three of them.",
                show="Count the *pairs* instead: *253* of them."),
         R.Beat(say="Pairs overlap, so multiply: each person must miss every birthday taken.",
                show="Pairs overlap, so *multiply:* each person must miss every birthday taken."),
         R.Beat(say="So the odds of a match are just over fifty percent.",
                show="So the odds of a match are just over *50 percent.*"),
         R.Beat(say="Send this to your group chat. Does anyone share a birthday?",
                show="Send this to your group chat. Does anyone share a birthday?")]
CTA = ("Send this to your group chat.", "Does anyone share a birthday?")


def times(tl):
    T = dict(odds=word_t(tl, 0, "share"), b1=tl[1]["start"], pw=word_t(tl, 1, "pairs"), n253=word_t(tl, 1, "253"), b2=tl[2]["start"],
             mult=word_t(tl, 2, "multiply"), each=word_t(tl, 2, "each"), taken=word_t(tl, 2, "taken"),
             b3=tl[3]["start"], fifty=word_t(tl, 3, "50"), cta=tl[4]["start"])
    T["pull"] = 0.0
    T["guess"] = T["odds"] + .1
    T["fans"] = T["pw"] + .12                      # after "Count the pairs": no pluck masks the words
    T["fans_end"] = T["n253"] + .3
    T["walk"] = T["each"] - .2
    T["walk_end"] = max(T["walk"] + 2.2, T["b3"] - .15)
    T["flip"] = T["fifty"] - .25
    T["final"] = T["cta"] - .35
    return T


def geom(t, T):
    """wheel centre and scale: opening close-up on a few people, full view, smaller final arrangement"""
    k0 = M.prog(t, 0, 2.0, M.CONTROL)
    s = M.lerp(1.75, 1.0, k0)
    cy = M.lerp(CYW + 470, CYW, k0)
    kf = M.prog(t, T["final"], .7, M.CONTROL)
    s = M.lerp(s, .8, kf)
    cy = M.lerp(cy, 840, kf)
    return CXW, cy, s


def seat(i, cx, cy, s):
    a = math.radians(-90 + 360 * i / N)
    return cx + 300 * s * math.cos(a), cy + 300 * s * math.sin(a)


def day_angle(d):
    return math.radians(-90 + 360 * (d + .5) / D)


def person(img, x, y, s, col=IVORY, alpha=1.0):
    c = tuple(int(v * alpha) for v in col)
    G.circle(img, (x, y - 11 * s), 10.5 * s, c)
    pts = [(x + 17 * s * math.cos(a), y + 21 * s - 19 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)]
    G.poly(img, pts, c)


def fan_times(T):
    """fan i (person i joins with the 22 - i people after them) starts on an accelerating schedule"""
    return M.accel_times(N - 1, T["fans"], T["fans_end"] - T["fans"] - .3, power=1.9)


def walk_times(T):
    return M.accel_times(N, T["walk"], T["walk_end"] - T["walk"] - .25, power=1.6)


def frame(t, T, tl, end):
    img = G.frame_from("radial", (10, 62, 42), (2, 20, 14), cy=.47, grain=4, vignette=.42)
    cx, cy, s = geom(t, T)
    light = np.zeros_like(img)
    ft = fan_times(T)
    wt = walk_times(T)
    # ---- year wheel: 365 day cells
    occupied = {}
    for j, x in enumerate(wt):
        if t >= x + .35:
            occupied[DAYS[j]] = min(1, (t - x - .35) / .2)
    r1, r2 = 402 * s, 440 * s
    for d in range(D):
        a = day_angle(d)
        ca, sa = math.cos(a), math.sin(a)
        if d in occupied:
            k = occupied[d]
            G.line(light, (cx + (r1 - 10 * s) * ca, cy + (r1 - 10 * s) * sa), (cx + (r2 + 6 * s) * ca, cy + (r2 + 6 * s) * sa),
                   tuple(int(c * (0.4 + 0.6 * k)) for c in GOLD), max(2, 5 * s))
        else:
            wake = M.pulse(t, T["mult"] - .1 + .5 * d / D, .6)
            G.line(img, (cx + r1 * ca, cy + r1 * sa), (cx + r2 * ca, cy + r2 * sa),
                   tuple(int(M.lerp(c, h, wake)) for c, h in zip((36, 96, 70), (120, 200, 150))), max(1, 3.4 * s))
    acc = 0
    for m, n in enumerate(MONTHS):                                     # month separators and initials
        a = math.radians(-90 + 360 * acc / D)
        G.line(img, (cx + (r1 - 6 * s) * math.cos(a), cy + (r1 - 6 * s) * math.sin(a)),
               (cx + (r2 + 8 * s) * math.cos(a), cy + (r2 + 8 * s) * math.sin(a)), (120, 170, 140), max(1, 2 * s))
        am = math.radians(-90 + 360 * (acc + n / 2) / D)
        Ty.put(img, "JFMAMJJASOND"[m], cx + 474 * s * math.cos(am), cy + 474 * s * math.sin(am), 30 * s, 800,
               (150, 200, 170), "mm")
        acc += n
    # ---- pairs, fan by fan: the current fan bright, earlier fans dim (no saturation)
    retract = M.prog(t, T["mult"] - .25, .75, M.CONTROL)      # every pair pulls back into its two people
    net_fade = 1 - retract
    drawn = 0
    if net_fade > 0 and t >= T["fans"]:
        for i, x in enumerate(ft):
            if t < x:
                break
            g = M.prog(t, x, .28, M.NATURAL)
            n_i = N - 1 - i
            cur = (i == len(ft) - 1 or t < ft[i + 1] + .15) and t < T["fans_end"]
            p = seat(i, cx, cy, s)
            for j in range(i + 1, N):
                kj = min(1, max(0, g * 1.6 - .6 * (j - i - 1) / max(1, n_i)))
                if kj <= 0:
                    continue
                q = seat(j, cx, cy, s)
                if retract > 0:                            # retracting: each thread shrinks toward both ends
                    mid = M.lerp(p, q, .5)
                    a_ = M.lerp(p, mid, retract)
                    b_ = M.lerp(q, mid, retract)
                    G.line(img, M.lerp(p, a_, 0), a_, (30, 92, 66), 1)
                    G.line(img, p, a_, tuple(int(c * net_fade) for c in (60, 140, 104)), 1)
                    G.line(img, q, b_, tuple(int(c * net_fade) for c in (60, 140, 104)), 1)
                    continue
                if cur:                                    # the fan being counted: lit, with bloom
                    G.line(light, p, M.lerp(p, q, kj), tuple(int(c * net_fade) for c in (150, 245, 200)), 3)
                else:                                      # counted fans recede: thin, dim, no bloom
                    lit = M.pulse(t, T["fans_end"] - .1, 1.0) * net_fade     # at 253 the whole web lights once
                    base = tuple(int(M.lerp(a_, b_, net_fade)) for a_, b_ in zip((10, 46, 32), (30, 92, 66)))
                    G.line(img, p, M.lerp(p, q, kj), tuple(int(M.lerp(c, h, lit)) for c, h in zip(base, (64, 150, 112))),
                           1 + (lit > .5))
                drawn += kj >= 1
    G.glow(img, light, sigma=14, gain=1.25)
    # ---- people: in their seats, then walking to their (different) birthdays
    for i in range(N):
        sx, sy = seat(i, cx, cy, s)
        j = ORDER_SEAT[i]
        hl = 1.0
        if t >= T["fans"] and t < T["fans_end"] and net_fade > 0:
            hl = .75 + .25 * (1 if any(abs(t - x) < .3 and k == i for k, x in enumerate(ft)) else 0)
        if t >= wt[j]:
            k = M.prog(t, wt[j], .4, M.PRECISE)
            a = day_angle(DAYS[j])
            tx, ty = cx + 372 * s * math.cos(a), cy + 372 * s * math.sin(a)
            x, y = M.arc((sx, sy), (tx, ty), k, lift=-40 * s)
            person(img, x, y, 1.25 * s * M.lerp(1, .78, k), GOLD if k >= 1 else IVORY)
        else:
            person(img, sx, sy, 1.25 * s, IVORY, hl)
    # ---- the top line: question, then the pairs sum, then the exact product
    head = 1 - M.prog(t, T["fans"] - .25, .25)
    if head > 0:
        Ty.put(img, "23 people.", 540, 170, 76, 900, IVORY, "mm", head, tag="h1")
        Ty.put(img, "365 possible birthdays.", 540, 255, 60, 850, IVORY, "mm", head, tag="h1b")
        Ty.put(img, "Do at least two share one?", 540, 335, 48, 750, MINT, "mm", head, tag="h2")
    gk = M.prog(t, T["guess"], .3) * (1 - M.prog(t, T["fans"] - .3, .25))
    if gk > 0:
        Ty.put(img, "Your guess?", 540, 1450, 44, 800, IVORY, "mm", gk, tag="guess")
        for i, sx in enumerate(("5%", "20%", "50%")):
            kk = M.prog(t, T["guess"] + .12 * i, .25, M.OUT_BACK) * gk
            if kk > 0:
                x = 300 + 240 * i
                G.rrect(img, (x - 90, 1500, x + 90, 1578), 39, tuple(int(c * kk) for c in (18, 78, 56)))
                Ty.put(img, sx, x, 1539, 46, 850, MINT, "mm", kk, tag=f"chip{i}")
    sk = M.prog(t, T["fans"], .3) * (1 - M.prog(t, T["mult"] - .3, .3))
    if sk > 0:
        n_done = sum(1 for x in ft if t >= x)
        terms = [str(N - 1 - i) for i in range(n_done)]
        pairs_now = sum(N - 1 - i for i in range(n_done))
        txt = " + ".join(terms[:3]) + (" + \u2026" if n_done > 3 else "") + (" + 1" if n_done == N - 1 else "")
        Ty.put(img, f"{pairs_now} pairs", 540, 205, 96, 900, IVORY if n_done < N - 1 else MINT, "mm", sk,
               scale=1 + .08 * M.pulse(t, T["fans_end"] - .1, .4), tag="pairs")
        Ty.put(img, txt if txt else "22 + \u2026", 540, 300, 46, 750, MINT, "mm", sk, tag="sum")
        frame.pairs = pairs_now
    pk = M.prog(t, T["mult"] + .02, .35) * (1 - M.prog(t, T["final"], .3))
    if pk > 0:
        j_done = sum(1 for x in wt if t >= x + .35)
        Ty.put(img, "No shared birthday:", 540, 180, 46, 800, IVORY, "mm", pk, tag="nb")
        parts = ["365/365", "364/365", "363/365", "\u2026", "343/365"]
        ws = [Ty.measure(p_, 44, 800)[0] for p_ in parts]
        times_w = Ty.measure(" \u00d7 ", 44, 800)[0]
        x = 540 - (sum(ws) + times_w * 4) / 2
        for q, (p_, w_) in enumerate(zip(parts, ws)):
            lit = (q < 3 and j_done > q) or (q == 3 and 3 < j_done < N) or (q == 4 and j_done >= N)
            Ty.put(img, p_, x, 262, 44, 800, GOLD if lit else (140, 180, 160), "lm", pk, tag="prod")
            x += w_
            if q < 4:
                Ty.put(img, " \u00d7 ", x, 262, 44, 800, (140, 180, 160), "lm", pk, tag="prod")
                x += times_w
        Ty.put(img, "pairs overlap (not independent), so the exact answer multiplies", 540, 330, 30, 650, (150, 200, 170), "mm", pk * .95, tag="note1")
        frame.jdone = j_done
    # ---- the bar: probability that everyone so far has a different birthday (true scale), then its complement
    bk = M.prog(t, T["mult"], .35) * (1 - M.prog(t, T["final"], .3))
    if bk > 0:
        j_done = sum(1 for x in wt if t >= x + .35)
        p = float(P_NO[j_done])
        x0, x1, y = 150, 930, 1470
        flip = M.prog(t, T["flip"], .5, M.CONTROL)
        G.rrect(img, (x0, y - 18, x1, y + 18), 18, tuple(int(c * bk) for c in (22, 70, 50)))
        G.rrect(img, (x0, y - 18, x0 + (x1 - x0) * p, y + 18), 18, tuple(int(c * bk) for c in MINT))
        if flip > 0:
            G.rrect(img, (x0 + (x1 - x0) * p, y - 18, x0 + (x1 - x0) * (p + (1 - p) * flip), y + 18), 18,
                    tuple(int(c * bk) for c in AMBER))
        xn = (x0 + x1) / 2
        G.line(img, (xn, y - 36), (xn, y + 36), tuple(int(c * bk) for c in IVORY), 4)
        Ty.put(img, "coin flip", xn, y + 64, 32, 700, IVORY, "mm", bk * .9, tag="notch")
        Ty.put(img, f"no match {p * 100:.1f}%", x0, y - 58, 40, 850, MINT, "lm", bk, tag="pno")
        if flip > 0:
            Ty.put(img, f"match {(1 - p) * 100:.1f}%", x1, y - 58, 40, 850, AMBER, "rm", bk * flip, tag="pyes")
        frame.p = p
    # ---- final: the answer, the principle, the assumptions, the CTA
    ck = M.prog(t, T["flip"] + .2, .45, M.OUT_BACK)                 # the climax: the answer at the centre of the calendar
    if ck > 0:
        pop = 1 + .1 * M.pulse(t, T["flip"] + .2, .5)
        halo = np.zeros_like(img)
        G.circle(halo, (cx, cy), 120 * s, (34, 25, 6))
        halo = cv2.GaussianBlur(halo, (0, 0), 70)
        cv2.add(img, cv2.convertScaleAbs(halo, alpha=1.6 * min(1, ck)), dst=img)
        Ty.put(img, f"{float(1 - P_NO[N]) * 100:.1f}%", cx, cy - 30 * s, 128 * s * pop, 900, GOLD, "mm", min(1, ck), tag="c1")
        Ty.put(img, "chance at least two", cx, cy + 58 * s, 38 * s, 800, IVORY, "mm", min(1, ck), tag="c2")
        Ty.put(img, "share a birthday", cx, cy + 102 * s, 38 * s, 800, IVORY, "mm", min(1, ck), tag="c3")
    fk = M.prog(t, T["final"] + .32, .4)
    if fk > 0:
        Ty.put(img, "23 people make 253 possible pairs:", 540, 200, 46, 850, MINT, "mm", fk, tag="f3")
        Ty.put(img, "pairs grow far faster than people.", 540, 262, 46, 850, MINT, "mm", fk, tag="f3b")
        Ty.put(img, "Assumes 365 equally likely, independent birthdays;", 540, 1352, 29, 650, (160, 205, 178), "mm", fk * .95, tag="f4")
        Ty.put(img, "leap day ignored. Pairs illustrate; the product is exact.", 540, 1392, 29, 650, (160, 205, 178), "mm", fk * .95, tag="f4b")
    sh = 1 - M.prog(t, 1.6, .6)                     # opening close-up: a soft dark band keeps the caption off the icons
    if sh > 0:
        band = getattr(frame, "band", None)
        if band is None:
            yy = np.arange(G.H, dtype=np.float32)
            frame.band = band = np.clip((yy - 1500) / 150, 0, 1)[:, None, None] * .88
        img[:] = (img * (1 - band * sh)).astype(np.uint8)
    Ty.cta_block(img, CTA, 1505, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=48, px2=60, gap=74)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1715, ink=IVORY, accent=GOLD, px=50)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1850, 30, 700, (150, 190, 170), "mm")
    return img


PENTA = [523.3, 587.3, 659.3, 784, 880, 1046.5]
for i in range(N - 1):
    S.register(f"k_pl{i}", (lambda f: (lambda: S.pluck(f, .9, .55) * .34))(PENTA[i % 6] / (2 if i < 6 else 1)))
S.register("k_step", lambda: S.wood(520) * .5)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_chime", lambda: S.glass(1175, 2.0))


def events(T):
    ev = [("k_step", T["guess"] + .12 * i) for i in range(3)]
    ev += [(f"k_pl{i}", x) for i, x in enumerate(fan_times(T))]
    last = -1
    for x in walk_times(T):
        if x - last > .09:
            ev.append(("k_step", x + .35))
            last = x
    ev += [("k_glass", T["flip"]), ("k_chime", T["final"] + .1)]
    return ev


def display(t, T):
    out = []
    if t >= T["fans_end"] and t < T["mult"] - .3 and hasattr(frame, "pairs"):
        out.append(("pairs", frame.pairs, PAIRS))
    if t >= T["walk_end"] + .2 and t < T["final"] and hasattr(frame, "p"):
        out.append(("no match", round(frame.p, 6), round(float(P_NO[N]), 6)))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["fans"], T["fans_end"], .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.4, display=display,
                              tests=lambda T: [(0, T["guess"] + .7), (T["fans"] - .2, T["flip"] + 1.0)], tests_only=test,
                              stills=lambda T, e: [0, 1.0, T["guess"] + .5, T["fans"] + .6, T["fans"] + 1.5, T["fans_end"],
                                                   T["walk"] + .6, T["walk"] + 1.6, T["walk_end"] + .1, T["flip"] + .6,
                                                   T["final"] + .8, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
