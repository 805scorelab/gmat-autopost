"""805 Score Lab: The Penny That Doubles v94 (directive V9.4, Master Prompt V12.3). One production timeline.

Artistic reinvention: an editorial coin mosaic replaces the copper column.
Model (authoritative): day n pays 2^(n-1) cents; after n days the recipient holds 2^n - 1 cents (every payment kept).
Mosaic: the holdings fill a 2^ceil(n/2) x 2^floor(n/2) grid of penny cells with one empty cell at the origin (2^n - 1
coins). Each day the whole arrangement is copied onto a sheet that unfolds over its own edge (alternately up and to the
right), and one new cent drops into the sheet's mirrored empty cell: copy + 1 = the day's payment 2^(n-1), exactly.
The million is laid out at the same scale: 10,000 original 100 notes, each covering 80 x 125 penny cells (10,000 cents),
a field of 8,000 x 12,500 cells = 100,000,000 cents. Day 20: the copper is a corner of the field (1.05%). Day 26 covers
8,000 x 8,192 of it; day 27's unfolding sheet (8,192 x 16,384) covers all of it. Finale: both amounts become theoretical
penny stacks on the Earth (152 km and 1,632 km, heights to scale, widths enlarged). Studio only; not queued."""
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

ID = "studio-v94-penny"
CENT_M, EARTH_KM = 0.00152, 6371.0
MILLION_C = 100_000_000
FW, FH, NCW, NCH = 8000, 12500, 80, 125          # the million: 100 x 100 notes of 80 x 125 cells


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
for _d in range(1, 31):
    _W, _H = dims(_d)
    assert _W * _H - 1 == total(_d) and (_W * _H) // 2 == pay(_d) == total(_d - 1) + 1     # sheet = copy + one cent
assert FW * FH == MILLION_C and (FW // NCW) * (FH // NCH) == 10_000 and NCW * NCH == 10_000      # 10,000 notes of $100
assert not (dims(26)[0] >= FW and dims(26)[1] >= FH) and dims(27)[0] >= FW and dims(27)[1] >= FH  # covered on day 27
assert total(26) < MILLION_C < total(27)
assert abs(MILLION_C * CENT_M - 152_000) < 1e-6 and abs(total(30) * CENT_M / 1000 - 1632.09) < .01
assert abs(total(20) / MILLION_C * 100 - 1.05) < .005 and abs(total(30) / MILLION_C - 10.74) < .005
H_MIL_KM, H_ALL_KM = MILLION_C * CENT_M / 1000, total(30) * CENT_M / 1000

IVORY, GOLD, COPPER, NAVY, EMER = A.IVORY, A.GOLD, (234, 158, 94), A.NAVY, A.EMER
CY = 880
SITE = (14.0, 79.0)

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Each day pays double, and you keep every payment.",
                show="Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: about one percent of the million.",
                show="Day 20: about *1%* of the million."),
         R.Beat(say="Day twenty seven: it passes a million.", show="Day 27: it *passes a million.*"),
         R.Beat(say="Day thirty: over ten million. Stacked, sixteen hundred kilometers.",
                show="Day 30: over *10 million.* Stacked, *1,600 km.*"),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")


# ---------------- timeline: L[d] = the instant day d's payment lands (HUD, mosaic and narration agree) ----------------
def times(tl):
    q = [b["start"] for b in tl]
    T = dict(q=q, cta=q[5])
    L = {1: max(word_t(tl, 0, "penny") - .15, 1.6)}
    L[20] = q[2] - .02
    L[19] = L[20] - .8
    span, D0 = L[19] - L[1], .5                       # days 2..19 accelerate geometrically (18 intervals)
    lo, hi = .3, 1.2
    for _ in range(60):
        r = (lo + hi) / 2
        lo, hi = (r, hi) if D0 * (1 - r ** 18) / (1 - r) < span else (lo, r)
    for d in range(2, 19):
        L[d] = L[d - 1] + D0 * r ** (d - 2)
    L[27] = q[3] - .02
    L[21] = max(L[20] + .95, L[27] - .9 - 1.25)
    L[26] = L[27] - .9
    for d in range(22, 26):
        L[d] = L[21] + (L[26] - L[21]) * (d - 21) / 5
    L[30] = q[4] - .02
    L[28] = L[27] + .9
    L[29] = L[28] + .55 * (L[30] - L[28])
    T["L"] = L
    T["M0"] = L[30] + .5
    T["km"] = next(t_ for w, t_ in tl[4]["words"] if "1,600" in w) - .1
    assert all(L[d] < L[d + 1] for d in range(1, 30)), L
    return T


def flip_window(T, d):
    L = T["L"]
    D = L[d] - L[d - 1]
    C = .2 if (D >= .42 and d <= 12) else 0.0
    F = .85 if d == 27 else .5 if d == 20 else min(.85 * (D - C), .5)
    return L[d] - C - F, L[d] - C, L[d]


