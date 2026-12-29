"""805 Score Lab: How long until heads, heads? (studio-wait-v1). Pillar C, probability and chance.

Question: flip a fair coin until you see heads, heads; in another game until heads, tails. Same odds per pair
(1 in 4). Which takes longer? (The intuitive answer, a tie, is wrong: HH needs 6 flips on average, HT needs 4.)
Act 1 (hook): two silver coins already spinning over two smoked-glass coin cases on a diner counter; each landed
flip drops into its case as an enamel chip (gold H, teal T), one column per game; a game ends when its last two
chips match the lane's pattern (they ring).
Signature (the mathematics is the spectacle): both coins flip together, faster and faster, 500 games per lane. The
columns become a skyline; the HT case fills its 500 games first while the HH coin is still flipping.
Second, bigger reveal in a new representation: each skyline levels out (chips spread evenly over the 500 columns:
the level is the average), the cases zoom in: HH stands 6.01 chips high, HT 3.97. Then the cases sink into the
counter and a state board rises: START, H, DONE. The first games are acted out on the board: in HH a tail sends the
token down a coral chute back to START; in HT a second head only loops the token in place: a first head is never
lost.

One authoritative model: build/studio/wait_model.py. Verified in docs/studio/verification/studio-wait-v1.md.
Environment: a retro diner at night: glossy teal subway tiles, a pink neon coffee-cup sign, warm pendant light, a
chrome counter edge over a cherry-red ribbed front; coin cases of smoked glass in chrome frames. All procedural.
"""
import bisect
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
import wait_model as WM  # noqa: E402

ID = "studio-wait-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
CORAL, PINK = (255, 120, 104), (255, 96, 170)
CH_H, CH_T = (236, 176, 62), (60, 190, 178)          # enamel chips: heads gold, tails teal
SILVER = (206, 212, 220)
LANES = (290.0, 734.0)                               # lane centres
HALF = 200.0                                         # rack half width
BASE = 1334.0                                        # rack floor (counter top)
TOP = 776.0                                          # rack top
SPOT = 668.0                                         # coin flip spot
TITLE_Y, CNT_Y = 530.0, 580.0
PATS = WM.PATS
SEQ = {p: "".join(WM.GAMES[p]) for p in PATS}
CUM = {p: np.cumsum([0] + [len(s) for s in WM.GAMES[p]]) for p in PATS}
NT = len(SEQ["HH"])                                  # 3007 ticks (HT runs out at 1985)
NSLOW = 8                                            # first 8 flips shown one by one
TILE_Y = {"start": 1236.0, "h": 1018.0, "done": 800.0}

beats = [R.Beat(say="Flip until heads, heads. Or heads, tails. Which takes longer?",
                show="Flip until *heads, heads.* Or *heads, tails.* Which takes *longer?*"),
         R.Beat(say="Same odds, so it is a tie?",
                show="Same *odds,* so it is a *tie?*", think=.6),
         R.Beat(say="No. Heads, heads: six flips on average. Heads, tails: just four.",
                show="*No.* Heads, heads: *6 flips* on average. Heads, tails: just *4.*"),
         R.Beat(say="Chasing heads, heads, one tail sends you back to the start.",
                show="Chasing heads, heads, one *tail* sends you *back to the start.*"),
         R.Beat(say="With heads, tails, your first head is never lost.",
                show="With heads, tails, your first head is *never lost.*"),
         R.Beat(say="Send this to someone who thinks they're equal.",
                show="Send this to someone who thinks they're equal.")]


# ---------------------------------------------------------------- timing
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["s0"] = .3                                       # first landing
    T["slow_dt"] = min(.4, (tl[0]["end"] - .1 - T["s0"]) / (NSLOW - 1))
    T["fast0"] = T["s0"] + NSLOW * T["slow_dt"]
    T["simend"] = q[2] - .12                            # last HH flip lands just before "No."
    T["lev"] = q[2] + .02
    T["zoom"] = T["lev"] + .78
    T["six"] = word_t(tl, 2, "6")
    T["four"] = word_t(tl, 2, "4")
    T["zoom_d"] = max(.3, min(.5, T["six"] - .05 - T["zoom"]))
    T["sink"] = q[3] - .2                               # cases sink, board rises
    T["board"] = T["sink"] + .55
    # act 3 flips: (time, face) per lane
    hh = [q[3] + .05, word_t(tl, 3, "heads", 0), word_t(tl, 3, "heads", 1), word_t(tl, 3, "tail")]
    ht = [word_t(tl, 3, "back"), word_t(tl, 4, "first"), word_t(tl, 4, "lost")]
    T["cta"] = max(q[5], ht[-1] + .75)
    hh += [q[4] + .1, q[4] + .5] + [T["cta"] + .2 + .4 * j for j in range(2)]
    T["a3"] = {"HH": list(zip(hh, WM.GAMES["HH"][0])), "HT": list(zip(ht, WM.GAMES["HT"][0]))}
    return T


@functools.lru_cache(4)
def _ticks(s0, dt, fast0, simend):
    """landing time of tick i (both coins land together); slow ticks evenly spaced, then an accelerating stream"""
    pt = np.zeros(NT)
    pt[:NSLOW] = s0 + dt * np.arange(NSLOW)
    u = (np.arange(NSLOW, NT) - NSLOW + 1) / (NT - NSLOW)
    pt[NSLOW:] = fast0 + (simend - fast0) * u ** .42
    return pt


def ticks(T):
    return _ticks(T["s0"], T["slow_dt"], T["fast0"], T["simend"])


def placed(p, t, T):
    """flips landed so far in lane p"""
    return min(int(np.searchsorted(ticks(T), t, side="right")), len(SEQ[p]))


