"""V8.1 concept test (opening + signature): the potato paradox.
World: a pale mint kitchen-lab; one giant potato cut open (cross-section). Area is drawn proportional to weight. The
water inside ripples; the 1 kg dry core keeps its size. Signature: the potato dries and shrinks to half its area while
"% water" crawls from 99 to 98 and the weight counter plunges from 100 kg to 50 kg. Maths: concepts_v81.py #3.
Not queued."""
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

ID = "studio-v81-test-potato"
M0, M1, DRY = 100.0, 50.0, 1.0
assert DRY / (M1) == 0.02 and (M0 - DRY) / M0 == 0.99
CX, CY = 540, 930
A_AX, B_AX = 360, 255
INK, DEEP, FOREST, TEAL = G.INK, G.DEEP, G.FOREST, (34, 132, 142)
SKIN, SKIN_D = (176, 128, 74), (120, 82, 44)
rng = np.random.default_rng(3)
PH = rng.uniform(0, 6.28, 6)

beats = [R.Beat(say="A hundred kilos of potatoes, ninety nine percent water. Dry them to ninety eight percent.",
                show="100 kilos of potatoes, *99 percent* water. Dry them to *98 percent.*", think=0.35),
         R.Beat(say="They now weigh fifty kilos.", show="They now weigh *50 kilos.*"),
         R.Beat(say="The dry part stays one kilo. One kilo at two percent means fifty kilos in total.",
                show="The dry part stays *1 kilo.* 1 kilo at 2 percent means *50 kilos* in total.")]


def outline(mass, t, wr):
    """potato outline (n, 2) whose enclosed area is exactly proportional to mass"""
    th = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    bump = sum(.035 * math.sin(0) + .03 * np.sin((j + 2) * th + PH[j]) / (j + 1) for j in range(4))
    wrinkle = wr * (np.sin(11 * th + 1.3) * .5 + np.sin(17 * th + 4.1) * .35 + np.sin(29 * th) * .2)
    r = 1 + bump + wrinkle
    x, y = A_AX * r * np.cos(th), B_AX * r * np.sin(th) * (1 + .06 * np.cos(th))
    area = .5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
    target = A0 * mass / M0
    s = math.sqrt(target / area)
    return np.stack([CX + x * s, CY + y * s], 1)


def _a0():
    th = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    bump = sum(.03 * np.sin((j + 2) * th + PH[j]) / (j + 1) for j in range(4))
    r = 1 + bump
    x, y = A_AX * r * np.cos(th), B_AX * r * np.sin(th) * (1 + .06 * np.cos(th))
    return .5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


A0 = _a0()
R_CORE = math.sqrt(A0 * DRY / M0 / math.pi)                  # the 1 kg dry core: 1 % of the starting area


def times(tl):
    T = dict(b1=tl[1]["start"], fifty=word_t(tl, 1, "50"), b2=tl[2]["start"], stays=word_t(tl, 2, "stays"),
             two=word_t(tl, 2, "2"), fifty2=word_t(tl, 2, "50"))
    T["guess"] = tl[0]["end"] - .15
    T["dry"] = T["b1"] - .3
    T["dry_end"] = T["fifty"] + .35
    return T


def mass_at(t, T):
    return M0 + (M1 - M0) * M.prog(t, T["dry"], T["dry_end"] - T["dry"], M.CONTROL)


