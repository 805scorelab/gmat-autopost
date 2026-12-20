"""Pizza paradox v84 (complete production). "One 18-inch pizza or two 12-inch pizzas?"
World: overhead on a dark green slate counter dusted with flour; illustrated margheritas; an 18-inch walnut board engraved
with 18 equal slice guides. Mechanism (area-preserving): each slice of a 12-inch pizza cut into 8 has area 36 pi / 8 =
4.5 pi sq in, exactly 1/18 of an 18-inch pizza (81 pi). In flight each slice morphs, keeping its area (r^2 theta / 2
constant), from a 45-degree wedge of radius 6 in into a 20-degree wedge of radius 9 in, and lands in one 18th of the board.
16 slices fill 16 places; 2 stay empty: the 18-inch has 18/16 = 12.5 % more pizza. Everything drawn to scale (33.3 px/in).
Maths: concepts_v81.py #1 plus asserts below. Not queued."""
import functools
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v84-pizza"
PPI = 100 / 3
RB, RS = 9 * PPI, 6 * PPI                                  # 18-inch and 12-inch radii in px
A_SLICE = math.pi * 6 ** 2 / 8                             # sq in
assert abs(math.pi * 9 ** 2 / 18 - A_SLICE) < 1e-12        # one 12-inch slice (of 8) = one 18th of an 18-inch
assert abs(18 / 16 - 1.125) < 1e-12 and 18 ** 2 == 324 and 2 * 12 ** 2 == 288
A_PX = A_SLICE * PPI ** 2
BIG = (540, 1150)
SMALL = [(300, 560), (780, 560)]
EMPTY = (17, 0)                                            # the two board places left empty (top)
TARGET = [i for i in range(18) if i not in EMPTY]          # 16 places for 16 slices
IVORY, MINT, AMBER, INK = G.IVORY, G.MINT, G.AMBER, G.INK
CREAM = (250, 236, 200)

beats = [R.Beat(say="One eighteen inch pizza, or two twelve inch pizzas?",
                show="One 18 inch pizza, or two 12 inch pizzas?", think=0.2),
         R.Beat(say="Slice each into eight. The big one holds eighteen.",
                show="Slice each into *eight.* The big one holds *eighteen.*"),
         R.Beat(say="Twelve and a half percent more pizza. Area grows with the square of the diameter.",
                show="*12.5 percent* more pizza. Area grows with the *square* of the diameter."),
         R.Beat(say="Send this to your pizza ordering friend.", show="Send this to your pizza ordering friend.")]
CTA = ("Send this to your", "pizza-ordering friend.")