def lane_state(p, t, T):
    c = placed(p, t, T)
    done = int(np.searchsorted(CUM[p], c, side="right")) - 1
    part = c - CUM[p][done]
    return c, done, part


# ---------------------------------------------------------------- scales (shared by both lanes)
@functools.lru_cache(4)
def _scale_tab(key):
    T = _TC[key]
    n = int(math.ceil((T["simend"] + .4) * 30)) + 1
    cw = np.zeros(n)
    hc = np.zeros(n)
    tgt_h, tgt_w = [], []
    for i in range(n):
        t = i / 30
        mx, ns = 1, 1
        for p in PATS:
            c, done, part = lane_state(p, t, T)
            lens = np.diff(CUM[p][:done + 1])
            mx = max(mx, int(lens.max()) if len(lens) else 1, part)
            ns = max(ns, done + (1 if part else 0))
        tgt_h.append(min(44.0, (BASE - TOP - 10) / mx))
        tgt_w.append(2 * HALF / max(6, ns))
    a, b = tgt_h[0], tgt_w[0]
    for i in range(n):                                  # smoothed, never larger than the target (nothing pokes out)
        a = min(tgt_h[i], a + (tgt_h[i] - a) * .25)
        b = min(tgt_w[i], b + (tgt_w[i] - b) * .25)
        hc[i], cw[i] = a, b
    return hc, cw


_TC = {}


def scales(t, T):
    key = round(T["s0"] + T["simend"], 6)
    _TC[key] = T
    hc, cw = _scale_tab(key)
    i = min(len(hc) - 1, max(0, int(t * 30)))
    h = hc[i]
    if t >= T["zoom"]:                                  # the zoom after leveling: chips 62 px tall
        h = h + (62.0 - h) * M.prog(t, T["zoom"], T["zoom_d"], M.CONTROL)
    return h, cw[i]