def frame(t, T, tl, end):
    img = G.frame_from("radial", (236, 244, 236), (198, 214, 202), cy=.48, grain=3, vignette=.25)
    mass = mass_at(t, T)
    dk = (M0 - mass) / (M0 - M1)
    pts = outline(mass, t, .004 + .03 * dk)
    # the cut: a knife line sweeps across at the start, revealing the inside
    cut = M.prog(t, -0.3, .8, M.PRECISE)
    G.shadow(img, CX + 18, CY + B_AX * math.sqrt(mass / M0) + 40, A_AX * .95 * math.sqrt(mass / M0), 30, .3)
    G.poly(img, pts, SKIN_D)
    inner = np.array((CX, CY)) + (pts - (CX, CY)) * .955
    inside = np.zeros_like(img)
    G.poly(inside, inner, (255, 255, 255))
    m = inside[..., 0].astype(np.float32) / 255
    # water: rippling teal with caustic light
    yy, xx = np.mgrid[0:G.H:4, 0:G.W:4].astype(np.float32)
    caust = (np.sin(xx / 23 + t * 2.1) * np.sin(yy / 19 - t * 1.7) + np.sin((xx + yy) / 31 + t * 1.3)) * .5
    caust = cv2.resize(caust, (G.W, G.H), interpolation=cv2.INTER_LINEAR)
    water = np.empty_like(img, dtype=np.float32)
    water[:] = np.array((236, 216, 146), np.float32) * .5 + np.array(TEAL, np.float32) * .5    # flesh soaked with water
    water *= (0.9 + 0.18 * caust)[..., None]
    skin_whole = np.empty_like(water)
    skin_whole[:] = SKIN
    reveal = (np.arange(G.W, dtype=np.float32)[None, :] < (CX - A_AX - 40) + (2 * A_AX + 80) * cut).astype(np.float32)
    content = water * reveal[..., None] + skin_whole * (1 - reveal[..., None])
    img[:] = (content * m[..., None] + img * (1 - m[..., None])).astype(np.uint8)
    if 0 < cut < 1:
        kx = (CX - A_AX - 40) + (2 * A_AX + 80) * cut
        G.line(img, (kx, CY - B_AX - 60), (kx, CY + B_AX + 60), (250, 252, 250), 4)
    # bubbles in the water
    for j in range(16):
        u = (t * .35 + j / 16) % 1
        bx = CX + (j * 97 % 420 - 210) * math.sqrt(mass / M0)
        by = CY + B_AX * .6 * math.sqrt(mass / M0) - u * B_AX * 1.1 * math.sqrt(mass / M0)
        if cut >= 1:
            G.circle(img, (bx, by), 3 + (j % 3), (150, 220, 222), 2)
    # the 1 kg dry core: fixed size (to scale)
    if cut > .5:
        G.circle(img, (CX, CY + 10), R_CORE, (246, 238, 214))
        G.circle(img, (CX - R_CORE * .3, CY + 10 - R_CORE * .3), R_CORE * .3, (255, 252, 240))
    ck = M.prog(t, T["stays"] - .15, .4)
    if ck > 0:
        G.circle(img, (CX, CY + 10), R_CORE + 10 + 4 * M.pulse(t, T["stays"], .5), (246, 206, 120), 4)
        Ty.put(img, "1 kg dry", CX, CY + 10 + R_CORE + 44, 40, 900, FOREST, "mm", ck, tag="core")
    # vapour leaving while it dries
    if 0 < dk < 1:
        for j in range(30):
            u = (t * .9 + j / 30) % 1
            vx = CX + (j * 61 % 520 - 260) * math.sqrt(mass / M0) + 20 * math.sin(u * 6 + j)
            vy = CY - B_AX * math.sqrt(mass / M0) - u * 260
            c = tuple(int(M.lerp(a, b, u)) for a, b in zip((150, 210, 214), (220, 234, 226)))
            G.circle(img, (vx, vy), 8 + 10 * u, c)
    # the counters: weight plunges, % water barely moves (true values from the model)
    water_pct = (mass - DRY) / mass * 100
    Ty.put(img, f"{mass:.0f} kg", 300, 1395, 96, 900, INK, "mm", tag="kg")
    Ty.put(img, "weight", 300, 1492, 36, 750, (90, 110, 100), "mm", tag="kgl")
    Ty.put(img, f"{water_pct:.1f}%", 790, 1395, 96, 900, DEEP, "mm", tag="pct")
    Ty.put(img, "water", 790, 1492, 36, 750, (90, 110, 100), "mm", tag="pctl")
    frame.state = (round(mass, 4), round(water_pct, 4))
    gk = M.prog(t, T["guess"], .25) * (1 - M.prog(t, T["dry"] - .15, .2))
    if gk > 0:
        for i, s in enumerate(("99 kg", "90 kg", "50 kg")):
            x = 260 + 280 * i
            kk = M.prog(t, T["guess"] + .07 * i, .2, M.OUT_BACK) * gk
            G.rrect(img, (x - 110, 1540, x + 110, 1616), 38, tuple(int(M.lerp(b, c, kk)) for b, c in zip((226, 236, 228), (1, 119, 77))))
            Ty.put(img, s, x, 1578, 44, 850, (240, 252, 244), "mm", kk, tag=f"chip{i}")
    ek = M.prog(t, T["two"] - .15, .4)
    if ek > 0:
        Ty.put(img, "1 kg \u00f7 2% = 50 kg", 540, 1580, 60, 900, FOREST, "mm", ek, tag="eq")
    Ty.put(img, "100 kg of potatoes, 99% water.", 540, 165, 54, 900, INK, "mm", tag="h1")
    Ty.put(img, "Dry them to 98% water.", 540, 240, 50, 800, DEEP, "mm", tag="h2")
    Ty.put(img, "area drawn in proportion to weight", 540, 305, 28, 650, (100, 124, 110), "mm", .95, tag="note")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1715, ink=INK, accent=DEEP, px=48)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1855, 28, 700, (100, 124, 110), "mm")
    return img


S.register("k_knife", lambda: S.stretch(.35, 900, 1600) * .5)
S.register("k_hiss", lambda: (S.riser(1.6) * .4).astype(np.float32))
S.register("k_tick", lambda: S.wood(520) * .6)
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    return [("k_knife", 0.0)] + [("k_tick", T["guess"] + .07 * i) for i in range(3)] + \
           [("k_hiss", T["dry"]), ("k_glass", T["dry_end"]), ("lock", T["stays"]), ("pen", T["two"] - .15)]


def display(t, T):
    out = []
    if t >= T["dry_end"]:
        out += [("mass", frame.state[0], M1), ("water %", round(frame.state[1], 4), 98.0)]
    if t < T["dry"]:
        out += [("mass", frame.state[0], M0), ("water %", round(frame.state[1], 4), 99.0)]
    return out


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, lead=0.0, gap=.12, tail=.9, display=display,
                              stills=lambda T, e: [0, .3, .7, T["guess"] + .3, T["dry"] + .5, T["dry"] + 1.0,
                                                   T["dry_end"], T["stays"] + .3, T["two"] + .4, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
