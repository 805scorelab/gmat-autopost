"""805 Score Lab: Keep doubling. How often does it start with a 1? (studio-benford-v1). Pillar A, counterintuitive
mathematics (Benford's law for powers of 2 and 3).

Question: keep doubling 1, 2, 4, 8, 16, ... How often does the number start with a 1? (The obvious answer, 1 in 9, is
wrong: 301 of the first thousand, 30.1%.)
Act 1 (the count, shown as motion of the counted objects): a brass ticker doubles; each number drops a bead from its
leading digit into the glass tube of that digit (gold beads for 1). Slow for 1 ... 512, then a fountain of 990 beads
for the first thousand. A dashed "1 in 9" line rises with the fair share; tube 1 climbs far above it and lands on 301.
Second, bigger reveal in a new representation: the beads pour out of the tubes into a slide-rule dial on the wall
(x sits at log10 x of a turn, 1 to 10 is one turn). Doubling turns the pointer the same step, log10 2 = 0.301 of a
turn, and the pocket it lands in is exactly the leading digit; pocket 1 (from 1 to 2) is 30.1% of the dial, the same
share the beads already fill. Tripling turns 0.477 of a turn and lands in pocket 1 300 times in a thousand.

One authoritative model: build/studio/benford_model.py. Verified in docs/studio/verification/studio-benford-v1.md.
Environment: an Art Deco games room at night: oxblood damask wall, walnut wainscot and shelf with a brass rail,
apothecary glass tubes with brass caps, pearl and gold beads, a walnut and ebony dial with brass frets, green velvet
pockets and ivory slide-rule numerals. All procedural.
"""
import functools
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import benford_model as B  # noqa: E402

ID = "studio-benford-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (214, 204, 206)
PEARL, PEARL_HI = (222, 214, 200), (255, 251, 240)
GBEAD, GBEAD_HI = (232, 170, 58), (255, 232, 160)
BRASS = (204, 160, 86)

beats = [R.Beat(say="Keep doubling a number. How often does it start with a one?",
                show="Keep *doubling* a number. How often does it start with a *1?*"),
         R.Beat(say="Not one in nine. Three hundred and one of the first thousand.",
                show="Not *1 in 9.* *301* of the first *thousand.*"),
         R.Beat(say="Now space one to ten around a wheel, like a slide rule. Each doubling turns the pointer the same step.",
                show="Now space *1 to 10* around a wheel, like a *slide rule.* Each doubling turns the pointer the *same step.*"),
         R.Beat(say="Pocket one is thirty percent of the wheel.",
                show="Pocket *1* is *30%* of the wheel."),
         R.Beat(say="Triple instead? Thirty percent again.",
                show="*Triple* instead? *30%* again."),
         R.Beat(say="Send this to someone who guessed one in nine.",
                show="Send this to someone who guessed 1 in 9.")]

# ---------------------------------------------------------------- geometry
TX = {d: SX + (d - 5) * 100 for d in range(1, 10)}       # tube centres
BOT = 1326.0                                             # inner bottom of the tubes
RIM = 602.0                                              # top of the tubes
BR, COLS, CSP, RSP = 6.2, 5, 13.0, 11.4                  # bead radius, columns, column / row spacing
TICK_Y = 546.0
WC = (SX, 932.0)                                         # dial centre
R_TUR, R_P0, R_P1, R_NUM, R_RIM = 214.0, 222.0, 336.0, 392.0, 406.0
P_ROWS, P_R0, P_DR, P_BR = 7, 233.0, 15.0, 5.7


ORDER = (2, 1, 3, 0, 4)                                  # centre first, so the first beads sit mid-tube


def slot_tube(d, k, g=1.0):
    """bead k of tube d; g > 1 while the first beads are shown enlarged (slow opening)"""
    row, ci = divmod(k, COLS)
    col = ORDER[ci]
    return TX[d] + ((col - (COLS - 1) / 2) * CSP + (row % 2) * 1.5 - .75) * g, BOT - BR * g - row * RSP * g


