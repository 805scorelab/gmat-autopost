"""Pizza paradox v87b (release gate, limited correction): the pi/4 note shortened and set larger for phones.
Pizza paradox v87 (V8.7 Part III): diameter-explicit opening with the 18-inch place outlined, no cropping in the
close-up, the extra wedge labelled by what it is ("Extra area = 2 small-pizza slices", not a percentage of an
unstated base), the 12.5% held back until the two empty places have been seen, and the pi/4 cancellation stated.
Pizza paradox v86 (V8.6 directive, production A): the v85 film with one final refinement. The viewer now reads
"Same area. Different shape." during the deformation; the rigorous transformation is unchanged and verified below.
Extra area made the visual hero of the ending. v85 docstring follows.
Pizza paradox v85 (complete production). Corrected mechanism: equal area is not identical shape.
Each 45-degree slice of a 12-inch pizza is carried to the 18-inch board by an explicit area-preserving polar
deformation: radius x s, angle x 1/s^2 (area x 1 at every s), ending at s = 1.5 as a 20-degree sector of radius 9 in,
exactly one 18th of an 18-inch pizza. A macro shot shows the deformation grid on one slice; then the other 15 follow.
On screen: "a graphical area transformation, not a way to move real slices". Layout inside the Reels safe zone.
Maths: concepts_v81.py #1 plus asserts. Not queued."""
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S, warp as W  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import pizza_art_v85 as PA  # noqa: E402

ID = "studio-v87b-pizza"
PPI = 30.0
RB, RS = 9 * PPI, 6 * PPI                          # 270 and 180 px
S_END = 1.5
assert abs(S_END ** 2 * 4 / 9 - 1) < 1e-12 and abs(45 / S_END ** 2 - 20) < 1e-12 and abs(RS * S_END - RB) < 1e-9
assert abs(math.pi * 9 ** 2 / 18 - math.pi * 6 ** 2 / 8) < 1e-12 and abs(18 / 16 - 1.125) < 1e-12
# V8.6 verification in inches: a 12-inch slice (r 6, 45 deg) and an 18-inch slice (r 9, 20 deg) are both 4.5 pi
sec = lambda r, deg: .5 * r * r * math.radians(deg)
assert abs(sec(6, 45) - 4.5 * math.pi) < 1e-12 and abs(sec(9, 20) - 4.5 * math.pi) < 1e-12
for s_ in np.linspace(1, S_END, 501):                                  # every intermediate shape keeps the area
    assert abs(sec(6 * s_, 45 / s_ ** 2) - 4.5 * math.pi) < 1e-9
A_TWO, A_ONE = 2 * math.pi * 6 ** 2, math.pi * 9 ** 2                       # 72 pi and 81 pi square inches
assert abs(A_TWO - 72 * math.pi) < 1e-12 and abs(A_ONE - 81 * math.pi) < 1e-12
assert abs(A_ONE / 18 - sec(6, 45)) < 1e-12                                   # each of the 18 places = one small slice
assert abs((A_ONE - A_TWO) / A_TWO - .125) < 1e-12                           # 12.5% of the TWO small pizzas
assert abs((A_ONE - A_TWO) / A_ONE - 1 / 9) < 1e-12                          # the wedge is 11.1% of the big one: never labelled 12.5%
assert 18 ** 2 == 324 and 12 ** 2 + 12 ** 2 == 288 and abs(324 / 288 - 1.125) < 1e-12   # pi/4 cancels in the ratio
assert abs(math.pi * 9 ** 2 - 2 * math.pi * 6 ** 2 - 9 * math.pi) < 1e-12 and abs(9 * math.pi / (2 * math.pi * 36) - .125) < 1e-12
BIG = (540, 1110)
SMALL = [(300, 630), (780, 630)]
EMPTY = (17, 0)
TARGET = [i for i in range(18) if i not in EMPTY]
IVORY, MINT, AMBER = G.IVORY, G.MINT, G.AMBER
CREAM = (250, 236, 200)
STYLE = "A"                                   # V8.6: Neapolitan chosen over pepperoni (see report)