# ---------------------------------------------------------------- environment
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def backdrop():
    """diner wall: glossy teal subway tiles, warm pendant glow, neon sign, chrome counter, red ribbed front"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((28, 92, 96), np.float32)
    lamp = np.exp(-((xx - 540) / 620) ** 2 - ((yy - 300) / 820) ** 2)
    img = base[None, None] * (.42 + .75 * lamp[..., None])
    row = np.floor(yy / 64.0)
    bx = (xx + (row % 2) * 64) / 128.0
    fy, fx = yy / 64.0 - row, bx - np.floor(bx)
    grout = np.clip(np.minimum(np.minimum(fy, 1 - fy) * 64, np.minimum(fx, 1 - fx) * 128) / 2.5, 0, 1)
    bevel = np.clip(1 - fy * 3.2, 0, 1) * .18                       # glaze highlight on each tile's top edge
    img = img * (.62 + .38 * grout)[..., None] + (bevel * 120 * lamp)[..., None]
    img += (_noise((H, W), 5, 2) * 3 + _noise((H, W), 6, 14) * 6)[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    # chrome counter edge and cherry-red ribbed front
    y0 = int(BASE)
    band = np.linspace(0, 1, 40, dtype=np.float32)
    chrome = (150 + 100 * np.exp(-((band - .3) / .12) ** 2) - 60 * band)[:, None, None] * np.array((1, 1.02, 1.06))
    img[y0:y0 + 40] = np.clip(chrome, 0, 255).astype(np.uint8)
    front = np.zeros((H - y0 - 40, W, 3), np.float32)
    front[:] = (120, 22, 34)
    rib = .75 + .25 * np.cos(xx[0] / 18.0 * math.pi) ** 2
    front *= rib[None, :, None]
    front *= np.linspace(1, .45, H - y0 - 40, dtype=np.float32)[:, None, None]
    img[y0 + 40:] = np.clip(front, 0, 255).astype(np.uint8)
    # pendant lamp shade at the top
    G.poly(img, [(470, 0), (610, 0), (650, 70), (430, 70)], (40, 30, 30))
    G.rrect(img, (436, 64, 644, 76), 5, (255, 236, 190))
    return img


@functools.lru_cache(1)
def light_base():
    lay = np.zeros((H, W, 3), np.uint8)
    G.rrect(lay, (420, 56, 660, 90), 18, (150, 120, 80))
    neon(lay, 1.0, glow=True)
    return lay


def neon(img, k, glow=False):
    """a neon coffee cup with steam and a star, left and right of the lamp (above the HUD)"""
    col = tuple(int(c * k * (.7 if glow else 1)) for c in PINK)
    w = 10 if glow else 4
    cx, cy = 196, 170
    G.polyline(img, [(cx - 50, cy - 30), (cx - 44, cy + 34), (cx + 44, cy + 34), (cx + 50, cy - 30)], col, w)
    G.ellipse_arc(img, (cx + 60, cy), (22, 20), 0, -90, 90, col, w)
    for j in (-22, 0, 22):
        G.polyline(img, [(cx + j, cy - 44), (cx + j + 8, cy - 62), (cx + j, cy - 80), (cx + j + 8, cy - 98)], col, w)
    sc = tuple(int(c * k * (.7 if glow else 1)) for c in (120, 230, 255))
    sx, sy = 884, 160
    pts = [(sx + (46 if j % 2 == 0 else 20) * math.cos(-math.pi / 2 + j * math.pi / 5),
            sy + (46 if j % 2 == 0 else 20) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)]
    G.polyline(img, pts, sc, w, closed=True)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 760, (yy - 950) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


def case(img, light, cx, dy=0.0):
    """smoked-glass coin case in a chrome frame"""
    x0, x1, y0, y1 = cx - HALF - 14, cx + HALF + 14, TOP - 18 + dy, BASE + dy
    lay = img.copy()
    G.rrect(lay, (x0, y0, x1, y1), 14, (12, 18, 26))
    img[:] = G.mix(img, lay, .82)
    G.polyline(img, [(x0, y1), (x0, y0 + 14), (x0 + 14, y0), (x1 - 14, y0), (x1, y0 + 14), (x1, y1)], (180, 188, 198), 3)
    G.line(img, (x0 + 22, y0 + 30), (x0 + 60, y0 + 8), (90, 100, 112), 2)        # glass glint
    for k in range(1, 4):                                                       # faint shelf marks every 5 chips
        pass


# ---------------------------------------------------------------- coins and chips
def coin(img, light, cx, cy, r, phase, face, blur=0.0):
    """a silver coin spinning about its horizontal axis; phase in turns, face 'H' or 'T' on the side facing us"""
    sq = abs(math.cos(phase * 2 * math.pi))
    ry = max(3.0, r * sq)
    G.shadow(img, cx, BASE - 4, r * .9, 8, .25) if False else None
    rim = tuple(int(c * (.75 + .25 * sq)) for c in SILVER)
    cv2.ellipse(img, (int(cx * 4), int(cy * 4)), (int(r * 4), int(ry * 4)), 0, 0, 360, rim, -1, cv2.LINE_AA, 2)
    if sq > .25 and blur < .5:
        en = CH_H if face == "H" else CH_T
        cv2.ellipse(img, (int(cx * 4), int(cy * 4)), (int(r * .8 * 4), int(ry * .8 * 4)), 0, 0, 360, en, -1, cv2.LINE_AA, 2)
        arr, ox, oy, adv, cap = Ty.sprite(face, int(r * 1.0), 900, (40, 28, 16))
        if sq < .98:
            arr = cv2.resize(arr, (arr.shape[1], max(1, int(arr.shape[0] * sq))), interpolation=cv2.INTER_AREA)
            oy, cap = oy * sq, cap * sq
        G.over(img, arr, cx - adv / 2 - ox, cy + cap / 2 - oy)
    if blur > 0:
        G.ellipse_arc(img, (cx, cy), (r, r * .9), 0, 0, 360, tuple(int(c * .6) for c in SILVER), 2)
    G.circle(light, (cx, cy), r * 1.3, tuple(int(c * .18) for c in SILVER))


def chip_col(face):
    return CH_H if face == "H" else CH_T


def draw_chip(img, x0, x1, ytop, h, col, ring=0.0, light=None):
    g = max(.6, min(2.0, h * .08))
    G.rrect(img, (x0, ytop + g, x1, ytop + h - g), max(1.0, min(6.0, h * .3)), tuple(int(c * .62) for c in col))
    G.rrect(img, (x0 + .5, ytop + g, x1 - .5, ytop + h * .62), max(1.0, min(5.0, h * .25)), col)
    if ring > 0 and light is not None:
        G.rrect(light, (x0 - 4, ytop - 2, x1 + 4, ytop + h + 2), 6, tuple(int(c * .8 * ring) for c in GOLD))


def rack(img, light, p, t, T, dy=0.0):
    """the lane's columns: chips per game (individual chips while wide, a numpy skyline once thin), leveling, zoom"""
    cx = LANES[PATS.index(p)]
    hc, cw = scales(t, T)
    c, done, part = lane_state(p, t, T)
    games = WM.GAMES[p]
    ncol = done + (1 if part else 0)
    x0 = cx - HALF
    m = float(WM.mean(p))
    kl = M.prog(t, T["lev"], .7, M.CONTROL) if t >= T["lev"] else 0.0
    base = BASE + dy
    pt = ticks(T)
    if cw >= 5 and kl == 0:
        for i in range(ncol):
            s = games[i] if i < done else games[i][:part]
            for j, f in enumerate(s):
                yt = base - (j + 1) * hc
                ring = 0.0
                if i < done and j >= len(s) - 2:          # the pattern chips ring when the game ends
                    tend = pt[CUM[p][i] + len(s) - 1]
                    ring = M.pulse(t, tend, .5)
                draw_chip(img, x0 + i * cw + 1.5, x0 + (i + 1) * cw - 1.5, yt, hc, chip_col(f), ring, light)
        return dict(cols=ncol, chips=c)
    # skyline: build a (rows_px, ncol) colour map, then resample to the pixel width
    hp = int(BASE - TOP + 400)
    nc = max(1, ncol)
    lens = np.array([len(games[i]) if i < done else part for i in range(nc)], np.float32)
    hgt = lens + (m - lens) * kl                       # common progress: the chip total is conserved
    if kl > 0:
        hgt = lens + (m - lens) * kl
    yrows = (np.arange(hp, dtype=np.float32) + .5)
    chip_idx = np.floor(yrows / hc).astype(int)        # chip index from the floor
    face = np.zeros((hp, nc), np.uint8)
    maxl = int(lens.max()) if nc else 1
    fa = np.zeros((nc, max(1, maxl)), np.uint8)
    for i in range(nc):
        s = games[i] if i < done else games[i][:part]
        if s:
            fa[i, :len(s)] = [1 if f == "H" else 2 for f in s]
    ci = np.clip(chip_idx, 0, fa.shape[1] - 1)
    face = fa[:, ci].T                                 # (hp, nc)
    face[chip_idx[:, None] >= lens[None, :]] = 3       # chips spread in from other columns
    filled = yrows[:, None] < hgt[None, :] * hc
    pal = np.array([(0, 0, 0), CH_H, CH_T, (0, 0, 0)], np.float32)
    lane_col = np.array(CH_H if p == "HH" else CH_T, np.float32)
    col = pal[face]
    col[face == 3] = lane_col
    if kl > 0:
        col = col + (lane_col - col) * (.45 * kl)
    # chip shading: a dark seam at each chip's edge, lighter top half
    fr = (yrows / hc) % 1.0
    shade = np.where(fr < .14, .55, np.where(fr > .55, 1.0, .82)).astype(np.float32)
    if hc < 4:
        shade = np.ones_like(shade) * .9
    col *= shade[:, None, None]
    alpha = filled.astype(np.float32)
    # partial top chip at the level: soft edge
    edge = np.clip(hgt[None, :] * hc - yrows[:, None], 0, 1)
    alpha = np.minimum(alpha + 0, 1) * np.clip(edge, 0, 1)
    wpx = max(1, int(round(nc * cw)))
    interp = cv2.INTER_AREA if cw < 1 else cv2.INTER_NEAREST
    colr = cv2.resize(col.astype(np.float32), (wpx, hp), interpolation=interp)
    ar = cv2.resize(alpha, (wpx, hp), interpolation=interp)
    if cw >= 2.5:                                       # gaps between columns while they are still readable
        gx = (np.arange(wpx) % cw) < max(.6, cw * .12)
        ar[:, gx] *= .25
    colr = colr[::-1]
    ar = ar[::-1]
    y1 = int(base)
    y0 = y1 - hp
    xa = int(round(x0))
    ys0 = max(0, -y0)
    y0c = max(0, y0)
    y1c = min(H, y1)
    yl = max(int(TOP - 14 + dy), y0c)
    if y1c <= yl:
        return dict(cols=ncol, chips=c, level=float(hgt.mean()) if nc else 0.0, sum=float(hgt.sum()))
    sl = slice(yl - y0, y1c - y0)
    reg = img[yl:y1c, xa:xa + wpx].astype(np.float32)
    a = ar[sl][..., None]
    img[yl:y1c, xa:xa + wpx] = np.clip(reg * (1 - a) + colr[sl] * a, 0, 255).astype(np.uint8)
    return dict(cols=ncol, chips=c, level=float(hgt.mean()), sum=float(hgt.sum()))


