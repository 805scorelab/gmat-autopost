"""805 Score Lab: Can the ant reach the end? (studio-band-v1). Pillar F, infinity and scale.

The ant on the stretching rubber band, in a discrete form anyone can follow: the band starts 3 cm long; every second
the ant walks 1 cm, then the band stretches 3 cm, evenly. The obvious answer (never: the band runs away three times
faster) is wrong. The ant reaches the end in second 11.
Signature (the mathematics is the spectacle): the ant paints a gold trail; every stretch carries the trail with the
rubber, so each second's piece keeps its share for ever (1/3, 1/6, 1/9 ...), and the pieces add up to the whole band.
Second, bigger reveal in a new representation: the pieces lift off into Oresme's groups (1, 1, 2, 4 steps), a 1/6
gauge sweeps down them, each group sends a sixth into a tower; further groups (9-16, 17-32, ...) keep coming, the
tower passes one whole band and keeps rising: the shares have no limit, so any band of this kind gets crossed.

One authoritative model: build/studio/ant_model.py. Verified in docs/studio/verification/studio-band-v1.md.
Environment: an entomologist's cork pinboard at night under a warm lamp: two brass posts, a coral latex band with
printed centimetre ticks, gold paint, a glossy black ant. All procedural.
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
import ant_model as A  # noqa: E402

ID = "studio-band-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, GOLD2, LIGHT = (248, 242, 230), (255, 204, 96), (226, 160, 60), (226, 218, 204)
LATEX, LATEX_D, LATEX_H = (206, 70, 60), (120, 34, 32), (246, 150, 130)
BX0 = 130.0                 # left post (band start), screen x
WFULL = 820.0               # band width on screen right after a stretch
BY = 930.0                  # band centre line
ANT = 1.55                  # ant drawing scale (drawn large: not to scale)
RX0 = 92.0                  # rows: left edge
RSC = 1640.0                # rows: px per whole band (2 x the stretched band)
ROW0, ROWD = 570.0, 112.0
TOWX, TOWB, BLK = 872.0, 1380.0, 100.0

beats = [R.Beat(say="Can this ant ever reach the end?", show="Can this ant *ever* reach the *end?*", think=.1),
         R.Beat(say="Each second it walks one centimeter, then the band stretches three more.",
                show="Each second it walks *1 cm,* then the band stretches *3 more.*"),
         R.Beat(say="But its trail stretches too.", show="But its *trail* stretches too.", think=.9),
         R.Beat(say="Second eleven: it reaches the end.", show="Second *11:* it reaches the *end.*", think=.35),
         R.Beat(say="Group them one, one, two and four at a time.", show="Group them *1, 1, 2* and *4* at a time.", think=.2),
         R.Beat(say="Each group tops a sixth, and they never run out.",
                show="Each group tops a *sixth,* and they *never* run out.", think=.2),
         R.Beat(say="Send this to someone who said never.", show="Send this to someone who said never.")]

GROUPS = [[1], [2], [3, 4], [5, 6, 7, 8]]
GHOSTS = [(2 ** j + 1, 2 ** (j + 1)) for j in range(3, 13)]          # 9-16, 17-32, ... (abstract further groups)


def gsum(a, b):
    return sum(1.0 / (3 * k) for k in range(a, b + 1))


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["pluck"] = .12
    # seconds 1-3 over beat 2, seconds 4-10 over beat 3 and its pause, second 11 over beat 4
    a, b = q[1] + .05, q[2] - .02
    sec = []
    d = (b - a) / 3
    for k in range(1, 4):
        t0 = a + (k - 1) * d
        sec.append((t0, t0 + .52 * d, t0 + .56 * d, t0 + d))
    w11 = word_t(tl, 3, "second") - .05
    T["arrive"] = max(word_t(tl, 3, "end") - .06, w11 + .75)
    wts = [1.0, .8, .7, .66, .72, .9, 1.15]
    a, b = q[2] - .02, w11 - .02
    tot = sum(wts)
    t0 = a
    for k, wgt in zip(range(4, 11), wts):
        dk = (b - a) * wgt / tot
        sec.append((t0, t0 + .48 * dk, t0 + .52 * dk, t0 + dk))
        t0 += dk
    u = A.walk_u_arrive()
    sec.append((w11, T["arrive"], None, None))
    T["sec"] = sec
    T["u11"] = u
    # act 2
    T["tg"] = q[4] - .1
    T["lift"] = [word_t(tl, 4, "1") - .1, word_t(tl, 4, "1", 1) - .1, word_t(tl, 4, "2") - .1,
                 word_t(tl, 4, "4") - .1]
    T["bandout"] = T["lift"][3] + .35
    T["gauge"] = max(q[5] - .15, T["lift"][3] + .55)
    T["sixth"] = word_t(tl, 5, "sixth")
    T["blocks0"] = T["gauge"] + .45                                 # the first five sixths fly to the tower
    T["ghost0"] = max(word_t(tl, 5, "never") - .25, T["blocks0"] + .95)
    T["cta"] = max(q[6], T["ghost0"] + 1.0)
    return T


def sec_state(t, T):
    """(k, phase, u, sp): second k, phase 'pre' | 'walk' | 'stretch' | 'done', walk progress u, stretch progress sp"""
    sec = T["sec"]
    if t < sec[0][0]:
        return 1, "pre", 0.0, 0.0
    for k, (w0, w1, s0, s1) in enumerate(sec, start=1):
        if k == 11:
            if t < w1:
                return 11, "walk", T["u11"] * max(0.0, (t - w0) / (w1 - w0)), 0.0
            return 11, "done", T["u11"], 0.0
        nxt = sec[k][0]
        if t < w1:
            return k, "walk", max(0.0, (t - w0) / (w1 - w0)), 0.0
        if t < s0:
            return k, "walk", 1.0, 0.0
        if t < s1:
            return k, "stretch", 1.0, M.prog(t, s0, s1 - s0, M.CONTROL)
        if t < nxt:
            return k, "stretch", 1.0, 1.0
    return 11, "done", T["u11"], 0.0


def ant_frac(t, T):
    k, ph, u, sp = sec_state(t, T)
    if ph == "pre":
        return 0.0
    if ph == "done":
        return 1.0
    return A.frac_f(k, u)


def band_len(t, T):
    """band length in cm (exact while walking; grows linearly with the stretch)"""
    k, ph, u, sp = sec_state(t, T)
    L = A.length(k)
    if ph == "stretch":
        w0, w1, s0, s1 = T["sec"][k - 1]
        lin = min(1.0, max(0.0, (t - s0) / (s1 - s0)))
        return L + A.V * lin
    return float(L)


def band_width(t, T):
    """screen width of the band: the right post moves out on a stretch; the camera pulls back at each new walk"""
    k, ph, u, sp = sec_state(t, T)
    if ph == "pre":
        return WFULL * 1 / 2
    if ph == "stretch":
        return WFULL * (k / (k + 1) + (1 - k / (k + 1)) * sp)
    w0 = T["sec"][k - 1][0]
    if k == 1:
        return WFULL / 2
    tgt = WFULL * k / (k + 1)
    if k == 11:
        tgt = WFULL * 11 / 12
    pb = M.prog(t, w0, min(.45, (T["sec"][k - 1][1] - w0) * .8), M.CONTROL)
    return WFULL + (tgt - WFULL) * pb


def phase(t, T):
    if t < T["sec"][0][0]:
        return "q"
    if t < T["arrive"]:
        return "walk"
    if t < T["tg"]:
        return "arrive"
    if t < T["gauge"]:
        return "group"
    if t < T["ghost0"]:
        return "gauge"
    if t < T["cta"]:
        return "ghost"
    return "cta"


# ---------------------------------------------------------------- environment
def _pnoise(n, sigma, seed):
    """periodic smooth noise on an n x n torus (FFT Gaussian filter)"""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n, n))
    f = np.fft.fftfreq(n)
    g = np.exp(-(f[:, None] ** 2 + f[None, :] ** 2) * (2 * math.pi * sigma) ** 2 / 2)
    y = np.real(np.fft.ifft2(np.fft.fft2(x) * g))
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


@functools.lru_cache(1)
def cork_tile():
    n = 512
    base = np.empty((n, n, 3), np.float32)
    base[:] = (150, 104, 62)
    big = _pnoise(n, 26, 1)
    mid = _pnoise(n, 5, 2)
    fine = _pnoise(n, 1.4, 3)
    img = base * (1 + .14 * big + .10 * mid)[..., None]
    pits = np.clip((mid * .6 + fine * .8 - .55) * 3, 0, 1)
    chips = np.clip((fine * .9 - mid * .3 - .62) * 3, 0, 1)
    img = img * (1 - .55 * pits[..., None]) + chips[..., None] * np.array((60, 44, 26), np.float32)
    img *= (1 + .06 * fine)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def _grid():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return xx, yy


@functools.lru_cache(1)
def light_mask():
    xx, yy = _grid()
    g = np.exp(-((xx - 560) ** 2 / (2 * 520 ** 2) + (yy - 930) ** 2 / (2 * 700 ** 2)))
    v = np.clip(1.15 - .45 * np.hypot((xx - 540) / 800, (yy - 930) / 1100) ** 2, .5, 1.0)
    return (.42 + .75 * g) * v


def cork(z, dx):
    """the cork board seen through a camera of zoom z about the left post (BX0, BY)"""
    xx, yy = _grid()
    tile = cork_tile()
    mx = ((xx - BX0) / z + BX0 + dx) % 512
    my = ((yy - BY) / z + BY) % 512
    img = cv2.remap(tile, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lm = light_mask()
    out = img.astype(np.float32) * lm[..., None]
    out += np.array((26, 14, 4), np.float32) * lm[..., None] ** 2
    return np.clip(out, 0, 255).astype(np.uint8)


def zoom(t, T):
    """camera zoom (px per cm relative to the opening)"""
    ph = phase(t, T)
    base = 410.0 / 3
    if ph in ("q", "walk", "arrive"):
        z = band_width(t, T) / band_len(t, T) / base
        return z ** .5 * (1 + .03 * M.prog(t, 0, 1.6, M.NATURAL))
    z = (WFULL * 11 / 12 / 33) / base
    return z ** .5


# ---------------------------------------------------------------- objects
@functools.lru_cache(4)
def pin_head(r):
    return G.sphere(r, (214, 168, 84), spec=.8, shine=36, rim=.35, rim_col=(255, 230, 170), ambient=.28)


def draw_post(img, x, ytop, ybot):
    G.shadow(img, x + 30, ybot + 6, 34, 12, .45)
    G.shadow(img, x + 26, (ytop + ybot) / 2 + 20, 16, (ybot - ytop) / 2, .25, .8)
    w = 24
    for i in range(-w // 2, w // 2 + 1, 2):
        f = .45 + .55 * math.cos((i + 3) / (w / 2) * 1.2) ** 2
        col = tuple(int(c * f) for c in (210, 164, 82))
        G.line(img, (x + i, ytop), (x + i, ybot), col, 2.4)
    G.line(img, (x - 3, ytop + 6), (x - 3, ybot - 4), (255, 232, 170), 2)
    G.over_center(img, pin_head(30), x, ytop)


def draw_band(img, light, x0, x1, y, L, glowk=0.0):
    G.line(img, (x0, y + 10), (x1, y + 10), (40, 22, 14), 78)                # shadow on the cork
    G.line(img, (x0, y), (x1, y), LATEX_D, 72)
    G.line(img, (x0, y - 4), (x1, y - 4), LATEX, 60)
    G.line(img, (x0, y - 24), (x1, y - 24), LATEX_H, 7)
    G.line(img, (x0, y + 26), (x1, y + 26), (150, 46, 40), 9)
    # printed centimetre ticks
    sp = (x1 - x0) / max(L, 1e-6)
    n = int(math.floor(L + 1e-6))
    a = min(1.0, max(0.0, (sp - 4) / 10))
    if a > 0:
        col = tuple(int(LATEX[i] + (IVORY[i] - LATEX[i]) * .85 * a) for i in range(3))
        for c in range(0, n + 1):
            x = x0 + c * sp
            G.line(img, (x, y + 6), (x, y + 26), col, 3)
    if glowk > 0:
        G.line(light, (x0, y - 30), (x1, y - 30), tuple(int(v * .35 * glowk) for v in GOLD), 20)


def draw_trail(img, light, x0, wb, y, f, n_done, shine=0.0, t=0.0):
    """gold pieces painted on the band: piece k spans [covered(k-1), covered(k)] (the last one up to the ant)"""
    drawn = 0
    for k in range(1, 12):
        a = float(A.covered(k - 1))
        if a >= f - 1e-9:
            break
        b = min(f, float(A.covered(k)))
        xa, xb = x0 + a * wb, x0 + b * wb
        col = GOLD if k % 2 else GOLD2
        G.line(img, (xa + 1, y - 15), (max(xa + 1, xb - 1), y - 15), col, 22)
        G.line(img, (xa + 1, y - 23), (max(xa + 1, xb - 1), y - 23), (255, 236, 170), 4)
        if k > 1:
            G.line(img, (xa, y - 28), (xa, y - 2), (90, 40, 20), 2.5)
        if shine > 0:
            G.line(light, (xa, y - 15), (xb, y - 15), tuple(int(v * .6 * shine) for v in GOLD), 26)
        drawn += 1 if b >= float(A.covered(k)) - 1e-12 else 0
    return drawn


def _ell(c, rx, ry, rot=0.0, n=28):
    cr, sr = math.cos(rot), math.sin(rot)
    return [(c[0] + rx * math.cos(a) * cr - ry * math.sin(a) * sr, c[1] + rx * math.cos(a) * sr + ry * math.sin(a) * cr)
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def draw_ant(img, light, xh, yf, s, gait, t, wave=0.0):
    """a glossy black ant facing right; head front at xh, feet on y = yf; s = scale (1 = 104 px long)"""
    G.shadow(img, xh - 50 * s, yf + 2, 52 * s, 7 * s, .45)
    body = (26, 22, 24)
    leg = (18, 15, 17)
    hips = [(-30, -22), (-24, -21), (-18, -22)]
    feet = [(-44, 0), (-25, 0), (-4, 0)]
    for side in (0, 1):                                   # far legs first, then near legs
        for i, ((hx, hy), (fx, fy)) in enumerate(zip(hips, feet)):
            ph = gait + math.pi * ((i + side) % 2)
            dx = 7 * math.sin(ph)
            lift = max(0.0, math.cos(ph)) * 4
            hip = (xh + hx * s, yf + hy * s)
            foot = (xh + (fx + dx + (side * 3 - 1.5)) * s, yf + (fy - lift) * s)
            knee = ((hip[0] + foot[0]) / 2 + (-4 if i == 0 else 4) * s, min(hip[1], foot[1]) - 9 * s)
            c = leg if side else (12, 10, 12)
            G.polyline(img, [hip, knee, foot], c, (3.2 if side else 2.6) * s)
        if side == 0:
            G.poly(img, _ell((xh - 64 * s, yf - 24 * s), 26 * s, 17 * s, -.15), body)          # gaster
            G.poly(img, _ell((xh - 38 * s, yf - 25 * s), 6 * s, 5 * s), body)                   # petiole
            G.poly(img, _ell((xh - 25 * s, yf - 27 * s), 15 * s, 8.5 * s, -.12), body)          # thorax
            G.poly(img, _ell((xh - 8 * s, yf - 29 * s), 11 * s, 9.5 * s, .1), body)             # head
            G.poly(img, _ell((xh - 66 * s, yf - 33 * s), 12 * s, 4 * s, -.2), (92, 84, 92))     # gloss
            G.poly(img, _ell((xh - 26 * s, yf - 32 * s), 7 * s, 2.5 * s, -.12), (88, 80, 88))
            G.poly(img, _ell((xh - 6 * s, yf - 34 * s), 4 * s, 2 * s), (110, 100, 110))
            G.circle(img, (xh - 4 * s, yf - 30 * s), 2.6 * s, (70, 66, 70))
    for side in (0, 1):                                   # elbowed antennae
        w = math.sin(t * 7 + side * 1.7) * 3 + wave * math.sin(t * 16 + side) * 9
        base = (xh - 4 * s, yf - 36 * s)
        elbow = (xh + (6 + side * 3) * s, yf - (52 - w * .3) * s)
        tip = (xh + (20 + side * 2) * s, yf - (46 + w) * s)
        G.polyline(img, [base, elbow, tip], (20, 18, 20) if side else (34, 30, 34), 2.2 * s)


# ---------------------------------------------------------------- act 1 drawing
def act1(img, light, t, T):
    ph = phase(t, T)
    wb = band_width(t, T)
    L = band_len(t, T)
    f = ant_frac(t, T)
    k, sph, u, sp = sec_state(t, T)
    out = 1.0 - M.prog(t, T["bandout"], .4, M.CONTROL) if t >= T["tg"] else 1.0
    drop = (1 - out) * 1100
    down = M.prog(t, T["tg"], .45, M.CONTROL) * 420 if t >= T["tg"] else 0.0
    y = BY + down + drop
    # elastic shiver after each stretch
    for (w0, w1, s0, s1) in T["sec"][:10]:
        if s1 is not None and t > s1:
            y += 3.0 * math.sin((t - s1) * 46) * math.exp(-(t - s1) * 9)
    if t < .9:
        y += 4.0 * math.sin((t - T["pluck"]) * 50) * math.exp(-max(0, t - T["pluck"]) * 6) * (t > T["pluck"])
    x1 = BX0 + wb
    post_top, post_bot = y - 330, y + 330
    stretch_glow = 0.0
    if ph == "walk" and sph == "stretch" and k <= 10:
        stretch_glow = math.sin(math.pi * min(1, sp)) * (1.0 if T["q"][2] - .3 <= t < T["q"][3] else .5)
    draw_band(img, light, BX0, x1, y, L, stretch_glow * .6)
    shine = stretch_glow
    if ph == "arrive":
        wv = (t - T["arrive"]) * 1.4
        shine = max(0.0, 1 - abs(wv % 1.6 - .6) * 2) * .7
    lifted = [i for i, tl_ in enumerate(T["lift"]) if t >= tl_]
    n_hidden = sum(len(GROUPS[i]) for i in lifted)
    n = draw_trail_from(img, light, BX0, wb, y, f, n_hidden, shine)
    draw_post(img, BX0, post_top, post_bot)
    draw_post(img, x1, post_top, post_bot)
    # the ant (drawn large: not to scale); head reaches the right post at arrival
    xa = BX0 + f * wb
    walking = sph == "walk" and ph == "walk"
    w0 = T["sec"][k - 1][0]
    gait = (t - w0) * 30 if walking else 0.0
    wave = 1.0 if ph in ("arrive", "group") else 0.0
    xh = max(BX0 + 104 * ANT, xa)
    if f >= 1:
        xh = x1 - 8
    draw_ant(img, light, xh - 6, y - 36, ANT, gait, t, wave)
    if ph == "arrive":
        fl = max(0.0, 1 - (t - T["arrive"]) / .7)
        G.circle(light, (x1, y - 30), 40 + 60 * (1 - fl), tuple(int(v * fl) for v in GOLD))
    # opening: the two rates, beside the objects
    if t < T["sec"][0][3]:
        ka = 1 - M.prog(t, T["sec"][0][2] - .1, .3)
        Ty.put(img, "ant: 1 cm a second", BX0 + 10, y - 150, 34, 800, IVORY, "lm", ka, tag="tag_ant")
        xa0 = 580.0
        Ty.put(img, "band: +3 cm a second", xa0, y - 150, 34, 800, GOLD, "lm", ka, tag="tag_band")
        if ka > .05:
            ya = y - 105
            pulse = 18 * math.sin(t * 5) ** 2
            G.line(img, (xa0, ya), (xa0 + 250 + pulse, ya), GOLD, 5)
            G.poly(img, [(xa0 + 270 + pulse, ya), (xa0 + 246 + pulse, ya - 14), (xa0 + 246 + pulse, ya + 14)], GOLD)
    # labels under the band: the first three shares (they keep their size while the band stretches)
    lab = []
    if ph in ("walk", "arrive", "group") and t < T["bandout"]:
        for kk in (1, 2, 3):
            if float(A.covered(kk)) <= f + 1e-9:
                a, b = float(A.covered(kk - 1)), float(A.covered(kk))
                xm = BX0 + (a + b) / 2 * wb
                txt = f"1/{3 * kk}"
                Ty.put(img, txt, xm, y + 76, 38, 900, GOLD, "mm", out, tag=f"share{kk}")
                lab.append(txt)
        Ty.put(img, f"{int(L + 1e-9)} cm", x1 - 22, y + 76, 36, 800, IVORY, "rm", out, tag="len")
    return dict(n=n, f=f, L=L, wb=wb, y=y, x1=x1)


def draw_trail_from(img, light, x0, wb, y, f, n_hidden, shine):
    """the trail with lifted pieces removed (they are on their way to the rows)"""
    if n_hidden == 0:
        return draw_trail(img, light, x0, wb, y, f, 0, shine)
    # draw only pieces after the lifted ones
    drawn = 0
    for k in range(n_hidden + 1, 12):
        a = float(A.covered(k - 1))
        if a >= f - 1e-9:
            break
        b = min(f, float(A.covered(k)))
        xa, xb = x0 + a * wb, x0 + b * wb
        G.line(img, (xa + 1, y - 15), (max(xa + 1, xb - 1), y - 15), GOLD if k % 2 else GOLD2, 22)
        G.line(img, (xa + 1, y - 23), (max(xa + 1, xb - 1), y - 23), (255, 236, 170), 4)
        G.line(img, (xa, y - 28), (xa, y - 2), (90, 40, 20), 2.5)
        drawn += 1
    return drawn


# ---------------------------------------------------------------- act 2: Oresme's groups and the tower of sixths
def row_y(r, t, T):
    """row r's screen y (rows scroll up once the ghost rows fill the space)"""
    sc = scroll(t, T)
    return ROW0 + r * ROWD - sc