beats = [R.Beat(say="One eighteen inch pizza, or two twelve inch pizzas?",
                show="One 18 inch pizza, or two 12 inch pizzas?", think=0.25),
         R.Beat(say="Slice each into eight. Stretch every slice, keeping its area.",
                show="Slice each into *eight.* Stretch every slice, keeping its *area.*"),
         R.Beat(say="The big one holds eighteen. Twelve and a half percent more.",
                show="The big one holds *eighteen.* *12.5 percent* more."),
         R.Beat(say="Send this to your pizza ordering friend.", show="Send this to your pizza ordering friend.")]
CTA = ("Send this to your", "pizza-ordering friend.")


def times(tl):
    T = dict(eight=word_t(tl, 1, "eight"), stretch=word_t(tl, 1, "stretch"), area=word_t(tl, 1, "area"),
             big=word_t(tl, 2, "big"), eighteen=word_t(tl, 2, "eighteen"), more=word_t(tl, 2, "more"), cta=tl[3]["start"])
    T["guess"] = tl[0]["end"] - .2
    T["cut"] = T["eight"] - .3
    T["macro"] = T["stretch"] - .25                  # the signature: one slice, close up, with its grid
    T["macro_end"] = T["area"] + .45
    T["cascade"] = T["macro_end"] - .1
    T["cascade_end"] = max(T["cascade"] + 1.6, T["eighteen"] + .2)
    T["result"] = max(T["cascade_end"] + .7, T["more"] - .9)      # the number only after the two empty places are seen
    return T


def slice_params(p, j, t, T):
    """apex, start angle (rad) and radial scale s for slice j of pizza p; angular scale is 1/s^2 by construction"""
    idx = p * 8 + j
    a_src = math.radians(-90 + 45 * j)
    a_dst = math.radians(-90 + 20 * TARGET[idx])
    if idx == 0:
        st, dur = T["macro"], T["macro_end"] - T["macro"]
    else:
        st = T["cascade"] + (T["cascade_end"] - T["cascade"] - .5) * (idx - 1) / 14
        dur = .5                                         # V8.7: fewer slices in flight at once, less overlap
    k = M.prog(t, st, dur, (0.45, 0, 0.3, 1))
    sep = 6 * M.prog(t, T["cut"] + .04 * j, .3, M.OUT_BACK)
    mid = a_src + math.radians(22.5)
    apex0 = (SMALL[p][0] + sep * math.cos(mid), SMALL[p][1] + sep * math.sin(mid))
    apex = M.arc(apex0, BIG, k, lift=60 if idx else 110)
    s = 1 + (S_END - 1) * k
    da = (a_dst - a_src + math.pi) % (2 * math.pi) - math.pi
    return apex, a_src + da * k, s, k


def draw_grid(img, apex, a0, s, alpha):
    """the deformation grid: radial lines every 9 degrees and arcs every quarter radius of the source slice"""
    col = tuple(int(c * alpha * .7) for c in (255, 236, 170))
    for q in range(4):
        ph = math.radians(15 * q)
        pts = [W.warp_point(RS * u / 10, ph, s, apex, a0) for u in range(11)]
        G.polyline(img, pts, col, 2)
    for u in (1 / 3, 2 / 3, 1.0):
        pts = [W.warp_point(RS * u, math.radians(45) * v / 20, s, apex, a0) for v in range(21)]
        G.polyline(img, pts, col, 2)


