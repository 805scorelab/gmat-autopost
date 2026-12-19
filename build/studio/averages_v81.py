"""Production C (V7.7): "Move one student to the other class. Each class average goes up."
World: a warm ivory workshop; lacquered green wood beams with grain and brass caps, machined brass fulcrums, ivory
ceramic score tiles. Mechanism: each fulcrum stands at its class average (the balance point), derived from the scores.
Signature: one transfer disturbs both systems at once (A tips as 60 leaves, B tips as it lands); then each fulcrum
slides to its new average and levels. Labels never show an intermediate average: "was 70" until the new balance, then
"avg 75". Composition: close-up on class A, pull back to both classes, final arrangement with the principle.
Maths: concepts_v71.py #7 plus asserts below. Not queued."""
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

ID = "studio-v81-averages"
A0, B0, MOVE = [60, 70, 80], [40, 50], 60
A1, B1 = [70, 80], [40, 50, 60]
mean = lambda xs: Fr(sum(xs), len(xs))
MA0, MB0, MA1, MB1 = (int(mean(x)) for x in (A0, B0, A1, B1))
assert (MA0, MB0, MA1, MB1) == (70, 45, 75, 50) and MB0 < MOVE < MA0       # 60 lies between the two averages
INK, DEEP, FOREST, MINT, AMBER, TRAP = G.INK, G.DEEP, G.FOREST, G.MINT, G.AMBER, (184, 64, 52)
BW, BT, TS = 860, 36, 100


def X(v):
    return 140 + (v - 30) / 60 * 800


beats = [R.Beat(say="Move one student. Each class average goes up.",
                show="Move one student. Each class average goes *up.*"),
         R.Beat(say="Sixty sits below class A's average, so A rises to seventy five.",
                show="60 sits *below* class A's average, so A rises to *75.*"),
         R.Beat(say="Above class B's average: B rises to fifty.",
                show="*Above* class B's average: B rises to *50.*"),
         R.Beat(say="Any score strictly between the two class means does this.",
                show="Any score *strictly between* the two class means does this."),
         R.Beat(say="Send this to someone who thinks that's impossible.",
                show="Send this to someone who thinks that's impossible.")]
CTA = ("Send this to someone who", "thinks that's impossible.")


def times(tl):
    T = dict(each=word_t(tl, 0, "each"), b1=tl[1]["start"], below=word_t(tl, 1, "below"), rA=word_t(tl, 1, "rises"),
             b2=tl[2]["start"], above=word_t(tl, 2, "above"), rB=word_t(tl, 2, "rises"), b3=tl[3]["start"],
             between=word_t(tl, 3, "between"), cta=tl[4]["start"])
    T["pull"] = T["each"] - .3
    T["lift"] = T["b1"] - .15
    T["land"] = T["lift"] + 1.05
    T["slideA"] = T["rA"] - .15
    T["slideB"] = T["rB"] - .15
    T["compose"] = T["b3"] - .1
    return T


# ---------------------------------------------------------------------------------------------- hero assets
_A = {}


