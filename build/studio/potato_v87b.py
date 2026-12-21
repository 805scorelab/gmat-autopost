"""Potato v87b (release gate, limited correction): precise percentage-point wording at the close.
Potato v87 hybrid C (V8.7 Part IV): A's fast narration and revelation, B's change of reference base, one
narrative. Mode A (absolute): before and after bars on one kg scale, the gold kilo the same length in both. Mode B
(composition): each bar stretched to 100% of its OWN total, labelled, so the same kilo reads 1% then 2%. Improved
potato asset (organic silhouette, layered skin with lenticels, vascular ring, lit cells). The gold cell is labelled
as a symbol of the 1 kg of dry matter, not anatomy. No invented audience claims.
Potato v86 (V8.6 directive, production C), two complete edits: VERSION "a" (about 11-12 s, shorter narration)
and VERSION "b" (about 15 s, adds a second perspective: the same bars re-read as shares of the weight, where the gold
unit doubles from 1% to 2%). Both: a frozen 'before' bar beside the live bar on one kg scale, the 50 evaporated units
left as a dashed ghost, a persistent outline of the original potato, and an explicit schematic-size qualification.
Run: python3 potato_v86.py a|b. v85 docstring follows.
Potato v85 (complete production): one potato hero, cut open at frame 0, made of exactly 100 cells of 1 kg each.
99 translucent water cells and 1 golden dry-matter cell. 50 water cells release vapour and vanish; the potato shrinks
to half its area while the other cells relax around the gold cell, which never changes. A mass bar of 100 one-kilo
units beneath (length proportional to mass) loses 50 units: the gold unit is 1 % of 100 kg, then 2 % of 50 kg.
Hypothetical puzzle numbers, not data about real potatoes. Not queued."""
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

VERSION = "c"
ID = "studio-v87b-potato-c"
TOTAL0, DRY, TOTAL1 = 100, 1, 50
WATER0, WATER1 = TOTAL0 - DRY, TOTAL1 - DRY
EVAP = WATER0 - WATER1
assert Fr(WATER0, TOTAL0) == Fr(99, 100) and Fr(WATER1, TOTAL1) == Fr(98, 100) and EVAP == 50
assert Fr(DRY, TOTAL0) == Fr(1, 100) and Fr(DRY, TOTAL1) == Fr(2, 100)
CX, CY, RX0, RY0 = 540, 790, 330, 262
K1 = math.sqrt(TOTAL1 / TOTAL0)                       # area halves with mass (drawn to scale)
IVORY, GOLD, WATER, SKIN = G.IVORY, (246, 196, 72), (120, 200, 236), (150, 104, 62)
BG = (14, 22, 30)

BEATS_B = [R.Beat(say="Dry them from ninety nine to ninety eight percent water.",
                  show="Dry them from *99* to *98 percent* water.", think=0.1),
           R.Beat(say="Fifty kilos of water evaporate. They now weigh fifty kilos.",
                  show="*50 kilos* of water evaporate. They now weigh *50 kilos.*"),
           R.Beat(say="The dry kilo never changes. Two percent of fifty is one.",
                  show="The dry kilo never *changes.* 2 percent of 50 is *one.*"),
           R.Beat(say="Send this to someone who thinks the answer is ninety nine kilos.",
                  show="Send this to someone who thinks the answer is 99 kilos.")]
BEATS_A = [R.Beat(say="Dry them from ninety nine to ninety eight percent water.",
                  show="Dry them from *99* to *98 percent* water.", think=0.05),
           R.Beat(say="They now weigh fifty kilos.", show="They now weigh *50 kilos.*"),
           R.Beat(say="The one dry kilo is now two percent.", show="The one dry kilo is now *2 percent.*"),
           BEATS_B[3]]
beats = BEATS_A                     # hybrid C uses the concise narration
CTA = ("Send this to someone who thinks", "the answer is 99 kg.")


