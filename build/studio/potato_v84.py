"""Potato paradox v84 (complete production, redesigned).
World: a warm kitchen-lab (ivory and sage); an illustrated organic potato (lumpy silhouette, russet skin with eyes,
cream flesh with a vascular ring) is cut open at frame 0; its cross-section breaks into 100 cubes of 1 kg each: 99
liquid-filled glass cubes (water) and 1 ivory starch cube with a gold edge (the dry matter, the invariant).
Signature: drying. 50 water cubes evaporate in a wave, the rest settle; the weight falls 100 -> 50 kg while the water
share only crawls 99.0 % -> 98.0 % (the dry cube goes from 1 of 100 to 1 of 50). Every number comes from the cube count.
Maths: concepts_v81.py #3. Not queued."""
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
from fractions import Fraction as Fr

ID = "studio-v84-potato"
N0, N1 = 100, 50                                   # cubes (kg) before and after
assert Fr(N0 - 1, N0) == Fr(99, 100) and Fr(N1 - 1, N1) == Fr(98, 100)
CS, GAP = 64, 8
GX0 = 540 - (10 * CS + 9 * GAP) / 2
GY0 = 560
DRY_IDX = 95                                       # bottom row, centre
INK, DEEP, FOREST = G.INK, G.DEEP, G.FOREST
GOLD = (222, 170, 64)
rng = np.random.default_rng(84)
EVAP = sorted([i for i in range(100) if i != DRY_IDX], key=lambda i: (i // 10, rng.random()))[:50]   # top rows go first
assert len(EVAP) == 50

beats = [R.Beat(say="Dry these potatoes from ninety nine to ninety eight percent water.",
                show="Dry these potatoes from *99* to *98 percent* water.", think=0.3),
         R.Beat(say="They now weigh fifty kilos, not ninety nine.", show="They now weigh *50 kilos,* not 99."),
         R.Beat(say="The dry kilo never changes. Two percent of fifty is one.",
                show="The dry kilo never *changes.* 2 percent of 50 is *one.*"),
         R.Beat(say="Send this to someone who thinks the answer is ninety nine kilos.",
                show="Send this to someone who thinks the answer is 99 kilos.")]
CTA = ("Send this to someone who thinks", "the answer is 99 kg.")


def cell(i):
    r, c = divmod(i, 10)
    return GX0 + c * (CS + GAP), GY0 + r * (CS + GAP)


@functools.lru_cache(1)
def potato_sprite():
    """an illustrated whole potato and its cut face (RGBA each): lumpy outline, russet skin with eyes, cream flesh"""
    w, h = 860, 640
    th = np.linspace(0, 2 * math.pi, 400, endpoint=False)
    r = 1 + .06 * np.sin(2 * th + .6) + .04 * np.sin(3 * th + 2.1) + .025 * np.sin(5 * th + .3) + .015 * np.sin(9 * th)
    xs, ys = w / 2 + 340 * r * np.cos(th), h / 2 + 235 * r * np.sin(th)
    pts = np.stack([xs, ys], 1)
    m = np.zeros((h, w), np.uint8)
    G.poly(m, pts, 255)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n1 = cv2.resize(rng.random((20, 28)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.random((90, 120)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    skin = np.array((168, 116, 66), np.float32) * (0.8 + 0.3 * n1[..., None]) * (0.92 + 0.12 * n2[..., None])
    light = 1.15 - 0.5 * ((xx - w * .35) ** 2 / (w * w * .6) + (yy - h * .3) ** 2 / (h * h * .6))
    skin *= np.clip(light, .55, 1.2)[..., None]
    whole = np.dstack([np.clip(skin, 0, 255), m]).astype(np.uint8)
    rgb = np.ascontiguousarray(whole[..., :3])
    for _ in range(9):                                 # eyes
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(.3, .85)
        ex, ey = w / 2 + 300 * rr * math.cos(a), h / 2 + 200 * rr * math.sin(a)
        cv2.ellipse(rgb, (int(ex), int(ey)), (9, 5), float(np.degrees(a)), 0, 360, (104, 70, 38), -1, cv2.LINE_AA)
        cv2.ellipse(rgb, (int(ex) - 1, int(ey) - 2), (6, 2), float(np.degrees(a)), 0, 360, (196, 150, 96), -1, cv2.LINE_AA)
    for _ in range(160):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if m[int(y) % h, int(x) % w]:
            cv2.circle(rgb, (int(x), int(y)), 2, (130, 88, 48), -1, cv2.LINE_AA)
    whole[..., :3] = rgb
    # cut face: cream flesh, darker vascular ring near the skin, thin skin rim, faint starch texture
    d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5)
    flesh = np.array((248, 232, 180), np.float32) * (0.94 + 0.08 * n2[..., None])
    ring = np.exp(-((d - 34) / 6) ** 2)[..., None]
    flesh = flesh * (1 - .12 * ring)
    rim = (d < 9)[..., None]
    face_rgb = np.where(rim, np.array((150, 100, 56), np.float32), flesh)
    face = np.dstack([np.clip(face_rgb, 0, 255), m]).astype(np.uint8)
    return whole, face


@functools.lru_cache(2)
def water_cube(level=1.0):
    """a glass cube holding water: teal liquid with a meniscus line, highlights, rounded corners (RGBA)"""
    s = CS
    img = np.zeros((s, s, 4), np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    G.rrect(rgb, (0, 0, s - 1, s - 1), 10, (206, 232, 226))
    G.rrect(rgb, (3, 3, s - 4, s - 4), 8, (150, 206, 204))
    top = 4 + (s - 8) * (1 - level)
    G.rrect(rgb, (4, top, s - 5, s - 5), 7, (36, 140, 150))
    G.rrect(rgb, (4, top, s - 5, top + 5), 3, (120, 210, 214))
    G.rrect(rgb, (8, 8, 14, s - 14), 3, (236, 250, 248))
    img[..., :3] = rgb
    m = np.zeros((s, s), np.uint8)
    G.rrect(m, (0, 0, s - 1, s - 1), 10, 255)
    img[..., 3] = (m * .92).astype(np.uint8)
    return img


@functools.lru_cache(1)
def dry_cube():
    spr = G.block(CS, CS, (248, 240, 214), bevel=8, radius=10, top_light=.15).copy()
    rgb = np.ascontiguousarray(spr[..., :3])
    for _ in range(30):
        cv2.circle(rgb, (int(rng.uniform(6, CS - 6)), int(rng.uniform(6, CS - 6))), 2, (226, 214, 176), -1, cv2.LINE_AA)
    spr[..., :3] = rgb
    return spr


def times(tl):
    T = dict(dry=word_t(tl, 0, "dry"), b1=tl[1]["start"], fifty=word_t(tl, 1, "50"), b2=tl[2]["start"],
             never=word_t(tl, 2, "never"), two=word_t(tl, 2, "2"), cta=tl[3]["start"])
    T["cubes"] = 1.0
    T["guess"] = tl[0]["end"] - .2
    T["evap"] = T["b1"] - .35
    T["evap_end"] = T["fifty"] + .15
    T["settle"] = T["evap_end"] + .05
    return T


def evap_time(j, T):
    return T["evap"] + (T["evap_end"] - T["evap"] - .45) * j / 49


def frame(t, T, tl, end):
    img = G.frame_from("radial", (246, 244, 234), (214, 220, 204), cy=.45, grain=3, vignette=.25)
    whole, face = potato_sprite()
    # opening: the potato is already being cut at frame 0; the halves part and the face becomes the cubes
    ck = M.prog(t, -0.2, .7, M.PRECISE)
    part = M.prog(t, .45, .5, M.PRECISE)
    gone = M.prog(t, T["cubes"] - .05, .35)
    if gone < 1:
        a = 1 - gone
        cx, cy = 540, 900
        h_, w_ = whole.shape[:2]
        left = whole.copy()
        left[:, w_ // 2:, 3] = 0
        right = face.copy()
        right[:, :w_ // 2, 3] = 0
        G.shadow(img, cx + 20, cy + 250, 330, 40, .3 * a)
        G.over(img, left, cx - w_ / 2 - 80 * part, cy - h_ / 2, a)
        G.over(img, right, cx - w_ / 2 + 80 * part, cy - h_ / 2, a)
        if ck < 1:
            kx = cx
            ky0, ky1 = cy - 330 + 600 * ck - 120, cy - 330 + 600 * ck
            G.line(img, (kx, ky0 - 140), (kx, ky1), (210, 216, 220), 16)
            G.line(img, (kx - 6, ky0 - 140), (kx - 6, ky1), (246, 250, 252), 4)
            G.rrect(img, (kx - 16, ky0 - 260, kx + 16, ky0 - 140), 10, (40, 46, 44))
    # the 100 cubes (each 1 kg): fly out of the cut face into the grid
    if t >= T["cubes"] - .2:
        evap_k = {i: M.prog(t, evap_time(j, T), .45) for j, i in enumerate(EVAP)}
        remaining = [i for i in range(100) if evap_k.get(i, 0) < 1]
        sk = M.prog(t, T["settle"], .6, M.OUT_BACK)
        order = sorted(remaining, key=lambda i: (i // 10, i % 10))
        slots = list(range(100 - len(remaining), 100))           # settle into the bottom rows
        target = {i: slots[n] for n, i in enumerate(order)} if sk > 0 else {}
        vapour = []
        for i in range(100):
            ek = evap_k.get(i, 0.0)
            if ek >= 1:
                continue
            fk = M.prog(t, T["cubes"] - .2 + .006 * i, .45, M.PRECISE)
            x1, y1 = cell(i)
            if i in target:
                x2, y2 = cell(target[i])
                x1, y1 = M.lerp(x1, x2, min(1, sk)), M.lerp(y1, y2, min(1, sk))
            x0, y0 = 540 + (i % 10 - 4.5) * 40, 900 + (i // 10 - 4.5) * 30
            x, y = M.lerp(x0, x1, fk), M.lerp(y0, y1, fk)
            if i == DRY_IDX:
                glow = np.zeros_like(img[int(y) - 30:int(y) + CS + 30, int(x) - 30:int(x) + CS + 30]) if False else None
                G.rrect(img, (x - 6, y - 6, x + CS + 6, y + CS + 6), 14, GOLD)
                G.over(img, dry_cube(), x, y)
            else:
                lvl = 1 - ek
                spr = water_cube(1.0) if ek <= 0 else water_cube(round(max(.05, lvl), 1))
                wob = 2 * math.sin(t * 6 + i) if ek > 0 else 0
                G.over(img, spr, x, y + wob, alpha=1 - ek * .9)
                if 0 < ek < 1:
                    vapour.append((x + CS / 2, y, ek, i))
        for x, y, ek, i in vapour:                            # water leaving as vapour
            for q in range(3):
                u = min(1, ek + q * .12)
                G.circle(img, (x + 14 * math.sin(u * 5 + i + q), y - 120 * u), 7 + 10 * u, (188, 222, 222))
        frame.n = len(remaining)
        # the dry kilo: labelled, always
        dx, dy = cell(target.get(DRY_IDX, DRY_IDX)) if sk > 0 else cell(DRY_IDX)
        lk = M.prog(t, T["cubes"] + .3, .3)
        Ty.put(img, "1 kg dry matter", dx + CS / 2, dy + CS + 36, 36, 900, (150, 106, 30), "mm", lk, tag="drylab")
        # counters, all from the cube count
        n = len(remaining)
        Ty.put(img, f"{n} kg", 290, 1390, 92, 900, INK, "mm", lk, tag="kg")
        Ty.put(img, "weight", 290, 1478, 32, 750, (100, 110, 100), "mm", lk, tag="kgl")
        Ty.put(img, f"{(n - 1) / n * 100:.1f}%", 790, 1390, 92, 900, DEEP, "mm", lk, tag="pct")
        Ty.put(img, "water", 790, 1478, 32, 750, (100, 110, 100), "mm", lk, tag="pctl")
        frame.pct = round((n - 1) / n * 100, 4)
    # explanation and principle
    ek2 = M.prog(t, T["never"] - .1, .4)
    if ek2 > 0:
        Ty.put(img, "50 kg of water left, not 1 kg", 540, 438, 40, 850, (36, 118, 126), "mm", ek2, tag="w1")
    pk = M.prog(t, T["two"] - .15, .4)
    if pk > 0:
        Ty.put(img, "1 kg is 1% of 100 kg, and 2% of 50 kg.", 540, 1532, 40, 900, FOREST, "mm", pk, tag="p1")
        Ty.put(img, "Same part, new percentage: the total must change.", 540, 1582, 32, 750, (70, 90, 80), "mm", pk, tag="p2")
    gk = M.prog(t, T["guess"], .2) * (1 - M.prog(t, T["evap"] - .15, .2))
    if gk > 0:
        for i, s in enumerate(("99 kg", "90 kg", "50 kg")):
            x = 260 + 280 * i
            kk = M.prog(t, T["guess"] + .06 * i, .18, M.OUT_BACK) * gk
            G.rrect(img, (x - 110, 1520, x + 110, 1594), 37, tuple(int(M.lerp(b, c, kk)) for b, c in zip((226, 232, 220), (1, 119, 77))))
            Ty.put(img, s, x, 1557, 44, 850, (240, 252, 244), "mm", kk, tag=f"chip{i}")
    Ty.put(img, "Dry 100 kg of potatoes from", 540, 150, 56, 900, INK, "mm", tag="h1")
    Ty.put(img, "99% water to 98% water.", 540, 222, 56, 900, DEEP, "mm", tag="h2")
    Ty.put(img, "What happens to their weight?", 540, 292, 40, 750, (70, 90, 80), "mm", tag="h3")
    Ty.put(img, "each cube = 1 kg", 540, 360, 28, 700, (100, 116, 104), "mm", M.prog(t, T["cubes"] + .2, .3), tag="note")
    Ty.cta_block(img, CTA, 1655, t, T["cta"] - .05, ink=INK, accent=DEEP, px1=44, px2=56, gap=64)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1760, ink=INK, accent=DEEP, px=46)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1872, 26, 700, (100, 116, 104), "mm")
    return img


S.register("k_knife", lambda: S.stretch(.35, 900, 1600) * .5)
S.register("k_part", lambda: S.thud() * .5)
S.register("k_clink", lambda: S.glass(2600, .35) * .25)
S.register("k_hiss", lambda: (S.riser(1.8) * .35).astype(np.float32))
S.register("k_settle", lambda: S.wood(260) * .6)
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_glass", lambda: S.glass(1568))


def events(T):
    ev = [("k_knife", 0.0), ("k_part", .5)] + [("k_clink", T["cubes"] - .1 + .05 * i) for i in range(8)]
    ev += [("k_tick", T["guess"] + .06 * i) for i in range(3)]
    ev += [("k_hiss", T["evap"]), ("k_settle", T["settle"] + .35), ("k_glass", T["settle"] + .5), ("lock", T["never"]),
           ("pen", T["two"] - .15)]
    return ev


def display(t, T):
    out = []
    if hasattr(frame, "n") and t >= T["settle"] + .6:
        out += [("kg", frame.n, N1), ("water %", frame.pct, 98.0)]
    if hasattr(frame, "n") and T["cubes"] + .5 < t < T["evap"]:
        out += [("kg", frame.n, N0), ("water %", frame.pct, 99.0)]
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["evap"], T["settle"] + .5, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(0, 2.2), (T["evap"] - .2, T["settle"] + 1.0)], tests_only=test,
                              stills=lambda T, e: [0, .3, .7, 1.2, 2.0, T["guess"] + .3, T["evap"] + .5, T["evap"] + 1.1,
                                                   T["settle"] + .7, T["two"] + .4, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