def ghost_t(j, T):
    """time ghost row j (0 = steps 9-16) slides in: accelerating"""
    t0 = T["ghost0"]
    gaps = [.5, .45, .4, .35, .32, .3, .28, .26, .25, .24, .23, .22, .21]
    return t0 + sum(gaps[:j])


def n_ghosts(t, T):
    return sum(1 for j in range(len(GHOSTS)) if t >= ghost_t(j, T))


def scroll(t, T):
    s = 0.0
    for j in range(len(GHOSTS)):
        r = 4 + j
        over = ROW0 + r * ROWD - 1260
        if over > 0:
            s = max(s, over * M.prog(t, ghost_t(j, T) - .05, .3, M.CONTROL))
    return s


def piece_rect_band(k, st):
    a, b = float(A.covered(k - 1)), float(A.covered(k))
    return BX0 + a * st["wb"], BX0 + b * st["wb"], st["y"] - 15


def act2(img, light, t, T, st):
    ph = phase(t, T)
    out = dict(rows=0, blocks=0, ghosts=0)
    if t < T["lift"][0]:
        return out
    hl = []
    gk = M.prog(t, T["gauge"], .5, M.CONTROL)
    # real rows from the trail
    for r, g in enumerate(GROUPS):
        k = M.prog(t, T["lift"][r], .5, M.CONTROL)
        if k <= 0:
            continue
        out["rows"] += 1
        yr = row_y(r, t, T)
        if yr < 470:
            continue
        x = RX0
        for kk in g:
            share = 1.0 / (3 * kk)
            xa, xb, yb = piece_rect_band(kk, st)
            w_band = xb - xa
            w_row = share * RSC
            xr0 = x
            cx0, cy0 = (xa + xb) / 2, yb
            cx1, cy1 = xr0 + w_row / 2, yr
            cx, cy = M.arc((cx0, cy0), (cx1, cy1), k, lift=160)
            w = w_band + (w_row - w_band) * k
            hgt = 22 + 46 * k
            col = GOLD if kk % 2 else GOLD2
            G.rrect(img, (cx - w / 2 + 1, cy - hgt / 2, cx + w / 2 - 1, cy + hgt / 2), int(6 * k) + 2, col)
            G.line(img, (cx - w / 2 + 4, cy - hgt / 2 + 5), (cx + w / 2 - 4, cy - hgt / 2 + 5), (255, 236, 170), 3)
            if k >= 1 and kk <= 3:
                Ty.put(img, f"1/{3 * kk}", cx, cy + 1, 30, 900, (70, 40, 10), "mm", tag=f"rs{kk}")
            x += w_row
        if k >= 1:
            lab = "step 1" if r == 0 else ("step 2" if r == 1 else f"steps {g[0]}-{g[-1]}")
            Ty.put(img, lab, x + 16, yr, 28, 800, LIGHT, "lm", min(1, (t - T["lift"][r] - .5) / .2 + 1), tag=f"rl{r}")
            # the gauge passes this row: the row's first sixth flashes
            if gk > 0 and r >= 1:
                pass
    # the 1/6 gauge: a dashed gold rule that sweeps down the rows
    if gk > 0:
        xg = RX0 + RSC / 6
        y0 = ROW0 - 40 - scroll(t, T)
        y1 = y0 + (ROWD * (3 + max(1, n_ghosts(t, T))) + 80) * gk
        G.dashed(img, (xg, max(470, y0)), (xg, y1), GOLD, 4, 16, 10)
        if y0 > 520:
            Ty.put(img, "1/6 of the band", xg, y0 - 26, 28, 800, GOLD, "mm", gk, tag="gauge")
        for r in range(1, 4 + n_ghosts(t, T)):
            yr = row_y(r, t, T)
            if y1 >= yr and 470 < yr:
                f = M.pulse(t, T["gauge"] + .5 * (yr - y0) / max(1, y1 - y0) * gk, .4) if r < 4 else 0
                G.line(light, (RX0, yr), (xg, yr), tuple(int(v * .5 * f) for v in GOLD), 50)
    # ghost rows: further groups, dashed outlines, each at least 1/6
    ng = n_ghosts(t, T)
    out["ghosts"] = ng
    for j in range(ng):
        a, b = GHOSTS[j]
        k = M.prog(t, ghost_t(j, T), .3, M.CONTROL)
        yr = row_y(4 + j, t, T)
        if yr < 470:
            continue
        w = gsum(a, b) * RSC
        x0 = RX0 - (1 - k) * 700
        lay = img.copy()
        G.rrect(lay, (x0, yr - 29, x0 + w, yr + 29), 8, (226, 170, 80))
        img[:] = G.mix(img, lay, .5)
        G.dashed(img, (x0, yr - 29), (x0 + w, yr - 29), GOLD, 2, 10, 7)
        G.dashed(img, (x0, yr + 29), (x0 + w, yr + 29), GOLD, 2, 10, 7)
        # thin dividers: one per step while they are wider than 3 px
        nst = b - a + 1
        if nst <= 64:
            xx = x0
            for kk in range(a, b):
                xx += RSC / (3 * kk)
                G.line(img, (xx, yr - 26), (xx, yr + 26), (210, 160, 80), 1)
        Ty.put(img, f"steps {a}-{b}", x0 + w + 14, yr, 25, 800, LIGHT, "lm", k, tag=f"gl{j}")
    # the tower of sixths
    nb = blocks(t, T)
    out["blocks"] = nb
    draw_tower(img, light, t, T, nb)
    return out


