"""V7.1 motion test 2 (opening + signature): "23 people: better than a coin flip that two share a birthday."
World: night green; 23 glowing ivory nodes on a ring. Hero mechanism: every pair is a thread (253). Signature:
threads arrive star-polygon by star-polygon ({23/1} .. {23/11}), accelerating, each a plucked string rising in pitch;
the pairs counter lands on 253; a gauge fills to 50.7 %, just past the coin-flip notch (true scale).
Assumption on screen: 365 equally likely birthdays, leap day ignored. Maths: concepts_v71.py #1. Not queued."""
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import concepts_v71 as C  # noqa: E402

ID = "studio-v71-test-birthday"
N = 23
P_MATCH = C.R["birthday"][0]                 # 0.5073
PAIRS = math.comb(N, 2)                      # 253
CX, CY, RAD = 540, 930, 380
NODES = [(CX + RAD * math.cos(-math.pi / 2 + 2 * math.pi * i / N), CY + RAD * math.sin(-math.pi / 2 + 2 * math.pi * i / N)) for i in range(N)]
ORDER = [(i, (i + d) % N, d) for d in range(1, 12) for i in range(N)]       # star polygon {23/d}, d = 1..11
assert len(ORDER) == PAIRS and len({frozenset(p[:2]) for p in ORDER}) == PAIRS
IVORY, MINT, AMBER = G.IVORY, G.MINT, G.AMBER
PENTA = [220, 261.6, 293.7, 329.6, 392, 440, 523.3, 587.3, 659.3, 784, 880]
GX0, GX1, GY = 160, 920, 1480

beats = [R.Beat(say="Twenty three people. The odds two share a birthday are better than a coin flip.",
                show="*23 people.* The odds two share a birthday are better than a coin flip."),
         R.Beat(say="Count pairs, not people. Twenty three people make two hundred fifty three pairs.",
                show="Count *pairs,* not people. 23 people make *253 pairs.*"),
         R.Beat(say="So a shared birthday is just over fifty percent likely.",
                show="So a shared birthday is just over *50 percent* likely.")]


def times(tl):
    T = dict(b1=tl[1]["start"], pairs=word_t(tl, 1, "pairs"), n253=word_t(tl, 1, "253"), b2=tl[2]["start"],
             fifty=word_t(tl, 2, "50"), coin=word_t(tl, 0, "coin"))
    T["flood"] = T["pairs"] - .05
    T["flood_end"] = T["n253"] + .25
    T["pre"] = 0.0                                          # the opening: step 1 already drawing at frame 0
    return T


def thread_times(T):
    """first 8 threads arrive slowly during the opening; the rest flood in, accelerating"""
    first = [-1.6 + .21 * i for i in range(40)]               # 8 already strung at frame 0: in progress
    first = [x for x in first if x < T["flood"] - .2]
    rest = M.accel_times(PAIRS - len(first), T["flood"], T["flood_end"] - T["flood"] - .12, power=2.4)
    return first + rest


GROW = .14
_cache = {"n": -1, "layer": None}


def settled_layer(n):
    """threads 0..n-1 fully drawn, accumulated additively (dense areas glow brighter); built incrementally"""
    if n < _cache["n"] or _cache["layer"] is None:
        _cache.update(n=0, layer=np.zeros((G.H, G.W, 3), np.uint8))
    lay = _cache["layer"]
    for k in range(_cache["n"], n):
        i, j, d = ORDER[k]
        tmp = np.zeros_like(lay)
        G.line(tmp, NODES[i], NODES[j], (80, 150, 115) if d == 1 else (36, 68, 53), 3 if d == 1 else 2)
        import cv2
        cv2.add(lay, tmp, dst=lay)
    _cache["n"] = n
    return lay