def day_shown(t, T):
    L = T["L"]
    return max([d for d in range(1, 31) if L[d] <= t], default=0)


def stack_cents(t, T):
    return total(day_shown(t, T))


# ---------------- camera ----------------
def fit(W, H):
    return min(960 / W, 860 / H, 300.0), W / 2, H / 2


def key(d):
    if d <= 19:
        return fit(*dims(max(d, 1)))
    if d <= 26:
        return fit(8192, FH)
    if d == 27:
        return fit(*dims(27))
    return fit(*dims(d))


def camera(t, T):
    L = T["L"]
    d = day_shown(t, T)
    if d >= 30 or d == 0:
        s, cx, cy = key(max(d, 1))
    else:
        a, b = key(d), key(d + 1)
        k = M.prog(t, L[d], L[d + 1] - L[d], M.CONTROL)
        s = math.exp(M.lerp(math.log(a[0]), math.log(b[0]), k))
        cx, cy = M.lerp(a[1], b[1], k), M.lerp(a[2], b[2], k)
    if L[20] <= t < L[27]:
        s *= 1 + .07 * M.prog(t, L[20], L[27] - L[20])
        cx -= 900 * M.prog(t, L[20], L[27] - L[20])
    if t > L[27]:
        s *= 1 + .05 * math.exp(-(t - L[27]) * 7) * math.sin(min(1, (t - L[27]) * 9) * math.pi / 2)
    return s, cx, cy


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


# ---------------- layers ----------------
@functools.lru_cache(1)
def table():
    """midnight navy printed paper with a soft vignette"""
    Y, X = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    v = 1 - .35 * (((X - 540) / 900) ** 2 + ((Y - 900) / 1300) ** 2)
    base = np.array(NAVY, np.float32) * v[..., None] * 1.25
    return np.clip(base + A.paper_grain().astype(np.float32) * .6, 0, 255).astype(np.uint8)