def block_times(T):
    """(t_fly, source_row) for each sixth: two from row 0, one from rows 1-3, then one per ghost row"""
    out = []
    b0 = T["blocks0"]
    for i, r in enumerate((0, 0, 1, 2, 3)):
        out.append((b0 + .16 * i, r))
    for j in range(len(GHOSTS)):
        out.append((ghost_t(j, T) + .25, 4 + j))
    return out


def blocks(t, T):
    return sum(1 for tf, r in block_times(T) if t >= tf + .35)


def tower_scale(nb):
    return min(1.0, 8.4 / max(nb, 1))


def draw_tower(img, light, t, T, nb):
    bt = block_times(T)
    if t < bt[0][0]:
        return
    nfly = sum(1 for tf, r in bt if t >= tf)
    target_n = max(nb, 1)
    sc_prev = tower_scale(max(1, nb))
    sc = sc_prev
    bh = BLK * sc
    # base plate
    G.rrect(img, (TOWX - 70, TOWB, TOWX + 70, TOWB + 14), 6, (90, 66, 36))
    # one-band line at 6 sixths, two bands at 12
    for m, lab in ((6, "1 band"), (12, "2 bands")):
        if nb >= m - 1 or (m == 6 and nfly >= 1):
            yl = TOWB - m * bh
            if yl > 470:
                G.dashed(img, (TOWX - 88, yl), (TOWX + 88, yl), IVORY, 2, 12, 8)
                Ty.put(img, lab, TOWX - 76, yl - 16, 25, 900, IVORY, "rm", tag=f"tl{m}")
    for i, (tf, r) in enumerate(bt):
        if t < tf:
            break
        k = M.prog(t, tf, .35, M.CONTROL)
        yr = row_y(r, t, T)
        sx0 = RX0 + RSC / 12 + (RSC / 6 if (r == 0 and i == 1) else 0)
        x = sx0 + (TOWX - sx0) * k
        ytgt = TOWB - (i + .5) * bh
        y = yr + (ytgt - yr) * k - math.sin(math.pi * k) * 120
        w = (RSC / 6) * (1 - k) + 128 * k
        hh = 58 * (1 - k) + (bh - 6) * k
        G.rrect(img, (x - w / 2, y - hh / 2, x + w / 2, y + hh / 2), 8, (255, 214, 120))
        G.rrect(img, (x - w / 2 + 4, y - hh / 2 + 4, x + w / 2 - 4, y - hh / 2 + 9), 3, (255, 244, 200))
        if k >= 1 and bh > 50:
            Ty.put(img, "1/6", x, y, 28, 900, (90, 54, 10), "mm", tag=f"b{i}")
        if 0 < k < 1:
            G.circle(light, (x, y), 36, (120, 90, 30))
        if k >= 1 and t < tf + .7:
            fl = 1 - (t - tf - .35) / .35
            if fl > 0:
                G.rrect(light, (x - 70, y - hh / 2 - 6, x + 70, y + hh / 2 + 6), 10, tuple(int(v * .6 * fl) for v in GOLD))


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T, st):
    ph = phase(t, T)
    if ph == "q":
        return [("CAN THE ANT REACH THE END?", 56, GOLD), ("band 3 cm, stretches 3 cm every second", 34, LIGHT)], "q"
    if ph == "walk":
        k = sec_state(t, T)[0]
        L = int(st["L"] + 1e-9)
        return [(f"SECOND {k}", 70, IVORY), (f"band {L} cm, ant {A.pct_floor(st['f'])} of the way", 36, LIGHT)], "walk"
    if ph == "arrive":
        return [("THE ANT MAKES IT", 70, GOLD), ("second 11, band 33 cm, 100% of the way", 36, LIGHT)], "arrive"
    if ph == "group":
        return [("GROUP THE STEPS", 64, GOLD), ("1, 1, 2, 4 steps: the same trail pieces", 36, LIGHT)], "group"
    nb = blocks(t, T)
    if ph == "gauge":
        return [("EACH GROUP TOPS 1/6", 62, GOLD), (f"sixths so far: {nb}", 38, LIGHT)], "gauge"
    if ph == "ghost" and nb < 6:
        return [("THE GROUPS NEVER RUN OUT", 56, GOLD), (f"sixths so far: {nb}", 38, LIGHT)], "ghost"
    return [("THE GROUPS NEVER RUN OUT", 56, GOLD), (f"sixths so far: {nb}, past a whole band", 36, LIGHT)], "ghost2"


