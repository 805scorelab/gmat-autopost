"""805 Score Lab: The Penny That Doubles v97 (directive V9.7, Master Prompt V14.7). One production timeline.
v97 over v96: a payment state machine (A: previous completed day; B: the incoming payment, set apart, tagged and still
outside the balance; C: completed, the instant it joins); countable coin states are verified each frame; each day's
block wears its own patina (newest brightest) and a light wave runs across it as it lands; the penny's win is said
once (day 27), then the magnitude ("n times the million"); the day-30 coins are carried row by row into the stack;
a cleaner engraved background and re-engraved notes.
v96 over v95: an exact state machine for the HUD (completed day totals only change when a payment has fully landed;
day 27's partial value is labelled "running total"); the crossing headline fires from the model threshold; days 2-19
are filmed as a tilted 2.5D coin landscape instead of a flat grid; grouped tokens carry an explicit legend; the finale
compares the stack with Earth's radius drawn to the same scale; qualifications are set at a readable size.

Model (authoritative): day n pays 2^(n-1) cents; after n days the recipient holds 2^n - 1 cents (every payment kept).
Coin mosaic (kept from v94): holdings fill a 2^ceil(n/2) x 2^floor(n/2) grid of penny cells with one empty origin cell;
each day a sheet copying everything so far unfolds over its edge and one cent drops into its mirrored empty cell.
AREA REPRESENTS DOLLAR VALUE (not physical size): one cell = one cent for both the coins and the million. The million is
a field 8,192 cells wide and 100,000,000 / 8,192 = 12,207.03 cells tall (exactly $1,000,000 of area), so the copper
covers the million at the instant its value passes $1,000,000. When coins are too small to see, the mosaic shows grouped
coin tokens (each token a power-of-two block of cents; area still equals value) and the field shows grouped notes.
Day 27 arrives as a cascade; the counter is the copper area landed so far (8,192 x rows - 1 cents), so it reads
$1,000,000 when the front crosses the top of the million. Finale: the same mosaic folds back along its sheets (each fold
halves the area and doubles the thickness) and rises as a theoretical stack on an illustrated Earth: 152 km for the
million, 1,632 km for the pennies (1.52 mm per cent; heights to scale, widths enlarged), about a quarter of Earth's
mean radius (6,371 km). Studio only; not queued."""
import functools
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S, globe as GL  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import penny_art_v91 as A1  # noqa: E402
import penny_art_v94 as A  # noqa: E402

ID = "studio-v97-penny"


@functools.lru_cache(1)
def banknote_v97():
    """a re-engraved original 100 note (portrait): warm paper, fine intaglio line fields instead of flat fills, a
    rosette chain border, a guilloche medallion with slender numerals, microtext, a security thread; no real
    currency is imitated"""
    NW, NH = A.NW, A.NH
    rng = np.random.default_rng(97)
    paper = np.empty((NH, NW, 3), np.float32)
    paper[:] = (240, 232, 212)
    fib = cv2.GaussianBlur(rng.normal(0, 1, (NH, NW)).astype(np.float32), (0, 0), 1.2) * 4
    paper += fib[..., None]
    ink = np.array((30, 84, 66), np.float32)
    yy, xx = np.mgrid[0:NH, 0:NW].astype(np.float32)
    # intaglio field: two crossing families of hairlines, denser toward the edges
    l1 = np.clip(1 - np.abs(np.sin((xx * .9 + yy * .35 + 9 * np.sin(yy / 60)) * .5)) * 5, 0, 1)
    l2 = np.clip(1 - np.abs(np.sin((yy * .9 - xx * .3 + 7 * np.sin(xx / 45)) * .5)) * 5, 0, 1)
    m = 30
    inside = ((xx > m) & (xx < NW - m) & (yy > m) & (yy < NH - m)).astype(np.float32)
    dens = .35 + .4 * np.clip(np.maximum(np.abs(xx - NW / 2) / (NW / 2), np.abs(yy - NH / 2) / (NH / 2)), 0, 1)
    field = np.maximum(l1, l2 * .8) * dens * inside
    img = paper * (1 - field[..., None] * .7) + ink * field[..., None] * .7
    img = np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))
    E = (30, 84, 66)
    for o, w in ((m, 3), (m + 9, 1), (m + 26, 1)):
        cv2.rectangle(img, (o, o), (NW - o, NH - o), E, w, cv2.LINE_AA)
    for k in range(int((NW - 2 * m) / 22)):                 # rosette chain along the border
        for y in (m + 17, NH - m - 17):
            cv2.circle(img, (int(m + 11 + k * 22), y), 7, E, 1, cv2.LINE_AA)
    for k in range(int((NH - 2 * m) / 22)):
        for x in (m + 17, NW - m - 17):
            cv2.circle(img, (x, int(m + 11 + k * 22)), 7, E, 1, cv2.LINE_AA)
    cx, cy = NW / 2, NH * .47
    cv2.ellipse(img, (int(cx), int(cy)), (196, 236), 0, 0, 360, (240, 232, 212), -1, cv2.LINE_AA)
    A._rosette(img, cx, cy, 180, (70, 128, 104), n=40, k=7)
    A._rosette(img, cx, cy, 112, (40, 100, 80), n=30, k=5)
    cv2.ellipse(img, (int(cx), int(cy)), (196, 236), 0, 0, 360, E, 2, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy)), (186, 226), 0, 0, 360, E, 1, cv2.LINE_AA)
    cv2.circle(img, (int(cx), int(cy)), 70, (240, 232, 212), -1, cv2.LINE_AA)
    cv2.circle(img, (int(cx), int(cy)), 70, E, 1, cv2.LINE_AA)
    cv2.circle(img, (int(cx), int(cy)), 64, E, 1, cv2.LINE_AA)
    Ty.put(img, "100", cx, cy + 2, 60, 800, E, "mm")
    for (x, y) in ((122, 116), (NW - 122, NH - 120)):
        Ty.put(img, "100", x, y, 50, 800, E, "mm")
    Ty.put(img, "ONE HUNDRED", NW / 2, NH * .825, 34, 800, E, "mm")
    Ty.put(img, "805 SCORE LAB  " * 5, NW / 2, NH * .86, 11, 700, E, "mm")
    Ty.put(img, "SL 08050100", NW * .70, NH * .115, 20, 800, (150, 70, 46), "mm")
    Ty.put(img, "SL 08050100", NW * .30, NH * .895, 20, 800, (150, 70, 46), "mm")
    for y in range(m + 40, NH - m - 40, 14):                # security thread
        cv2.line(img, (int(NW * .2), y), (int(NW * .2), y + 7), (120, 110, 90), 2, cv2.LINE_AA)
    return img


A.banknote = banknote_v97
CENT_M, EARTH_KM = 0.00152, 6371.0
MILLION_C = 100_000_000
FW = 8192
FH = MILLION_C / FW                              # 12,207.03125 cells: area of the million = 100,000,000 cents
NCW, NCH = 80, 125                               # banknote illustration aspect, in cells (texture only)
TOK, TOKN = 44.0, 120.0                          # smallest coin token / note token on screen (px)
IVORY, GOLD, COPPER, NAVY, EMER = A.IVORY, A.GOLD, (234, 158, 94), A.NAVY, A.EMER
CY = 880
SITE = (14.0, 79.0)
TH_CU, TH_EM = 1.2, -1.4                         # stack positions on the globe (degrees from the top of the limb)
def pay(d):
    return 2 ** (d - 1) if d >= 1 else 0


def total(d):
    return 2 ** d - 1 if d > 0 else 0


def usd(c):
    return f"${c / 100:,.2f}"