def flips_at_spot(img, light, p, t, T):
    """act 1 and 2: the lane's coin spins and lands each flip; slow flips fly down into their column"""
    cx = LANES[PATS.index(p)]
    pt = ticks(T)
    n = len(SEQ[p])
    i = min(int(np.searchsorted(pt, t, side="right")), n)   # next flip index
    if t < T["fast0"] - .05 or i <= NSLOW:
        if i < NSLOW:
            tl_ = pt[i]
            ph = max(0.0, (tl_ - t)) / .34 * 1.5            # spins down to land on the face at its landing time
            face = SEQ[p][i]
            coin(img, light, cx, SPOT - 30 * math.sin(math.pi * min(1, max(0, tl_ - t) / .34)), 58, ph, face)
        # flight of the last landed chip to its column top
        j = i - 1
        if 0 <= j < NSLOW and t - pt[j] < .16:
            k = (t - pt[j]) / .16
            hc, cw = scales(t, T)
            g = int(np.searchsorted(CUM[p], j, side="right")) - 1
            row = j - CUM[p][g]
            tx = cx - HALF + (g + .5) * cw
            ty = BASE - (row + .5) * hc
            x = cx + (tx - cx) * k
            y = SPOT + (ty - SPOT) * k * k
            r = 58 * (1 - k) + 16 * k
            G.circle(img, (x, y), r, chip_col(SEQ[p][j]))
            G.ellipse_arc(img, (x, y), (r, r), 0, 0, 360, SILVER, 2)
        return
    if i < n:                                              # fast: a continuous blurred spin showing the stream
        face = SEQ[p][i]
        coin(img, light, cx, SPOT, 50, t * 7.3 + PATS.index(p) * .2, face, blur=1.0)
        G.circle(light, (cx, SPOT), 64, (40, 36, 28))
    else:                                                  # lane finished: the coin rests, DONE badge
        coin(img, light, cx, SPOT, 50, 0.0, SEQ[p][-1])


def done_badge(img, light, p, t, T):
    c, done, part = lane_state(p, t, T)
    if done < WM.N:
        return
    cx = LANES[PATS.index(p)]
    tdone = ticks(T)[len(SEQ[p]) - 1]
    k = M.prog(t, tdone, .25, M.OUT_BACK)
    G.rrect(light, (cx - 120, SPOT - 34, cx + 120, SPOT + 34), 18, tuple(int(c_ * .5 * M.pulse(t, tdone, .6)) for c_ in GOLD))
    lay = img.copy()
    G.rrect(lay, (cx - 116, SPOT - 30, cx + 116, SPOT + 30), 18, (30, 26, 14))
    img[:] = G.mix(img, lay, .88 * min(1, k))
    Ty.put(img, "500 DONE", cx, SPOT, 40, 900, GOLD, "mm", min(1.0, k), scale=.8 + .2 * min(1, k), tag=f"dn{p}")


def lane_titles(img, t, T, alpha=1.0):
    for p, cx in zip(PATS, LANES):
        txt = "HEADS, HEADS" if p == "HH" else "HEADS, TAILS"
        lay = img.copy()
        G.rrect(lay, (cx - 190, TITLE_Y - 30, cx + 190, TITLE_Y + 30), 20, (10, 14, 22))
        img[:] = G.mix(img, lay, .75 * alpha)
        Ty.put(img, txt, cx + 36, TITLE_Y, 32, 900, IVORY, "mm", alpha, tag=f"tt{p}")
        for j, f in enumerate(p):                       # two mini chips: the pattern
            draw_chip(img, cx - 182 + j * 32, cx - 156 + j * 32, TITLE_Y - 9, 18, chip_col(f))