def hud(img, t, T, st):
    rows, key = hud_rows(t, T, st)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key in ("q", "walk", "ghost2") else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 256, 954, 452), 28, (16, 10, 6))
    img[:] = G.mix(img, lay, .8)
    y = 302
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .64 + 24
    ph = phase(t, T)
    rule = ("each second: walk 1 cm, then the band stretches evenly" if ph in ("q", "walk", "arrive") else
            "Oresme's grouping, about 1350: groups of 1, 2, 4, 8 ... steps")
    Ty.put(img, rule, SX, 428, 27, 700, (206, 190, 170), "mm", .95, tag="rule")
    hud.state = (rows, key)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    z = zoom(t, T)
    dx = 0.0
    if t >= T["tg"]:
        dx = -260 * M.prog(t, T["tg"], 1.2, M.CONTROL) - 40 * max(0.0, t - T["tg"] - 1.2)
    img = cork(z, dx)
    light = np.zeros_like(img)
    st = act1(img, light, t, T)
    a2 = act2(img, light, t, T, st)
    G.glow(img, light, 18, .8)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (14, 9, 6))
    img[:] = G.mix(img, lay, .64)
    hud(img, t, T, st)
    frame.state = dict(st=st, a2=a2)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who said never."), 1462, t, T["cta"], ink=IVORY,
                     accent=GOLD, px1=36, px2=46, gap=48)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (214, 200, 186), "mm", tag="handle")
    return img