def scene(t, T):
    img = G.frame_from("radial", (22, 70, 52), (6, 26, 19), cy=.52, grain=6, vignette=.5)
    fl = getattr(scene, "flour", None)
    if fl is None:
        rng = np.random.default_rng(11)
        scene.flour = fl = [(rng.uniform(0, G.W), rng.uniform(0, G.H), rng.uniform(.6, 2.2)) for _ in range(320)]
    for x, y, s_ in fl:
        G.circle(img, (x, y), s_, (92, 126, 106))
    sl = M.prog(t, -0.3, .8, M.PRECISE)               # the board is still sliding in at frame 0
    bx = BIG[0] + (1 - sl) * 520
    G.shadow(img, bx + 16, BIG[1] + 26, RB + 22, RB + 14, .5)
    G.over_center(img, PA.board(int(RB)), bx, BIG[1])
    pk = M.pulse(t, T["big"] - .1, .7)                 # the 18 places light once when named
    if pk > 0:
        for i in range(18):
            ang = math.radians(-90 + 20 * i + 10)
            q = M.pulse(t, T["big"] - .1 + .025 * i, .45)
            if q > 0:
                a = np.linspace(ang - math.radians(10), ang + math.radians(10), 12)
                pts = np.vstack([[BIG], np.stack([BIG[0] + RB * np.cos(a), BIG[1] + RB * np.sin(a)], 1)])
                G.poly(img, pts, tuple(int(M.lerp(c0, c1, q * .5)) for c0, c1 in zip((132, 88, 52), (230, 190, 120))))
    if t >= T["cascade_end"] + .1:                     # the two empty places, lit only once all 16 slices have landed
        gk = M.prog(t, T["cascade_end"] + .1, .5)
        a = np.linspace(math.radians(-110), math.radians(-70), 30)          # places 17 and 0: one 40-degree wedge
        pts = np.vstack([[BIG], np.stack([BIG[0] + RB * np.cos(a), BIG[1] + RB * np.sin(a)], 1)])
        halo = np.zeros_like(img)
        G.poly(halo, pts, (120, 80, 20))
        G.glow(img, halo, sigma=22, gain=1.4 * gk)
        G.poly(img, pts, tuple(int(M.lerp(c0, c1, gk * (.85 + .15 * math.sin(t * 4)))) for c0, c1 in zip((132, 88, 52), AMBER)))
        G.polyline(img, list(pts), tuple(int(c * gk) for c in (255, 236, 180)), 4, closed=True)
        G.line(img, BIG, (BIG[0] + RB * math.cos(math.radians(-90)), BIG[1] - RB), tuple(int(c * gk * .6) for c in (120, 70, 20)), 2)
    landed, flying, onplate = [], [], []
    for p in range(2):
        for j in range(8):
            apex, a0, s, k = slice_params(p, j, t, T)
            (landed if k >= 1 else flying if k > 0 else onplate).append((p, j, apex, a0, s, k))
    for p in range(2):                                 # pizzas still whole, or cut and parted
        sx = SMALL[p][0] - (1 - sl) * 520
        rest = [o for o in onplate if o[0] == p]
        if len(rest) == 8 and t < T["cut"]:
            G.shadow(img, sx + 12, SMALL[p][1] + 18, RS + 10, RS + 4, .45)
            G.over_center(img, PA.pizza(int(RS), STYLE, 5 + p), sx, SMALL[p][1])
        else:
            if rest:
                G.shadow(img, sx + 12, SMALL[p][1] + 18, RS + 10, RS + 4, .45 * len(rest) / 8)
            for (_, j, apex, a0, s, k) in rest:
                draw_slice(img, p, j, (apex[0] - (1 - sl) * 520, apex[1]), a0, 1.0)
    for (p, j, apex, a0, s, k) in landed:
        draw_slice(img, p, j, apex, a0, s)
    for (p, j, apex, a0, s, k) in flying:
        G.shadow(img, apex[0] + 14, apex[1] + 22, RS * s * .3, RS * s * .2, .12)
        draw_slice(img, p, j, apex, a0, s)
        if p == 0 and j == 0:
            draw_grid(img, apex, a0, s, min(1, M.prog(t, T["macro"], .3)) * (1 - M.prog(t, T["macro_end"] - .3, .3)))
    # the cutter rolls through both pizzas in the opening
    for p, (t0, dur) in enumerate(((-0.25, 1.0), (1.0, 1.1))):
        ck = M.prog(t, t0, dur, M.NATURAL)
        if ck <= 0 or t >= T["cut"]:
            continue
        sx = SMALL[p][0] - (1 - sl) * 520
        y_end = SMALL[p][1] - RS + 2 * RS * min(1, ck)
        G.line(img, (sx, SMALL[p][1] - RS), (sx, y_end), (96, 30, 18), 3)
        if ck < 1:
            dist = 2 * RS * ck
            PA.cutter(img, sx, SMALL[p][1] - RS * 1.06 + 2.12 * RS * ck, math.degrees(dist / 44))
    scene.counts = (len(landed), len(flying), len(onplate))
    return img


def draw_slice(img, p, j, apex, a0, s):
    spr = PA.pizza(int(RS), STYLE, 5 + p)
    c = spr.shape[0] / 2
    W.sector_warp(img, spr, (c, c), math.radians(-90 + 45 * j), math.radians(45), RS * 1.03, s, apex, a0)