def counters(img, t, T, act3=None):
    tp = T["a3"]["HH"][-1][0] + .35
    for p, cx in zip(PATS, LANES):
        if act3 is not None and t >= tp:
            k = M.prog(t, tp, .3, M.OUT_BACK)
            big = "6" if p == "HH" else "4"
            Ty.put(img, f"average: {big} flips", cx, CNT_Y, 40, 900, GOLD, "mm", min(1.0, k), scale=.8 + .2 * min(1, k), tag=f"av{p}")
            continue
        if act3 is not None:
            txt = f"game 1: {act3[p]} flip" + ("" if act3[p] == 1 else "s")
            tag = f"fa{p}"
        else:
            c, done, part = lane_state(p, t, T)
            txt = f"games {done}   flips {c}"
            tag = f"cn{p}"
        Ty.put(img, txt, cx, CNT_Y, 32, 800, (228, 234, 242), "mm", 1.0, tag=tag)


def level_marks(img, light, t, T, dy=0.0):
    """after leveling: the level line and the average sitting on each block"""
    if t < T["lev"] + .55:
        return
    hc, cw = scales(t, T)
    for p, cx in zip(PATS, LANES):
        m = float(WM.mean(p))
        y = BASE + dy - m * hc
        k = M.prog(t, T["lev"] + .55, .25)
        G.dashed(img, (cx - HALF - 10, y), (cx + HALF + 10, y), GOLD, 3, 16, 10, k)
        tk = T["six"] if p == "HH" else T["four"]
        kn = M.prog(t, tk, .3, M.OUT_BACK)
        if kn > 0 and dy < 300:
            big = "6" if p == "HH" else "4"
            yy = y - 92
            pz = M.pulse(t, tk, .5)
            G.circle(light, (cx - 60, yy), 70 + 30 * pz, tuple(int(c * (.25 + .4 * pz)) for c in GOLD))
            Ty.put(img, big, cx - 70, yy, 100, 900, GOLD, "mm", min(1.0, kn), scale=.7 + .3 * min(1, kn), tag=f"bg{p}")
            Ty.put(img, "flips", cx + 40, yy - 18, 36, 850, IVORY, "lm", min(1.0, kn), tag=f"bf{p}")
            Ty.put(img, "on average", cx + 40, yy + 22, 28, 700, LIGHT, "lm", min(1.0, kn), tag=f"bo{p}")
        ka = 0
        if ka > 0:
            Ty.put(img, f"level {m:.2f}", cx + HALF - 8, y + 26, 26, 800, GOLD, "rm", ka, tag=f"lv{p}")


# ---------------------------------------------------------------- act 3: the state board
def board_dy(t, T):
    return 640 * (1 - M.prog(t, T["sink"] + .2, .55, M.CONTROL))


def token_state(p, t, T):
    """(position name, motion) of the lane's token from its scripted flips"""
    pos, flips = "start", 0
    seq = T["a3"][p]
    move = None
    for tf, f in seq:
        if t < tf:
            break
        flips += 1
        if pos == "start":
            new = "h" if f == "H" else "start"
        elif pos == "h":
            new = "done" if f == p[1] else ("h" if f == "H" else "start")
        else:
            new = "done"
        move = (tf, pos, new, f)
        pos = new
    return pos, flips, move


def tile(img, light, cx, y, label, sub, k, lit=0.0, kind="n"):
    if k <= 0:
        return
    lay = img.copy()
    edge = GOLD if kind == "done" else (210, 214, 200)
    G.rrect(lay, (cx - 132, y - 50, cx + 132, y + 50), 24, (244, 236, 214))
    img[:] = G.mix(img, lay, k)
    if lit > 0:
        G.rrect(light, (cx - 128, y - 58, cx + 128, y + 58), 28, tuple(int(c * .7 * lit) for c in GOLD))
    Ty.put(img, label, cx + 44, y - (10 if sub else 0), 46, 900, (40, 34, 30), "mm", k, tag=f"tl{cx:.0f}{label}")
    if sub:
        Ty.put(img, sub, cx + 28, y + 26, 22, 800, (110, 100, 90), "mm", k, tag=f"ts{cx:.0f}{label}")


def arrow_label(img, x, y, f, k, col):
    G.circle(img, (x, y), 22, tuple(int(c * k) for c in (20, 22, 30)))
    G.ellipse_arc(img, (x, y), (22, 22), 0, 0, 360, col, 2)
    Ty.put(img, f, x, y, 26, 900, col, "mm", k, tag=f"al{x:.0f}{y:.0f}")


def chute_pts(cx, dy):
    a = (cx + 132, TILE_Y["h"] + dy + 10)
    b = (cx + 132, TILE_Y["start"] + dy - 10)
    pts = []
    for j in range(25):
        u = j / 24
        x = a[0] + 70 * math.sin(math.pi * u)
        y = a[1] + (b[1] - a[1]) * u
        pts.append((x, y))
    return pts