def dims(n):
    """(W, H) of the mosaic after n days: 2^n cells, one of them the empty origin cell"""
    return 2 ** (n // 2), 2 ** ((n + 1) // 2)


def up(d):
    return d % 2 == 1                               # odd days unfold upward, even days to the right


def mirror_gap(d):
    W, H = dims(d - 1)
    return (0, 2 * H - 1) if up(d) else (2 * W - 1, 0)


assert [usd(total(1)), usd(total(10)), usd(total(20)), usd(total(26)), usd(total(27)), usd(total(30)), usd(pay(30))] == \
    ["$0.01", "$10.23", "$10,485.75", "$671,088.63", "$1,342,177.27", "$10,737,418.23", "$5,368,709.12"]


def fit(W, H):
    return min(960 / W, 860 / H, 300.0), W / 2, H / 2


def to_screen(cam, x, y):
    s, cx, cy = cam
    return 540 + (x - cx) * s, CY - (y - cy) * s


def grid(cam, x0, y0, x1, y1):
    """screen pixel grid for the cell rectangle, clipped to the frame; returns (X0, Y0, xs, ys) or None"""
    sx0, sy1 = to_screen(cam, x0, y0)
    sx1, sy0 = to_screen(cam, x1, y1)
    X0, Y0 = max(0, int(math.floor(sx0))), max(0, int(math.floor(sy0)))
    X1, Y1 = min(G.W, int(math.ceil(sx1)) + 1), min(G.H, int(math.ceil(sy1)) + 1)
    if X1 <= X0 or Y1 <= Y0:
        return None
    s, cx, cy = cam
    xs = cx + (np.arange(X0, X1, dtype=np.float32) + .5 - 540) / s
    ys = cy - (np.arange(Y0, Y1, dtype=np.float32) + .5 - CY) / s
    return X0, Y0, xs, ys


def field_frame(img, cam, col=IVORY, a=1.0, w=2):
    x0, y1 = to_screen(cam, 0, 0)
    x1, y0 = to_screen(cam, FW, FH)
    c = lambda v: int(max(-4000, min(6000, v)))
    ov = img.copy()
    cv2.rectangle(ov, (c(x0) - 5, c(y0) - 5), (c(x1) + 5, c(y1) + 5), col, w, cv2.LINE_AA)
    cv2.rectangle(ov, (c(x0) - 11, c(y0) - 11), (c(x1) + 11, c(y1) + 11), col, 1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)


def sprite_cells(buf_pm, buf_a, x0c, ytop, s, W0, W1, H0, H1, gaps):
    """large coins (s > 128 px): paste the per-cell sprites; buffer origin = cell (x0c, ytop) at its top-left"""
    c = int(round(s))
    for gy in range(int(H0), int(H1)):
        for gx in range(int(W0), int(W1)):
            if (gx, gy) in gaps:
                continue
            j, i = (-gy - 1) % 8, gx % 8
            sp = A.coin_sprite(c, j, i).astype(np.float32)
            px, py = int(round((gx - x0c) * s)), int(round((ytop - gy - 1) * s))
            hh, ww = buf_a.shape
            xa, ya, xb, yb = max(0, px), max(0, py), min(ww, px + c), min(hh, py + c)
            if xb <= xa or yb <= ya:
                continue
            spr = sp[ya - py:yb - py, xa - px:xb - px]
            al = spr[..., 3] / 255
            buf_pm[ya:yb, xa:xb] = buf_pm[ya:yb, xa:xb] * (1 - al[..., None]) + spr[..., :3] * al[..., None]
            buf_a[ya:yb, xa:xb] = al + buf_a[ya:yb, xa:xb] * (1 - al)


def comp(img, X0, Y0, pm, a, gain=1.0):
    h, w = a.shape
    roi = img[Y0:Y0 + h, X0:X0 + w].astype(np.float32)
    img[Y0:Y0 + h, X0:X0 + w] = np.clip(pm * gain + roi * (1 - a[..., None]), 0, 255).astype(np.uint8)


def seams(img, cam, W, H):
    """the recursive structure: the edges of every earlier sheet, strongest for the most recent folds"""
    s = cam[0]
    ov = img.copy()
    lines = []
    w, h, lev = W, H, 0
    while (w > 1 or h > 1) and lev < 5:
        if h >= w:
            h //= 2
            if h * s >= 14:
                lines += [((0, y), (W, y), lev) for y in range(h, H, h)]
        else:
            w //= 2
            if w * s >= 14:
                lines += [((x, 0), (x, H), lev) for x in range(w, W, w)]
        lev += 1
    for (p0, p1, lev) in sorted(lines, key=lambda l: -l[2]):
        a0, b0 = to_screen(cam, *p0)
        a1, b1 = to_screen(cam, *p1)
        c = lambda v: int(max(-4000, min(6000, v)))
        col = (250, 214, 150) if lev == 0 else (214, 160, 100)
        cv2.line(ov, (c(a0), c(b0)), (c(a1), c(b1)), col, 2 if lev == 0 else 1, cv2.LINE_AA)
    cv2.addWeighted(ov, .55, img, .45, 0, img)


def draw_sheet(img, cam, d, p, gaps_sheet):
    """day d's sheet (a copy of everything so far) unfolding over its hinge; p in [0,1]"""
    s = cam[0]
    Wp, Hp = dims(d - 1)
    if up(d):
        cx0, cy0, cx1, cy1 = 0, Hp, Wp, 2 * Hp
    else:
        cx0, cy0, cx1, cy1 = Wp, 0, 2 * Wp, Hp
    pw, ph = (cx1 - cx0) * s, (cy1 - cy0) * s
    r = min(1.0, 1400 / max(pw, ph))                        # render big sheets at reduced resolution
    bw, bh = max(2, int(math.ceil(pw * r))), max(2, int(math.ceil(ph * r)))
    sb = s * r
    if sb > 128:
        pm = np.zeros((bh, bw, 3), np.float32)
        a = np.zeros((bh, bw), np.float32)
        sprite_cells(pm, a, cx0, cy1, sb, cx0, cx1, cy0, cy1, gaps_sheet)
    else:
        xs = cx0 + (np.arange(bw, dtype=np.float32) + .5) / sb
        ys = cy1 - (np.arange(bh, dtype=np.float32) + .5) / sb
        xx, yy = np.meshgrid(xs, ys)
        pm, a = coins_at(xx, yy, max(sb, s), gaps_sheet)
    ang = math.pi * (1 - p)
    cs, sn = math.cos(ang), math.sin(ang)
    light = .72 + .38 * max(0.0, math.cos(ang - .5)) if cs >= 0 else .86 + .1 * sn
    if cs < 0:
        pm = pm * np.array((1.0, .95, .9), np.float32)
    rgba = np.dstack([np.clip(pm * light, 0, 255), a * 255]).astype(np.float32)
    X0s, Y1s = to_screen(cam, cx0, cy0)
    X1s, Y0s = to_screen(cam, cx1, cy1)
    widen = .2 * sn if cs >= 0 else .05 * sn
    if up(d):
        yh = Y1s
        yf = yh - ph * cs
        hw = (X1s - X0s) / 2 * (1 + widen)
        mx = (X0s + X1s) / 2
        dst = np.float32([[mx - hw, yf], [mx + hw, yf], [X1s, yh], [X0s, yh]])
        shadow = [(X0s, yh), (X1s, yh), (X1s, yh - ph if cs >= 0 else yh + ph), (X0s, yh - ph if cs >= 0 else yh + ph)]
    else:
        xh = X0s
        xf = xh + pw * cs
        hh = (Y1s - Y0s) / 2 * (1 + widen)
        my = (Y0s + Y1s) / 2
        dst = np.float32([[xh, Y0s], [xf, my - hh], [xf, my + hh], [xh, Y1s]])
        shadow = [(xh, Y0s), (xh + pw if cs >= 0 else xh - pw, Y0s), (xh + pw if cs >= 0 else xh - pw, Y1s), (xh, Y1s)]
    # contact shadow on whatever lies under the lifted sheet
    if sn > .02:
        ov = img.copy()
        G.poly(ov, shadow, (4, 8, 16))
        cv2.addWeighted(ov, .25 * sn, img, 1 - .25 * sn, 0, img)
    src = np.float32([[0, 0], [bw, 0], [bw, bh], [0, bh]])
    bx0, by0 = max(0, int(dst[:, 0].min()) - 2), max(0, int(dst[:, 1].min()) - 2)
    bx1, by1 = min(G.W, int(dst[:, 0].max()) + 3), min(G.H, int(dst[:, 1].max()) + 3)
    if bx1 <= bx0 or by1 <= by0 or abs(cs) < .004:
        return
    Mw = cv2.getPerspectiveTransform(src, dst - np.float32([bx0, by0]))
    out = cv2.warpPerspective(rgba, Mw, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR)
    comp(img, bx0, by0, out[..., :3], out[..., 3] / 255)
    # the sheet's leading edge catches the light
    ov = img.copy()
    G.line(ov, *((tuple(dst[0]), tuple(dst[1])) if up(d) else (tuple(dst[1]), tuple(dst[2]))), (255, 226, 170), 3)
    cv2.addWeighted(ov, .5 * sn, img, 1 - .5 * sn, 0, img)


def ghost(img, cam, a=1.0):
    s = cam[0]
    if s < 26 or a <= 0:
        return
    x, y = to_screen(cam, .5, .5)
    ov = img.copy()
    n = 28
    for k in range(n):
        if k % 2 == 0:
            cv2.ellipse(ov, (int(x), int(y)), (int(s * .44), int(s * .44)), 0, k * 360 / n, (k + 1) * 360 / n,
                        (226, 204, 160), max(1, int(s / 90)), cv2.LINE_AA)
    cv2.addWeighted(ov, .55 * a, img, 1 - .55 * a, 0, img)


def soft_halo(img, cx, cy, rx, ry, k=.55):
    x0, y0, x1, y1 = int(max(0, cx - rx * 2)), int(max(0, cy - ry * 2)), int(min(G.W, cx + rx * 2)), int(min(G.H, cy + ry * 2))
    if x1 <= x0 or y1 <= y0:
        return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) * 1.2) * k
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - m[..., None]) + np.array((6, 10, 20)) * m[..., None]).astype(np.uint8)


@functools.lru_cache(1)
def fan_blade():
    w = 236
    n = A.fan_note(w)
    h = n.shape[0]
    pad = 10
    out = np.zeros((h + pad, w + pad, 4), np.uint8)
    for k in range(4, 0, -1):                                 # bundle depth: paper edges behind the face note
        o = k * 2
        sh = int(220 - 18 * k)
        out[o:o + h, o:o + w, :3] = (sh, sh - 8, sh - 22)
        out[o:o + h, o:o + w, 3] = 255
        out[o + h - 1:o + h, o:o + w, :3] = 140
    out[:h, :w, :3] = n
    out[:h, :w, 3] = 255
    return out


@functools.lru_cache(4)
def stack_art(w, h, kind):
    """an illustrated theoretical stack: fine reeded coin edges, cylinder shading, gold seams where each of the last days
    began (the top half is day 30 alone)"""
    w, h = max(4, w), max(4, h)
    xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    shade = .55 + .55 * np.clip(1 - (xx + .35) ** 2, 0, 1) ** .7
    base = np.array((206, 120, 62) if kind == "cu" else (52, 128, 98), np.float32)
    ridge = 1 - .16 * (np.mod(yy, 3.0) < 1.0)
    img = base * (shade * ridge)[..., None]
    if kind == "cu":
        for k in range(1, 5):
            y = int(h * (1 - (2 ** (30 - k) - 1) / (2 ** 30 - 1)))
            img[max(0, y - 1):y + 1] = (250, 214, 150)
    return np.clip(img, 0, 255).astype(np.uint8)


