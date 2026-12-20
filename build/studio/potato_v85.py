"""Potato v85 (complete production): one potato hero, cut open at frame 0, made of exactly 100 cells of 1 kg each.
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

ID = "studio-v85-potato"
TOTAL0, DRY, TOTAL1 = 100, 1, 50
WATER0, WATER1 = TOTAL0 - DRY, TOTAL1 - DRY
EVAP = WATER0 - WATER1
assert Fr(WATER0, TOTAL0) == Fr(99, 100) and Fr(WATER1, TOTAL1) == Fr(98, 100) and EVAP == 50
assert Fr(DRY, TOTAL0) == Fr(1, 100) and Fr(DRY, TOTAL1) == Fr(2, 100)
CX, CY, RX0, RY0 = 540, 860, 360, 300
K1 = math.sqrt(TOTAL1 / TOTAL0)                       # area halves with mass (drawn to scale)
IVORY, GOLD, WATER, SKIN = G.IVORY, (246, 196, 72), (120, 200, 236), (150, 104, 62)
BG = (14, 22, 30)

beats = [R.Beat(say="Dry them from ninety nine to ninety eight percent water.",
                show="Dry them from *99* to *98 percent* water.", think=0.1),
         R.Beat(say="Fifty kilos of water evaporate. They now weigh fifty kilos.",
                show="*50 kilos* of water evaporate. They now weigh *50 kilos.*"),
         R.Beat(say="The dry kilo never changes. Two percent of fifty is one.",
                show="The dry kilo never *changes.* 2 percent of 50 is *one.*"),
         R.Beat(say="Send this to someone who thinks the answer is ninety nine kilos.",
                show="Send this to someone who thinks the answer is 99 kilos.")]
CTA = ("Send this to someone who thinks", "the answer is 99 kg.")


def outline(k, t=0.0, n=160):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    wob = (1 + .006 * math.sin(t * 2.4)) + .055 * np.sin(3 * a + .7) + .035 * np.sin(5 * a + 2.1) + .02 * np.sin(2 * a)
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
    T = dict(dry=word_t(tl, 0, "dry"), b1=tl[1]["start"], evap_w=word_t(tl, 1, "evaporate"),
             weigh=word_t(tl, 1, "weigh"), b2=tl[2]["start"], never=word_t(tl, 2, "never"), two=word_t(tl, 2, "2"),
             cta=tl[3]["start"])
    T["evap"] = T["b1"] - .2
    T["evap_end"] = T["weigh"] + .1
    T["guess"] = tl[0]["end"] - .25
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
    inner = (poly - (CX, CY)) * .955 + (CX, CY)
    G.poly(img, inner, (236, 226, 190))                         # pale flesh between cells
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


def mass_bar(img, t, T):
    """100 one-kilo units, 8 px each; water units drop out as cells evaporate; the gold unit stays"""
    s0, s1, gold, gone, keep, rank = layout()
    units = [("dry", None)] + [("w", i) for i in range(TOTAL0) if i != gold]
    x0, y0, w, h = 120, 1262, 7, 40
    n_left, x = 0, x0
    for kind, i in units:
        g = gone_k(i, t, T, rank) if kind == "w" and i in rank else 0.0
        width = w * (1 - g)
        if width < .3:
            continue
        col = GOLD if kind == "dry" else tuple(int(v * (1 - .5 * g)) for v in WATER)
        G.rrect(img, (x, y0, x + max(1.0, width - 1.5), y0 + h), 1, col)
        x += width
        n_left += 1 if g < .5 else 0
    return x, n_left


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    img[:] = BG
    yy = getattr(frame, "vg", None)
    if yy is None:
        g = np.linspace(0, 1, G.H, dtype=np.float32)[:, None, None]
        frame.vg = yy = (np.array(BG, np.float32) * (1.25 - .4 * g)).clip(0, 255).astype(np.uint8)
    img[:] = yy
    k, gold, seeds = potato(img, t, T)
    gx, gy = seeds[gold]
    gk = M.prog(t, T["never"] - .1, .4)
    if gk > 0:                                                   # the gold kilo, ringed
        G.ring(img, (gx, gy), 52 + 4 * math.sin(t * 5), tuple(int(c * gk) for c in GOLD), 3)
        G.rrect(img, (gx - 92, gy - 112, gx + 92, gy - 58), 27, tuple(int(c * gk) for c in (40, 30, 12)))
        Ty.put(img, "1 kg dry", gx, gy - 85, 34, 900, GOLD, "mm", gk, tag="dry")
    xe, nleft = mass_bar(img, t, T)
    evk = M.prog(t, T["evap"], T["evap_end"] - T["evap"])
    tot = TOTAL0 - round(EVAP * evk)
    Ty.put(img, f"{tot} kg", xe + 16, 1282, 34, 900, IVORY, "lm", tag="tot")
    pct = "99%" if tot > 50 else "98%"
    Ty.put(img, f"water {tot - DRY} kg  ·  dry 1 kg", 120, 1336, 30, 800, (180, 214, 232), "lm", tag="wd")
    a2 = M.prog(t, T["two"] - .05, .4)
    if a2 > 0:
        Ty.put(img, "1 kg is 1% of 100 kg, and 2% of 50 kg", 540, 1206, 34, 900, GOLD, "mm", a2, tag="two")
    ev = M.prog(t, T["evap"] + .2, .3)
    if ev > 0:
        Ty.put(img, f"{round(EVAP * evk)} kg of water evaporated", 540, 1392, 34, 900, WATER, "mm",
               ev * (1 - M.prog(t, T["two"] - .3, .2)), tag="ev")
    # headline
    h1 = "100 kg of potatoes, 99% water" if tot > 50 else "50 kg of potatoes, 98% water"
    Ty.put(img, h1, 540, 262, 54, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Dry them to 98% water. What do they weigh?", 540, 330, 38, 800, (180, 214, 232), "mm",
           1 - M.prog(t, T["evap_end"], .3), tag="h2")
    hy = M.prog(t, T["evap_end"] + .35, .4)
    if hy > 0:
        Ty.put(img, "Water 99 kg  →  49 kg.  Exactly 50 kg evaporated.", 540, 330, 36, 850, WATER, "mm", hy, tag="h3")
    Ty.put(img, "a classic hypothetical puzzle, not data about real potatoes", 540, 392, 28, 700, (130, 150, 160), "mm", tag="hyp")
    gs = M.prog(t, T["guess"], .3) * (1 - M.prog(t, T["evap"] - .1, .2))
    if gs > 0:
        G.rrect(img, (300, 1176, 780, 1236), 28, tuple(int(c * gs) for c in (60, 40, 40)))
        Ty.put(img, "Most people guess 99 kg", 540, 1206, 32, 850, (255, 190, 170), "mm", gs, tag="guess")
    Ty.cta_block(img, CTA, 1395, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=56, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1462, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1), (T["evap"] + .1, T["evap_end"] + .1), (T["two"] - .3, T["cta"])]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 180, 190), "mm")
    frame.state = (tot, nleft)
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
    ev += [("p_gold", T["never"]), ("p_pl", T["two"] + .35)]
    return ev


def display(t, T):
    tot, nleft = getattr(frame, "state", (100, 100))
    out = []
    if t < T["evap"] - .05 or t > T["evap_end"] + .6:
        out.append(("bar units = kg", nleft, tot))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["never"], T["never"] + 1.2, .5), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.3, display=display,
                              tests=lambda T: [(0, T["evap_end"] + 1.0)], tests_only=test,
                              stills=lambda T, e: [0, .3, 1.0, T["guess"] + .3, T["evap"] + .6, (T["evap"] + T["evap_end"]) / 2,
                                                   T["evap_end"] + .5, T["never"] + .5, T["two"] + .6, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