def fill_top(c, g=1.0):
    return BOT - BR * 2 * g - ((c - 1) // COLS) * RSP * g if c > 0 else BOT


def grow_k(t, T):
    """0 in the slow opening (short tubes, big number), 1 once the fountain runs (tall tubes, ticker up top)"""
    return M.prog(t, T["fast0"] - .25, .6, M.CONTROL)


def rim_y(t, T):
    return (BOT - 250) + (RIM - (BOT - 250)) * grow_k(t, T)


def bscale(t, T):
    return 1 + .85 * (1 - M.prog(t, T["fast0"] - .1, .55, M.CONTROL))


def pocket_range(d):
    return math.log10(d), math.log10(d + 1)


@functools.lru_cache(1)
def wheel_slots():
    """(d, k) -> (u, r): bead k of pocket d sits inside the frets of pocket d, column by column"""
    out = {}
    for d in range(1, 10):
        c = B.FINAL2[d]
        a0, a1 = pocket_range(d)
        pad = .0035
        m = math.ceil(c / P_ROWS)
        for k in range(c):
            j, i = divmod(k, P_ROWS)
            u = a0 + pad + (a1 - a0 - 2 * pad) * (j + .5) / m
            out[(d, k)] = (u, P_R0 + i * P_DR)
    return out


def polar(u, r, s=1.0, rot=0.0, c=WC):
    th = 2 * math.pi * u + rot
    return c[0] + s * r * math.sin(th), c[1] - s * r * math.cos(th)


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    L = [.08 + n * .3 for n in range(10)]
    fl = [.36] * 10
    t_last = word_t(tl, 1, "301") + .04
    f0 = max(L[9] + .3, word_t(tl, 1, "not") - .05)
    ffl = .24
    L += M.accel_times(B.N - 10, f0, t_last - ffl - f0, power=1.7)
    fl += [ffl] * (B.N - 10)
    T["L"], T["land"] = L, [a + b for a, b in zip(L, fl)]
    T["fast0"], T["slam"] = f0, T["land"][-1]
    T["fair"] = f0 + .35
    T["A"] = T["slam"] + .95                      # beads leave the tubes
    T["sweep0"] = word_t(tl, 2, "space") - .05    # slide-rule numerals sweep round
    T["sweep1"] = word_t(tl, 2, "slide") + .55
    T["ptr"] = T["sweep1"] - .1                    # pointer appears at 1
    T["h0"] = max(word_t(tl, 2, "each") - .02, T["ptr"] + .45)
    hop = .33
    n2 = int((q[4] - .25 - T["h0"]) / hop)
    T["hops2"] = [T["h0"] + i * hop for i in range(n2)]     # hop i takes the pointer from 2^i to 2^(i+1)
    T["hopd"] = .2
    T["pocket"] = word_t(tl, 3, "pocket") - .05
    T["x3"] = word_t(tl, 4, "triple") - .05
    T["reset"] = T["x3"]                           # pointer swings home to 1
    s3 = [T["x3"] + .32 + i * .17 for i in range(4)]
    t30 = word_t(tl, 4, "30") + .05
    T["x3_land"] = s3 + M.accel_times(B.N - 1 - 4, s3[-1] + .17, t30 - s3[-1] - .17, power=1.5)
    T["x3_end"] = t30
    T["cta"] = max(q[5], t30 + .9)
    return T


def hop_state(t, T):
    """(phase, n, k): pointer at b^n moving toward b^(n+1) with progress k (0 when resting)"""
    if t < T["x3"]:
        hs = T["hops2"]
        n = sum(1 for h in hs if t >= h + T["hopd"])
        if n < len(hs) and t >= hs[n]:
            return 2, n, M.prog(t, hs[n], T["hopd"], M.NATURAL)
        return 2, n, 0.0
    ls = T["x3_land"]
    n = sum(1 for x in ls if t >= x)
    return 3, n, 0.0


def pointer_turns(t, T):
    """unwrapped pointer angle in turns, and the number it rests on (b, n)"""
    ph, n, k = hop_state(t, T)
    if ph == 2:
        return (n + k) * B.LOG2, (2, n)
    base = len(T["hops2"]) * B.LOG2
    home = math.ceil(base)
    kr = M.prog(t, T["reset"], .3, M.CONTROL)
    ls = T["x3_land"]
    kk = M.prog(t, ls[n] - .14, .14, M.NATURAL) if n < 4 else 0.0     # the slow hops glide into each landing
    return home - (home - base) * (1 - kr) + (n + kk) * B.LOG3, (3, n)


def gliding(t, T):
    ph, n, k = hop_state(t, T)
    if ph == 2:
        return k > 0
    ls = T["x3_land"]
    return t < T["reset"] + .3 or (n < 4 and t >= ls[n] - .14)


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


SHELF = 1342.0


@functools.lru_cache(1)
def room():
    """oxblood damask wall, warm lamp pools, walnut wainscot and the shelf with its brass rail"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((64, 16, 24), np.float32)
    img = np.empty((H, W, 3), np.float32)
    img[:] = base
    # damask: a repeating ogee motif, embossed (slightly darker / lighter silk)
    u, v = (xx - 540) / 92.0, yy / 120.0
    ogee = np.sin(np.pi * u) * np.cos(np.pi * v + .6 * np.sin(np.pi * u * .5)) + .5 * np.cos(2 * np.pi * u) * np.sin(2 * np.pi * v)
    leaf = np.clip(np.abs(ogee) - .55, 0, 1) * 2.2
    img *= (1 + .16 * leaf - .05)[..., None]
    img *= (1 + .05 * _noise((H, W), 3, 1.2))[..., None]
    # lamp pools
    for lx, ly, s, a in ((150, 380, 420, 1.0), (930, 560, 360, .8), (540, 980, 700, .55)):
        g = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (2 * s ** 2))
        img += g[..., None] * np.array((92, 48, 30), np.float32) * a
    # walnut wainscot below the shelf
    wy = SHELF
    gr = np.sin(xx / 7.0 + _noise((H, W), 7, 14) * 8)
    wal = np.array((70, 40, 26), np.float32)[None, None] * (1 + .08 * gr[..., None])
    m = (yy >= wy)[..., None]
    img = np.where(m, wal * (1 - .35 * np.clip((yy - wy) / 500, 0, 1))[..., None], img)
    # panel mouldings
    out = np.clip(img, 0, 255).astype(np.uint8)
    for x0 in (90, 560):
        cv2.rectangle(out, (x0, int(wy) + 70), (x0 + 430, H + 20), (46, 26, 18), 3, cv2.LINE_AA)
        cv2.rectangle(out, (x0 + 4, int(wy) + 74), (x0 + 426, H + 20), (96, 60, 38), 1, cv2.LINE_AA)
    # shelf: walnut top, brass rail
    cv2.rectangle(out, (0, int(wy) - 6), (W, int(wy) + 22), (88, 52, 32), -1)
    cv2.rectangle(out, (0, int(wy) - 6), (W, int(wy) - 3), (130, 86, 54), -1)
    cv2.rectangle(out, (0, int(wy) + 22), (W, int(wy) + 30), (32, 18, 12), -1)
    for y, c in ((int(wy) + 36, (210, 166, 92)), (int(wy) + 39, (150, 110, 56))):
        cv2.line(out, (0, y), (W, y), c, 2, cv2.LINE_AA)
    # soft bokeh of a chandelier far behind (top)
    bok = np.zeros_like(out, np.float32)
    rng = np.random.default_rng(11)
    for _ in range(30):
        x, y, r = rng.uniform(0, W), rng.uniform(40, 520), rng.uniform(10, 34)
        a = rng.uniform(.08, .22)
        cv2.circle(bok, (int(x), int(y)), int(r), (255 * a, 196 * a, 120 * a), -1, cv2.LINE_AA)
    bok = cv2.GaussianBlur(bok, (0, 0), 3)
    out = np.clip(out.astype(np.float32) + bok, 0, 255).astype(np.uint8)
    return out


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .48 * np.hypot((xx - 520) / 760, (yy - 930) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- beads
def bead(img, p, r, gold, flash=0.0):
    c, hi = (GBEAD, GBEAD_HI) if gold else (PEARL, PEARL_HI)
    if flash > 0:
        c = tuple(int(v + (255 - v) * .6 * flash) for v in c)
    G.circle(img, (p[0] + r * .18, p[1] + r * .28), r, (34, 16, 14))
    G.circle(img, p, r, c)
    if r >= 3:
        G.circle(img, (p[0] - r * .32, p[1] - r * .34), r * .36, hi)


# ---------------------------------------------------------------- tubes (act 1)
def tube_dy(t, T):
    return 900 * M.prog(t, T["A"] + .3, .55, M.CONTROL)


def draw_tubes_back(img, dy, RIM):
    lay = img.copy()
    for d in range(1, 10):
        x = TX[d]
        G.rrect(lay, (x - 40, RIM + dy, x + 40, BOT + 10 + dy), 14, (24, 10, 14))
    img[:] = G.mix(img, lay, .42)


def draw_tubes_front(img, light, dy, t, T):
    RIM = rim_y(t, T)
    lay = img.copy()
    for d in range(1, 10):
        x = TX[d]
        G.line(lay, (x - 28, RIM + 18 + dy), (x - 28, BOT - 6 + dy), (255, 248, 236), 4)
        G.line(lay, (x + 31, RIM + 30 + dy), (x + 31, BOT - 30 + dy), (255, 248, 236), 2)
    img[:] = G.mix(img, lay, .22)
    for d in range(1, 10):
        x = TX[d]
        G.polyline(img, [(x - 40, RIM + dy), (x - 40, BOT - 4 + dy), (x - 26, BOT + 10 + dy), (x + 26, BOT + 10 + dy),
                         (x + 40, BOT - 4 + dy), (x + 40, RIM + dy)], (150, 132, 128), 2)
        G.rrect(img, (x - 45, RIM - 10 + dy, x + 45, RIM + 8 + dy), 6, BRASS)
        G.line(img, (x - 42, RIM - 7 + dy), (x + 42, RIM - 7 + dy), (250, 220, 150), 2)
        G.rrect(img, (x - 44, BOT + 6 + dy, x + 44, SHELF - 4 + dy), 5, (168, 126, 64))
        # brass digit plaque on the shelf edge
        G.rrect(img, (x - 24, SHELF + 2 + dy, x + 24, SHELF + 32 + dy), 5, (186, 144, 76))
    for d in range(1, 10):
        if dy > 1:
            break
        col = (40, 22, 10) if d != 1 else (60, 20, 6)
        Ty.put(img, str(d), TX[d], SHELF + 18 + dy, 26, 900, col, "mm", tag=f"pl{d}")


def act1_beads(img, light, t, T):
    """landed beads in the tubes and beads in flight; returns per-digit drawn counts"""
    dy = tube_dy(t, T)
    drawn = [0] * 10
    flying = []
    landed = [0] * 10
    for n in range(B.N):
        if t < T["L"][n]:
            break
        d = B.LEAD2[n]
        k = landed[d]
        landed[d] += 1
        if t >= T["land"][n]:
            continue
        flying.append((n, d, k))
    dep = T["A"]
    slots = wheel_slots()
    sw, rot = wheel_xf(t, T)
    for d in range(1, 10):
        c = sum(1 for n in range(B.N) if B.LEAD2[n] == d and t >= T["land"][n])
        g = bscale(t, T)
        for k in range(c):
            p = slot_tube(d, k, g)
            if t >= dep:
                kd = bead_depart_k(t, T, d, k)
                if kd > 0:
                    if kd >= 1:
                        continue                      # handled by the wheel
                    u, r = slots[(d, k)]
                    p1 = polar(u, r, sw, rot)
                    pp = M.arc(p, p1, kd, lift=90 + 50 * ((k * 7) % 5) / 4)
                    bead(img, pp, BR + (P_BR - BR) * kd, d == 1)
                    continue
            p = (p[0], p[1] + dy)
            gl = 0.0
            if d == 1 and T["slam"] <= t < T["A"]:
                ph = (t - T["slam"]) * 2.2 % 1.4
                gl = max(0.0, 1 - abs((1 - (BOT - p[1]) / 720) - (1 - ph)) * 6)
            bead(img, p, BR * g, d == 1, gl)
            drawn[d] += 1
    # in flight from the ticker: a gentle arc into the tube, then a fall onto the stack
    for n, d, k in flying:
        k_all = (t - T["L"][n]) / (T["land"][n] - T["L"][n])
        p0 = ticker_lead_pos(n, t, T)
        top = (TX[d], rim_y(t, T) - 30)
        g = bscale(t, T)
        end = slot_tube(d, k, g)
        if k_all < .62:
            kk = k_all / .62
            p = M.arc(p0, top, kk, lift=60 if n < 10 else 30)
        else:
            kk = (k_all - .62) / .38
            p = (top[0] + (end[0] - top[0]) * kk, top[1] + (end[1] - top[1]) * kk * kk)
        r0 = 13 if n < 10 else 7.5
        r = r0 - (r0 - BR * g) * k_all
        bead(img, p, r, d == 1)
        if n < 10:
            G.circle(light, p, 18, tuple(int(c * .5) for c in (GOLD if d == 1 else PEARL)))
    return drawn


def bead_depart_k(t, T, d, k):
    """progress of bead k of tube d on its way to the dial"""
    rnd = ((d * 131 + k * 977) % 1000) / 1000
    t0 = T["A"] + .05 + .38 * rnd + .03 * (d - 1)
    return M.prog(t, t0, .7, M.CONTROL)


# ---------------------------------------------------------------- ticker (act 1)
def ticker_parts(n):
    s, ln = B.mantissa_text(n)
    return s, ln


def ticker_geom(n, t, T):
    s, ln = ticker_parts(n)
    px = 150 + (66 - 150) * grow_k(t, T)
    w0 = Ty.measure(s[0], px, 900)[0]
    w1 = Ty.measure(s[1:], px, 900)[0] if len(s) > 1 else 0
    extra = f"... ({ln} digits)" if ln else ""
    w2 = Ty.measure(extra, 30, 700)[0] + 10 if ln else 0
    x0 = SX - (w0 + w1 + w2) / 2
    return s, extra, px, x0, w0, w1


def tick_y(t, T):
    return 880 + (TICK_Y - 880) * grow_k(t, T)


def ticker_lead_pos(n, t, T):
    s, extra, px, x0, w0, w1 = ticker_geom(n, t, T)
    return x0 + w0 / 2, tick_y(t, T) + 6


def current_n(t, T):
    n = -1
    for i, x in enumerate(T["L"]):
        if t >= x:
            n = i
        else:
            break
    return n


def ticker(img, light, t, T):
    if t >= T["A"] + .1:
        return None
    n = current_n(t, T)
    if n < 0:
        n = 0
    a = 1 - M.prog(t, T["A"] - .1, .2)
    s, extra, px, x0, w0, w1 = ticker_geom(n, t, T)
    TICK_Y = tick_y(t, T)
    wt = w0 + w1 + (Ty.measure(extra, 30, 700)[0] + 10 if extra else 0)
    lay = img.copy()
    hh = px * .66
    G.rrect(lay, (x0 - 26, TICK_Y - hh, x0 + wt + 26, TICK_Y + hh * .92), 22, (18, 8, 10))
    img[:] = G.mix(img, lay, .78 * a)
    Ty.put(img, s[0], x0, TICK_Y, px, 900, GOLD if s[0] == "1" else IVORY, "lm", a, tag="ticker")
    if len(s) > 1:
        Ty.put(img, s[1:], x0 + w0, TICK_Y, px, 900, (226, 216, 210), "lm", a, tag="ticker")
    if extra:
        Ty.put(img, extra, x0 + w0 + w1 + 10, TICK_Y + 8, 30, 700, (196, 184, 186), "lm", a, tag="ticker")
    pz = M.pulse(t, T["L"][n], .25) if n < 10 else 0
    if pz:
        G.circle(light, (x0 + w0 / 2, TICK_Y), px * .6, tuple(int(c * .5 * pz) for c in GOLD))
    return n


# ---------------------------------------------------------------- the dial (act 2)
def _brass(r_in, r_out, S_, cx, img, sc):
    yy, xx = np.mgrid[0:S_, 0:S_].astype(np.float32)
    rr = np.hypot(xx - cx, yy - cx) / sc
    th = np.arctan2(yy - cx, xx - cx)
    m = (rr >= r_in) & (rr < r_out)
    sh = .78 + .22 * np.cos(th + 2.2) + .08 * np.cos(6 * th)
    col = np.array(BRASS, np.float32)[None, None] * sh[..., None]
    img[m] = col[m]


@functools.lru_cache(1)
def dial_sprite():
    """walnut turret, green velvet pocket ring with brass frets at log10 d, ebony scale ring, brass rim (RGBA)"""
    sc = 2
    S_ = int(2 * (R_RIM + 6) * sc)
    cx = S_ / 2
    yy, xx = np.mgrid[0:S_, 0:S_].astype(np.float32)
    rr = np.hypot(xx - cx, yy - cx) / sc
    th = np.arctan2(xx - cx, -(yy - cx))                  # 0 at the top, clockwise
    img = np.zeros((S_, S_, 3), np.float32)
    # turret: walnut with radial grain and engraved rings
    gr = np.sin(th * 60 + _noise((S_, S_), 5, 10) * 6) * .5 + np.sin(rr / 3.0) * .3
    wal = np.array((86, 50, 30), np.float32)[None, None] * (1 + .1 * gr[..., None])
    wal *= (1.05 - .35 * (rr / R_TUR) ** 2)[..., None]
    img[:] = wal
    for r0 in (R_TUR - 12, 150, 146):
        ring = np.abs(rr - r0) < .9
        img[ring] = (150, 112, 62)
    # velvet pockets
    vel = np.array((22, 58, 44), np.float32)[None, None] * (1 + .12 * _noise((S_, S_), 9, 1.0)[..., None])
    vel *= (.8 + .3 * ((rr - R_P0) / (R_P1 - R_P0)))[..., None]
    m = (rr >= R_P0) & (rr < R_P1)
    img[m] = vel[m]
    # ebony scale ring
    eb = np.array((26, 20, 22), np.float32)[None, None] * (1 + .15 * np.sin(th * 3 + 1)[..., None])
    m = (rr >= R_P1) & (rr < R_NUM)
    img[m] = eb[m]
    _brass(R_TUR, R_P0, S_, cx, img, sc)
    _brass(R_P1, R_P1 + 5, S_, cx, img, sc)
    _brass(R_NUM, R_RIM, S_, cx, img, sc)
    out = np.clip(img, 0, 255).astype(np.uint8)
    # frets at log10 d
    for d in range(1, 10):
        u = math.log10(d)
        a = 2 * math.pi * u
        p0 = (cx + sc * R_P0 * math.sin(a), cx - sc * R_P0 * math.cos(a))
        p1 = (cx + sc * R_P1 * math.sin(a), cx - sc * R_P1 * math.cos(a))
        G.line(out, p0, p1, (120, 88, 40), 9)
        G.line(out, p0, p1, (236, 200, 128), 4)
    alpha = np.clip((R_RIM + .5 - rr) * sc, 0, 1)
    rgba = np.dstack([out, (alpha * 255).astype(np.uint8)])
    return cv2.resize(rgba, (S_ // sc, S_ // sc), interpolation=cv2.INTER_AREA)


def wheel_xf(t, T):
    """dial scale and rotation (radians): it grows from the shelf as the beads arrive, then breathes under the CTA"""
    k = M.prog(t, T["A"] + .05, .85, M.OUT_BACK)
    s = .25 + .75 * k
    rot = math.radians(-70) * (1 - M.prog(t, T["A"] + .05, .85, M.PRECISE)) \
        + math.radians(-14) * (1 - M.prog(t, T["A"] + .5, T["sweep1"] - T["A"] - .5, M.NATURAL))
    s *= 1 + .035 * M.prog(t, T.get("cta", 99), 2.0, M.NATURAL)
    return s, rot


def wheel_on(t, T):
    return t >= T["A"] + .05


def draw_dial(img, light, t, T):
    sw, rot = wheel_xf(t, T)
    spr = dial_sprite()
    # shadow on the wall
    G.shadow(img, WC[0] + 10, WC[1] + 22, R_RIM * sw * 1.02, R_RIM * sw * 1.02, .5, .3)
    G.over_center(img, spr, WC[0], WC[1], 1.0, sw, -math.degrees(rot))
    # the counter window in the turret
    lay = img.copy()
    G.rrect(lay, (SX - 168 * sw, WC[1] - 92 * sw, SX + 168 * sw, WC[1] + 92 * sw), 22 * sw, (14, 10, 12))
    img[:] = G.mix(img, lay, .88)
    G.polyline(img, [(SX - 168 * sw, WC[1] - 92 * sw), (SX + 168 * sw, WC[1] - 92 * sw),
                     (SX + 168 * sw, WC[1] + 92 * sw), (SX - 168 * sw, WC[1] + 92 * sw)], BRASS, 3, closed=True)
    return sw, rot


def scale_marks(img, light, t, T, sw, rot):
    """slide-rule ticks and numerals sweep round as the voice says it; returns numerals drawn"""
    k = M.prog(t, T["sweep0"], T["sweep1"] - T["sweep0"] - .2, M.NATURAL)
    if k <= 0:
        return []
    uk = k                                        # the sweep front, in turns (1 at the top, 10 back at the top)
    marks = []
    for d in range(1, 10):
        step = .05 if d < 2 else .1 if d < 5 else .2
        x = d
        while x < d + 1 - 1e-9:
            marks.append((x, abs(x - round(x)) < 1e-9, abs(x * 10 - round(x * 10)) < 1e-9 and step < .1))
            x = round(x + step, 4)
    for x, major, mid in marks:
        u = math.log10(x)
        if u > uk:
            continue
        r1 = R_P1 + 6
        r2 = r1 + (18 if major else 11 if mid else 7)
        G.line(img, polar(u, r1, sw, rot), polar(u, r2, sw, rot), (240, 230, 208), 3 if major else 1.4)
    if k < 1:                                      # the sweep front: a gold radial light across the pockets
        for j in range(6):
            uu = uk - j * .006
            G.line(light, polar(uu, R_P0, sw, rot), polar(uu, R_NUM, sw, rot),
                   tuple(int(c * .7 * (1 - j / 6)) for c in GOLD), 10)
    out = []
    for d in range(1, 10):
        u = math.log10(d)
        if u > uk:
            continue
        a = M.prog(t, T["sweep0"] + (T["sweep1"] - T["sweep0"] - .2) * u, .18)
        p = polar(u, R_NUM - 18, sw, rot)
        Ty.put(img, str(d), p[0], p[1], 28, 900, GOLD if d in (1, 2) else IVORY, "mm", a, tag=f"n{d}")
        out.append(d)
        pz = M.pulse(t, T["sweep0"] + (T["sweep1"] - T["sweep0"] - .2) * u, .3)
        if pz:
            G.circle(light, p, 26, tuple(int(c * .6 * pz) for c in GOLD))
    return out


def dial_beads(img, light, t, T, sw, rot):
    """beads that have arrived in the pockets (gold for pocket 1); returns the count drawn"""
    slots = wheel_slots()
    n = 0
    hl = max(M.prog(t, T["pocket"], .3) * (1 - M.prog(t, T["x3"], .3)), .8 * M.prog(t, T["x3_end"], .3))
    for (d, k), (u, r) in slots.items():
        if bead_depart_k(t, T, d, k) < 1:
            continue
        fl = 0.0
        if d == 1 and hl > 0:
            ph = ((t - T["pocket"]) * 1.1) % 1
            fl = .55 * hl * max(0.0, 1 - abs(u / math.log10(2) - ph) * 5)
        bead(img, polar(u, r, sw, rot), P_BR * sw, d == 1, fl)
        n += 1
    return n


def pocket_glow(img, light, t, T, sw, rot):
    hl = max(M.prog(t, T["pocket"], .3) * (1 - M.prog(t, T["x3"] + .3, .3)), .7 * M.prog(t, T["x3_end"], .3))
    if hl <= 0:
        return
    pts_o = [polar(u, R_P1 + 2, sw, rot) for u in np.linspace(0, math.log10(2), 40)]
    pts_i = [polar(u, R_P0 - 2, sw, rot) for u in np.linspace(math.log10(2), 0, 40)]
    G.polyline(light, pts_o + pts_i, tuple(int(c * .9 * hl) for c in GOLD), 8, closed=True)
    G.polyline(img, pts_o + pts_i, tuple(int(c * hl + 60 * (1 - hl)) for c in GOLD), 3, closed=True)


def draw_pointer(img, light, t, T, sw, rot):
    if t < T["ptr"]:
        return None
    ka = M.prog(t, T["ptr"], .3, M.OUT_BACK)
    turns, (b, n) = pointer_turns(t, T)
    u = turns % 1
    th = 2 * math.pi * u + rot
    # needle across the pocket ring and a brass pointer on the scale ring, pointing in
    p_in, p_out = polar(u, R_P0 + 4, sw, rot), polar(u, R_P1 - 2, sw, rot)
    G.line(light, p_in, p_out, tuple(int(c * .9 * ka) for c in GOLD), 7)
    G.line(img, p_in, p_out, (255, 226, 150), 2.5 * ka)
    tip = polar(u, R_P1 + 4, sw, rot)
    base_c = polar(u, R_RIM + 30 * ka, sw, rot)
    nx, ny = math.cos(th), math.sin(th)
    wdt = 15 * sw * ka
    tri = [tip, (base_c[0] + nx * wdt, base_c[1] + ny * wdt), (base_c[0] - nx * wdt, base_c[1] - ny * wdt)]
    G.poly(img, [(x + 4, y + 6) for x, y in tri], (30, 12, 12))
    G.poly(img, tri, (226, 184, 104))
    G.polyline(img, tri, (255, 236, 176), 1.5, closed=True)
    return b, n, u


def step_arc(img, light, t, T, sw, rot):
    """the constant step: a gold arc from the last landing to the next, with its multiplier"""
    ph, n, k = hop_state(t, T)
    if ph != 2 or t < T["h0"]:
        return
    hs = T["hops2"]
    if n >= len(hs):
        return
    if t < hs[n]:
        # between hops the last arc fades
        if n == 0:
            return
        f = 1 - M.prog(t, hs[n - 1] + T["hopd"], .12)
        a0, a1 = (n - 1) * B.LOG2, n * B.LOG2
    else:
        f = 1.0
        a0, a1 = n * B.LOG2, (n + k) * B.LOG2
    if f <= 0 or a1 - a0 < .003:
        return
    us = np.linspace(a0, a1, 40)
    pts = [polar(u % 1, R_RIM + 14, sw, rot) for u in us]
    G.polyline(light, pts, tuple(int(c * .8 * f) for c in GOLD), 9)
    lay = img.copy()
    G.polyline(lay, pts, (255, 226, 150), 3)
    img[:] = G.mix(img, lay, f)
    um = (a0 + a1) / 2 % 1
    p = polar(um, R_RIM + 34, sw, rot)
    Ty.put(img, "\u00d72", p[0], p[1], 28, 900, GOLD, "mm", f, tag="x2arc")


def window_text(img, light, t, T, sw, ptr):
    """the counter window: the number the pointer rests on and its leading digit"""
    if ptr is None or sw < .9:
        if wheel_on(t, T) and sw >= .9:
            Ty.put(img, "1 to 10", SX, WC[1] - 12, 52, 900, IVORY, "mm", M.prog(t, T["sweep0"], .3), tag="win0")
            Ty.put(img, "= one turn", SX, WC[1] + 46, 32, 700, LIGHT, "mm", M.prog(t, T["sweep0"] + .2, .3), tag="win1")
        return None
    b, n, u = ptr
    s, ln = B.mantissa_text(n, b)
    px = 64 if len(s) <= 6 else 54 if len(s) <= 7 else 46
    top = f"\u00d7{b} \u00d7{b} \u00d7{b} ..." if n else "start at 1"
    Ty.put(img, top, SX, WC[1] - 58, 28, 800, (190, 178, 176), "mm", tag="win_top")
    d = int(s[0])
    w0 = Ty.measure(s[0], px, 900)[0]
    w1 = Ty.measure(s[1:], px, 900)[0] if len(s) > 1 else 0
    x0 = SX - (w0 + w1 + (Ty.measure("...", px * .6, 900)[0] if ln else 0)) / 2
    Ty.put(img, s[0], x0, WC[1] + 4, px, 900, GOLD if d == 1 else IVORY, "lm", tag="ctr")
    if len(s) > 1:
        Ty.put(img, s[1:], x0 + w0, WC[1] + 4, px, 900, (226, 216, 210), "lm", tag="ctr")
    if ln:
        Ty.put(img, "...", x0 + w0 + w1 + 2, WC[1] + 14, px * .6, 900, (226, 216, 210), "lm", tag="ctr")
    lab = f"{b}^{n}, starts with {d}" if not ln else f"{b}^{n}: {ln} digits"
    Ty.put(img, lab, SX, WC[1] + 62, 28, 800, GOLD if d == 1 else LIGHT, "mm", tag="ctr_lab")
    return b, n, d


def x3_sparks(img, light, t, T, sw, rot):
    if not (T["x3"] <= t < T["x3_end"] + .6):
        return
    ls = T["x3_land"]
    for i, tl_ in enumerate(ls):
        if tl_ > t:
            break
        age = t - tl_
        if age > .2:
            continue
        n = i + 1
        u = B.turn_of(n, 3)
        f = 1 - age / .2
        p = polar(u, (R_P0 + R_P1) / 2, sw, rot)
        col = GOLD if B.LEAD3[n] == 1 else PEARL_HI
        G.circle(light, p, 6 + 4 * f, tuple(int(c * .35 * f) for c in col))
        G.circle(img, p, 3 + 2 * f, col)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def landed_count(t, T, d=None):
    c = [0] * 10
    n = 0
    for i in range(B.N):
        if t < T["land"][i]:
            break
        c[B.LEAD2[i]] += 1
        n += 1
    return (c, n)


def x3_count(t, T):
    ls = T["x3_land"]
    m = 1 + sum(1 for x in ls if t >= x)        # 3^0 = 1 is the start, already in pocket 1
    return B.counts(B.LEAD3, m)[1], m


def hud_rows(t, T):
    if t >= T["x3"]:
        c3, m = x3_count(t, T)
        if t >= T["x3_end"]:
            return [("\u00d73: 300 OF 1,000 START WITH 1", 54, GOLD), ("\u00d72: 301 of 1,000. Same 30%.", 38, LIGHT)], "x3e"
        return [(f"\u00d73: {c3} OF {m} START WITH 1", 54, IVORY), ("tripling turns it log 3 = 0.477 of a turn", 36, LIGHT)], "x3"
    if t >= T["pocket"]:
        return [("POCKET 1 = 30.1% OF THE WHEEL", 56, GOLD), ("1 to 2 spans log 2 = 0.301 of a turn", 38, LIGHT)], "pk"
    if t >= T["h0"] - .1:
        return [("\u00d72 = THE SAME STEP", 60, IVORY), ("0.301 of a turn every time (log 2)", 38, LIGHT)], "hop"
    if t >= T["A"]:
        return [("1 TO 10 = ONE TURN", 60, IVORY), ("number x sits log x of the way round", 38, LIGHT)], "dial"
    c, n = landed_count(t, T)
    if t >= T["slam"]:
        return [("301 OF 1,000 START WITH 1", 58, GOLD), ("30.1%, not 1 in 9 (11%)", 40, LIGHT)], "301"
    if n <= 10 and t < T["fast0"]:
        return [("HOW OFTEN DOES IT START WITH 1?", 52, GOLD), ("keep doubling: 1, 2, 4, 8, 16 ...", 38, LIGHT)], "q"
    return [(f"STARTS WITH 1: {c[1]} OF {n}", 58, IVORY), ("guess: 1 in 9 = 11%", 40, LIGHT)], "count"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("count", "x3") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 452), 28, (14, 8, 10))
    img[:] = G.mix(img, lay, .8)
    y = 318
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        tag = ("h0", "h1")[i]
        if key in ("count", "x3") and i == 0:
            tag = "cnt"
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=tag)
        y += 78
    hud.state = (rows, key)


# ---------------------------------------------------------------- act 1 labels
def tube_labels(img, light, t, T, drawn):
    if t >= T["A"] + .1:
        return []
    out = []
    dy = tube_dy(t, T)
    for d in range(1, 10):
        c = drawn[d]
        if c <= 0:
            continue
        y = fill_top(c, bscale(t, T)) - 22 + dy
        if t >= T["slam"] and d == 1:
            continue
        Ty.put(img, str(c), TX[d], y, 30, 900, GOLD if d == 1 else IVORY, "mm", tag=f"c{d}")
        out.append(c)
    if t >= T["slam"]:
        kk = M.prog(t, T["slam"], .25, M.OUT_BACK)
        y = fill_top(drawn[1]) - 34 + dy
        G.rrect(img, (TX[1] - 52, y - 30, TX[1] + 52, y + 24), 14, (60, 30, 10))
        Ty.put(img, "301", TX[1], y - 3, 40 * min(1.1, .7 + .3 * kk), 900, GOLD, "mm", tag="c1")
        pz = M.pulse(t, T["slam"], .6)
        G.circle(light, (TX[1], y), 70, tuple(int(c * .8 * pz) for c in GOLD))
    return out


def fair_line(img, light, t, T):
    """the fair share n / 9 as a dashed line across the tubes (rises with n)"""
    k = M.prog(t, T["fair"], .3) * (1 - M.prog(t, T["A"], .2))
    if k <= 0:
        return None
    c, n = landed_count(t, T)
    rows = (n / 9) / COLS
    y = BOT - BR - rows * RSP + tube_dy(t, T)
    G.dashed(img, (66, y), (958, y), tuple(int(v * k) for v in (150, 220, 255)), 3, 16, 10)
    Ty.put(img, "1 in 9", 958, y - 20, 28, 800, (170, 226, 255), "rm", k, tag="fair")
    return n / 9


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = room().copy()
    light = np.zeros_like(img)
    st = {}
    dy = tube_dy(t, T)
    if wheel_on(t, T):
        sw, rot = draw_dial(img, light, t, T)
        st["marks"] = scale_marks(img, light, t, T, sw, rot)
        st["dial_n"] = dial_beads(img, light, t, T, sw, rot)
        pocket_glow(img, light, t, T, sw, rot)
        x3_sparks(img, light, t, T, sw, rot)
        step_arc(img, light, t, T, sw, rot)
        ptr = draw_pointer(img, light, t, T, sw, rot)
        st["ptr"] = ptr
        st["win"] = window_text(img, light, t, T, sw, ptr)
        if T["pocket"] <= t < T["x3"] + .3 and sw > .9:
            a = M.prog(t, T["pocket"] + .1, .25) * (1 - M.prog(t, T["x3"], .3))
            p = polar(.16, 279, sw, rot)
            lay = img.copy()
            G.rrect(lay, (p[0] - 74, p[1] - 30, p[0] + 74, p[1] + 30), 16, (30, 14, 6))
            img[:] = G.mix(img, lay, .85 * a)
            Ty.put(img, "30.1%", p[0], p[1], 40, 900, GOLD, "mm", a, tag="pct")
    keep = img[int(SHELF) - 6:].copy() if dy > 1 else None
    if dy < 960:
        draw_tubes_back(img, dy, rim_y(t, T))
    st["drawn"] = act1_beads(img, light, t, T)
    if dy < 960:
        draw_tubes_front(img, light, dy, t, T)
    if keep is not None:                                   # the tubes sink into the shelf
        img[int(SHELF) - 6:] = keep
    st["labels"] = tube_labels(img, light, t, T, st["drawn"])
    st["fair"] = fair_line(img, light, t, T)
    st["tick"] = ticker(img, light, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 20, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (12, 6, 8))
    img[:] = G.mix(img, lay, .64)
    hud(img, t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed 1 in 9."), 1462, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=36, px2=46, gap=48)
    Ty.put(img, "@805scorelab", SX, 1578, 24, 700, (200, 190, 196), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    rows, key = getattr(hud, "state", ([], ""))
    if not fs:
        return out
    c, n = landed_count(t, T)
    if t < T["A"]:
        out.append(("beads in tubes = numbers landed, per digit", fs["drawn"][1:], c[1:]))
    if key == "count":
        out.append(("HUD starts-with-1 = model", int(rows[0][0].split(":")[1].split()[0]), c[1]))
        out.append(("HUD n = model", int(rows[0][0].split()[-1]), n))
    if key == "301":
        out.append(("model 301", c[1], 301))
    if fs.get("fair") is not None:
        out.append(("fair line = n/9", round(fs["fair"], 6), round(n / 9, 6)))
    if t >= T["A"] + 1.5:
        out.append(("beads in the dial = 1000", fs.get("dial_n"), 1000))
    ptr = fs.get("ptr")
    win = fs.get("win")
    if ptr is not None and win is not None:
        b, nn, u = ptr
        if not gliding(t, T):
            out.append(("pointer pocket = leading digit", B.pocket_of_turn(u), (B.LEAD2 if b == 2 else B.LEAD3)[nn]))
        out.append(("window digit = model", win[2], (B.LEAD2 if b == 2 else B.LEAD3)[nn]))
    if key == "x3":
        c3, m = x3_count(t, T)
        out.append(("HUD x3 count = model", int(rows[0][0].split(":")[1].split()[0]), c3))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _tick(seed, f, g=.5):
    """a glass bead dropping onto beads: a bright click with a short pitched ring"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.16 * S.SR)) / S.SR
    body = np.sin(2 * np.pi * f * t) * np.exp(-t * 46) + .35 * np.sin(2 * np.pi * f * 2.41 * t) * np.exp(-t * 80)
    click = S._bp(rng.standard_normal(len(t)), 3000, 11000) * np.exp(-t * 380)
    return S._norm(body + .9 * click, g).astype(np.float32)


def _cluster(offs, freqs, gain, seed):
    n = int((max(offs) + .2) * S.SR)
    out = np.zeros(n, np.float32)
    for j, (off, f) in enumerate(zip(offs, freqs)):
        c = _tick(seed * 97 + j, f, 1.0)
        a = int(off * S.SR)
        seg = c[:n - a] * gain
        out[a:a + len(seg)] += seg
    return out


def _whoosh(dur=.6, g=.2, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


SCALE = {1: 1046.5, 2: 1174.7, 3: 1318.5, 4: 1568.0, 5: 1760.0, 6: 2093.0, 7: 2349.3, 8: 2637.0, 9: 3136.0}


def events(T):
    ev = []
    for n in range(10):
        nm = reg(f"bf_d{n}", lambda n=n: (_tick(n, SCALE[B.LEAD2[n]] / 2, .55)).astype(np.float32))
        ev.append((nm, T["land"][n]))
    lt = T["land"][10:]
    t0 = lt[0]
    offs = [x - t0 for x in lt]
    fr = [SCALE[B.LEAD2[n]] / 2 for n in range(10, B.N)]
    reg("bf_rain", lambda: _cluster(offs, fr, .1, 3))
    ev.append(("bf_rain", t0))
    reg("bf_thud", lambda: (S.thud() * .8).astype(np.float32))
    reg("bf_shim", lambda: (S.glass(1568.0, 1.6) * .32).astype(np.float32))
    reg("bf_rise", lambda: (S.riser(1.0) * .12).astype(np.float32))
    reg("bf_sw", lambda: _whoosh(.9, .22))
    ev += [("bf_rise", T["slam"] - 1.0), ("bf_thud", T["slam"]), ("bf_shim", T["slam"] + .02), ("bf_sw", T["A"])]
    # beads pouring into the pockets
    arr = sorted(T["A"] + .05 + .38 * (((d * 131 + k * 977) % 1000) / 1000) + .03 * (d - 1) + .7
                 for d in range(1, 10) for k in range(0, B.FINAL2[d], 6))
    reg("bf_pour", lambda: _cluster([a - arr[0] for a in arr], [1500 + 300 * ((i * 7) % 5) for i in range(len(arr))], .14, 5))
    ev.append(("bf_pour", arr[0]))
    # numerals sweep: a soft tick per numeral
    for d in range(1, 10):
        nm = reg(f"bf_n{d}", lambda d=d: (S.wood(520.0 + 40 * d) * .3).astype(np.float32))
        ev.append((nm, T["sweep0"] + (T["sweep1"] - T["sweep0"] - .2) * math.log10(d)))
    # hops: a ratchet click on each landing, a glass ping when it lands in pocket 1
    for i, h in enumerate(T["hops2"]):
        n = i + 1
        nm = reg(f"bf_h{n}", lambda n=n: (S.wood(300.0 + 30 * B.LEAD2[n]) * .5).astype(np.float32))
        ev.append((nm, h + T["hopd"]))
        if B.LEAD2[n] == 1:
            ev.append(("bf_ping", h + T["hopd"]))
    reg("bf_ping", lambda: (S.glass(2093.0, .9) * .22).astype(np.float32))
    ev.append(("bf_shim", T["pocket"] + .05))
    ls = T["x3_land"]
    reg("bf_x3", lambda: _cluster([x - ls[0] for x in ls[:300]] + [x - ls[0] for x in ls[300::3]],
                                  [SCALE[B.LEAD3[i + 1]] / 2 for i in range(300)] +
                                  [SCALE[B.LEAD3[i + 1]] / 2 for i in range(300, len(ls), 3)], .12, 7))
    ev.append(("bf_x3", ls[0]))
    ev += [("bf_shim", T["x3_end"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .2, T["cta"] + 1.7)


def stills(T, end):
    return [0, .5, 1.5, 2.9, T["fast0"] + .4, T["slam"] - .4, T["slam"] + .1, T["slam"] + .6, T["A"] + .3,
            T["A"] + .7, T["A"] + 1.2, (T["sweep0"] + T["sweep1"]) / 2, T["sweep1"], T["h0"] + .1, T["h0"] + .6,
            T["h0"] + 1.6, T["pocket"] + .4, T["pocket"] + 1.2, T["x3"] + .5, T["x3"] + 1.0, T["x3_end"] + .2,
            T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items()
               if k not in ("q", "L", "land", "hops2", "x3_land")},
              [round(b["start"], 2) for b in tl], [b["heard"] for b in tl], round(end, 2))
        import time
        sel = [float(a) for a in sys.argv[2:] if a.replace(".", "").isdigit()]
        for t in (sel or stills(T, end)):
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), [d for d in display(t, T) if d[1] != d[2]])
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["slam"] - .1, T["slam"] + .7, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8209,
                              stills=stills, allow=("ticker", "ctr", "win_top", "x2arc"))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