def _coin(f0=2600, dur=.32, seed=0, gain=.5):
    rng = np.random.default_rng(seed)
    n = int(S.SR * dur)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for ratio, amp, dec in ((1.0, 1, 14), (1.52, .6, 18), (2.13, .45, 22), (2.79, .3, 28), (3.41, .2, 34)):
        x += (amp * np.sin(2 * np.pi * f0 * ratio * (1 + rng.uniform(-.01, .01)) * tt) * np.exp(-dec * tt)).astype(np.float32)
    click = rng.normal(0, 1, n).astype(np.float32) * np.exp(-tt * 500)
    return (x * .5 + click * .22) * gain


def _cluster(d):
    """day d's payment lands: more coins, lower body, brighter as the days go on"""
    rng = np.random.default_rng(100 + d)
    n = int(S.SR * .7)
    x = np.zeros(n, np.float32)
    k = min(1 + d // 2, 12)
    for i in range(k):
        c = _coin(rng.uniform(2300, 3900), .4, d * 31 + i, .32 if k > 1 else .55)
        o = int(rng.uniform(0, .035 + .006 * k) * S.SR)
        x[o:o + len(c)] += c[:n - o]
    tt = np.arange(n) / S.SR
    body = np.sin(2 * np.pi * (180 - 3 * d) * tt) * np.exp(-9 * tt) * (.15 + .012 * d)
    return x + body.astype(np.float32)


def _flip(dur, d):
    """a paper sheet unfolding: band-limited noise swept upward, louder for later (bigger) sheets"""
    n = int(S.SR * dur)
    rng = np.random.default_rng(d)
    tt = np.arange(n) / S.SR
    noise = rng.normal(0, 1, n).astype(np.float32)
    lo = S._bp(noise, 500, 2500)
    hi = S._bp(noise, 2500, 8000)
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    mixk = tt / dur
    return ((lo * (1 - mixk) + hi * mixk) * env * (.1 + .006 * d)).astype(np.float32)


def _low():
    n = int(S.SR * 1.6)
    tt = np.arange(n) / S.SR
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((55.0, 1), (65.4, .55), (82.4, .4)))
    return (x * np.exp(-1.8 * tt) * .38).astype(np.float32)


def _slam():
    n = int(S.SR * 3.6)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for f, a in ((130.8, 1), (196.0, .8), (261.6, .75), (329.6, .5), (392.0, .45), (523.3, .32), (659.3, .2)):
        x += (a * np.sin(2 * np.pi * f * tt) * np.exp(-.8 * tt)).astype(np.float32)
    x = x / np.abs(x).max() * .5
    th = np.sin(2 * np.pi * 52 * tt) * np.exp(-7 * tt) * .7
    rng = np.random.default_rng(3)
    sh = np.zeros(n, np.float32)
    for i in range(70):
        c = _coin(rng.uniform(2400, 4200), .3, i, .22)
        o = int(rng.uniform(0, 1.3) ** 1.5 * S.SR)
        sh[o:o + len(c)] += c[:n - o]
    return (x + th + sh * .5).astype(np.float32)


def _swell():
    n = int(S.SR * 3.6)
    tt = np.arange(n) / S.SR
    env = np.clip(tt / 1.6, 0, 1) ** 2 * np.exp(-np.clip(tt - 1.6, 0, None) * .9)
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((65.4, 1), (98.0, .6), (130.8, .45), (196.0, .3), (261.6, .2), (392.0, .12)))
    return (x * env / 2.6 * .7).astype(np.float32)
for _d in range(1, 31):
    _W, _H = dims(_d)
    assert _W * _H - 1 == total(_d) and (_W * _H) // 2 == pay(_d) == total(_d - 1) + 1     # sheet = copy + one cent
assert [usd(total(d)) for d in (1, 5, 10, 20, 26, 27, 28, 29, 30)] == ["$0.01", "$0.31", "$10.23", "$10,485.75",
    "$671,088.63", "$1,342,177.27", "$2,684,354.55", "$5,368,709.11", "$10,737,418.23"] and usd(pay(30)) == "$5,368,709.12"
assert FW * FH == MILLION_C and dims(26)[0] == FW and dims(26)[1] < FH <= dims(27)[1]       # covered only on day 27
assert total(26) < MILLION_C < total(27)
assert abs(MILLION_C * CENT_M - 152_000) < 1e-6 and abs(total(30) * CENT_M / 1000 - 1632.09) < .01
assert abs(total(20) / MILLION_C * 100 - 1.05) < .005 and abs(total(30) / MILLION_C - 10.74) < .005
assert abs(total(30) * CENT_M / 1000 / EARTH_KM - .256) < .001                              # about a quarter of R
H_MIL_KM, H_ALL_KM = MILLION_C * CENT_M / 1000, total(30) * CENT_M / 1000

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Each day pays double, and you keep every payment.",
                show="Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: about one percent of the million.",
                show="Day 20: about *1%* of the million."),
         R.Beat(say="Day twenty seven: it passes a million.", show="Day 27: it *passes a million.*"),
         R.Beat(say="Day thirty: over ten million.", show="Day 30: over *10 million.*"),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")
FOLDS = [.28, .24, .21, .18, .15, .13, .11, .1, .09, .08]          # days 30 .. 21 fold back


def ease_in(x):
    return x ** 1.7


# ---------------- timeline ----------------
def times(tl):
    q = [b["start"] for b in tl]
    T = dict(cta=q[5])
    L = {1: max(word_t(tl, 0, "penny") - .15, 1.5)}
    L[20] = q[2] - .02
    L[19] = L[20] - .8
    span, D0 = L[19] - L[1], .5
    lo, hi = .3, 1.2
    for _ in range(60):
        r = (lo + hi) / 2
        lo, hi = (r, hi) if D0 * (1 - r ** 18) / (1 - r) < span else (lo, r)
    for d in range(2, 19):
        L[d] = L[d - 1] + D0 * r ** (d - 2)
    C0 = q[3] - .05                                   # day 27 begins: the cascade
    C1 = C0 + 1.0
    L[27] = C0
    L[26] = C0 - .25
    L[21] = max(L[20] + .95, L[26] - 1.0)
    for d in range(22, 26):
        L[d] = L[21] + (L[26] - L[21]) * (d - 21) / 5
    L[30] = q[4] - .02
    L[28] = C1 + .55 * (L[30] - C1)
    L[29] = C1 + .8 * (L[30] - C1)
    T.update(L=L, C0=C0, C1=C1)
    for i in range(2001):                             # the instant the copper's value reaches $1,000,000
        tt = C0 + (C1 - C0) * i / 2000
        if front(tt, T) >= FH:
            T["X"] = tt
            break
    T["M0"] = L[30] + 1.0                             # day 30 holds: the final amount and its ratio
    T["F1"] = T["M0"] + .25
    T["R1"] = T["M0"] + .25 + 1.1 + .45
    T["P0"] = T["R1"] + .1
    T["km"] = T["R1"] - .1
    assert all(L[d] < L[d + 1] for d in range(1, 30)), L
    assert C1 < L[28] and L[26] < C0
    return T


def front(t, T):
    """day 27's cascade front, in cells (8,192 .. 16,384)"""
    k = float(np.clip((t - T["C0"]) / (T["C1"] - T["C0"]), 0, 1))
    return 8192 + 8192 * ease_in(k)


def pay_window(T, d):
    """the incoming interval of day d's payment (state B); it joins the balance at L[d] (state C)"""
    L = T["L"]
    D = L[d] - (T["C1"] if d == 28 else L[d - 1])
    F = .5 if d == 20 else min(.88 * D, .62 if d <= 10 else .5)
    return L[d] - F, L[d]


def day_shown(t, T):
    L = T["L"]
    return max([d for d in range(1, 31) if L[d] <= t], default=0)


def shown_cents(t, T):
    """the holdings the HUD shows: the model total, except during day 27's cascade, where it is the copper landed"""
    d = day_shown(t, T)
    if d == 27 and t < T["C1"]:
        return FW * int(front(t, T)) - 1
    return total(d)


# ---------------- camera ----------------
OFF = .45                                            # incoming payment set apart by 45% of its own size


def key(d):
    if d <= 9:                                       # room for the next incoming payment beside the balance
        W, H = dims(max(d, 1))
        return fit(W, H * (2 + OFF)) if up(d + 1) else fit(W * (2 + OFF), H)
    if d <= 19:
        return fit(*dims(max(d, 1)))
    if d <= 26:
        return fit(8192, FH)
    return fit(*dims(d))


def keyframes(T):
    L = T["L"]
    kf = [(L[d], key(d)) for d in range(1, 21)] + [(L[26], key(26)), (T["C1"], key(27)), (L[28], key(28)),
                                                   (L[29], key(29)), (L[30], key(30))]
    return kf