def expected_pieces(t, T):
    k, ph, u, sp = sec_state(t, T)
    if ph == "pre":
        return 0
    if ph == "done":
        return 10
    return k if (ph == "stretch" or u >= 1) else k - 1


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    if not fs:
        return out
    rows, key = getattr(hud, "state", ([], ""))
    st, a2 = fs["st"], fs["a2"]
    ph = phase(t, T)
    if ph == "walk":
        out.append(("HUD percent = model", rows[1][0].split("ant ")[1].split(" ")[0], A.pct_floor(ant_frac(t, T))))
        out.append(("HUD second = model", rows[0][0], f"SECOND {sec_state(t, T)[0]}"))
        out.append(("trail pieces completed = seconds walked", st["n"], expected_pieces(t, T)))
        out.append(("ant x = fraction x band", round(BX0 + st["f"] * st["wb"], 6), round(BX0 + ant_frac(t, T) * band_width(t, T), 6)))
    if ph == "arrive":
        out.append(("arrival only at fraction 1", st["f"], 1.0))
    if ph in ("gauge", "ghost", "ghost2", "cta"):
        out.append(("tower blocks = sixths counted", a2["blocks"], blocks(t, T)))
        for txt, _, _ in rows:
            if "sixths so far" in txt:
                out.append(("HUD sixths = blocks landed", int(txt.split(": ")[1].split(",")[0]), a2["blocks"]))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _chord(freqs, dur=1.8, g=.5):
    parts = [S.glass(f, dur) for f in freqs]
    n = max(len(p) for p in parts)
    out = np.zeros(n, np.float32)
    for p in parts:
        out[:len(p)] += p
    return S._norm(out, g)