def draw_field(img, cam, alpha=1.0):
    g = grid(cam, 0, 0, FW, FH)
    if g is None or alpha <= 0:
        return
    X0, Y0, xs, ys = g
    s = cam[0]
    xx, yy = np.meshgrid(xs, ys)
    nw = NCW * s
    pyr = A.note_pyramid()
    lvl = 0
    while lvl + 1 < len(pyr) and pyr[lvl + 1].shape[1] >= nw:
        lvl += 1
    tex = pyr[lvl]
    th, tw = tex.shape[:2]
    u = (np.mod(xx, NCW) / NCW * tw).astype(np.float32)
    v = ((1 - np.mod(yy, NCH) / NCH) * th).astype(np.float32)
    col = cv2.remap(tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    if nw < 6:
        col = col * 0 + tex.reshape(-1, 3).mean(0)
    gr = float(np.clip((160 - nw) / 120, 0, 1)) * .85
    if gr > 0:
        col = col * (1 - gr) + (col * np.array((.3, .62, .5), np.float32) + np.array((6, 24, 18), np.float32)) * gr
    wg = float(np.clip((nw - 900) / 900, 0, 1))
    if wg > 0:                                        # inside a giant note: log-periodic engraving (infinite zoom)
        gt = A.guilloche_tile()
        z = math.log2(s)
        f = z - math.floor(z)
        acc = 0
        for size, wt in ((380 * 2 ** f, 1 - f), (190 * 2 ** f, f)):
            gu = (np.mod(xx * s / size, 1) * gt.shape[1]).astype(np.float32)
            gv = (np.mod(-yy * s / size, 1) * gt.shape[0]).astype(np.float32)
            acc = acc + wt * cv2.remap(gt, gu, gv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        col = col * (1 - wg) + (acc * 1.12 + 6) * wg
    edge = np.clip(np.minimum.reduce([xx * s, (FW - xx) * s, yy * s, (FH - yy) * s]) + .5, 0, 1) * alpha
    roi = img[Y0:Y0 + len(ys), X0:X0 + len(xs)].astype(np.float32)
    img[Y0:Y0 + len(ys), X0:X0 + len(xs)] = (col * edge[..., None] + roi * (1 - edge[..., None])).astype(np.uint8)


def field_frame(img, cam, col=IVORY, a=1.0, w=2):
    x0, y1 = to_screen(cam, 0, 0)
    x1, y0 = to_screen(cam, FW, FH)
    c = lambda v: int(max(-4000, min(6000, v)))
    ov = img.copy()
    cv2.rectangle(ov, (c(x0) - 5, c(y0) - 5), (c(x1) + 5, c(y1) + 5), col, w, cv2.LINE_AA)
    cv2.rectangle(ov, (c(x0) - 11, c(y0) - 11), (c(x1) + 11, c(y1) + 11), col, 1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)


DARK_CU = np.array((192, 112, 58), np.float32)


def coins_at(xx, yy, s, gaps):
    """premultiplied RGB and alpha of the mosaic at cell coordinates (arrays), for cell size s px"""
    pyr = A.coin_pyramid()
    k = int(np.clip(math.floor(math.log2(128 / max(s, 1e-6))), 0, len(pyr) - 1))
    tile = pyr[k]
    c = tile.shape[0] / 8
    u = (np.mod(xx, 8) * c).astype(np.float32)
    v = (np.mod(-yy, 8) * c).astype(np.float32)
    smp = cv2.remap(tile, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    pm, a = smp[..., :3], smp[..., 3] / 255
    b = float(np.clip((44 - s) / 34, 0, 1)) * .9
    if b > 0:
        pm = pm + ((1 - a) * b)[..., None] * DARK_CU
        a = a + (1 - a) * b
    fx, fy = np.floor(xx), np.floor(yy)
    for gx, gy in gaps:
        m = (fx == gx) & (fy == gy)
        if m.any():
            pm[m] = 0
            a[m] = 0
    return pm, a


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


def draw_mosaic(img, cam, W, H, gaps, glint=None):
    s = cam[0]
    g = grid(cam, 0, 0, W, H)
    if g is None:
        return
    X0, Y0, xs, ys = g
    if s > 128:
        pm = np.zeros((len(ys), len(xs), 3), np.float32)
        a = np.zeros((len(ys), len(xs)), np.float32)
        x0c = cam[1] + (X0 - 540) / s
        ytop = cam[2] - (Y0 - CY) / s
        sprite_cells(pm, a, x0c, ytop, s, 0, W, 0, H, gaps)
    else:
        xx, yy = np.meshgrid(xs, ys)
        pm, a = coins_at(xx, yy, s, gaps)
        if glint is not None:
            pm = pm * glint(xx, yy)[..., None]
    comp(img, X0, Y0, pm, a)
    seams(img, cam, W, H)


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


# ---------------- opening: a monumental fan of notes vs one penny ----------------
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


def opening(img, t, T):
    L1 = T["L"][1]
    e1 = M.prog(t, 0, .6, M.CONTROL)
    e2 = M.prog(t, 1.1, L1 - 1.1, M.CONTROL)
    if e2 < 1:
        blade = fan_blade()
        n = 15
        piv = (540, 930 + 260 * e2 ** 1.4)
        sc = 1 - .45 * e2
        fa = 1 - e2 ** 1.6
        bh = blade.shape[0] * sc
        for i in range(n):
            th = (-76 + 152 * i / (n - 1)) * e1 * (1 - e2)
            r = math.radians(th)
            cx, cy = piv[0] + bh / 2 * math.sin(r), piv[1] - bh / 2 * math.cos(r)
            G.over_center(img, blade, cx, cy, alpha=fa, scale=sc, rot=-th)
        G.shadow(img, piv[0], piv[1] + 10, 120 * sc, 18, .5 * fa)
    # the penny: tossed at once, then carried into its cell (day 1 lands at L1)
    s1, cx1, cy1 = key(1)
    tx, ty = to_screen((s1, cx1, cy1), .5, 1.5)
    k = M.prog(t, 1.0, L1 - 1.0, M.CONTROL)
    toss = M.prog(t, 0, 1.0)
    lift = 150 * 4 * toss * (1 - toss)
    x = M.lerp(540, tx, k)
    y = M.lerp(1236 - lift, ty, k)
    Rr = M.lerp(150, s1 * .47, k)
    tilt = abs(math.cos(toss * 3 * math.pi)) if k < .6 else M.lerp(abs(math.cos(.6 * 3 * math.pi)), 1.0, (k - .6) / .4)
    tilt = 1.0 if k >= 1 else tilt
    G.shadow(img, x, y + Rr * .9, Rr * .9, Rr * .2, .45)
    A1.coin_3d(img, x, y, Rr, max(.08, tilt), edge_px=max(3, Rr * .1 * (1 - tilt) + 3))
    oa = 1 - M.prog(t, 1.2, .35)
    if oa > 0:
        Ty.put(img, "$1 million now.", 540, 250, 82, 900, A.GOLD, "mm", oa, tag="o1")
        Ty.put(img, "Or a penny that doubles", 540, 338, 46, 850, IVORY, "mm", oa, tag="o2")
        Ty.put(img, "daily for 30 days?", 540, 400, 46, 850, IVORY, "mm", oa, tag="o3")
        Ty.put(img, "You keep every payment.", 540, 1420, 34, 800, (214, 226, 218), "mm", oa, tag="o4")


# ---------------- finale: stacks on the Earth ----------------
_TEX = None


def tex():
    """the studio's stylised Earth, re-inked for the finale: ragged natural coastlines (domain warp), shaded relief,
    a deeper emerald and sand palette, ivory coastline ink, a faint graticule and crisper clouds"""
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
        land = np.clip(1 - ocean, 0, 1)
        out = rgb.astype(np.float32)
        # palette: deepen greens toward emerald, warm the dry zones
        g = out[..., 1] - out[..., 0]
        lush = np.clip(g / 70, 0, 1)[..., None] * land[..., None]
        out = out * (1 - .45 * lush) + np.array((38, 112, 78), np.float32) * .45 * lush
        # shaded relief from a fractal height field (light from the upper left)
        h = GL._noise(Ww, Hh, 220, 21, 5)
        relief = np.clip(1 + 5.0 * (h - np.roll(np.roll(h, 2, 0), 2, 1)), .72, 1.28)
        out = out * (1 + (relief[..., None] - 1) * land[..., None])
        # ocean: depth tone and a pale shelf along the coast
        shelf = cv2.GaussianBlur(land, (0, 0), 5) * (1 - land)
        out = out * (1 - shelf[..., None] * .5) + np.array((60, 150, 150), np.float32) * shelf[..., None] * .5
        edge = cv2.morphologyEx((land > .5).astype(np.uint8) * 255, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        edge = cv2.GaussianBlur(edge.astype(np.float32) / 255, (0, 0), .7)
        out = out * (1 - edge[..., None] * .6) + np.array((238, 232, 208), np.float32) * edge[..., None] * .6
        gr = np.zeros((Hh, Ww), np.float32)
        for lon in range(-180, 180, 15):
            x = int((lon + 180) / 360 * Ww)
            gr[:, max(0, x - 1):x + 1] = 1
        for lat in range(-75, 90, 15):
            y = int((90 - lat) / 180 * Hh)
            gr[max(0, y - 1):y + 1, :] = 1
        out = out * (1 - gr[..., None] * .08) + 230 * gr[..., None] * .08
        cl = GL._noise(Ww, Hh, 26, 9, 6)
        clouds = (np.clip((cl - .6) * 7, 0, 1) ** 1.3 * .5).astype(np.float32)
        _TEX = (np.clip(out, 0, 255).astype(np.uint8), ocean.astype(np.float32), clouds)
    return _TEX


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


def earth_cam(t, T):
    """(R px, surface y) of the final view: a slow pull-back after the stacks land"""
    m1 = T["M0"] + 2.0
    k = M.prog(t, m1, max(.5, T["end"] - m1), M.CONTROL)
    return M.lerp(3000, 1900, k), 1260.0


def finale(img, t, T, snap):
    tm = M.prog(t, T["M0"], 1.8)
    Rp, ys = earth_cam(t, T)
    ppkm = Rp / EARTH_KM
    e = M.prog(t, T["M0"] + .2, 1.2, M.CONTROL)
    # space fades in, the Earth rises under the stacks
    sp = getattr(finale, "stars", None)
    if sp is None:
        finale.stars = sp = G.stars(220, 11)
    dark = np.zeros_like(img)
    dark[:] = (4, 8, 18)
    G.draw_stars(dark, sp, t)
    cv2.addWeighted(dark, e, img, 1 - e, 0, img)
    # the day-30 picture breaks up sheet by sheet as its coins leave (oldest first, day 30's half last)
    tp0 = t - T["M0"]
    for (x0, y0, x1, y1), ta, pic in snap["regions"]:
        al = 1 - M.prog(tp0, ta + .05, .3)
        if al <= 0:
            continue
        X0, Y0, X1, Y1 = max(0, int(x0)), max(0, int(y0)), min(G.W, int(math.ceil(x1))), min(G.H, int(math.ceil(y1)))
        if X1 > X0 and Y1 > Y0:
            cv2.addWeighted(pic[Y0:Y1, X0:X1], al, img[Y0:Y1, X0:X1], 1 - al, 0, img[Y0:Y1, X0:X1])
    rise = (1 - e) * 700
    cy = ys + Rp + rise
    if e > 0:
        lon0, lat0 = SITE[0] + .8 * (t - T["M0"]), SITE[1] - 90 + 4
        # atmosphere layers (outside the limb), drawn under the globe
        ov = img.copy()
        for dr, col, wd in ((34, (40, 120, 150), 18), (18, (90, 190, 210), 8), (8, (210, 240, 236), 3)):
            cv2.circle(ov, (540, int(cy)), int(Rp + dr), col, wd, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 6)
        cv2.addWeighted(ov, .6 * e, img, 1 - .6 * e, 0, img)
        GL.render(img, 540, cy, Rp, lon0, lat0, tex(), light=(-.5, -.62, .6), atmos=(120, 200, 220), atmos_k=1.2,
                  cloud_lon=(t - T["M0"]) * 3, night=.1, alpha=e)
    # the two amounts pour into two stacks (heights to scale); coins keep their order: the bottom of the stack is the
    # first days, and the last day's sheet (half of everything) pours in last and doubles the height
    hm, hp = H_MIL_KM * ppkm, H_ALL_KM * ppkm
    base = ys + rise
    P = snap["parts"]
    tp = t - T["M0"]
    out = []
    for kind, xc, wt, H in (("em", 470, 58, hm), ("cu", 600, 78, hp)):
        sel = P["kind"] == (1 if kind == "cu" else 0)
        ta = P["ta"][sel]
        f = P["f"][sel]
        arrived = ta + P["fly"][sel] <= tp
        hnow = H * (f[arrived].max() if arrived.any() else 0.0)
        if hnow >= 1:
            art = stack_art(int(wt), int(max(4, H)), kind)
            hh = int(min(art.shape[0], hnow))
            X0, Y0 = int(xc - wt / 2), int(base - hh)
            ya, yb = max(0, Y0), min(G.H, Y0 + hh)
            if yb > ya:
                img[ya:yb, X0:X0 + art.shape[1]] = art[art.shape[0] - hh + (ya - Y0):art.shape[0] - hh + (yb - Y0)]
            face = A1.cent_face()
            cap = cv2.resize(face, (int(wt), max(2, int(wt * .3))), interpolation=cv2.INTER_AREA)
            G.over_center(img, cap, xc, base - hh)
            if kind == "cu" and tp > 2.0:
                yy = base - ((t * .4) % 1.0) * hh
                ov = img.copy()
                G.line(ov, (X0 + 3, yy), (X0 + wt - 3, yy), (255, 232, 190), 3)
                cv2.addWeighted(ov, .5, img, .5, 0, img)
        # coins in flight
        fl = (ta <= tp) & ~arrived
        if fl.any():
            k = np.clip((tp - ta[fl]) / P["fly"][sel][fl], 0, 1)
            k = k * k * (3 - 2 * k)
            sx, sy = P["sx"][sel][fl], P["sy"][sel][fl]
            ex = xc + P["jx"][sel][fl] * wt * .42
            ey = base - f[fl] * H
            cx_, cy_ = (sx + ex) / 2 + P["bend"][sel][fl], np.minimum(sy, ey) - 160
            x = (1 - k) ** 2 * sx + 2 * (1 - k) * k * cx_ + k * k * ex
            y = (1 - k) ** 2 * sy + 2 * (1 - k) * k * cy_ + k * k * ey
            cols = P["col"][sel][fl]
            r = 2.6 + 3.2 * np.sin(np.pi * k)
            for xi, yi, ri, ci in zip(x, y, r, cols):
                cv2.circle(img, (int(xi), int(yi)), int(ri), tuple(int(c) for c in ci), -1, cv2.LINE_AA)
        out.append((xc - wt / 2, base - hnow, xc + wt / 2, base))
    return out, ys + rise, ppkm


# ---------------- frame ----------------
def frame(t, T, tl, end):
    L = T["L"]
    d = day_shown(t, T)
    img = table().copy()
    cam = camera(t, T)
    s = cam[0]
    fin = t >= T["M0"]
    if not fin:
        fa = M.prog(t, 1.1, L[1] - 1.1 + .1) if t < L[1] + .2 else 1.0
        draw_field(img, cam, fa)
        crossed = t >= L[27]
        flash = M.prog(t, L[27], .9)
        fcol = IVORY if not crossed else tuple(int(M.lerp(255, c, flash)) for c in (234, 158, 94))
        if fa > 0 and (not crossed or flash < 1):
            field_frame(img, cam, fcol, fa * (1 - .7 * flash))
        # the field's name: set inside the top of the million, it is covered by day 27's sheet
        if 20 <= d <= 26:
            la = M.prog(t, L[20], .3)
            x, y = to_screen(cam, FW / 2, FH * .86)
            Ty.put(img, "$1,000,000", x, y, 60, 900, IVORY, "mm", la, tag="fname")
            Ty.put(img, "10,000 notes laid flat,", x, y + 58, 26, 800, (214, 236, 222), "mm", la, tag="fsub")
            Ty.put(img, "same scale as the pennies", x, y + 96, 26, 800, (214, 236, 222), "mm", la, tag="fsub2")
        # mosaic: landed state + today's sheet
        nd = 0
        for dd in range(2, 31):
            fs, fe, lnd = flip_window(T, dd)
            if t < fe:
                nd = dd
                break
        if nd and t >= flip_window(T, nd)[0]:
            fs, fe, lnd = flip_window(T, nd)
            W, H = dims(nd - 1)
            if t >= L[1]:
                draw_mosaic(img, cam, W, H, {(0, 0)})
            p = M.prog(t, fs, fe - fs, M.NATURAL if nd != 27 else (.5, .05, .9, .6))
            draw_sheet(img, cam, nd, p, {mirror_gap(nd)} if flip_window(T, nd)[2] > fe else set())
        else:
            dl = 30 if not nd else nd - 1
            W, H = dims(dl)
            gaps = {(0, 0)}
            fs, fe, lnd = flip_window(T, dl) if dl >= 2 else (0, 0, 0)
            drop = dl >= 2 and fe <= t < lnd
            if drop:
                gaps.add(mirror_gap(dl))
            if t >= L[1]:
                glint = None
                if L[27] <= t < L[27] + 1.2:                      # the crossing: a light wave runs through the copper
                    r0 = (t - L[27]) * 26000
                    glint = lambda xx, yy: 1 + .3 * np.exp(-((np.hypot(xx - 4096, yy - 8192) - r0) / 650) ** 2)
                draw_mosaic(img, cam, W, H, gaps, glint)
            if drop:
                k = M.prog(t, fe, lnd - fe, (.5, 0, 1, .5))
                gx, gy = mirror_gap(dl)
                x, y = to_screen(cam, gx + .5, gy + .5)
                c = int(round(s * M.lerp(1.8, 1.0, k)))
                if c >= 4:
                    sp = A.coin_sprite(c, (-gy - 1) % 8, gx % 8)
                    G.shadow(img, x + 10 * (1 - k), y + 14 * (1 - k), c * .45, c * .45, .35 * k)
                    G.over_center(img, sp, x - 6 * (1 - k), y - 30 * (1 - k))
        if t >= L[1]:
            ghost(img, cam, 1 - M.prog(t, L[4], .5))
        # day 27: the million is covered, sparkles over the copper
        x27 = M.prog(t, L[27], 1.1)
        if 0 < x27 < 1:
            rng = np.random.default_rng(27)
            W, H = dims(27)
            for i in range(70):
                gx, gy = rng.uniform(0, FW), rng.uniform(0, FH)
                ph = rng.uniform(0, .6)
                kk = M.prog(x27, ph, .35)
                if 0 < kk < 1:
                    x, y = to_screen(cam, gx, gy)
                    rr = 9 * math.sin(kk * math.pi)
                    G.line(img, (x - rr, y), (x + rr, y), (255, 240, 200), 2)
                    G.line(img, (x, y - rr), (x, y + rr), (255, 240, 200), 2)
            img[:] = cv2.add(img, np.full_like(img, int(70 * (1 - x27) ** 3)))
        if L[27] <= t < L[28] + .2:
            a27 = M.prog(t, L[27] + .05, .2) * (1 - M.prog(t, L[28] - .1, .3))
            sc = 1 + .15 * (1 - M.prog(t, L[27], .45, M.CONTROL))
            soft_halo(img, 540, 800, 420, 120, .7 * a27)
            Ty.put(img, "THE PENNY WINS", 540, 776, int(66 * sc), 900, IVORY, "mm", a27, tag="m27")
            Ty.put(img, "the million is completely covered", 540, 846, 30, 800, (255, 226, 176), "mm", a27, tag="m27b")
        # day 20: the copper is a corner of the green
        a20 = M.prog(t, L[20] + .05, .3) * (1 - M.prog(t, L[21] - .05, .25))
        if a20 > 0:
            x, y = to_screen(cam, 1024, 1024)
            x0, y1 = to_screen(cam, 0, 0)
            ov = img.copy()
            G.line(ov, (x + 6, y + 4), (x + 60, y - 50), IVORY, 2)
            cv2.addWeighted(ov, a20, img, 1 - a20, 0, img)
            soft_halo(img, x + 190, y - 82, 180, 60, .5 * a20)
            Ty.put(img, "1.05%", x + 66, y - 92, 52, 900, (255, 214, 170), "lm", a20, tag="p20")
            Ty.put(img, "of the million", x + 66, y - 46, 28, 800, IVORY, "lm", a20, tag="p20b")
        if d >= 28:
            ta = M.prog(t, L[28], .4)
            x, y = to_screen(cam, FW / 2, FH / 2)
            fx0, fy1 = to_screen(cam, 0, 0)
            fx1, fy0 = to_screen(cam, FW, FH)
            ov = img.copy()
            cv2.rectangle(ov, (int(fx0), int(fy0)), (int(fx1), int(fy1)), (52, 128, 98), -1)
            cv2.addWeighted(ov, .7 * ta, img, 1 - .7 * ta, 0, img)
            field_frame(img, cam, IVORY, ta)
            Ty.put(img, "the", x, y - 34, 24, 800, IVORY, "mm", ta, tag="t28a")
            Ty.put(img, "million", x, y, 34, 900, IVORY, "mm", ta, tag="t28")
        if t < L[1] + .1:
            opening(img, t, T)
        snap = None
    else:
        snap = getattr(frame, "snap", None)
        if snap is None:
            snap = frame.snap = make_snap(T)
        stacks, ysurf, ppkm = finale(img, t, T, snap)
    # HUD (top): day, holdings, today's payment; it becomes the final headline
    if d >= 1:
        band = getattr(frame, "band", None)
        if band is None:
            yy_ = np.arange(G.H, dtype=np.float32)
            frame.band = band = ((np.clip(1 - np.abs(yy_ - 300) / 250, 0, 1) ** .6 * .8)[:, None, None],
                                 (np.clip(1 - np.abs(yy_ - 1470) / 170, 0, 1) ** .8 * .55)[:, None, None])
        ba = M.prog(t, L[1] - .15, .3)
        img[:] = (img * (1 - band[0] * ba) * (1 - band[1] * ba)).astype(np.uint8)
        k = M.prog(t, T["M0"], .9, M.CONTROL)
        if k < .5:
            Ty.put(img, f"Day {d}", 540, 240, 76, 900, IVORY, "mm", 1 - 2 * k, tag="day")
            Ty.put(img, f"today +{usd(pay(d))}", 540, 392, 30, 800, COPPER, "mm", 1 - 2 * k, tag="today")
        if k > .5:
            Ty.put(img, "after 30 days", 540, 218, 34, 800, IVORY, "mm", 2 * k - 1, tag="aft")
        k2 = M.prog(k, .5, .5)
        Ty.put(img, usd(total(d)), 540, M.lerp(336, 292, k2), int(M.lerp(54, 90, k2)), 900,
               (255, 230, 150) if t >= L[27] else GOLD, "mm", tag="tot")
    if fin:
        (mx0, my0, mx1, my1), (cx0, cy0, cx1, cy1) = stacks
        la = M.prog(t, max(T["km"], T["M0"] + 1.95), .35)
        if la > 0:
            Ty.put(img, "1,632 km", cx1 + 22, cy0 + 24, 60, 900, IVORY, "lm", la, tag="fkm")
            Ty.put(img, "of pennies", cx1 + 22, cy0 + 80, 34, 800, (226, 232, 238), "lm", la, tag="fkm2")
            Ty.put(img, "$1M: 152 km", mx0 - 16, my0 + 6, 28, 900, GOLD, "rm", la, tag="fm")
        qa = M.prog(t, T["M0"] + 1.0, .4)
        Ty.put(img, "theoretical stacks (1.52 mm per cent): heights to scale, widths enlarged", 540, 370, 23, 700,
               (184, 198, 214), "mm", qa, tag="fq")
    Ty.cta_block(img, CTA, 1420, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=40, px2=58, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1450, ink=IVORY, accent=GOLD, px=38, maxw=880)
        cap.hide = [(T["cta"] - .08, end + 1), (0, L[1] + .35)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1580, 26, 700, (176, 190, 200), "mm")
    img[:] = np.clip(img.astype(np.int16) + A.paper_grain(), 0, 255).astype(np.uint8)
    frame.state = d
    return img


def arrival_day(x, y):
    """the day on which mosaic cell (x, y) was paid (from the unfolding order)"""
    for d in range(30, 0, -1):
        W, H = dims(d - 1)
        if x >= W or y >= H:
            return d
    return 0


def make_snap(T):
    """where every flying coin starts (the day-30 picture) and where it lands in the stack (its day's band)"""
    t = T["M0"] - 1e-3
    cam = camera(t, T)
    W, H = dims(30)
    rng = np.random.default_rng(30)
    big = table().copy()
    draw_mosaic(big, cam, W, H, {(0, 0)})
    n_cu, n_em = 2600, 420
    xs = rng.uniform(0, W, n_cu)
    ys = rng.uniform(0, H, n_cu)
    keep = ~((xs < FW) & (ys < FH))                        # the green field leaves as its own stack
    xs, ys = xs[keep], ys[keep]
    day = np.array([arrival_day(int(x), int(y)) for x, y in zip(xs, ys)])
    lo = (2.0 ** (day - 1) - 1) / (2 ** 30 - 1)
    hi = (2.0 ** day - 1) / (2 ** 30 - 1)
    f_cu = lo + (hi - lo) * rng.uniform(0, 1, len(day))
    ta_cu = np.clip(.15 + .16 * (day - 22), .15, None) + rng.uniform(0, .14, len(day))
    ex, ey = rng.uniform(0, FW, n_em), rng.uniform(0, FH, n_em)
    sx = np.concatenate([[to_screen(cam, x, y)[0] for x, y in zip(xs, ys)], [to_screen(cam, x, y)[0] for x, y in zip(ex, ey)]])
    sy = np.concatenate([[to_screen(cam, x, y)[1] for x, y in zip(xs, ys)], [to_screen(cam, x, y)[1] for x, y in zip(ex, ey)]])
    col = np.array([big[int(np.clip(b, 0, G.H - 1)), int(np.clip(a, 0, G.W - 1))] for a, b in zip(sx[:len(xs)], sy[:len(xs)])], np.float32)
    col = np.concatenate([np.clip(col * 1.15, 0, 255), np.tile(np.array([[70, 160, 120]], np.float32), (n_em, 1))])
    parts = dict(kind=np.concatenate([np.ones(len(xs), int), np.zeros(n_em, int)]),
                 f=np.concatenate([f_cu, rng.uniform(0, 1, n_em)]),
                 ta=np.concatenate([ta_cu, .05 + rng.uniform(0, .35, n_em)]),
                 fly=rng.uniform(.38, .55, len(xs) + n_em),
                 sx=sx, sy=sy, jx=rng.uniform(-1, 1, len(xs) + n_em), bend=rng.uniform(-120, 120, len(xs) + n_em), col=col)
    pic = table().copy()
    draw_mosaic(pic, cam, W, H, {(0, 0)})
    pic_cu = pic.copy()
    fx0, fy1 = to_screen(cam, 0, 0)
    fx1, fy0 = to_screen(cam, FW, FH)
    ov = pic.copy()
    cv2.rectangle(ov, (int(fx0), int(fy0)), (int(fx1), int(fy1)), (52, 128, 98), -1)
    cv2.addWeighted(ov, .7, pic, .3, 0, pic)
    field_frame(pic, cam, IVORY, 1.0)
    regions = [((fx0 - 12, fy0 - 12, fx1 + 12, fy1 + 12), .05)]
    sx0, sy1 = to_screen(cam, 0, 0)
    for k in range(21, 31):
        Wk, Hk = dims(k)
        Wp, Hp = dims(k - 1)
        if k == 21:
            box = (0, 0, Wk, Hk)
        else:
            box = (0, Hp, Wk, Hk) if up(k) else (Wp, 0, Wk, Hk)
        a0, b1 = to_screen(cam, box[0], box[1])
        a1, b0 = to_screen(cam, box[2], box[3])
        regions.append(((a0, b0, a1, b1), max(.15, .15 + .16 * (k - 22))))
    regions = [regions[0]] + regions[1:][::-1]
    reg_cu = [r for r in regions[1:]]
    return {"parts": parts, "regions": [(r, ta, pic_cu) for r, ta in reg_cu] + [(regions[0][0], regions[0][1], pic)]}


# ---------------- sound ----------------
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


def _riffle():
    """the fan of notes opening: a quick riffle of paper edges"""
    n = int(S.SR * .7)
    x = np.zeros(n, np.float32)
    rng = np.random.default_rng(4)
    for i in range(15):
        o = int((.04 + .5 * (i / 14) ** 1.3) * S.SR)
        m = int(S.SR * .03)
        b = S._bp(rng.normal(0, 1, m).astype(np.float32), 1500, 7000) * np.exp(-np.arange(m) / S.SR * 120)
        x[o:o + m] += b[:n - o] * .5
    return x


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


S.register("p_riffle", _riffle)
S.register("p_one", lambda: _coin(2700, .6, 3, .6))
for _d in range(2, 31):
    S.register(f"p_land{_d}", lambda _d=_d: _cluster(_d))
S.register("p_low", _low)
S.register("p_slam", _slam)
S.register("p_swell", _swell)
S.register("p_rise", lambda: (S.riser(1.4) * .5).astype(np.float32))
S.register("p_glass", lambda: (S.glass(1568, 2.4) * .3 + S.glass(2093, 2.4) * .2).astype(np.float32))
_FL = {}


def events(T):
    L = T["L"]
    ev = [("p_riffle", 0.0), ("p_one", L[1] - .02)]
    for d in range(2, 31):
        fs, fe, lnd = flip_window(T, d)
        name = f"p_flip{d}"
        if name not in _FL:
            S.register(name, lambda dur=fe - fs, d=d: _flip(dur, d))
            _FL[name] = 1
        ev.append((name, fs))
        if d != 27:
            ev.append((f"p_land{d}", lnd - .01))
    ev += [("p_low", L[20] - .03), ("p_slam", L[27] - .03), ("p_rise", T["M0"] - .3), ("p_swell", T["M0"] + .9),
           ("p_glass", T["km"])]
    return ev


def display(t, T):
    d = getattr(frame, "state", 0)
    return [("cents shown = model total", total(d), stack_cents(t, T))] if d else []


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["L"][27], T["L"][27] + 1.8, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.5, display=display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .5, 1.3, T["L"][2] - .2, T["L"][4] + .1, T["L"][9] + .05, T["L"][16],
                                                   T["L"][20] + .5, T["L"][24], T["L"][27] - .3, T["L"][27] + .3,
                                                   T["L"][30] + .2, T["M0"] + .9, T["M0"] + 2.2, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