def board(img, light, t, T, dy):
    out = {}
    for p, cx in zip(PATS, LANES):
        k = 1.0
        pos, flips, move = token_state(p, t, T)
        out[p] = flips
        tile(img, light, cx, TILE_Y["start"] + dy, "START", "", k, kind="n")
        tile(img, light, cx, TILE_Y["h"] + dy, "ONE H", "", k)
        donek = M.pulse(t, move[0], .8) if (move and move[2] == "done") else 0.0
        tile(img, light, cx, TILE_Y["done"] + dy, p + "!", "", k, lit=max(donek, .35 if pos == "done" else 0), kind="done")
        # up arrows with their letters
        for ya, yb, f in ((TILE_Y["start"] - 52, TILE_Y["h"] + 52, "H"), (TILE_Y["h"] - 52, TILE_Y["done"] + 52, p[1])):
            G.line(img, (cx - 40, ya + dy), (cx - 40, yb + 8 + dy), (230, 232, 236), 4)
            G.poly(img, [(cx - 52, yb + 14 + dy), (cx - 28, yb + 14 + dy), (cx - 40, yb - 4 + dy)], (230, 232, 236))
            arrow_label(img, cx - 92, (ya + yb) / 2 + dy, f, 1.0, IVORY)
        if p == "HH":                                    # the chute: a tail from H drops back to START
            pts = chute_pts(cx, dy)
            hot = M.pulse(t, move[0], .9) if (move and move[1] == "h" and move[2] == "start") else 0.0
            ccol = tuple(int(c * (.75 + .25 * hot)) for c in CORAL)
            G.polyline(img, pts, ccol, 6 + 3 * hot)
            G.poly(img, [(pts[-1][0] - 2, pts[-1][1] + 6), (pts[-1][0] + 20, pts[-1][1] - 10), (pts[-1][0] + 8, pts[-1][1] - 22)], ccol)
            if hot > 0:
                G.polyline(light, pts, tuple(int(c * .8 * hot) for c in CORAL), 16)
            arrow_label(img, cx + 214, (TILE_Y["h"] + TILE_Y["start"]) / 2 + dy, "T", 1.0, CORAL)
        else:                                            # the loop: another head keeps the H
            hot = M.pulse(t, move[0], .9) if (move and move[1] == "h" and move[2] == "h") else 0.0
            lcol = tuple(int(c * (.75 + .25 * hot)) for c in GOLD)
            G.ellipse_arc(img, (cx + 172, TILE_Y["h"] + dy), (44, 40), 0, -150, 150, lcol, 6 + 3 * hot)
            G.poly(img, [(cx + 134, TILE_Y["h"] + dy + 28), (cx + 158, TILE_Y["h"] + dy + 16), (cx + 142, TILE_Y["h"] + dy + 4)], lcol)
            if hot > 0:
                G.ellipse_arc(light, (cx + 172, TILE_Y["h"] + dy), (44, 40), 0, -150, 150, tuple(int(c * .8 * hot) for c in GOLD), 16)
            arrow_label(img, cx + 196, TILE_Y["h"] + dy - 64, "H", 1.0, GOLD)
            kk = M.prog(t, move[0], .25, M.OUT_BACK) * (1 - M.prog(t, move[0] + 1.6, .3)) if hot > 0 or (move and move[1] == "h" and move[2] == "h" and t - move[0] < 1.9) else 0.0
            if kk > 0:
                Ty.put(img, "kept", cx + 172, TILE_Y["h"] + dy + 72, 30, 900, GOLD, "mm", min(1.0, kk), tag="kept")
        # START self loop on a tail (both lanes), small, on the left
        G.ellipse_arc(img, (cx - 150, TILE_Y["start"] + dy), (30, 28), 0, 40, 320, (150, 160, 172), 3)
        Ty.put(img, "T", cx - 198, TILE_Y["start"] + dy, 32, 900, (170, 180, 190), "mm", 1.0, tag=f"sl{p}")
        # the token
        tx, ty = token_xy(p, t, T, dy, cx, pos, move)
        ty -= 5 * math.sin(t * 5.5 + cx)
        G.shadow(img, tx, ty + 18, 30, 8, .3)
        G.circle(img, (tx, ty), 30, (200, 206, 214))
        G.circle(img, (tx, ty), 24, CH_H if p == "HH" else CH_T)
        G.circle(light, (tx, ty), 40, (60, 50, 30))
    return out


def token_xy(p, t, T, dy, cx, pos, move):
    px = cx - 40
    y_of = lambda s: TILE_Y[s] + dy
    if move is None:
        return px - 46, y_of("start")
    tf, a, b, f = move
    u = min(1.0, (t - tf) / (.7 if (a == "h" and b == "start") else .32))
    e = u * u * (3 - 2 * u)
    x0 = px - 46
    if a == b:                                         # a hop in place (or the loop)
        if a == "h" and p == "HT":
            ang = math.pi * 2 * e
            return x0 + 30 * math.sin(ang) * (1 - e) * 0 + 0, y_of(a) - 46 * math.sin(math.pi * e)
        return x0, y_of(a) - 22 * math.sin(math.pi * e)
    if a == "h" and b == "start":                      # down the chute on the right, then home
        pts = chute_pts(cx, dy)
        if e < .8:
            v = e / .8
            j = v * (len(pts) - 1)
            i0 = int(j)
            i1 = min(len(pts) - 1, i0 + 1)
            fr = j - i0
            if v < .12:
                s = v / .12
                return x0 + (pts[0][0] - x0) * s, y_of("h") + (pts[0][1] - y_of("h")) * s
            return pts[i0][0] + (pts[i1][0] - pts[i0][0]) * fr, pts[i0][1] + (pts[i1][1] - pts[i0][1]) * fr
        s = (e - .8) / .2
        return pts[-1][0] + (x0 - pts[-1][0]) * s, pts[-1][1] + (y_of("start") - pts[-1][1]) * s
    return x0, y_of(a) + (y_of(b) - y_of(a)) * e - 20 * math.sin(math.pi * e)


def act3_coins(img, light, t, T):
    for p, cx in zip(PATS, LANES):
        seq = T["a3"][p]
        nxt = [(tf, f) for tf, f in seq if tf > t - .2]
        if nxt:
            tf, f = nxt[0]
            if t < tf:
                if tf - t < .34:
                    coin(img, light, cx + 120, SPOT, 40, (tf - t) / .34 * 1.5, f)
                else:                                   # waiting: the coin turns slowly on its edge, no face yet
                    coin(img, light, cx + 120, SPOT, 40, .25 + .05 * math.sin(t * 6 + cx), f, blur=1.0)
                continue
            coin(img, light, cx + 120, SPOT, 40, 0.0, f)
            pz = M.pulse(t, tf, .3)
            if pz > 0:
                G.circle(light, (cx + 120, SPOT), 60, tuple(int(c * .6 * pz) for c in GOLD))
        else:
            coin(img, light, cx + 120, SPOT, 40, 0.0, seq[-1][1])