def frame(t, T, tl, end):
    img = G.frame_from("radial", (8, 52, 34), G.NIGHT, cy=.46, grain=4, vignette=.38)
    ts = frame.ts if getattr(frame, "T", None) is T else None
    if ts is None:
        frame.ts, frame.T = ts, _ = thread_times(T), T
        ts = frame.ts
    done = sum(1 for x in ts if x + GROW <= t)
    light = settled_layer(done).copy()
    for k in range(done, len(ts)):               # threads still growing: bright heads
        if ts[k] > t:
            break
        i, j, d = ORDER[k]
        g = M.prog(t, ts[k], GROW, M.NATURAL)
        a, b = NODES[i], NODES[j]
        G.line(light, a, M.lerp(a, b, g), (150, 230, 190), 3)
    full = M.prog(t, T["flood_end"], .5)
    if full > 0:                                 # the completed web brightens once
        light = np.clip(light.astype(np.int16) * (1 + .5 * M.pulse(t, T["flood_end"], .6)), 0, 255).astype(np.uint8)
    for x, y in NODES:                           # nodes: people (halo, rotated with the web)
        G.circle(light, (x, y), 15, (60, 110, 85))
    ang = -2.5 * t                                # the web turns slowly (degrees)
    import cv2
    Mr = cv2.getRotationMatrix2D((CX, CY), ang, 1.0)
    light = cv2.warpAffine(light, Mr, (G.W, G.H), flags=cv2.INTER_LINEAR)
    G.glow(img, light, sigma=16, gain=1.3)
    ca, sa = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    for n, (x0, y0) in enumerate(NODES):
        x, y = CX + (x0 - CX) * ca - (y0 - CY) * sa, CY + (x0 - CX) * sa + (y0 - CY) * ca
        br = .8 + .2 * math.sin(t * 2.2 + n)
        G.circle(img, (x, y), 15, tuple(int(c * br) for c in IVORY))
        G.circle(img, (x, y), 6, (20, 70, 48))
    # headline (complete at frame 0) -> the pairs counter
    hk = M.prog(t, T["b1"] - .2, .4)
    if hk < 1:
        Ty.put(img, "23 people. 365 days.", 540, 265 - 30 * hk, 78, 850, IVORY, "mm", 1 - hk, tag="head")
        Ty.put(img, "Two share a birthday?", 540, 365 - 30 * hk, 56, 700, MINT, "mm", 1 - hk, tag="head2")
    if t >= T["b1"] + .2:                         # after the headline has gone (no overlap)
        n = sum(1 for x in ts if x <= t)
        a = M.prog(t, T["b1"] + .2, .3)
        Ty.put(img, f"{n}", 540, 270, 150 if n < PAIRS else 150 + 14 * M.pulse(t, T["flood_end"], .4), 900,
               IVORY if n < PAIRS else MINT, "mm", a, tag="count")
        Ty.put(img, "pairs", 540, 380, 50, 700, MINT, "mm", a, tag="count2")
        frame.shown = n
    # the gauge: true scale, coin-flip notch at 50 %
    ga = M.prog(t, T["b2"] - .3, .4)
    if ga > 0:
        f = M.prog(t, T["b2"] + .1, max(.6, T["fifty"] - T["b2"]), M.CONTROL) * P_MATCH
        G.rrect(img, (GX0, GY - 16, GX1, GY + 16), 16, tuple(int(c * ga) for c in (24, 70, 50)))
        if f > 0:
            G.rrect(img, (GX0, GY - 16, GX0 + (GX1 - GX0) * f, GY + 16), 16, tuple(int(c * ga) for c in MINT))
        xn = GX0 + (GX1 - GX0) * .5
        G.line(img, (xn, GY - 34), (xn, GY + 34), tuple(int(c * ga) for c in AMBER), 4)
        Ty.put(img, "coin flip 50%", xn, GY + 66, 36, 700, AMBER, "mm", ga, tag="notch")
        pct = f * 100
        Ty.put(img, f"{pct:.1f}%", 540, GY - 78, 76 if f < P_MATCH else 76 + 8 * M.pulse(t, T["fifty"] + .3, .4), 900,
               MINT, "mm", ga, tag="pct")
        frame.pct = round(pct, 1)
        Ty.put(img, "365 equally likely birthdays, leap day ignored", 540, GY + 118, 30, 600, (150, 190, 170), "mm", ga * .9, tag="note")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1700, ink=IVORY, accent=MINT, px=52)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1845, 30, 700, (150, 190, 170), "mm")
    return img


for d in range(1, 12):
    S.register(f"k_pl{d}", (lambda f: (lambda: S.pluck(f, 1.1, .55) * .45))(PENTA[d - 1]))
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    ts = thread_times(T)
    ev, last = [], -1
    for k, x in enumerate(ts):
        i, j, d = ORDER[k]
        if x < 0:
            continue
        if x - last >= .07 or i == 0:            # a pluck per thread while they are sparse, then about 14 per second
            ev.append((f"k_pl{d}", max(0, x)))
            last = x
    return ev + [("chime", T["flood_end"]), ("swell_up", T["b2"]), ("k_glass", T["fifty"] + .3)]


def display(t, T):
    out = []
    if hasattr(frame, "pct") and t > T["fifty"] + 1.5:
        out.append(("pct", f"{frame.pct:.1f}", f"{P_MATCH * 100:.1f}"))
    if hasattr(frame, "shown") and t > T["flood_end"]:
        out.append(("pairs", frame.shown, PAIRS))
    return out


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["flood"], T["flood_end"] + .3, .3)],
                              lead=0.0, gap=.25, tail=1.0, display=display,
                              stills=lambda T, e: [0, .6, T["b1"] - .1, T["flood"] + .5, T["flood"] + 1.2, T["flood"] + 1.8,
                                                   T["flood_end"], T["flood_end"] + .4, T["b2"] + .3, T["fifty"], T["fifty"] + .5, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words")})