# ------------------------------------------------------------------------------------------- hero assets
@functools.lru_cache(1)
def topping():
    """a margherita surface: sauce, smooth melted mozzarella pools with browned blisters and oil sheen, basil"""
    n = 1000
    rng = np.random.default_rng(84)
    low = cv2.resize(rng.random((14, 14)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    mid = cv2.resize(rng.random((40, 40)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    sauce = np.array((182, 46, 28), np.float32) * (0.82 + 0.3 * low[..., None]) + np.array((30, 6, 0), np.float32) * mid[..., None]
    pools = cv2.GaussianBlur((mid * .65 + low * .35).astype(np.float32), (0, 0), 6)
    m = np.clip((pools - .43) * 14, 0, 1)
    dist = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
    dome = np.clip(dist / 26, 0, 1)
    cheese = np.array((246, 222, 156), np.float32) * (0.9 + 0.12 * dome[..., None]) + np.array((8, 8, 6), np.float32) * dome[..., None]
    col = sauce * (1 - m[..., None]) + cheese * m[..., None]
    for _ in range(260):                                   # browned blisters on the cheese
        x, y = rng.integers(0, n, 2)
        if m[y, x] > .9:
            r = int(rng.integers(4, 11))
            cv2.circle(col, (int(x), int(y)), r, (196, 130, 64), -1, cv2.LINE_AA)
            cv2.circle(col, (int(x) - 1, int(y) - 1), max(1, r - 4), (220, 160, 86), -1, cv2.LINE_AA)
    for _ in range(140):                                   # oil sheen highlights
        x, y = rng.integers(0, n, 2)
        if .3 < m[y, x] < .95:
            cv2.ellipse(col, (int(x), int(y)), (int(rng.integers(5, 12)), 2), float(rng.uniform(0, 180)), 0, 360,
                        (255, 250, 228), -1, cv2.LINE_AA)
    for _ in range(26):                                    # basil leaves with a midrib
        x, y = rng.integers(60, n - 60, 2)
        ang = float(rng.uniform(0, 180))
        a, b = int(rng.integers(20, 30)), int(rng.integers(10, 14))
        cv2.ellipse(col, (int(x), int(y)), (a + 2, b + 2), ang, 0, 360, (14, 70, 38), -1, cv2.LINE_AA)
        cv2.ellipse(col, (int(x), int(y)), (a, b), ang, 0, 360, (36, 128, 66), -1, cv2.LINE_AA)
        dx, dy = math.cos(math.radians(ang)) * a * .9, math.sin(math.radians(ang)) * a * .9
        cv2.line(col, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), (120, 190, 120), 2, cv2.LINE_AA)
    return np.clip(col, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def crust_noise():
    rng = np.random.default_rng(7)
    n_ = cv2.resize(rng.random((10, 60)).astype(np.float32), (720, 64), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(n_, (0, 0), 3)


def wedge(apex, r, a_mid, theta, n=26):
    a = np.linspace(a_mid - theta / 2, a_mid + theta / 2, n)
    return np.vstack([[apex], np.stack([apex[0] + r * np.cos(a), apex[1] + r * np.sin(a)], 1)])


def draw_slice(img, apex, r, a_mid, theta, tex_origin, crust=True):
    """one slice: topping clipped to the wedge (texture fixed to tex_origin), crust band with browning and char"""
    pts = wedge(apex, r, a_mid, theta)
    x0, y0 = np.floor(pts.min(0)).astype(int) - 2
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(G.W, x1), min(G.H, y1)
    if x0 >= x1 or y0 >= y1:
        return
    tex = topping()
    tx0, ty0 = int(x0 - tex_origin[0] + 500), int(y0 - tex_origin[1] + 500)
    sub = tex[max(0, ty0):ty0 + (y1 - y0), max(0, tx0):tx0 + (x1 - x0)]
    if sub.shape[0] != y1 - y0 or sub.shape[1] != x1 - x0:
        sub = cv2.resize(tex[:min(1000, y1 - y0 + 10), :min(1000, x1 - x0 + 10)], (x1 - x0, y1 - y0))
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    G.poly(m, pts - (x0, y0), 255)
    inner = wedge(apex, r * .87, a_mid, theta)
    mi = np.zeros_like(m)
    G.poly(mi, inner - (x0, y0), 255)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot(xx - apex[0], yy - apex[1]) / max(r, 1)
    ang = (np.degrees(np.arctan2(yy - apex[1], xx - apex[0])) % 360) * 2
    cn = cv2.remap(crust_noise(), ang.astype(np.float32), np.clip((d - .85) * 400, 0, 63).astype(np.float32), cv2.INTER_LINEAR)
    t_ = np.clip((d - .87) / .13, 0, 1)
    crustc = (np.array((236, 186, 108), np.float32) * (1 - t_[..., None]) + np.array((196, 126, 60), np.float32) * t_[..., None])
    crustc *= (0.86 + 0.28 * cn[..., None])
    char = (cn > .82) & (t_ > .3)
    crustc[char] = crustc[char] * .45
    rim = np.abs(d - .885) < .012
    crustc[rim] = crustc[rim] * .7 + np.array((255, 226, 160), np.float32) * .3
    body = sub.astype(np.float32)
    mif = (mi.astype(np.float32) / 255)[..., None]
    col = body * mif + crustc * (1 - mif) if crust else body
    mf = (m.astype(np.float32) / 255)[..., None]
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (col * mf + roi * (1 - mf)).astype(np.uint8)


@functools.lru_cache(1)
def board():
    """an 18-inch walnut board (exactly the 18-inch pizza's area), engraved with 18 equal slice guides"""
    n = int(2 * RB + 40)
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    grain = np.sin((xx * .9 + cv2.resize(rng.random((8, 8)).astype(np.float32), (n, n)) * 120) / 7)
    col = np.array((150, 104, 64), np.float32) * (0.85 + 0.1 * grain[..., None])
    d = np.hypot(xx - n / 2, yy - n / 2)
    col *= (1.08 - 0.25 * (d / (RB + 20)) ** 3)[..., None]
    a = np.clip(RB + 14 - d + .5, 0, 1) * 255
    img = np.dstack([np.clip(col, 0, 255), a]).astype(np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    for i in range(18):
        ang = math.radians(-90 + 20 * i)
        G.line(rgb, (n / 2, n / 2), (n / 2 + RB * math.cos(ang), n / 2 + RB * math.sin(ang)), (104, 68, 38), 2)
    G.circle(rgb, (n / 2, n / 2), RB, (104, 68, 38), 2)
    img[..., :3] = rgb
    return img


def cutter(img, x, y, rot):
    """a pizza wheel: steel disc with hub, ivory handle"""
    hx, hy = x + 120 * math.cos(math.radians(rot - 35)), y + 120 * math.sin(math.radians(rot - 35))
    G.line(img, (x, y), (hx, hy), (40, 50, 46), 26)
    G.line(img, (x + (hx - x) * .35, y + (hy - y) * .35), (hx, hy), (236, 230, 212), 22)
    G.circle(img, (x + 4, y + 6), 50, (20, 30, 26))
    disc = G.sphere(48, (196, 204, 206), spec=.8, shine=60, rim=.1, rim_col=(255, 255, 255), ambient=.5)
    G.over_center(img, disc, x, y)
    G.circle(img, (x, y), 48, (120, 130, 132), 2)
    G.circle(img, (x, y), 10, (90, 96, 98))


# ------------------------------------------------------------------------------------------- choreography
def times(tl):
    T = dict(eight=word_t(tl, 1, "eight"), big=word_t(tl, 1, "big"), eighteen=word_t(tl, 1, "eighteen"),
             b2=tl[2]["start"], square=word_t(tl, 2, "square"), cta=tl[3]["start"])
    T["guess"] = tl[0]["end"] - .25
    T["cut"] = T["eight"] - .25
    T["fly"] = T["eighteen"] - .35
    T["fly_end"] = T["fly"] + 2.0
    T["result"] = max(T["b2"] - .1, T["fly_end"] - .1)
    return T


def slice_state(p, j, t, T):
    """(apex, r, a_mid_rad, theta_rad, tex_origin, landed)"""
    sx, sy = SMALL[p]
    a_src = math.radians(-90 + 45 * j + 22.5)
    idx = p * 8 + j
    tgt = TARGET[idx]
    a_dst = math.radians(-90 + 20 * tgt + 10)
    sep = 7 * M.prog(t, T["cut"] + .05 * j, .3, M.OUT_BACK)               # the cut opens
    st = T["fly"] + .085 * idx
    k = M.prog(t, st, .7, (0.45, 0, 0.25, 1))
    th0, th1 = math.radians(45), math.radians(20)
    theta = th0 + (th1 - th0) * k
    r = math.sqrt(2 * A_PX / theta)                                        # area conserved at every frame
    apex0 = (sx + sep * math.cos(a_src), sy + sep * math.sin(a_src))
    apex = M.arc(apex0, BIG, k, lift=140)
    da = (a_dst - a_src + math.pi) % (2 * math.pi) - math.pi
    a_mid = a_src + da * k
    origin = (M.lerp(sx, BIG[0], k), M.lerp(sy, BIG[1], k))
    return apex, r, a_mid, theta, origin, k >= 1, k


def frame(t, T, tl, end):
    img = G.frame_from("radial", (22, 70, 52), (6, 26, 19), cy=.56, grain=6, vignette=.5)
    fl = getattr(frame, "flour", None)
    if fl is None:
        rng = np.random.default_rng(11)
        frame.flour = fl = [(rng.uniform(0, G.W), rng.uniform(0, G.H), rng.uniform(.6, 2.2)) for _ in range(380)]
    for x, y, s_ in fl:
        G.circle(img, (x, y), s_, (98, 132, 112))
    # the 18-inch board (opening: slides in already moving)
    sl = M.prog(t, -0.3, .8, M.PRECISE)
    bx = BIG[0] + (1 - sl) * 520
    bd = board()
    G.shadow(img, bx + 16, BIG[1] + 22, RB + 16, RB + 10, .5)
    G.over_center(img, bd, bx, BIG[1])
    guide = M.prog(t, T["big"] - .1, .5)
    if guide > 0:                                                         # the 18 places glow once
        for i in range(18):
            k = M.pulse(t, T["big"] - .1 + .03 * i, .4)
            if k > 0:
                ang = math.radians(-90 + 20 * i + 10)
                G.poly(img, wedge(BIG, RB * .98, ang, math.radians(20) * .98), tuple(int(c * k * .5 + c2 * (1 - k * .5)) for c, c2 in zip((230, 190, 120), (150, 104, 64))))
    # empty places after the fill: lit amber, the missing area
    if t >= T["fly_end"] - .2:
        gk = M.prog(t, T["fly_end"] - .2, .5)
        for i in EMPTY:
            ang = math.radians(-90 + 20 * i + 10)
            c = tuple(int(M.lerp(a, b, gk * (.75 + .25 * math.sin(t * 5)))) for a, b in zip((150, 104, 64), AMBER))
            G.poly(img, wedge(BIG, RB, ang, math.radians(20)), c)
        G.poly(img, wedge(BIG, RB, math.radians(-90), math.radians(40)), (255, 220, 140)) if False else None
    # slices: on the small pizzas, cut, flying (area-preserving morph), landed
    landed_n = 0
    flying = []
    for p in range(2):
        sx0 = SMALL[p][0] - (1 - sl) * 520
        for j in range(8):
            apex, r, am, th, org, landed, k = slice_state(p, j, t, T)
            if k <= 0:
                apex = (apex[0] - (1 - sl) * 520, apex[1])
                org = (sx0, SMALL[p][1])
            if landed:
                landed_n += 1
                draw_slice(img, apex, r, am, th, org)
            elif k > 0:
                flying.append((apex, r, am, th, org))
            else:
                if j == 0:
                    G.shadow(img, sx0 + 12, SMALL[p][1] + 18, RS + 6, RS, .45)
                if t < T["cut"]:                                   # uncut: one seamless pizza
                    if j == 0:
                        draw_slice(img, (sx0, SMALL[p][1]), RS, 0.0, 2 * math.pi * .9999, org)
                else:
                    draw_slice(img, apex, r, am, th, org)
    for apex, r, am, th, org in flying:
        G.shadow(img, apex[0] + 18 + r * .4 * math.cos(am), apex[1] + 30 + r * .4 * math.sin(am), r * .4, r * .25, .3)
        draw_slice(img, apex, r, am, th, org)
    frame.landed = landed_n
    # first second: the wheel is already rolling through the first cut of the left pizza
    for p, (t0, dur) in enumerate(((-0.25, 1.0), (1.05, 1.2))):        # the wheel cuts one pizza, then the other
        ck = M.prog(t, t0, dur, M.NATURAL)
        if ck <= 0 or t >= T["cut"]:
            continue
        sx0 = SMALL[p][0] - (1 - sl) * 520
        cy_end = SMALL[p][1] - RS + 2 * RS * min(1, ck)
        G.line(img, (sx0, SMALL[p][1] - RS), (sx0, cy_end), (90, 30, 16), 3)
        if ck < 1:
            hop = M.prog(t, 0.75, .3) * (1 - M.prog(t, 1.05, .01)) if p == 0 else 0
            cutter(img, sx0, SMALL[p][1] - RS * 1.05 + 2.1 * RS * ck, 90 + 400 * ck)
    for p in range(2):
        if t < T["fly"] + .2:
            Ty.put(img, "12 in", SMALL[p][0] - (1 - sl) * 520, SMALL[p][1] + RS + 40, 42, 850, IVORY, "mm",
                   1 - M.prog(t, T["fly"], .2), tag=f"l12{p}")
    Ty.put(img, "18-inch size" if t < T["fly"] else "18 in", bx, BIG[1] + RB + 46, 42, 850, IVORY, "mm", tag="l18")
    # the count on the board while the slices land
    if T["fly"] <= t < T["result"] + .3:
        Ty.put(img, f"{landed_n} of 18 places", BIG[0], BIG[1] + RB + 104, 46, 900, CREAM, "mm",
               1 - M.prog(t, T["result"], .25), tag="cnt")
    # the result: 12.5 % more, the precise "two slices" statement, the principle
    rk = M.prog(t, T["result"], .45, M.OUT_BACK)
    if rk > 0:
        Ty.put(img, "18-inch: 12.5% more pizza", 540, 430, 66, 900, AMBER, "mm", min(1, rk), scale=.9 + .1 * min(1, rk), tag="r1")
        Ty.put(img, "than two 12-inch pizzas", 540, 505, 46, 800, IVORY, "mm", min(1, rk), tag="r2")
        Ty.put(img, "The gap = 2 slices of a 12-inch pizza cut into 8 equal slices.", 540, 568, 28, 650, (186, 214, 196), "mm",
               min(1, rk), tag="r3")
    sk = M.prog(t, T["square"] - .15, .4)
    if sk > 0:
        Ty.put(img, "18\u00b2 = 324   vs   12\u00b2 + 12\u00b2 = 288", 540, 700, 52, 900, MINT, "mm", sk, tag="eq")
        Ty.put(img, "Area grows with the square of the diameter.", 540, 1568, 40, 850, IVORY, "mm", sk, tag="pr")
    # headline (complete at frame 0), the guess, scale note
    hk = M.prog(t, T["result"] - .3, .3)
    if hk < 1:
        Ty.put(img, "One 18-inch pizza", 540, 150, 68, 900, IVORY, "mm", 1 - hk, tag="h1")
        Ty.put(img, "or two 12-inch pizzas?", 540, 230, 56, 800, MINT, "mm", 1 - hk, tag="h2")
    Ty.put(img, "drawn to scale", 540, 300 if hk < 1 else 630, 28, 700, (160, 205, 178), "mm", .9, tag="scale")
    gk = M.prog(t, T["guess"], .2) * (1 - M.prog(t, T["cut"] - .15, .2))
    if gk > 0:
        for i, s in enumerate(("Two 12s", "Same", "One 18")):
            x = 250 + 290 * i
            kk = M.prog(t, T["guess"] + .06 * i, .18, M.OUT_BACK) * gk
            G.rrect(img, (x - 120, 1530, x + 120, 1604), 37, tuple(int(c * kk) for c in (10, 46, 32)))
            Ty.put(img, s, x, 1567, 44, 850, MINT, "mm", kk, tag=f"chip{i}")
    Ty.cta_block(img, CTA, 1660, t, T["cta"] - .05, ink=IVORY, accent=AMBER, px1=44, px2=58, gap=64)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1735, ink=IVORY, accent=AMBER, px=48)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1862, 28, 700, (150, 200, 170), "mm")
    return img


S.register("k_roll", lambda: (S.stretch(1.0, 160, 220) * .45).astype(np.float32))
S.register("k_slide", lambda: S.stretch(.5, 200, 120) * .5)
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_cut", lambda: S.snap() * .6)
S.register("k_land", lambda: S.wood(300) * .5)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_chime", lambda: S.glass(1175, 1.8))


def events(T):
    ev = [("k_roll", 0.0), ("k_slide", 0.05), ("k_roll", 1.05)] + [("k_tick", T["guess"] + .06 * i) for i in range(3)]
    ev += [("k_cut", T["cut"] + .05 * j) for j in range(8)]
    ev += [("k_land", T["fly"] + .085 * i + .7) for i in range(16)]
    ev += [("k_glass", T["fly_end"] - .15), ("k_chime", T["result"]), ("pen", T["square"] - .15)]
    return ev


def display(t, T):
    out = []
    for p in range(2):
        for j in range(8):
            _, r, _, th, _, _, _ = slice_state(p, j, t, T)
            out.append((f"slice area {p}{j}", round(.5 * r * r * th, 3), round(A_PX, 3)))
    if t >= T["fly_end"]:
        out.append(("landed", frame.landed, 16))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["fly"], T["fly_end"], .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(0, T["guess"] + .5), (T["cut"] - .2, T["result"] + .8)], tests_only=test,
                              stills=lambda T, e: [0, .3, .7, T["guess"] + .3, T["cut"] + .4, T["fly"] + .5, T["fly"] + 1.0,
                                                   T["fly"] + 1.6, T["fly_end"] + .2, T["result"] + .5, T["square"] + .4, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