def glare(light, t, T):
    """a moving sheen: over the leveled cases while the averages are read, over the board under the CTA"""
    wins = [(T["lev"] + .8, T["sink"], TOP, BASE), (T["a3"]["HH"][-1][0] + .3, T.get("end", 99), TILE_Y["done"] - 60, TILE_Y["start"] + 60)]
    for t0, t1, ya, yb in wins:
        if not (t0 <= t < t1):
            continue
        ph = ((t - t0) / 1.1) % 1
        x = -100 + 1280 * ph
        lay = np.zeros_like(light)
        G.poly(lay, [(x, ya), (x + 90, ya), (x - 60, yb), (x - 150, yb)], (110, 98, 70))
        m = np.zeros(light.shape[:2], np.uint8)
        for cx in LANES:
            m[int(ya):int(yb), int(cx - HALF - 14):int(cx + HALF + 14)] = 1
        cv2.add(light, lay * m[..., None], dst=light)


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    q = T["q"]
    if t >= q[4] - .1:
        return [("HT NEVER LOSES ITS H", 58, GOLD), ("after one head, every flip keeps it or wins", 34, LIGHT)], "keep"
    if t >= T["sink"] + .3:
        return [("WHY? A TAIL RESETS HH", 58, IVORY), ("after one head, a tail sends HH back to start", 34, LIGHT)], "why"
    if t >= T["six"]:
        return [("HH: 6 FLIPS.  HT: 4." if t >= T["four"] else "HH: 6 FLIPS ON AVERAGE", 60, GOLD),
                (f"average of 500 games: {float(WM.mean('HH')):.2f} vs {float(WM.mean('HT')):.2f}", 34, LIGHT)], "res"
    if t >= T["lev"]:
        return [("LEVEL THE CHIPS", 60, IVORY), ("the level of each case is its average game", 34, LIGHT)], "lev"
    if t >= q[1]:
        return [("500 GAMES EACH", 60, IVORY), ("each pair: 25% at any two flips", 36, LIGHT)], "sim"
    return [("WHICH TAKES LONGER?", 62, GOLD), ("keep flipping until your pair shows up", 36, LIGHT)], "q"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .22)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 452), 28, (10, 14, 22))
    img[:] = G.mix(img, lay, .82)
    y = 318
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k, tag=f"h{i}")
        y += px * .7 + 40
    hud.state = (rows, key)