def outline(k, t=0.0, n=160):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    wob = ((1 + .006 * math.sin(t * 2.4)) + .055 * np.sin(3 * a + .7) + .035 * np.sin(5 * a + 2.1) + .02 * np.sin(2 * a)
           + .022 * np.sin(7 * a + 1.3) + .007 * np.sin(13 * a + .4) + .05 * np.exp(-((a - 4.0) ** 2) / .18))   # organic lobe
    return np.stack([CX + RX0 * k * wob * np.cos(a), CY + RY0 * k * wob * np.sin(a) * (1 - .04 * np.cos(a))], 1)


def inside(pts, poly):
    return np.array([cv2.pointPolygonTest(poly.astype(np.float32), (float(x), float(y)), False) > 0 for x, y in pts])


def lloyd(seeds, poly, it=40):
    x0, y0 = poly.min(0)
    x1, y1 = poly.max(0)
    rng = np.random.default_rng(5)
    samp = rng.uniform((x0, y0), (x1, y1), (40000, 2))
    samp = samp[inside(samp, poly)]
    for _ in range(it):
        d = ((samp[:, None, :] - seeds[None]) ** 2).sum(-1)
        lab = d.argmin(1)
        seeds = np.array([samp[lab == i].mean(0) if (lab == i).any() else seeds[i] for i in range(len(seeds))])
    return seeds


@functools.lru_cache(1)
def layout():
    rng = np.random.default_rng(805)
    p0 = outline(1.0)
    pts = []
    while len(pts) < TOTAL0:
        q = rng.uniform((CX - RX0, CY - RY0), (CX + RX0, CY + RY0))
        if inside([q], p0)[0]:
            pts.append(q)
    s0 = lloyd(np.array(pts), p0)
    gold = int(((s0 - (CX + 20, CY - 10)) ** 2).sum(1).argmin())
    order = np.argsort(-((s0 - (CX, CY)) ** 2).sum(1))         # outer cells evaporate first
    gone = [int(i) for i in order if i != gold][:EVAP]
    keep = [i for i in range(TOTAL0) if i not in gone]
    p1 = outline(K1)
    s1 = s0.copy()
    s1[keep] = lloyd((s0[keep] - (CX, CY)) * K1 + (CX, CY), p1)
    rank = {i: r for r, i in enumerate(gone)}
    assert len(keep) == TOTAL1 and gold in keep
    return s0, s1, gold, gone, keep, rank


def times(tl):
    if VERSION in "ac":
        T = dict(dry=word_t(tl, 0, "dry"), b1=tl[1]["start"], weigh=word_t(tl, 1, "weigh"), b2=tl[2]["start"],
                 never=word_t(tl, 2, "dry"), two=word_t(tl, 2, "2"), cta=tl[3]["start"])
        T["evap"] = word_t(tl, 0, "98") - .25 if VERSION == "c" else tl[0]["end"] - .55
        T["evap_end"] = T["weigh"] + .3
    else:
        T = dict(dry=word_t(tl, 0, "dry"), b1=tl[1]["start"], evap_w=word_t(tl, 1, "evaporate"),
                 weigh=word_t(tl, 1, "weigh"), b2=tl[2]["start"], never=word_t(tl, 2, "never"), two=word_t(tl, 2, "2"),
                 cta=tl[3]["start"])
        T["evap"] = T["b1"] - .2
        T["evap_end"] = T["weigh"] + .1
    T["guess"] = min(tl[0]["end"] - .9, T["evap"] - .9)
    T["share"] = T["two"] - .1 if VERSION != "c" else T["b2"] + .05   # mode B begins with the line about the dry kilo
    return T


def gone_k(i, t, T, rank):
    st = T["evap"] + (T["evap_end"] - T["evap"] - .5) * rank[i] / (EVAP - 1)
    return M.prog(t, st, .5)