def camera(t, T):
    kf = T.setdefault("_kf", keyframes(T))
    if t >= T["M0"]:
        return key(30)
    if t <= kf[0][0]:
        s, cx, cy = kf[0][1]
    elif t >= kf[-1][0]:
        s, cx, cy = kf[-1][1]
    else:
        i = max(j for j in range(len(kf)) if kf[j][0] <= t)
        (t0, a), (t1, b) = kf[i], kf[i + 1]
        k = M.prog(t, t0, t1 - t0, M.CONTROL)
        s = math.exp(M.lerp(math.log(a[0]), math.log(b[0]), k))
        # move the origin corner (where the coins start) smoothly on screen, so a zoom never swings away from them
        oxa, oya = 540 - a[1] * a[0], CY + a[2] * a[0]
        oxb, oyb = 540 - b[1] * b[0], CY + b[2] * b[0]
        ox, oy = M.lerp(oxa, oxb, k), M.lerp(oya, oyb, k)
        cx, cy = (540 - ox) / s, (oy - CY) / s
    L = T["L"]
    if L[20] <= t < L[26]:
        k = M.prog(t, L[20], L[26] - L[20])
        s *= 1 + .06 * k
    if t > T.get("X", 1e9):
        s *= 1 + .06 * math.exp(-(t - T["X"]) * 6) * math.sin(min(1, (t - T["X"]) * 10) * math.pi / 2)
    return s, cx, cy


BASE_CU = (561.0, 1260.0)


def fold_cam(t, T):
    s, cx, cy = key(30)
    o0 = (540 - cx * s, CY + cy * s)                  # screen position of the origin cell at day 30
    k = M.prog(t, T["M0"], T["F1"] - T["M0"] + .1, M.CONTROL)
    ox, oy = M.lerp(o0[0], BASE_CU[0], k), M.lerp(o0[1], BASE_CU[1], k)
    return s, (540 - ox) / s, (oy - CY) / s