def _whoosh(dur=.6, g=.2, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    reg("bd_pluck", lambda: (S.pluck(110.0, 1.0, .4) * .45).astype(np.float32))
    ev.append(("bd_pluck", T["pluck"]))
    for k, (w0, w1, s0, s1) in enumerate(T["sec"], start=1):
        nsteps = 4 if k <= 3 or k == 11 else 1
        for i in range(nsteps):
            reg(f"bd_step{i}", lambda i=i: (S.wood(1900.0 + 140 * i) * .10).astype(np.float32))
            ev.append((f"bd_step{i}", w0 + (w1 - w0) * i / nsteps))
        if s0 is not None:
            d = max(.12, s1 - s0)
            f0 = 260.0 * (3.0 / A.length(k)) ** .25
            name = f"bd_str{k}"
            reg(name, lambda d=d, f0=f0, k=k: (S.stretch(d, f0, f0 * 1.6) * (.5 if k <= 3 else .3)).astype(np.float32))
            ev.append((name, s0))
    reg("bd_arrive", lambda: _chord([784.0, 987.8, 1174.7, 1568.0], 1.8, .6))
    reg("bd_thud", lambda: (S.thud() * .6).astype(np.float32))
    ev += [("bd_arrive", T["arrive"]), ("bd_thud", T["arrive"])]
    for r, tl_ in enumerate(T["lift"]):
        reg(f"bd_lift{r}", lambda r=r: (S.glass(523.3 * 2 ** (r / 4), 1.0) * .35).astype(np.float32))
        ev.append((f"bd_lift{r}", tl_ + .45))
    reg("bd_sw", lambda: _whoosh(.6, .16))
    ev.append(("bd_sw", T["tg"]))
    ev.append(("bd_sw", T["gauge"]))
    scale = [659.3, 784.0, 880.0, 987.8, 1174.7, 1318.5, 1568.0, 1760.0, 1975.5, 2349.3]
    for i, (tf, r) in enumerate(block_times(T)):
        f = scale[min(i, len(scale) - 1)]
        reg(f"bd_blk{i}", lambda f=f: (S.glass(f, .8) * .3).astype(np.float32))
        ev.append((f"bd_blk{i}", tf + .35))
    reg("bd_band1", lambda: _chord([523.3, 784.0, 1046.5, 1568.0], 1.8, .5))
    t6 = block_times(T)[5][0] + .35
    ev += [("bd_band1", t6), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .3, T["cta"] + 2.4)


def stills(T, end):
    s = T["sec"]
    return [0, .6, s[0][0] + .2, s[0][2] + .1, s[1][1], s[2][3] - .05, s[4][0], s[7][2], s[9][3], T["arrive"] - .2,
            T["arrive"] + .3, T["tg"] + .3, T["lift"][2] + .3, T["lift"][3] + .6, T["gauge"] + .3, T["blocks0"] + .9,
            T["ghost0"] + .4, T["ghost0"] + 1.0, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "sec")},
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
                              dips=lambda T: [(T["arrive"] - .1, T["arrive"] + .6, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=6131,
                              stills=stills)
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