# ---------------------------------------------------------------- scene
def camera(img, t, T):
    s = (1 + .05 * (1 - M.prog(t, 0, 1.6, M.NATURAL)) + .05 * M.prog(t, T["cta"], 3.0, M.NATURAL)
         + .05 * M.prog(t, T["six"], T["sink"] - T["six"], M.NATURAL) * (1 - M.prog(t, T["sink"], .4, M.NATURAL)))
    if abs(s - 1) < 1e-4:
        return img
    cx, cy = 540.0, 980.0
    A = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = backdrop().copy()
    light = light_base().copy()
    neon(img, .9 + .1 * math.sin(t * 9) * (1 if int(t * 3) % 7 else 0))
    st = {}
    if t < T["board"]:
        dyc = 620 * M.prog(t, T["sink"], .5, M.CONTROL) if t >= T["sink"] else 0.0
        for p, cx in zip(PATS, LANES):
            case(img, light, cx, dyc)
            st[p] = rack(img, light, p, t, T, dyc)
        level_marks(img, light, t, T, dyc)
        # the counter front occludes the sinking cases
        if dyc > 0:
            img[int(BASE):] = backdrop()[int(BASE):]
        if t < T["sink"]:
            for p in PATS:
                flips_at_spot(img, light, p, t, T)
                done_badge(img, light, p, t, T)
    a3 = None
    if t >= T["sink"] + .2:
        dy = board_dy(t, T)
        lay = img.copy()
        a3 = board(lay, light, t, T, dy)
        # the board rises from behind the counter edge
        yb = int(BASE)
        img[:yb] = lay[:yb]
        light[yb:] = light_base()[yb:]
        act3_coins(img, light, t, T)
    if t >= T["sink"] + .2:
        Ty.REG[:] = [(tg, bx) for tg, bx in Ty.REG if bx[1] < BASE - 4]
    glare(light, t, T)
    lane_titles(img, t, T)
    counters(img, t, T, a3)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 20, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    img = camera(img, t, T)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 18))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.state = dict(st=st, a3=a3)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who thinks they're equal."), 1450, t, T["cta"], ink=IVORY, accent=GOLD,
                     px1=38, px2=50, gap=50)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 210), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    fs = getattr(frame, "state", {})
    rows, key = getattr(hud, "state", ([], ""))
    for p, s in fs.get("st", {}).items():
        c, done, part = lane_state(p, t, T)
        out.append((f"{p} chips drawn = flips landed", s["chips"], c))
        if "sum" in s and done == WM.N:
            out.append((f"{p} chip total conserved", round(s["sum"]), len(SEQ[p])))
    if key == "res":
        pass
    if key == "res":
        out.append(("HUD HH average = model", rows[1][0].split()[-3], f"{float(WM.mean('HH')):.2f}"))
        out.append(("HUD HT average = model", rows[1][0].split()[-1], f"{float(WM.mean('HT')):.2f}"))
    a3 = fs.get("a3")
    if a3 and t >= T["cta"] + 2.0:
        out.append(("HH game 1 flips", a3["HH"], len(WM.GAMES["HH"][0])))
        out.append(("HT game 1 flips", a3["HT"], len(WM.GAMES["HT"][0])))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _ping(f, g, seed=0):
    """a silver coin landing: a bright metallic ring"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(.5 * S.SR)) / S.SR
    x = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) * np.exp(-t * d)
            for a, m, d in ((.8, 1.0, 9), (.45, 2.76, 14), (.3, 5.4, 22)))
    click = S._bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 300) * .8
    return S._norm(x + click, g).astype(np.float32)


def _clack(g, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(.12 * S.SR)) / S.SR
    x = S._bp(rng.standard_normal(len(t)), 900, 4200) * np.exp(-t * 90) + .5 * np.sin(2 * np.pi * 620 * t) * np.exp(-t * 60)
    return S._norm(x, g).astype(np.float32)


def _stream(times_, g, seed):
    """the fast phase: one tiny clack per landed chip of both lanes"""
    t0 = times_[0]
    n = int((times_[-1] - t0 + .3) * S.SR)
    out = np.zeros(n, np.float32)
    base = _clack(1.0, seed)
    rng = np.random.default_rng(seed)
    for tt in times_:
        a = int((tt - t0) * S.SR)
        seg = base[: n - a] * g * rng.uniform(.6, 1.0)
        out[a:a + len(seg)] += seg
    return S._norm(out, .35)


def _glide(dur=.7, f0=900, f1=260, g=.25):
    t = np.arange(int(dur * S.SR)) / S.SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / S.SR
    return S._norm(np.sin(ph) * np.sin(np.pi * t / dur) ** .8, g).astype(np.float32)


def _whoosh(dur=.5, g=.2, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    pt = ticks(T)
    for i in range(NSLOW):
        reg(f"wt_p{i}", lambda i=i: _ping(1480 + 60 * (i % 3), .34, i))
        ev.append((f"wt_p{i}", pt[i]))
        reg(f"wt_c{i}", lambda i=i: _clack(.3, 50 + i))
        ev.append((f"wt_c{i}", pt[i] + .16))
    # game ends in the slow phase: a soft bell
    for p in PATS:
        for g in range(1, len(CUM[p])):
            j = CUM[p][g] - 1
            if j < NSLOW:
                reg(f"wt_b{p}{g}", lambda: (S.glass(1568.0, .9) * .22).astype(np.float32))
                ev.append((f"wt_b{p}{g}", pt[j] + .18))
    # the stream, in 0.5 s chunks so the effects bus can sync it
    fast = pt[NSLOW:]
    edges = np.arange(fast[0], fast[-1] + .5, .5)
    for k in range(len(edges) - 1):
        sel = fast[(fast >= edges[k]) & (fast < edges[k + 1])]
        if len(sel) == 0:
            continue
        sel = sel[:: max(1, len(sel) // 60)]
        reg(f"wt_s{k}", lambda sel=sel, k=k: _stream(list(sel), .5, 300 + k))
        ev.append((f"wt_s{k}", float(sel[0])))
    ht_done = pt[len(SEQ["HT"]) - 1]
    reg("wt_done", lambda: (S.glass(2093.0, 1.2) * .3).astype(np.float32))
    ev += [("wt_done", ht_done), ("wt_done", pt[NT - 1])]
    reg("wt_rise", lambda: (S.riser(1.2) * .14).astype(np.float32))
    ev.append(("wt_rise", T["simend"] - 1.2))
    reg("wt_pour", lambda: _whoosh(.7, .22, 200, 1800))
    ev.append(("wt_pour", T["lev"]))
    reg("wt_thud", lambda: (S.thud() * .8).astype(np.float32))
    reg("wt_shim", lambda: (S.glass(2349.0, 1.4) * .26).astype(np.float32))
    ev += [("wt_thud", T["six"]), ("wt_shim", T["six"] + .02), ("wt_thud", T["four"])]
    reg("wt_sink", lambda: _whoosh(.55, .2))
    ev.append(("wt_sink", T["sink"]))
    for p in PATS:
        pos = "start"
        for j, (tf, f) in enumerate(T["a3"][p]):
            reg(f"wt_a{p}{j}", lambda j=j, p=p: _ping(1320 + 90 * j, .26, 70 + j))
            ev.append((f"wt_a{p}{j}", tf))
            new = ("h" if f == "H" else "start") if pos == "start" else (("done" if f == p[1] else ("h" if f == "H" else "start")) if pos == "h" else "done")
            if pos == "h" and new == "start":
                reg("wt_chute", lambda: _glide(.7, 900, 240, .28))
                ev.append(("wt_chute", tf + .02))
            if new == "done":
                reg(f"wt_win{p}", lambda: (S.glass(1760.0, 1.4) * .3).astype(np.float32))
                ev.append((f"wt_win{p}", tf + .3))
            pos = new
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    last_hh = T["a3"]["HH"][-1][0]
    return max(tl[-1]["end"] + .4, last_hh + .9, T["cta"] + 2.0)


def stills(T, end):
    pt = ticks(T)
    return [0, .25, .9, pt[3] + .05, pt[7] + .1, T["fast0"] + .4, T["fast0"] + 1.4, pt[1984] + .1,
            T["simend"] - .05, T["lev"] + .35, T["lev"] + .75, T["six"] + .3, T["four"] + .3, T["sink"] + .25,
            T["board"] + .2, T["a3"]["HH"][2][0] + .1, T["a3"]["HH"][3][0] + .35, T["a3"]["HT"][1][0] + .2,
            T["a3"]["HT"][2][0] + .25, T["cta"] + .5, T["a3"]["HH"][-1][0] + .3, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q", "a3")},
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
                              dips=lambda T: [(T["six"] - .1, T["six"] + .7, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8221,
                              stills=stills, allow=("cnHH", "cnHT", "faHH", "faHT", "lvHH", "lvHT"))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