# ---------------- layers ----------------
@functools.lru_cache(1)
def table():
    """midnight navy security paper: fine engraved line families, soft vignette, printed grain"""
    lines = A._waves(512, 512, [(0, 30, 2.0, 3, 0.0), (0, 30, 2.0, 3, math.pi), (21, 0, 1.4, 2, .4)])
    tile = np.array(NAVY, np.float32) * 1.25 * (1 - lines[..., None] * .0) + np.array((40, 58, 92), np.float32) * lines[..., None] * .55
    tile = np.clip(np.array(NAVY, np.float32) * 1.3 * (1 - lines[..., None] * .55) + tile * 0 + np.array((44, 62, 98), np.float32) * lines[..., None] * .55, 0, 255)
    full = np.tile(tile, (4, 3, 1))[:G.H, :G.W]
    Y, X = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    v = 1 - .42 * (((X - 540) / 820) ** 2 + ((Y - 880) / 1250) ** 2)
    rose = np.zeros((G.H, G.W), np.float32)
    for j in range(48):                               # a faint engraved rosette behind the stage
        ph = 2 * math.pi * j / 48
        pts = [(540 + (520 + 60 * math.cos(9 * a + ph)) * math.cos(a), 900 + (520 + 60 * math.cos(9 * a + ph)) * math.sin(a))
               for a in np.linspace(0, 2 * math.pi, 400)]
        cv2.polylines(rose, [np.array(pts, np.int32)], True, 1.0, 1, cv2.LINE_AA)
    full = full * (1 - rose[..., None] * .25) + np.array((52, 96, 92), np.float32) * rose[..., None] * .25
    return np.clip(full * v[..., None], 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def fine_grain():
    rng = np.random.default_rng(9)
    g = cv2.GaussianBlur(rng.normal(0, 1, (G.H, G.W)).astype(np.float32), (0, 0), .6) * 4.5
    return g.astype(np.int16)[..., None]


def _note_layer(xx, yy, ncells):
    """banknote illustration tiled with one note per ncells x (ncells * 125 / 80) cells"""
    pyr = A.note_pyramid()
    return pyr, ncells


def draw_field(img, cam, alpha=1.0, wash=0.0):
    g = grid(cam, 0, 0, FW, FH)
    if g is None or alpha <= 0:
        return
    X0, Y0, xs, ys = g
    s = cam[0]
    xx, yy = np.meshgrid(xs, ys)
    pyr = A.note_pyramid()

    def layer(ncw):
        px = ncw * s
        lvl = 0
        while lvl + 1 < len(pyr) and pyr[lvl + 1].shape[1] >= px:
            lvl += 1
        tex = pyr[lvl]
        th, tw = tex.shape[:2]
        u = (np.mod(xx / ncw, 1) * tw).astype(np.float32)
        v = ((1 - np.mod(yy / (ncw * NCH / NCW), 1)) * th).astype(np.float32)
        return cv2.remap(tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    nw = NCW * s
    if nw >= TOKN:
        col = layer(NCW)
    else:                                              # grouped notes: each note token stands for more value
        uu = math.log2(TOKN / nw)
        m, f = math.floor(uu), uu - math.floor(uu)
        col = layer(NCW * 2 ** m) * (1 - f) + layer(NCW * 2 ** (m + 1)) * f
    wg = float(np.clip((nw - 900) / 900, 0, 1))
    if wg > 0:                                        # inside one giant note: log-periodic engraving
        gt = A.guilloche_tile()
        z = math.log2(s)
        f = z - math.floor(z)
        acc = 0
        for size, wt in ((380 * 2 ** f, 1 - f), (190 * 2 ** f, f)):
            gu = (np.mod(xx * s / size, 1) * gt.shape[1]).astype(np.float32)
            gv = (np.mod(-yy * s / size, 1) * gt.shape[0]).astype(np.float32)
            acc = acc + wt * cv2.remap(gt, gu, gv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        col = col * (1 - wg) + (acc * 1.12 + 6) * wg
    col = col * np.array((.78, .92, .86), np.float32)                     # deep emerald grade
    if wash > 0:
        col = col * (1 - wash) + np.array((40, 110, 84), np.float32) * wash
    edge = np.clip(np.minimum.reduce([xx * s, (FW - xx) * s, yy * s, (FH - yy) * s]) + .5, 0, 1) * alpha
    roi = img[Y0:Y0 + len(ys), X0:X0 + len(xs)].astype(np.float32)
    img[Y0:Y0 + len(ys), X0:X0 + len(xs)] = (col * edge[..., None] + roi * (1 - edge[..., None])).astype(np.uint8)


BED = np.array((112, 58, 30), np.float32)


def _coin_layer(xx, yy, n, px):
    """coin tokens: one coin per n x n block of cells, drawn px wide"""
    pyr = A.coin_pyramid()
    k = int(np.clip(math.floor(math.log2(128 / max(px, 1e-6))), 0, len(pyr) - 1))
    tile = pyr[k]
    c = tile.shape[0] / 8
    u = (np.mod(xx / n, 8) * c).astype(np.float32)
    v = (np.mod(-yy / n, 8) * c).astype(np.float32)
    smp = cv2.remap(tile, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return smp[..., :3], smp[..., 3] / 255


def coins_at(xx, yy, s, gaps):
    """premultiplied RGB and alpha of the mosaic at cell coordinates: real cents while they are big enough to see,
    then grouped coin tokens (never a flat surface)"""
    if s >= TOK:
        pm, a = _coin_layer(xx, yy, 1, s)
        fx, fy = np.floor(xx), np.floor(yy)
        for gx, gy in gaps:
            m = (fx == gx) & (fy == gy)
            if m.any():
                pm[m] = 0
                a[m] = 0
        return pm, a
    uu = math.log2(TOK / s)
    m, f = math.floor(uu), uu - math.floor(uu)
    p0, a0 = _coin_layer(xx, yy, 2 ** m, s * 2 ** m)
    p1, a1 = _coin_layer(xx, yy, 2 ** (m + 1), s * 2 ** (m + 1))
    pm = p0 * (1 - f) + p1 * f
    a = a0 * (1 - f) + a1 * f
    pm = pm + (1 - a)[..., None] * BED
    return pm, np.ones_like(a)


def draw_cells(img, cam, x0, y0, x1, y1, gaps=frozenset(), shimmer=None):
    s = cam[0]
    g = grid(cam, x0, y0, x1, y1)
    if g is None:
        return
    X0, Y0, xs, ys = g
    if s > 128:
        pm = np.zeros((len(ys), len(xs), 3), np.float32)
        a = np.zeros((len(ys), len(xs)), np.float32)
        x0c = cam[1] + (X0 - 540) / s
        ytop = cam[2] - (Y0 - CY) / s
        sprite_cells(pm, a, x0c, ytop, s, x0, x1, y0, y1, gaps)
    else:
        xx, yy = np.meshgrid(xs, ys)
        pm, a = coins_at(xx, yy, s, gaps)
        if shimmer is not None:
            pm = pm * shimmer(xx, yy)[..., None]
    comp(img, X0, Y0, pm, a)


def draw_mosaic(img, cam, W, H, gaps, shimmer=None):
    draw_cells(img, cam, 0, 0, W, H, gaps, shimmer)
    seams(img, cam, W, H)


def coins_count_ok():
    return True


# ---------------- opening: the million towers over one small penny ----------------
@functools.lru_cache(1)
def strap():
    w, h = 300, 70
    img = np.zeros((h, w, 3), np.uint8)
    img[:] = (236, 222, 184)
    for y in (6, h - 7):
        img[y:y + 2, :] = (176, 140, 70)
    Ty.put(img, "$1,000,000", w / 2, h / 2 + 1, 40, 900, (40, 70, 54), "mm")
    return np.dstack([img, np.full((h, w), 255, np.uint8)])


def opening(img, t, T):
    L1 = T["L"][1]
    e1 = M.prog(t, 0, .45, M.CONTROL)
    e2 = M.prog(t, 1.05, L1 - 1.05, M.CONTROL)
    if e2 < 1:
        blade = fan_blade()
        fa = 1 - e2 ** 1.4
        piv = (540, 1000 + 300 * e2 ** 1.4)
        for layer, (n, span, sc0, dy) in enumerate(((19, 84, 1.18, 0), (13, 62, .98, 40))):
            sc = sc0 * (1 - .45 * e2)
            bh = blade.shape[0] * sc
            for i in range(n):
                th = (-span + 2 * span * i / (n - 1)) * e1 * (1 - e2)
                r = math.radians(th)
                cx, cy = piv[0] + bh / 2 * math.sin(r), piv[1] + dy - bh / 2 * math.cos(r)
                G.over_center(img, blade, cx, cy, alpha=fa * (.82 if layer == 0 else 1), scale=sc, rot=-th)
        G.shadow(img, piv[0], piv[1] + 50, 200, 26, .55 * fa)
        G.over_center(img, strap(), piv[0], piv[1] + 10, alpha=fa * e1, scale=1 - .4 * e2)
    s1, cx1, cy1 = key(1)
    tx, ty = to_screen((s1, cx1, cy1), .5, 1.5)
    k = M.prog(t, .95, L1 - .95, M.CONTROL)
    toss = M.prog(t, .05, .9)
    lift = 110 * 4 * toss * (1 - toss)
    x = M.lerp(540, tx, k)
    y = M.lerp(1290 - lift, ty, k)
    Rr = M.lerp(46, s1 * .47, k ** 1.3)
    tilt = abs(math.cos(toss * 3 * math.pi))
    tilt = M.lerp(tilt, 1.0, M.prog(k, .4, .6))
    G.shadow(img, x, y + Rr * .95, Rr * .9, Rr * .2, .45)
    A1.coin_3d(img, x, y, Rr, max(.08, tilt), edge_px=max(2, Rr * .1 * (1 - tilt) + 2))
    oa = 1 - M.prog(t, 1.15, .3)
    if oa > 0:
        Ty.put(img, "$1 million now.", 540, 200, 86, 900, A.GOLD, "mm", oa, tag="o1")
        Ty.put(img, "Or a penny that doubles", 540, 290, 46, 850, IVORY, "mm", oa, tag="o2")
        Ty.put(img, "daily for 30 days?", 540, 350, 46, 850, IVORY, "mm", oa, tag="o3")
        Ty.put(img, "You keep every payment.", 540, 1400, 34, 800, (214, 226, 218), "mm", oa, tag="o4")


# ---------------- the Earth ----------------
_TEX = None


def tex():
    """the studio's stylised Earth, re-inked: natural coastlines (domain warp), quiet relief, muted emerald and sand
    land, deep navy-teal oceans with a pale shelf, ivory coast ink, a faint graticule, illustrated cloud banks"""
    global _TEX
    if _TEX is None:
        rgb, ocean, clouds = GL.earth_texture()
        Hh, Ww = ocean.shape
        yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
        wx = (GL._noise(Ww, Hh, 90, 41, 3) - .5) * 26 + (GL._noise(Ww, Hh, 400, 42, 2) - .5) * 7
        wy = (GL._noise(Ww, Hh, 90, 43, 3) - .5) * 26 + (GL._noise(Ww, Hh, 400, 44, 2) - .5) * 7
        mx, my = xx + wx, np.clip(yy + wy, 0, Hh - 1)
        rgb = cv2.remap(rgb, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        ocean = cv2.remap(ocean, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        land = np.clip(1 - ocean, 0, 1)[..., None]
        out = rgb.astype(np.float32)
        lum = out.mean(-1, keepdims=True)
        dry = np.clip((out[..., 0:1] - out[..., 1:2] + 30) / 50, 0, 1)
        landc = np.array((46, 92, 70), np.float32) * (1 - dry) + np.array((176, 156, 116), np.float32) * dry
        landc = landc * (.8 + .4 * (lum / 200))
        h = GL._noise(Ww, Hh, 220, 21, 5)
        relief = np.clip(1 + 2.6 * (h - np.roll(np.roll(h, 2, 0), 2, 1)), .85, 1.15)[..., None]
        ice = (lum > 225).astype(np.float32)
        landc = landc * (1 - ice) + np.array((228, 230, 222), np.float32) * ice
        oc = np.array((10, 34, 52), np.float32) * (0.9 + 0.2 * GL._noise(Ww, Hh, 16, 3)[..., None])
        shelf = cv2.GaussianBlur(land[..., 0], (0, 0), 6)[..., None] * (1 - land)
        oc = oc * (1 - shelf * .6) + np.array((40, 110, 118), np.float32) * shelf * .6
        out = oc * (1 - land) + landc * relief * land
        edge = cv2.morphologyEx((land[..., 0] > .5).astype(np.uint8) * 255, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        edge = cv2.GaussianBlur(edge.astype(np.float32) / 255, (0, 0), .7)[..., None]
        out = out * (1 - edge * .5) + np.array((232, 224, 196), np.float32) * edge * .5
        gr = np.zeros((Hh, Ww), np.float32)
        for lon in range(-180, 180, 15):
            x = int((lon + 180) / 360 * Ww)
            gr[:, max(0, x - 1):x + 1] = 1
        for lat in range(-75, 90, 15):
            y = int((90 - lat) / 180 * Hh)
            gr[max(0, y - 1):y + 1, :] = 1
        out = out * (1 - gr[..., None] * .07) + 220 * gr[..., None] * .07
        cl = GL._noise(Ww, Hh, 22, 9, 6)
        band = .55 + .45 * np.cos(np.radians(np.linspace(90, -90, Hh))[:, None] * 6) ** 2
        clouds = (np.clip((cl * band - .5) * 6, 0, 1) ** 1.2 * .62).astype(np.float32)
        _TEX = (np.clip(out, 0, 255).astype(np.uint8), ocean.astype(np.float32), clouds)
    return _TEX


def draw_earth(img, cx, cy, Rp, t, alpha, light):
    ov = img.copy()
    for dr, col, wd in ((Rp * .018 + 30, (30, 90, 130), 22), (Rp * .01 + 14, (80, 170, 200), 9), (4, (210, 236, 236), 3)):
        cv2.circle(ov, (int(cx), int(cy)), int(Rp + dr), col, int(wd), cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 7)
    cv2.addWeighted(ov, .7 * alpha, img, 1 - .7 * alpha, 0, img)
    GL.render(img, cx, cy, Rp, SITE[0] + .9 * t, SITE[1] - 90 + 4, tex(), light=light, atmos=(110, 180, 210),
              atmos_k=1.3, cloud_lon=t * 2.5, night=.06, alpha=alpha, spec=.35)


def draw_stack(img, xc, base, w, h, kind, cap=True, sweep=None):
    if h < 1:
        return
    H_ = int(max(4, h))
    art = stack_art(int(max(4, w)), H_, kind)
    X0, Y0 = int(xc - art.shape[1] / 2), int(base - H_)
    xa, ya, xb, yb = max(0, X0), max(0, Y0), min(G.W, X0 + art.shape[1]), min(G.H, Y0 + H_)
    if xb > xa and yb > ya:
        img[ya:yb, xa:xb] = art[ya - Y0:yb - Y0, xa - X0:xb - X0]
    if cap and w >= 10:
        face = A1.cent_face()
        c = cv2.resize(face, (int(w), max(2, int(w * .3))), interpolation=cv2.INTER_AREA)
        G.over_center(img, c, xc, base - H_)
    if sweep is not None and kind == "cu":
        yy = base - sweep * H_
        ov = img.copy()
        G.line(ov, (X0 + 2, yy), (X0 + art.shape[1] - 2, yy), (255, 232, 190), 3)
        cv2.addWeighted(ov, .5, img, .5, 0, img)


def earth_view(t, T):
    """(cx, cy, R, ppkm, light): the Earth rises under the folding mosaic, holds while the stacks grow, then the
    camera withdraws to the whole planet while the sunlight moves across it"""
    e = M.prog(t, T["M0"] + .5, 1.3, M.CONTROL)
    k = M.prog(t, T["P0"], max(.6, T["end"] - .35 - T["P0"]), M.CONTROL)
    Rp = math.exp(M.lerp(math.log(2900), math.log(420), k))
    top = M.lerp(1260, 570, k) + (1 - e) * 760
    li = np.array(M.lerp(np.array((-.75, -.35, .45)), np.array((-.35, -.55, .76)), k))
    return 540.0, top + Rp, Rp, Rp / EARTH_KM, tuple(li), e


def stack_bases(cx, cy, Rp):
    out = {}
    for kind, th in (("cu", TH_CU), ("em", TH_EM)):
        r = math.radians(th)
        out[kind] = (cx + Rp * math.sin(r), cy - Rp * math.cos(r))
    return out


# ---------------- frame ----------------
def frame(t, T, tl, end):
    L = T["L"]
    d = day_shown(t, T)
    img = table().copy()
    cam = camera(t, T)
    s = cam[0]
    X = T["X"]
    if t < T["M0"]:
        fa = M.prog(t, 1.05, L[1] - 1.05 + .1) if t < L[1] + .2 else 1.0
        crossed = t >= X
        draw_field(img, cam, fa, wash=.45)
        if fa > 0 and not crossed:
            field_frame(img, cam, IVORY, fa)
        if 20 <= d and t < X:                        # the million's name, inside its top: the cascade covers it
            la = M.prog(t, L[20], .3)
            x, y = to_screen(cam, FW / 2, FH * .88)
            Ty.put(img, "$1,000,000", x, y, 64, 900, IVORY, "mm", la, tag="fname")
            soft_halo(img, x, y + 26, 230, 70, .55 * la)
            Ty.put(img, "area = dollar value", x, y + 56, 32, 900, (232, 244, 236), "mm", la, tag="fsub")
        # ---- the mosaic: completed balance (state A/C) and the incoming payment (state B)
        cas = T["C0"] <= t < T["C1"]
        frame.coins = None
        if cas:
            draw_mosaic(img, cam, *dims(26), {(0, 0)}, shade_fn(t, T, 26))
            cascade(img, cam, t, T)
        else:
            dl = d
            W, H = dims(dl)
            if t >= L[1]:
                draw_mosaic(img, cam, W, H, {(0, 0)}, shade_fn(t, T, dl))
            nd = dl + 1 if 1 <= dl < 30 else None
            inc = nd is not None and nd != 27 and pay_window(T, nd)[0] <= t < L[nd]
            settled = W * H - 1 if t >= L[1] else 0
            frame.coins = (settled, total(dl), pay(nd) if inc else 0)
            if inc:
                incoming(img, cam, t, T, nd)
        if t >= L[1]:
            ghost(img, cam, 1 - M.prog(t, L[4], .5))
        if crossed:                                          # the million stays visible as a reference
            ra = M.prog(t, X, .35)
            million_ref(img, cam, ra, t >= L[28] - .3)
        crossing(img, cam, t, T)
        day20(img, cam, t, T)
        if t < L[1] + .1:
            opening(img, t, T)
    else:
        finale(img, t, T)
    tag = frame.__dict__.pop("tag", None)
    if t < T["M0"]:
        tk = tilt_k(t, T)
        if tk > 0:
            tilt(img, tk)
            if tag:
                pt = cv2.perspectiveTransform(np.float32([[[tag[1], tag[2]]]]), tilt_matrix(tk))[0, 0]
                tag = (tag[0], pt[0], pt[1], tag[3])
    hud(img, t, T, d)
    if tag:                                           # the incoming payment's own label, beside it, below the HUD
        txt, tx, ty, ta = tag
        ty = float(np.clip(ty, 520, 1330))
        soft_halo(img, tx, ty, 150, 34, .7 * ta)
        Ty.put(img, txt, tx, ty, 34, 900, (255, 226, 176), "mm", ta, tag="inc")
    Ty.cta_block(img, CTA, 1450, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=40, px2=60, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1462, ink=IVORY, accent=GOLD, px=38, maxw=880)
        cap.hide = [(T["cta"] - .08, end + 1), (0, L[1] + .35)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1600, 26, 700, (176, 190, 200), "mm")
    img[:] = np.clip(img.astype(np.int16) + fine_grain(), 0, 255).astype(np.uint8)
    frame.state = (shown_cents(t, T), frame.__dict__.get("coins", None))
    return img


def shade_fn(t, T, dl):
    """each day's block wears its own patina (the newest is the brightest; it is always half of everything), and a
    light wave crosses the newest block as it lands"""
    sa = shimmer_after(t, T)
    Wp, Hp = dims(max(dl - 1, 0))
    wk = (t - T["L"][dl]) / .5 if dl >= 2 else 9

    def f(xx, yy):
        fx, fy = np.floor(xx), np.floor(yy)
        a = np.where(fx >= 1, np.floor(np.log2(np.maximum(fx, 1))) + 1, 0)
        b = np.where(fy >= 1, np.floor(np.log2(np.maximum(fy, 1))) + 1, 0)
        age = np.clip(dl - np.maximum(2 * a, 2 * b - 1), 0, 6)
        g = 1.04 - .055 * age
        if 0 <= wk < 1:
            dist = (yy - Hp) / Hp if up(dl) else (xx - Wp) / max(Wp, 1)
            g = g + .3 * np.exp(-((dist - wk * 1.25) / .16) ** 2) * (dist >= 0)
        if sa is not None:
            g = g * sa(xx, yy)
        return g
    return f


def incoming(img, cam, t, T, nd):
    """state B: day nd's payment is assembled apart from the balance, tagged, then joins it at L[nd]"""
    b0, b1 = pay_window(T, nd)
    p = (t - b0) / (b1 - b0)
    s = cam[0]
    if nd > 10:                                       # too many coins to count: the payment unfolds as one sheet
        draw_sheet(img, cam, nd, M.prog(t, b0, b1 - b0, M.NATURAL), set())
        return
    Wp, Hp = dims(nd - 1)
    rect = (0, Hp, Wp, 2 * Hp) if up(nd) else (Wp, 0, 2 * Wp, Hp)
    a = M.prog(p, 0, .22, M.CONTROL)
    kd = M.prog(p, .22, .3, (.5, 0, 1, .5))
    m = M.prog(p, .62, .38, M.CONTROL)
    ox, oy = (0, OFF * Hp * (1 - m)) if up(nd) else (OFF * Wp * (1 - m), 0)
    cam2 = (s, cam[1] - ox, cam[2] - oy)
    mg = mirror_gap(nd)
    tmp = img.copy()
    x0, y1 = to_screen(cam2, rect[0], rect[1])
    x1, y0 = to_screen(cam2, rect[2], rect[3])
    pad = max(6, s * .08)
    G.rrect(tmp, (x0 - pad, y0 - pad, x1 + pad, y1 + pad), int(pad * 1.5), (60, 46, 26))
    cv2.rectangle(tmp, (int(x0 - pad), int(y0 - pad)), (int(x1 + pad), int(y1 + pad)), (240, 200, 130), 2, cv2.LINE_AA)
    draw_cells(tmp, cam2, *rect, {mg} if kd < 1 else set())
    cv2.addWeighted(tmp, a, img, 1 - a, 0, img)
    if 0 < kd < 1:                                    # the one new cent completes the copy
        x, y = to_screen(cam2, mg[0] + .5, mg[1] + .5)
        c = int(round(s * M.lerp(1.7, 1.0, kd)))
        if c >= 4:
            sp = A.coin_sprite(min(c, 256), (-mg[1] - 1) % 8, mg[0] % 8)
            G.shadow(img, x + 8 * (1 - kd), y + 12 * (1 - kd), c * .45, c * .45, .35 * kd)
            G.over_center(img, sp, x - 4 * (1 - kd), y - 40 * (1 - kd), scale=c / sp.shape[0])
    ta = a * (1 - M.prog(p, .85, .15))
    if ta > 0:
        tx, ty = (x0 + x1) / 2, y0 - pad - 30
        if not up(nd):
            tx, ty = (x0 + x1) / 2, y0 - pad - 30
        frame.tag = (f"+{pay(nd):,} {'penny' if pay(nd) == 1 else 'pennies'}", tx, (y0 + y1) / 2, ta)


def tilt_k(t, T):
    """days 2-19 are filmed as a tilted coin landscape; the camera rises overhead for the day-20 comparison"""
    L = T["L"]
    return M.prog(t, L[2], L[4] - L[2], M.CONTROL) * (1 - M.prog(t, L[18], L[20] - .1 - L[18], M.CONTROL))


@functools.lru_cache(1)
def _haze():
    y = np.arange(G.H, dtype=np.float32)
    return np.clip(1 - y / 1000, 0, 1)[:, None, None]


def tilt_matrix(k):
    src = np.float32([[0, 0], [G.W, 0], [G.W, G.H], [0, G.H]])
    tw, bw, top, bot = 1 - .4 * k, 1 + .5 * k, 380 * k, G.H + 580 * k
    dst = np.float32([[540 - 540 * tw, top], [540 + 540 * tw, top], [540 + 540 * bw, bot], [540 - 540 * bw, bot]])
    return cv2.getPerspectiveTransform(src, dst)


def tilt(img, k):
    Mw = tilt_matrix(k)
    base = table().copy()
    cv2.warpPerspective(img, Mw, (G.W, G.H), dst=base, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    h = _haze() * (.45 * k)
    img[:] = (base * (1 - h) + np.array((10, 18, 34), np.float32) * h).astype(np.uint8)


def shimmer_after(t, T):
    """after the crossing, a bright wave runs down through the copper (the coins catching light)"""
    X = T["X"]
    if not (X <= t < X + 1.0):
        return None
    y0 = FH - (t - X) * 16000

    def f(xx, yy):
        return 1 + .35 * np.exp(-((yy - y0) / 900) ** 2)
    return f


def cascade(img, cam, t, T):
    """day 27: the payment pours in from above, row after row of flipping cents; the counter is the area landed"""
    s = cam[0]
    yf = front(t, T)
    draw_cells(img, cam, 0, 8192, FW, yf)
    x0, yb = to_screen(cam, 0, yf)
    x1, _ = to_screen(cam, FW, yf)
    tk = 46
    # shadow of the falling coins on the notes ahead of the front
    ov = img.copy()
    G.poly(ov, [(x0, yb), (x1, yb), (x1, yb - tk * 3.5), (x0, yb - tk * 3.5)], (4, 10, 14))
    cv2.addWeighted(ov, .35, img, .65, 0, img)
    rng = np.random.default_rng(int(t * 30))
    n = int((x1 - x0) / tk) + 1
    for j in range(3, -1, -1):
        for i in range(n):
            h = ((i * 7919 + j * 104729) % 1000) / 1000
            ph = (t * 6 + h) % 1
            fall = (1 - ph) * tk * 1.2
            cx = x0 + (i + .5) * (x1 - x0) / n
            cy = yb - (j + .5) * tk * .9 - fall
            sq = abs(math.cos(math.pi * (j * .35 + ph * .8)))
            c = int(tk * .96)
            sp = A.coin_sprite(64, (i + j) % 8, (i * 3 + j) % 8)
            spr = cv2.resize(sp, (c, max(2, int(c * max(.12, sq)))), interpolation=cv2.INTER_AREA)
            G.over_center(img, spr, cx, cy, alpha=1 - j * .2)
    ov = img.copy()
    G.line(ov, (x0, yb), (x1, yb), (255, 226, 170), 4)
    cv2.addWeighted(ov, .7, img, .3, 0, img)


def million_ref(img, cam, a, washed):
    """after day 27 the million remains on screen: its outline and a green veil over the copper that now covers it"""
    x0, y1 = to_screen(cam, 0, 0)
    x1, y0 = to_screen(cam, FW, FH)
    ov = img.copy()
    cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), (40, 120, 90), -1)
    cv2.addWeighted(ov, .42 * a, img, 1 - .42 * a, 0, img)
    for k in range(0, int(x1 - x0), 22):
        G.line(img, (x0 + k, y0), (min(x1, x0 + k + 12), y0), IVORY, 3)
    for k in range(0, int(y1 - y0), 22):
        G.line(img, (x1, y0 + k), (x1, min(y1, y0 + k + 12)), IVORY, 3)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    px = int(np.clip((x1 - x0) / 8, 26, 56))
    Ty.put(img, "$1,000,000", x, y, px, 900, IVORY, "mm", a, tag="mref")


def crossing(img, cam, t, T):
    """the moment the running total passes $1,000,000 (front at the top of the million): the million's border flashes
    and the copper takes a brief light; the headline lives in the HUD, not over the comparison"""
    X = T["X"]
    k = M.prog(t, X, .9)
    if 0 < k < 1:
        x0, y1 = to_screen(cam, 0, 0)
        x1, y0 = to_screen(cam, FW, FH)
        ov = img.copy()
        cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), (255, 240, 200), 6, cv2.LINE_AA)
        cv2.addWeighted(ov, (1 - k) ** 1.5, img, 1 - (1 - k) ** 1.5, 0, img)
        img[:] = cv2.add(img, np.full_like(img, int(50 * (1 - k) ** 4)))


def day20(img, cam, t, T):
    L = T["L"]
    a = M.prog(t, L[20] + .05, .3) * (1 - M.prog(t, L[21] - .05, .25))
    if a <= 0:
        return
    x, y = to_screen(cam, 1024, 1024)
    x0, y1 = to_screen(cam, 0, 0)
    # a pulse ring marks how small the copper corner is
    r = 20 + 60 * ((t - L[20]) * 1.4 % 1)
    ov = img.copy()
    cv2.circle(ov, (int((x0 + x) / 2), int((y1 + y) / 2)), int(r), (255, 214, 170), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, a * (1 - ((t - L[20]) * 1.4 % 1)), img, 1 - a * (1 - ((t - L[20]) * 1.4 % 1)), 0, img)
    ov = img.copy()
    G.line(ov, (x + 6, y + 4), (x + 60, y - 50), IVORY, 2)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)
    soft_halo(img, x + 190, y - 82, 190, 64, .55 * a)
    Ty.put(img, "1.05%", x + 66, y - 94, 56, 900, (255, 214, 170), "lm", a, tag="p20")
    Ty.put(img, "of the million", x + 66, y - 46, 28, 800, IVORY, "lm", a, tag="p20b")


def hud(img, t, T, d):
    L = T["L"]
    if d < 1:
        return
    band = getattr(hud, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        hud.band = band = ((np.clip(1 - np.abs(yy_ - 290) / 250, 0, 1) ** .6 * .8)[:, None, None],
                           (np.clip(1 - np.abs(yy_ - 1490) / 170, 0, 1) ** .8 * .55)[:, None, None])
    ba = M.prog(t, L[1] - .15, .3)
    img[:] = (img * (1 - band[0] * ba) * (1 - band[1] * ba)).astype(np.uint8)
    k = M.prog(t, T["M0"], .9, M.CONTROL)
    cas = d == 27 and t < T["C1"]
    cents = shown_cents(t, T)
    X = T["X"]
    win = X <= t < min(T["C1"] + .75, T["L"][28] - .05)
    nd = d + 1 if 1 <= d < 30 else None
    inc = nd is not None and nd != 27 and pay_window(T, nd)[0] <= t < T["L"][nd]
    if k < .5:
        Ty.put(img, f"DAY {d}" if win else f"Day {d}", 540, 206, 80 if win else 76, 900, GOLD if win else IVORY, "mm",
               1 - 2 * k, tag="day")
        if win:
            wa = M.prog(t, X, .15)
            sc = 1 + .18 * (1 - M.prog(t, X, .45, M.CONTROL))
            Ty.put(img, "THE PENNY WINS.", 540, 392, int(56 * sc), 900, IVORY, "mm", wa, tag="win")
        elif d >= 28 and not cas:
            Ty.put(img, f"{total(d) / MILLION_C:.2f} times the million", 540, 384, 40, 900, (255, 220, 160), "mm",
                   (1 - 2 * k) * M.prog(t, T["L"][d], .2), tag="ratio")
        elif inc:
            Ty.put(img, f"incoming +{usd(pay(nd))}", 540, 372, 30, 900, (255, 214, 160), "mm", 1 - 2 * k, tag="today")
        else:
            Ty.put(img, f"today +{usd(pay(d))}", 540, 392 if cas else 372, 30, 800, COPPER, "mm", 1 - 2 * k, tag="today")
    if k > .5:
        Ty.put(img, "after 30 days", 540, 196, 34, 800, IVORY, "mm", 2 * k - 1, tag="aft")
    k2 = M.prog(k, .5, .5)
    if cas:                                              # a payment in progress: a labelled running total
        Ty.put(img, "running total", 540, 276, 26, 800, COPPER, "mm", tag="run")
        Ty.put(img, usd(cents), 540, 334, 50, 900, (255, 214, 160) if cents >= MILLION_C else (236, 186, 130), "mm", tag="tot")
    else:
        pop = 1.0
        for dd in (27, 30):
            t0 = T["C1"] if dd == 27 else T["L"][30]
            if t0 <= t < t0 + .45:
                pop = 1 + .14 * (1 - M.prog(t, t0, .45, M.CONTROL))
        Ty.put(img, usd(cents), 540, M.lerp(312, 274, k2), int(M.lerp(54, 92, k2) * pop), 900,
               (255, 230, 150) if cents >= MILLION_C else GOLD, "mm", tag="tot")
    if k > 0:
        ra = M.prog(k, .5, .3) * (1 - M.prog(t, T["M0"] + .35, .2))
        Ty.put(img, f"{total(30) / MILLION_C:.2f} times the million", 540, 374, 40, 900, (255, 220, 160), "mm", ra, tag="ratio2")
        sa = M.prog(t, T["M0"] + .6, .25) * (1 - M.prog(t, T["R1"] - .3, .25))
        Ty.put(img, f"the same {total(30):,} pennies", 540, 360, 32, 800, COPPER, "mm", sa, tag="same")
        qa = M.prog(t, T["R1"] - .05, .35)
        Ty.put(img, "Theoretical stacks: 1.52 mm per penny.", 540, 350, 30, 800, (206, 216, 228), "mm", qa, tag="fq1")
        Ty.put(img, "Heights to scale, widths exaggerated.", 540, 392, 30, 800, (206, 216, 228), "mm", qa, tag="fq2")
    leg = legend(t, T, d)
    if leg and not win and not cas and k == 0 and d < 28:
        soft_halo(img, 540, 430, 260, 26, .6)
        Ty.put(img, leg, 540, 430, 28, 800, (236, 214, 178), "mm", tag="leg")


def legend(t, T, d):
    """grouped tokens are labelled: one drawn coin = n x n pennies (area still equals value)"""
    L = T["L"]
    if t < L[1] or (L[20] - .1 < t < L[21]) or t >= T["M0"]:
        return None
    s = camera(t, T)[0]
    if s >= TOK:
        return None
    uu = math.log2(TOK / s)
    m = math.floor(uu) + (1 if uu - math.floor(uu) > .5 else 0)
    n = (2 ** m) ** 2
    return f"each coin drawn = {n:,} pennies" if n > 1 else None


NSTRIP, NSTRIP_EM = 24, 4


def strip_time(T, i, n, kind):
    """when strip i (0 = bottom row) leaves; the million's rows go first, the copper rows accelerate"""
    if kind == "em":
        return T["M0"] + .05 + .12 * i
    return T["M0"] + .25 + 1.1 * (i / (n - 1)) ** 1.6


def make_snap(T):
    """the day-30 picture, without and with the million's veil, and both screen rectangles"""
    cam = key(30)
    W, H = dims(30)
    pic_cu = table().copy()
    draw_mosaic(pic_cu, cam, W, H, {(0, 0)}, shade_fn(T["M0"], T, 30))
    pic_em = pic_cu.copy()
    million_ref(pic_em, cam, 1.0, True)
    x0, y1 = to_screen(cam, 0, 0)
    x1, y0 = to_screen(cam, W, H)
    fx1, fy0 = to_screen(cam, FW, FH)
    return dict(cu=pic_cu, em=pic_em, r_cu=(x0, y0, x1, y1), r_em=(x0, fy0, fx1, y1))


def finale(img, t, T):
    """the same coins are carried, row after row, into one theoretical stack standing on the Earth; then the whole
    planet comes into view with its radius drawn to the same scale"""
    cx, cy, Rp, ppkm, light, e = earth_view(t, T)
    snap = T.get("_snap")
    if snap is None:
        snap = T["_snap"] = make_snap(T)
    dark = np.zeros_like(img)
    dark[:] = (3, 7, 16)
    st = getattr(finale, "stars", None)
    if st is None:
        finale.stars = st = G.stars(260, 11)
    G.draw_stars(dark, st, t)
    cv2.addWeighted(dark, e, img, 1 - e, 0, img)
    if e > 0:
        draw_earth(img, cx, cy, Rp, t, e, light)
    bases = stack_bases(cx, cy, Rp)
    kz = M.prog(t, T["P0"], max(.6, T["end"] - .35 - T["P0"]), M.CONTROL)
    wcu, wem = M.lerp(76, 24, kz), M.lerp(56, 18, kz)
    hcu, hem = H_ALL_KM * ppkm, H_MIL_KM * ppkm
    done = t >= T["R1"]
    if not done:
        for kind, n, pic, (rx0, ry0, rx1, ry1), (bx, by), w, h in (
                ("cu", NSTRIP, snap["cu"], snap["r_cu"], bases["cu"], wcu, hcu),
                ("em", NSTRIP_EM, snap["em"], snap["r_em"], bases["em"], wem, hem)):
            by = 1260.0
            art = stack_art(int(w), int(max(4, h)), kind)
            for i in range(n):
                sy1 = ry1 - (ry1 - ry0) * i / n
                sy0 = ry1 - (ry1 - ry0) * (i + 1) / n
                td = strip_time(T, i, n, kind)
                k = M.prog(t, td, .45, M.CONTROL)
                ty1 = by - h * i / n
                ty0 = by - h * (i + 1) / n
                if k >= 1:                            # joined the stack: a band of coin edges
                    a0 = int(art.shape[0] * (1 - (i + 1) / n))
                    a1 = int(art.shape[0] * (1 - i / n))
                    band = art[a0:max(a0 + 1, a1)]
                    X0, Y0 = int(bx - band.shape[1] / 2), int(ty0)
                    hh = max(1, int(ty1) - Y0)
                    band = cv2.resize(band, (band.shape[1], hh), interpolation=cv2.INTER_AREA)
                    ya, yb = max(0, Y0), min(G.H, Y0 + hh)
                    if yb > ya:
                        img[ya:yb, X0:X0 + band.shape[1]] = band[ya - Y0:yb - Y0]
                    continue
                strip = pic[max(0, int(sy0)):max(int(sy0) + 1, int(sy1)), max(0, int(rx0)):int(rx1)]
                if strip.size == 0:
                    continue
                lift = 120 * math.sin(math.pi * k)
                X0 = M.lerp(rx0, bx - w / 2, k)
                X1 = M.lerp(rx1, bx + w / 2, k)
                Y0 = M.lerp(sy0, ty0, k) - lift
                Y1 = M.lerp(sy1, ty1, k) - lift
                ww, hh = int(max(2, X1 - X0)), int(max(1, Y1 - Y0))
                spr = cv2.resize(strip, (ww, hh), interpolation=cv2.INTER_AREA)
                if k > .55:                           # the coins turn edge-on as they settle into the stack
                    q = M.prog(k, .55, .45)
                    edge = cv2.resize(art[:max(2, hh * 2)], (ww, hh), interpolation=cv2.INTER_AREA)
                    spr = cv2.addWeighted(spr, 1 - q, edge, q, 0)
                xa, ya, xb, yb = max(0, int(X0)), max(0, int(Y0)), min(G.W, int(X0) + ww), min(G.H, int(Y0) + hh)
                if xb > xa and yb > ya:
                    img[ya:yb, xa:xb] = spr[ya - int(Y0):yb - int(Y0), xa - int(X0):xb - int(X0)]
        return
    draw_stack(img, bases["em"][0], bases["em"][1], wem, hem, "em")
    draw_stack(img, bases["cu"][0], bases["cu"][1], wcu, hcu, "cu", sweep=(t * .45) % 1)
    mx0, my0, cx1, cy0 = bases["em"][0] - wem / 2, bases["em"][1] - hem, bases["cu"][0] + wcu / 2, bases["cu"][1] - hcu
    la = M.prog(t, T["km"], .35)
    if la > 0:
        Ty.put(img, "1,632 km", cx1 + 22, cy0 + 22, 60, 900, IVORY, "lm", la, tag="fkm")
        Ty.put(img, "of pennies", cx1 + 22, cy0 + 78, 34, 800, (226, 232, 238), "lm", la, tag="fkm2")
        Ty.put(img, "$1M: 152 km", mx0 - 14, my0 + 4, 28, 900, GOLD, "rm", la, tag="fm")
    ra = M.prog(kz, .62, .3)
    if ra > 0:                                        # Earth's radius at the same scale, in quarters
        bxc, byc = bases["cu"]
        ov = img.copy()
        n = 40
        for i in range(0, n, 2):
            p0 = (M.lerp(cx, bxc, i / n), M.lerp(cy, byc, i / n))
            p1 = (M.lerp(cx, bxc, (i + 1) / n), M.lerp(cy, byc, (i + 1) / n))
            G.line(ov, p0, p1, IVORY, 3)
        for q in (.25, .5, .75):
            qx, qy = M.lerp(cx, bxc, q), M.lerp(cy, byc, q)
            G.line(ov, (qx - 14, qy), (qx + 14, qy), IVORY, 3)
        G.circle(ov, (cx, cy), 5, IVORY)
        cv2.addWeighted(ov, ra, img, 1 - ra, 0, img)
        Ty.put(img, "Earth's radius", cx - 26, M.lerp(cy, byc, .55), 30, 900, IVORY, "rm", ra, tag="er1")
        Ty.put(img, "6,371 km", cx - 26, M.lerp(cy, byc, .55) + 38, 30, 800, (214, 224, 236), "rm", ra, tag="er2")
        Ty.put(img, "about a quarter of", cx1 + 22, cy0 + 124, 28, 800, (200, 214, 228), "lm", ra, tag="fr1")
        Ty.put(img, "Earth's radius", cx1 + 22, cy0 + 162, 28, 800, (200, 214, 228), "lm", ra, tag="fr2")


# ---------------- sound ----------------
def _rain(dur):
    """day 27's cascade: a coin rain that thickens as the front accelerates"""
    n = int(S.SR * dur)
    x = np.zeros(n, np.float32)
    rng = np.random.default_rng(27)
    for i in range(160):
        u = rng.uniform(0, 1) ** .55
        c = _coin(rng.uniform(2200, 4200), .25, 500 + i, .16 + .2 * u)
        o = int(u * (n - len(c) - 1))
        x[o:o + len(c)] += c
    tt = np.arange(n) / S.SR
    roar = S._bp(rng.normal(0, 1, n).astype(np.float32), 300, 3000) * (tt / dur) ** 2 * .18
    return (x + roar) * .33


def _tick(k):
    tt = np.arange(int(S.SR * .3)) / S.SR
    f = 220 * 2 ** (k / 6)
    return ((np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-14 * tt) * .32).astype(np.float32)


def _riffle():
    n = int(S.SR * .55)
    x = np.zeros(n, np.float32)
    rng = np.random.default_rng(4)
    for i in range(32):
        o = int((.02 + .4 * (i / 31) ** 1.2) * S.SR)
        m = int(S.SR * .025)
        b = S._bp(rng.normal(0, 1, m).astype(np.float32), 1500, 7000) * np.exp(-np.arange(m) / S.SR * 130)
        x[o:o + m] += b[:n - o] * .45
    return x


S.register("q_riffle", _riffle)
S.register("q_one", lambda: _coin(2700, .6, 3, .6))
for _d in range(2, 31):
    S.register(f"q_land{_d}", lambda _d=_d: (_cluster(_d) * (.55 if 6 <= _d <= 19 else 1.0)).astype(np.float32))
for _k in range(11):
    S.register(f"q_tick{_k}", lambda _k=_k: _tick(_k))
S.register("q_low", _low)
S.register("q_slam", lambda: (_slam() * .42).astype(np.float32))
S.register("q_swell", _swell)
S.register("q_glass", lambda: (S.glass(1568, 2.6) * .3 + S.glass(2093, 2.6) * .2 + S.glass(1175, 2.6) * .2).astype(np.float32))
_REG = {}


def _reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def events(T):
    L = T["L"]
    ev = [("q_riffle", 0.0), ("q_one", L[1] - .02)]
    for d in range(2, 31):
        if d == 27:
            continue
        b0, b1 = pay_window(T, d)
        ev.append((_reg(f"q_flip{d}", lambda dur=b1 - b0, d=d: (_flip(dur, d) * (.6 if d <= 10 else 1)).astype(np.float32)), b0))
        if d <= 10:
            ev.append(("q_one", b0 + (b1 - b0) * .5))      # the one new cent
        ev.append((f"q_land{d}", b1 - .01))
    ev.append((_reg("q_rain", lambda dur=T["C1"] - T["C0"]: _rain(dur)), T["C0"]))
    ev += [("q_low", L[20] - .03), ("q_slam", T["X"] - .02)]
    for i in range(NSTRIP):
        if i % 2 == 0:
            ev.append((f"q_tick{min(10, i // 2)}", strip_time(T, i, NSTRIP, "cu") + .42))
    ev += [("q_swell", T["M0"] + .2), ("q_glass", T["P0"] + .2)]
    return ev


def display(t, T):
    """programmatic checks each frame: the HUD equals the model; while no payment is moving, the settled coins equal
    the completed total; while one is moving, the settled coins are still the previous total (it is not counted yet)"""
    shown, coins = getattr(frame, "state", (0, None))
    out = [("holdings shown = model", shown, shown_cents(t, T))]
    if coins:
        settled, completed, incoming_n = coins
        out.append(("settled coins = completed total", settled, completed))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["C0"] - .05, T["X"] + 1.6, .3), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.5, display=display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .4, 1.2, T["L"][3], T["L"][8], T["L"][14], T["L"][18],
                                                   T["L"][20] + .5, T["L"][24], T["C0"] + .6, T["X"] + .3, T["C1"] + .2,
                                                   T["L"][29], T["L"][30] + .5, T["M0"] + .8, T["M0"] + 1.5, T["P0"] + 1.0, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