def assets():
    if _A:
        return _A
    rng = np.random.default_rng(4)
    # lacquered green wood beam with grain and brass end caps
    h, w = BT, BW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = cv2.resize(rng.random((4, 40)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    grain = np.sin(yy * 0.85 + warp * 9 + np.sin(xx / 90) * 1.5)
    fine = cv2.resize(rng.random((h, w // 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    base = np.array((16, 78, 54), np.float32)
    col = base * (0.86 + 0.1 * grain[..., None] + 0.08 * fine[..., None])
    col *= (1.25 - 0.55 * (yy / h))[..., None]                          # lit from above
    col[:3] = col[:3] * .6 + 255 * .4 * np.array([.75, .95, .85])        # lacquer highlight on the top edge
    for x0, x1 in ((0, 18), (w - 18, w)):                               # brass caps
        g = (1.3 - yy[:, x0:x1] / h * .7)[..., None]
        col[:, x0:x1] = np.array((200, 160, 80), np.float32) * g
    m = np.zeros((h * 3, w * 3), np.uint8)
    G.rrect(m, (0, 0, w * 3 - 1, h * 3 - 1), 24, 255)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    _A["beam"] = np.dstack([np.clip(col, 0, 255), m]).astype(np.uint8)
    # ivory ceramic tile
    _A["tile"] = G.block(TS, TS, (248, 245, 234), bevel=10, radius=18, top_light=.14)
    return _A


def plinth():
    if "plinth" not in _A:
        _A["plinth"] = G.block(BW + 40, 44, (226, 220, 204), bevel=8, radius=12, top_light=.2)
    return _A["plinth"]


def brass_fulcrum(img, fx, top, base_y):
    hw = 56
    G.shadow(img, fx + 8, base_y + 4, 78, 12, .28)
    G.poly(img, [(fx, top), (fx - hw, base_y), (fx + hw, base_y)], (150, 116, 52))
    G.poly(img, [(fx, top), (fx - hw, base_y), (fx - 6, base_y)], (214, 178, 96))         # lit facet
    G.line(img, (fx, top + 2), (fx - hw + 3, base_y - 1), (246, 222, 150), 2)
    G.rrect(img, (fx - hw - 10, base_y - 2, fx + hw + 10, base_y + 12), 5, (110, 84, 36))
    G.circle(img, (fx, top + 6), 9, (232, 206, 130))
    G.circle(img, (fx - 2, top + 4), 3.5, (255, 246, 210))


def rot(px, py, cx, cy, ang):
    a = math.radians(ang)
    dx, dy = px - cx, py - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


def beam_state(t, T, which):
    """fulcrum value (physical position, not a label) and beam angle (deg, + = right end down)"""
    disturb = T["lift"] + .1 if which == "A" else T["land"]
    slide_t = T["slideA"] if which == "A" else T["slideB"]
    f0, f1, amp = (MA0, MA1, 7.5) if which == "A" else (MB0, MB1, 9.0)
    tip = M.spring(t, disturb, 0, 1, freq=1.6, damp=5.5) if t > disturb else 0.0
    slide = M.prog(t, slide_t, .55, M.CONTROL)
    level = M.spring(t, slide_t + .4, 1, 0, freq=2.2, damp=7.0) if t > slide_t + .4 else 1.0
    return f0 + (f1 - f0) * slide, amp * tip * level


def layout(t, T):
    k = M.prog(t, T["compose"], .8, M.CONTROL)
    return M.lerp(690, 545, k), M.lerp(1210, 985, k)


def draw_class(img, t, T, which, scores, y, side, hide=None):
    A = assets()
    f, ang = beam_state(t, T, which)
    fx = X(f)
    pivot_y = y + BT
    ny = y + BT + 122
    # stone plinth and brass scale rail
    G.shadow(img, 540, ny + 30, 470, 14, .16)
    G.over_center(img, plinth(), 540, ny + 14)
    G.rrect(img, (X(30) - 10, ny - 5, X(90) + 10, ny + 5), 5, (176, 140, 70))
    G.rrect(img, (X(30) - 10, ny - 5, X(90) + 10, ny - 1), 3, (232, 204, 140))
    for v in range(30, 91, 5):
        big = v % 10 == 0
        G.line(img, (X(v), ny - (12 if big else 6)), (X(v), ny + (12 if big else 6)), (120, 112, 92), 3 if big else 2)
        if big and 30 < v < 90:
            Ty.put(img, str(v), X(v), ny + 40, 30, 700, (110, 104, 88), "mm", tag=f"nl{which}{v}")
    # the reason: distance of 60 from this class's average
    if which == "A":
        g = M.prog(t, T["below"] - .1, .4) * (1 - M.prog(t, T["slideA"] + .7, .3))
        seg, txt, col = (60, 70), "60 is 10 below", TRAP
    else:
        g = M.prog(t, T["above"] - .1, .4) * (1 - M.prog(t, T["slideB"] + .7, .3))
        seg, txt, col = (45, 60), "60 is 15 above", DEEP
    if g > 0:
        xa, xb = X(seg[0]), X(seg[0]) + (X(seg[1]) - X(seg[0])) * min(1, g * 1.4)
        G.line(img, (xa, ny), (xb, ny), col, 10)
        for xx in (xa, xb):
            G.line(img, (xx, ny - 17), (xx, ny + 17), col, 5)
        Ty.put(img, txt, (X(seg[0]) + X(seg[1])) / 2, ny + 84, 40, 850, col, "mm", g, tag=f"gap{which}")
    brass_fulcrum(img, fx, pivot_y + 2, ny - 8)
    bx, by = rot(540, y + BT / 2, fx, pivot_y, ang)
    G.shadow(img, 540, ny + 20, 430, 10, .08)
    G.over_center(img, A["beam"], bx, by, rot=-ang)
    for v in scores:
        if v == hide:
            continue
        px, py = rot(X(v), y - TS / 2, fx, pivot_y, ang)
        sq = 0.0
        if which == "B" and v == MOVE:
            sq = M.pulse(t, T["land"], .28)
        G.shadow(img, px + 5, py + TS / 2 + 4, 46, 8, .25)
        spr = G.transform(A["tile"], 1.0, -ang)
        if sq:
            spr = cv2.resize(spr, (int(spr.shape[1] * (1 + .12 * sq)), int(spr.shape[0] * (1 - .14 * sq))))
            py += TS * .07 * sq
        G.over_center(img, spr, px, py)
        Ty.put(img, str(v), px, py, 48, 900, AMBER if v == MOVE and t > T["lift"] - .4 else FOREST, "mm")
    # the average label: original, then "was", then the new balance (no intermediate values)
    lx, anc = (140, "lm") if side == "l" else (940, "rm")
    f0, f1 = (MA0, MA1) if which == "A" else (MB0, MB1)
    disturb = T["lift"] if which == "A" else T["land"]
    settled = (T["slideA"] if which == "A" else T["slideB"]) + .55
    Ty.put(img, f"CLASS {which}", lx, y - 196, 34, 800, (110, 115, 100), anc, tag=f"lab{which}")
    if t < disturb:
        Ty.put(img, f"avg {f0}", lx, y - 138, 72, 900, INK, anc, tag=f"avg{which}")
    elif t < settled:
        b = Ty.put(img, f"was {f0}", lx, y - 138, 72, 900, (150, 150, 140), anc, tag=f"avg{which}")
        G.line(img, (b[0] + 6, y - 132), (b[0] + 6 + (b[2] - b[0] - 12) * M.prog(t, disturb, .3), y - 138), TRAP, 6)
    else:
        k = M.prog(t, settled, .3, M.OUT_BACK)
        w_, _ = Ty.measure(f"avg {f1}", 84, 900)
        x0 = lx - 18 if side == "l" else lx - w_ - 18
        G.rrect(img, (x0, y - 186, x0 + w_ + 36, y - 92), 47, tuple(int(M.lerp(c, m_, min(1, k))) for c, m_ in zip((240, 236, 222), (196, 246, 212))))
        b = Ty.put(img, f"avg {f1}", lx, y - 138, 84, 900, DEEP, anc, scale=.88 + .12 * min(1, k), tag=f"avg{which}")
        cxb = b[2] + 52 if side == "l" else b[0] - 52
        G.circle(img, (cxb, y - 139), 34 * min(1, k), DEEP)
        Ty.put(img, "+5", cxb, y - 139, 38, 900, (240, 252, 244), "mm", min(1, k), tag=f"up{which}")
    return f


def tile_flight(t, T, ya, yb):
    """the signature: 60 lifts off A and lands on B along a lifted arc, with a fading trail"""
    fA, angA = beam_state(T["lift"], T, "A")
    p0 = rot(X(MOVE), ya - TS / 2, X(MA0), ya + BT, 0)
    p1 = (X(MOVE), yb - TS / 2)
    k = M.prog(t, T["lift"], T["land"] - T["lift"], (0.5, 0, 0.35, 1))
    p = M.arc(p0, p1, k, lift=-300)
    spin = 180 * M.prog(t, T["lift"], T["land"] - T["lift"], (0.3, 0, 0.2, 1)) - 8 * math.sin(math.pi * k)
    return p, spin, k


def scene(t, T, tl, end, with_b=True):
    img = G.frame_from("linear", (250, 248, 241), (230, 225, 210), grain=3, vignette=.2)
    ya, yb = layout(t, T)
    flying = T["lift"] <= t < T["land"]
    landed = t >= T["land"]
    draw_class(img, t, T, "A", A0 if t < T["lift"] else A1, ya, "l", hide=MOVE if t < T["lift"] else None)
    if with_b:
        draw_class(img, t, T, "B", B1 if landed else B0, yb, "r")
    if t < T["lift"]:                                   # opening: the 60 tile is already being picked up
        A = assets()                                   # still on the beam (A stays balanced): selected, being gripped
        px, py = X(MOVE), ya - TS / 2 - 3 * abs(math.sin(t * 5))
        ring = .6 + .4 * math.sin(t * 4)
        G.circle(img, (px, py), TS * (.74 + .04 * ring), (250, 222, 150), 4)
        sq = M.prog(t, T["lift"] - .18, .18)                          # anticipation: a squash just before the jump
        spr = A["tile"]
        if sq > 0:
            spr = cv2.resize(spr, (int(TS * (1 + .12 * sq)), int(TS * (1 - .16 * sq))))
            py += TS * .08 * sq
        G.over_center(img, spr, px, py, rot=6 * math.sin(t * 6.5) * (1 - sq))
        Ty.put(img, "60", px, py, 48, 900, AMBER, "mm")
    if flying:
        A = assets()
        for j in range(5, 0, -1):                      # trail
            tt = t - j * .035
            if tt > T["lift"]:
                p, spin, _ = tile_flight(tt, T, ya, yb)
                G.over_center(img, G.transform(A["tile"], .96, spin), p[0], p[1], alpha=.12 * (6 - j) / 5)
        p, spin, k = tile_flight(t, T, ya, yb)
        G.shadow(img, p[0] + 10, p[1] + TS / 2 + 34, 48, 9, .14)
        G.over_center(img, G.transform(A["tile"], 1.08, spin), p[0], p[1])
        Ty.put(img, "60", p[0], p[1], 50, 900, AMBER, "mm")
    return img


def frame(t, T, tl, end):
    pk_ = M.prog(t, T["pull"], .95, M.CONTROL)
    img = scene(t, T, tl, end)
    if pk_ < 1:                                         # class B enters during the pull-back, never cut off in the close-up
        img = G.mix(scene(t, T, tl, end, with_b=False), img, M.prog(t, T["pull"] + .55, .4))
    z = M.lerp(1.36 + .06 * min(1, t / max(.1, T["pull"])), 1.0, pk_)      # slow push-in, then pull back
    fk_ = M.pulse(t, T["lift"], T["land"] - T["lift"] + .35)                # during the transfer the camera leans in
    if fk_ > 0 and pk_ >= 1:
        img = G.camera(img, 1 + .07 * fk_, cx=540, cy=M.lerp(860, 1000, M.prog(t, T["lift"], T["land"] - T["lift"])))
    if z > 1.0001:                                      # opening close-up on class A and the 60 tile
        img = G.camera(img, z, cx=M.lerp(470, 540, 0), cy=M.lerp(640, 960, M.prog(t, T["pull"], .95, M.CONTROL)))
        Ty.REG.clear()
    Ty.put(img, "Move 1 student.", 540, 200, 80, 900, INK, "mm", 1 - M.prog(t, T["compose"], .3), tag="h1")
    Ty.put(img, "Both averages go up?", 540, 292, 54, 750, DEEP, "mm", 1 - M.prog(t, T["compose"], .3), tag="h2")
    pk = M.prog(t, T["between"] - .15, .45)
    if pk > 0:
        Ty.put(img, "Move a score strictly between the", 540, 1262, 46, 850, INK, "mm", pk, tag="p1")
        Ty.put(img, "two averages from the higher class", 540, 1320, 46, 850, INK, "mm", pk, tag="p2")
        Ty.put(img, "to the lower: both averages rise.", 540, 1378, 46, 850, DEEP, "mm", pk, tag="p3")
    Ty.cta_block(img, CTA, 1505, t, T["cta"] - .05, ink=INK, accent=DEEP, px1=48, px2=62, gap=76)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1700, ink=INK, accent=DEEP, px=50)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1845, 30, 700, (120, 122, 110), "mm")
    return img


S.register("k_lift", lambda: S.stretch(.35, 300, 700) * .5)
S.register("k_creak", lambda: S.stretch(.5, 120, 170) * .7)
S.register("k_slide", lambda: S.stretch(.65, 260, 520) * .55)
S.register("k_wood", lambda: S.wood(360))
S.register("k_wood2", lambda: S.wood(300))
S.register("k_thud", S.thud)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_glass2", lambda: S.glass(1976))


def events(T):
    return [("k_wood2", 0.0), ("k_lift", T["lift"]), ("k_creak", T["lift"] + .12), ("k_thud", T["land"]),
            ("k_wood", T["land"] + .01), ("k_creak", T["land"] + .06), ("pen", T["below"] - .1),
            ("k_slide", T["slideA"]), ("k_wood", T["slideA"] + .62), ("k_glass", T["slideA"] + .75),
            ("pen", T["above"] - .1), ("k_slide", T["slideB"]), ("k_wood2", T["slideB"] + .62),
            ("k_glass2", T["slideB"] + .75)]


def display(t, T):
    out = []
    fA, _ = beam_state(t, T, "A")
    fB, _ = beam_state(t, T, "B")
    if t >= T["slideA"] + .75:
        out.append(("fulcrum A at mean(A1)", round(fA, 3), MA1))
    if t >= T["slideB"] + .75:
        out.append(("fulcrum B at mean(B1)", round(fB, 3), MB1))
    if t < T["lift"]:
        out.append(("fulcrum A at mean(A0)", round(fA, 3), MA0))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["lift"], T["land"] + .5, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.08, tail=.5, display=display,
                              tests=lambda T: [(0, T["pull"] + 1.2), (T["lift"] - .3, T["slideB"] + 1.4)], tests_only=test,
                              stills=lambda T, e: [0, T["pull"] + .4, T["pull"] + 1.2, T["lift"] + .35, T["lift"] + .7,
                                                   T["land"] + .2, T["below"] + .3, T["slideA"] + .5, T["slideA"] + 1.0,
                                                   T["slideB"] + 1.0, T["between"] + .6, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