def frame(t, T, tl, end):
    img = scene(t, T)
    # signature camera: a macro move onto the first slice while it deforms, then back out for the cascade
    mk = M.prog(t, T["macro"] - .1, .5, M.CONTROL) * (1 - M.prog(t, T["macro_end"] - .25, .5, M.CONTROL))
    if mk > 0:
        apex, a0, s, k = slice_params(0, 0, t, T)
        mid = a0 + math.radians(22.5) / (s * s)
        cx, cy = apex[0] + RS * s * .5 * math.cos(mid), apex[1] + RS * s * .5 * math.sin(mid)
        img = G.camera(img, 1 + .1 * mk, M.lerp(540, cx, .35 * mk), M.lerp(960, cy, .35 * mk))   # gentle: nothing cropped
        Ty.REG.clear()
    band = getattr(frame, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip((440 - yy_) / 200, 0, 1) * .72 + np.clip((yy_ - 1390) / 80, 0, 1) * .6)[:, None, None]
    img = (img * (1 - band)).astype(np.uint8)
    # macro annotations: the transformation, stated precisely
    ak = mk
    if ak > .2:
        apex, a0, s, k = slice_params(0, 0, t, T)
        Ty.put(img, "Same area.", 540, 292, 70, 900, CREAM, "mm", ak, tag="m1")
        Ty.put(img, "Different shape.", 540, 372, 70, 900, MINT, "mm", ak, tag="m2")
        G.rrect(img, (150, 1308, 930, 1416), 26, tuple(int(c * ak) for c in (24, 18, 12)))
        Ty.put(img, "Each slice is redrawn with its area kept.", 540, 1338, 33, 800, CREAM, "mm", ak, tag="m3")
        Ty.put(img, "Real slices can't be reshaped like this.", 540, 1388, 30, 700, (214, 200, 170), "mm", ak, tag="m4")
    # headline (complete at frame 0) and the scale assumption
    hk = M.prog(t, T["macro"] - .3, .25)
    if hk < 1:
        Ty.put(img, "One 18-inch pizza or", 540, 262, 64, 900, IVORY, "mm", 1 - hk, tag="h1")
        Ty.put(img, "two 12-inch pizzas?", 540, 338, 64, 900, MINT, "mm", 1 - hk, tag="h2")
        Ty.put(img, "sizes are diameters; round pizzas drawn to scale", 540, 408, 30, 700, (186, 214, 196), "mm",
               (1 - hk) * .95, tag="h3")
    dk = M.prog(t, .15, .35) * (1 - M.prog(t, T["guess"] - .25, .2))            # diameter markers
    if dk > 0:
        col = tuple(int(c * dk) for c in CREAM)
        for (cx_, cy_, r_, lab) in ((SMALL[0][0], SMALL[0][1], RS, "12 in"), (SMALL[1][0], SMALL[1][1], RS, "12 in"), (BIG[0], BIG[1], RB, "18 in")):
            y_ = cy_ + (r_ + 24 if lab != "18 in" else 0)                    # the 18 in arrow runs through the board's centre
            G.line(img, (cx_ - r_, y_), (cx_ + r_, y_), col, 3)
            for e in (-1, 1):
                G.poly(img, [(cx_ + e * r_, y_), (cx_ + e * (r_ - 16), y_ - 9), (cx_ + e * (r_ - 16), y_ + 9)], col)
            G.rrect(img, (cx_ - 54, y_ - 20, cx_ + 54, y_ + 20), 20, tuple(int(c * dk) for c in (14, 36, 26)))
            Ty.put(img, lab, cx_, y_, 30, 900, CREAM, "mm", dk, tag=f"d{lab}{cx_}")
    gk = M.prog(t, T["guess"], .2) * (1 - M.prog(t, T["cut"] - .15, .2))
    if gk > 0:
        for i, s_ in enumerate(("Two 12s", "Same", "One 18")):
            x = 250 + 290 * i
            kk = M.prog(t, T["guess"] + .06 * i, .18, M.OUT_BACK) * gk
            G.rrect(img, (x - 122, 1073, x + 122, 1147), 37, tuple(int(c * kk) for c in (8, 40, 28)))
            Ty.put(img, s_, x, 1110, 44, 850, MINT, "mm", kk, tag=f"chip{i}")
    landed_n = scene.counts[0]
    if T["macro_end"] + .3 <= t < T["result"] + .4:
        Ty.put(img, f"{landed_n} of 18 places", 540, 1392, 44, 900, CREAM, "mm", 1 - M.prog(t, T["result"], .3), tag="cnt")
    rk = M.prog(t, T["result"], .45, M.OUT_BACK)
    if rk > 0:
        k1 = min(1, rk)
        Ty.put(img, "One 18-inch pizza has", 540, 300, 52, 900, IVORY, "mm", k1, tag="r0")
        Ty.put(img, "12.5% more area", 540, 372, 72, 900, AMBER, "mm", k1, scale=.9 + .1 * k1, tag="r1")
        Ty.put(img, "than two 12-inch pizzas combined.", 540, 446, 44, 800, IVORY, "mm", k1, tag="r2")
        Ty.put(img, "81\u03c0 vs 72\u03c0 sq in: the extra 9\u03c0 = 2 small slices.", 540, 504, 34, 800, CREAM, "mm", k1, tag="r3")
    ek = M.prog(t, T["cascade_end"] + .4, .4)
    if ek > 0:
        Ty.put(img, "Extra area = 2 small-pizza slices", 540, 792, 38, 900, AMBER, "mm", ek, tag="ex")
    pr = M.prog(t, T["more"], .4)
    if pr > 0:
        Ty.put(img, "Area grows with the square of the diameter:", 540, 586, 34, 800, MINT, "mm", pr, tag="p1")
        Ty.put(img, "18\u00b2 = 324   vs   12\u00b2 + 12\u00b2 = 288", 540, 636, 44, 900, MINT, "mm", pr, tag="p2")
        Ty.put(img, "area = \u03c0/4 \u00d7 diameter\u00b2, so the \u03c0/4 cancels", 540, 692, 31, 800, (186, 214, 196), "mm", pr, tag="p3")
    Ty.cta_block(img, CTA, 1410, t, T["cta"] - .05, ink=IVORY, accent=AMBER, px1=44, px2=58, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1448, ink=IVORY, accent=AMBER, px=42, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1), (T["macro"] - .1, T["macro_end"] + .2)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 200, 170), "mm")
    return img