def cells(t, T):
    s0, s1, gold, gone, keep, rank = layout()
    sk = M.prog(t, T["evap"] + .3, T["evap_end"] - T["evap"] + .2, M.CONTROL)
    k = M.lerp(1.0, K1, sk)
    poly = outline(k, t)
    alive = [i for i in range(TOTAL0) if i not in rank or gone_k(i, t, T, rank) < 1]
    seeds = s0 + (s1 - s0) * sk
    for i in rank:                                              # vanishing cells keep shrinking toward their seed
        pass
    return poly, seeds, alive, gold, rank, k


def voronoi(seeds, ids, rect=(0, 0, G.W, G.H)):
    sd = cv2.Subdiv2D(rect)
    for i in ids:
        x, y = seeds[i]
        sd.insert((float(x), float(y)))
    facets, centers = sd.getVoronoiFacetList([])
    return facets


@functools.lru_cache(1)
def skin_tex():
    rng = np.random.default_rng(3)
    return [(rng.uniform(0, 2 * np.pi), rng.uniform(.55, .95), rng.uniform(5, 11)) for _ in range(26)]


def potato(img, t, T):
    poly, seeds, alive, gold, rank, k = cells(t, T)
    cut = M.prog(t, .05, .55, M.CONTROL)
    # shadow and skin rim
    G.shadow(img, CX, CY + RY0 * k * 1.02, RX0 * k * .95, 40 * k, .45)
    G.poly(img, poly + (0, 10 * k), (92, 60, 34))
    G.poly(img, poly, SKIN)
    G.poly(img, (poly - (CX, CY)) * .985 + (CX, CY) - (2, 3), (176, 124, 76))      # lit skin band
    for j in range(0, len(poly), 9):                                              # lenticels on the skin
        q_ = (poly[j] - (CX, CY)) * .975 + (CX, CY)
        G.circle(img, q_, 2.2, (120, 80, 46))
    inner = (poly - (CX, CY)) * .955 + (CX, CY)
    G.poly(img, inner, (236, 226, 190))                         # pale flesh between cells
    G.poly(img, (poly - (CX, CY)) * .935 + (CX, CY), (226, 214, 176))            # cortex shading
    # cells
    facets = voronoi(seeds, alive)
    mask = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(mask, [np.round(inner * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    layer = img.copy()
    vap = []
    for f, i in zip(facets, alive):
        f = np.array(f)
        c = seeds[i]
        g = gone_k(i, t, T, rank) if i in rank else 0.0
        shrink = .86 * (1 - .9 * g)
        q = (f - c) * shrink + c
        if i == gold:
            G.poly(layer, q, GOLD)
            G.poly(layer, (q - c) * .55 + c - (4, 5), (255, 228, 140))
        else:
            col = tuple(int(M.lerp(a, b, .62)) for a, b in zip((236, 226, 190), WATER))
            G.poly(layer, q, tuple(int(M.lerp(cc, 236, g * .6)) for cc in col))
            ph = t * 1.7 + i
            G.poly(layer, (q - c) * .45 + c - (5 + 3 * math.sin(ph), 6 + 3 * math.cos(ph)), tuple(min(255, int(v * 1.12)) for v in col))
            if 0 < g < 1:
                vap.append((c, g, i))
    m3 = (mask[..., None].astype(np.float32) / 255)
    img[:] = (layer * m3 + img * (1 - m3)).astype(np.uint8)
    ring = (poly - (CX, CY)) * .86 + (CX, CY)                    # stylised vascular ring: depth in the cut face
    for j in range(0, len(ring), 2):
        G.line(img, ring[j], ring[(j + 1) % len(ring)], (204, 188, 146), 2)
    # skin top layer lifting away at the cut (whole potato -> cross-section)
    if cut < 1:
        top = img.copy()
        G.poly(top, poly, (170, 120, 72))
        for a, r, sz in skin_tex():
            G.circle(top, (CX + RX0 * r * math.cos(a), CY + RY0 * r * math.sin(a)), sz, (128, 88, 50))
        off = int(cut * 900)
        sh = np.zeros_like(img)
        sh[:, off:] = top[:, :G.W - off] if off < G.W else 0
        cutmask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(cutmask, [np.round((poly + (off, -off * .25)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        M_ = np.float32([[1, 0, off], [0, 1, -off * .25]])
        moved = cv2.warpAffine(top, M_, (G.W, G.H))
        a = (cutmask[..., None].astype(np.float32) / 255) * (1 - cut)
        img[:] = (moved * a + img * (1 - a)).astype(np.uint8)
        bx = M.lerp(CX - RX0 - 80, CX + RX0 + 80, M.prog(t, 0, .35))   # the blade
        if t < .5:
            G.line(img, (bx - 60, CY - RY0 - 60), (bx + 60, CY + RY0 + 60), (225, 232, 240), 5)
    # vapour: translucent droplets rising out of the potato
    if vap:
        fog = np.zeros_like(img)
        for c, g, i in vap:
            for j in range(5):
                ph = (g + j * .17) % 1
                y = c[1] - ph * 420 - j * 18
                x = c[0] + 26 * math.sin(i * 1.3 + j + ph * 5)
                G.circle(fog, (x, y), 6 + 9 * ph, tuple(int(v * (1 - ph) * .55) for v in (150, 210, 240)))
        G.glow(img, fog, sigma=10, gain=1.0)
        cv2.add(img, (fog * .6).astype(np.uint8), dst=img)
    return k, gold, seeds


UNIT, BX0, BH = 7, 120, 30                        # one kilo = 7 px on both bars (one scale)
Y_BEFORE, Y_LIVE = 1108, 1196


def ghost_outline(img, k_now, a):
    """persistent reference: the original potato's outline, dashed"""
    if a <= 0 or k_now > .995:
        return
    p = outline(1.0)
    col = tuple(int(c * a) for c in (150, 170, 180))
    for j in range(0, len(p), 4):
        G.line(img, p[j], p[(j + 2) % len(p)], col, 2)


def bars(img, t, T):
    """live bar (losing units) and the frozen 'before' bar on the same kg scale; returns (kg shown, units drawn)"""
    s0, s1, gold, gone, keep, rank = layout()
    ref = M.prog(t, T["evap"] - .2, .4)
    sh = M.prog(t, T["share"], .9, M.CONTROL) if VERSION in "bc" else 0.0
    # before: 100 units, frozen (fades in as evaporation starts)
    if ref > 0:
        x = BX0
        w_b = UNIT * M.lerp(1, 1, sh)
        for n in range(TOTAL0):
            col = GOLD if n == 0 else WATER
            G.rrect(img, (x, Y_BEFORE, x + w_b - 1.5, Y_BEFORE + BH), 1, tuple(int(c * ref * (1 if n == 0 else .8)) for c in col))
            x += w_b
        Ty.put(img, "before  100 kg" if sh < .5 else "before: 100% = 100 kg", BX0, Y_BEFORE - 22, 28, 800, (180, 200, 210), "lm", ref, tag="lb")
    # live: water units leave as their cells evaporate; in version b the 50 left are re-read as shares (stretch x2)
    x, n_left = BX0, 0
    units = [("dry", None)] + [("w", i) for i in range(TOTAL0) if i != gold]
    scale = M.lerp(1.0, TOTAL0 / TOTAL1, sh)
    for kind, i in units:
        g = gone_k(i, t, T, rank) if kind == "w" and i in rank else 0.0
        width = UNIT * (1 - g) * scale
        if width < .3:
            continue
        col = GOLD if kind == "dry" else tuple(int(v * (1 - .5 * g)) for v in WATER)
        G.rrect(img, (x, Y_LIVE, x + max(1.0, width - 1.5), Y_LIVE + BH), 1, col)
        x += width
        n_left += 1 if g < .5 else 0
    # the 50 evaporated units: a dashed ghost on the live row (kg view only)
    gk = M.prog(t, T["evap"] + .3, .4) * (1 - sh)
    if gk > 0 and x < BX0 + UNIT * TOTAL0 - 2:
        col = tuple(int(c * gk * .7) for c in WATER)
        xe = BX0 + UNIT * TOTAL0
        for xx in np.arange(x + 4, xe, 14):
            G.line(img, (xx, Y_LIVE), (min(xx + 7, xe), Y_LIVE), col, 2)
            G.line(img, (xx, Y_LIVE + BH), (min(xx + 7, xe), Y_LIVE + BH), col, 2)
        G.line(img, (xe, Y_LIVE), (xe, Y_LIVE + BH), col, 2)
    return x, n_left, sh


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    yy = getattr(frame, "vg", None)
    if yy is None:
        g = np.linspace(0, 1, G.H, dtype=np.float32)[:, None, None]
        frame.vg = yy = (np.array(BG, np.float32) * (1.25 - .4 * g)).clip(0, 255).astype(np.uint8)
    img[:] = yy
    k, gold, seeds = potato(img, t, T)
    ghost_outline(img, k, M.prog(t, T["evap_end"] - .2, .4))
    gx, gy = seeds[gold]
    gk = M.prog(t, T["never"] - .1, .4)
    if gk > 0:
        G.ring(img, (gx, gy), 46 + 4 * math.sin(t * 5), tuple(int(c * gk) for c in GOLD), 3)
        G.rrect(img, (gx - 138, gy - 150, gx + 138, gy - 54), 26, tuple(int(c * gk) for c in (40, 30, 12)))
        Ty.put(img, "1 kg dry matter", gx, gy - 82, 32, 900, GOLD, "mm", gk, tag="dry")
        Ty.put(img, "(symbol, not anatomy)", gx, gy - 122, 22, 700, (214, 190, 120), "mm", gk, tag="sym")
    xe, nleft, sh = bars(img, t, T)
    evk = M.prog(t, T["evap"], T["evap_end"] - T["evap"])          # a continuous process: intermediate kg are real
    tot = TOTAL0 - round(EVAP * evk)
    assert TOTAL1 <= tot <= TOTAL0
    la = max(0.0, 1 - 2.2 * sh)                                   # kg labels leave before share labels arrive
    sa = max(0.0, 2.2 * sh - 1.2)
    if la > 0:
        Ty.put(img, f"{tot} kg", xe + 14, Y_LIVE + BH / 2, 32, 900, IVORY, "lm", la, tag="tot")
        Ty.put(img, f"water {tot - DRY} kg  +  dry 1 kg", BX0, Y_LIVE + BH + 26, 28, 800, (180, 214, 232), "lm", la, tag="wd")
    ev = M.prog(t, T["evap"] + .35, .3) * la
    if ev > 0 and tot < TOTAL0:
        Ty.put(img, f"{round(EVAP * evk)} kg evaporated", 930, Y_LIVE + BH + 26, 28, 850, WATER, "rm", ev, tag="ev")
    a2 = M.prog(t, T["two"] - .05, .4)
    if a2 > 0 and VERSION == "a":
        Ty.put(img, "1 kg is 1% of 100 kg, and 2% of 50 kg", 540, 1300, 34, 900, GOLD, "mm", a2, tag="two")
    if sa > 0:                                                        # version b: the share view
        Ty.put(img, "after: 100% = 50 kg", BX0, Y_LIVE + BH + 26, 28, 800, (180, 214, 232), "lm", sa, tag="lsh")
        Ty.put(img, "gold: 1 of 100 = 1%", BX0, Y_BEFORE + BH + 21, 27, 900, GOLD, "lm", sa, tag="g1")
        Ty.put(img, "gold: 1 of 50 = 2%", 930, Y_LIVE + BH + 26, 28, 900, GOLD, "rm", sa, tag="g2")
        G.line(img, (BX0 + UNIT / 2, Y_BEFORE + BH + 2), (BX0 + UNIT / 2, Y_LIVE - 2), tuple(int(c * sh) for c in GOLD), 2)
        da = M.prog(t, T["share"] + .5, .4) * (1 - M.prog(t, T["cta"] - .5, .3))
        if da > 0:
            Ty.put(img, "Same 1 kg. Its share doubles.", 540, 1302, 36, 900, GOLD, "mm", da, tag="dbl")
        pa = M.prog(t, T["cta"] - .2, .4)
        if pa > 0:
            Ty.put(img, "99% \u2192 98% water: 1 percentage point, not 1% of the weight.", 540, 1302, 32, 900, WATER, "mm", pa, tag="pt")
        Ty.put(img, "scale: % of its own total", 930, Y_BEFORE - 22, 26, 800, (180, 200, 210), "rm", sa, tag="sc2")
    sa1 = M.prog(t, T["evap"] - .2, .4) * max(0.0, 1 - 2.2 * sh)
    if sa1 > 0:
        Ty.put(img, "scale: kg, same for both", 930, Y_BEFORE - 22, 26, 800, (180, 200, 210), "rm", sa1, tag="sc1")
    h1 = "100 kg of potatoes, 99% water" if tot > TOTAL1 else "50 kg of potatoes, 98% water"
    Ty.put(img, h1, 540, 262, 54, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Dry them to 98% water. What do they weigh?", 540, 330, 38, 800, (180, 214, 232), "mm",
           1 - M.prog(t, T["evap_end"], .3), tag="h2")
    hy = M.prog(t, T["evap_end"] + .35, .4)
    if hy > 0:
        Ty.put(img, "Water 99 kg  →  49 kg.  Exactly 50 kg evaporated.", 540, 330, 36, 850, WATER, "mm", hy, tag="h3")
    Ty.put(img, "a hypothetical puzzle; the drawing is schematic, not to scale", 540, 392, 27, 700, (130, 150, 160), "mm", tag="hyp")
    gs = M.prog(t, T["guess"], .3) * (1 - M.prog(t, T["evap"] + .1, .25))
    if gs > 0:
        G.rrect(img, (300, 1300, 780, 1356), 28, tuple(int(c * gs) for c in (60, 40, 40)))
        Ty.put(img, "Would you guess 99 kg?", 540, 1328, 30, 850, (255, 190, 170), "mm", gs, tag="guess")
    Ty.cta_block(img, CTA, 1395, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=56, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1462, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 180, 190), "mm")
    frame.state = (tot, nleft, sh)
    return img


S.register("p_cut", lambda: S.snap() * .8)
S.register("p_hiss", lambda: (S.riser(.6) * .25).astype(np.float32))
S.register("p_drop", lambda: S.glass(2093, .2) * .18)
S.register("p_pl", lambda: S.pluck(784) * .5)
S.register("p_gold", lambda: S.glass(1046, 2.0))


def events(T):
    s0, s1, gold, gone, keep, rank = layout()
    ev = [("p_cut", .05), ("pen", T["guess"]), ("p_hiss", T["evap"])]
    ev += [("p_drop", T["evap"] + (T["evap_end"] - T["evap"] - .5) * r / (EVAP - 1) + .2) for r in range(0, EVAP, 5)]
    ev += [("p_gold", T["never"]), ("p_pl", T["two"] + .35)] + ([("p_pl", T["share"] + .6)] if VERSION == "b" else [])
    return ev


def display(t, T):
    tot, nleft, sh = getattr(frame, "state", (100, 100, 0))
    out = [("dry constant", DRY, 1)]
    if t < T["evap"] - .05 or t > T["evap_end"] + .6:
        out.append(("bar units = kg", nleft, tot))
    if t > T["evap_end"] + .6:
        out.append(("final kg", tot, 50))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["never"], T["never"] + 1.2, .5), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.8, display=display,
                              tests=lambda T: [(0, T["evap_end"] + 1.0)], tests_only=test,
                              stills=lambda T, e: [0, .3, 1.0, T["guess"] + .3, T["evap"] + .6, (T["evap"] + T["evap_end"]) / 2,
                                                   T["evap_end"] + .5, T["never"] + .5, T["two"] + .6, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