S.register("k_roll", lambda: (S.stretch(1.0, 160, 220) * .45).astype(np.float32))
S.register("k_slide", lambda: S.stretch(.5, 200, 120) * .5)
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_cut", lambda: S.snap() * .55)
S.register("k_dough", lambda: (S.stretch(1.4, 140, 260) * .55).astype(np.float32))
S.register("k_land", lambda: S.wood(300) * .45)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_chime", lambda: S.glass(1175, 1.8))


def events(T):
    ev = [("k_roll", 0.0), ("k_slide", .05), ("k_roll", 1.0)] + [("k_tick", T["guess"] + .06 * i) for i in range(3)]
    ev += [("k_cut", T["cut"] + .04 * j) for j in range(8)]
    ev += [("k_dough", T["macro"]), ("k_land", T["macro_end"])]
    ev += [("k_land", T["cascade"] + (T["cascade_end"] - T["cascade"] - .8) * i / 14 + .8) for i in range(15)]
    return ev + [("k_glass", T["cascade_end"] - .1), ("k_chime", T["result"]), ("pen", T["more"])]


def display(t, T):
    out = []
    for p in range(2):
        for j in range(8):
            _, _, s, _ = slice_params(p, j, t, T)
            area = .5 * (RS * s) ** 2 * (math.radians(45) / (s * s))
            out.append((f"area {p}{j}", round(area, 6), round(.5 * RS ** 2 * math.radians(45), 6)))
    if t >= T["result"]:
        out.append(("landed", scene.counts[0], 16))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["macro"], T["cascade_end"], .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(T["cut"] - .1, T["result"] + .6)], tests_only=test,
                              stills=lambda T, e: [0, .5, 1.5, T["guess"] + .3, T["cut"] + .4, T["macro"] + .3, T["macro"] + .9,
                                                   T["macro_end"] - .2, T["cascade"] + .8, T["cascade_end"] + .1, T["result"] + .6, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
