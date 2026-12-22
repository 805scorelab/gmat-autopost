"""805 Score Lab: The Penny That Doubles v102 (directive V10.2, Master Prompt V16.6). Final publication master.
v102 over v101: the banknote field is sampled in full precision (a float32 offset had quantised the note texture into
16-pixel blocks: the "pixelated" background); grouped coins are labelled as approximate ("each coin drawn = about N
pennies"; the HUD stays exact); the waiting payment always fits the frame and the shared scale widens smoothly into
day 27; the narration says the payments keep doubling; coins in the ribbon keep their coin shape (they tumble and turn
edge-on only as they settle); a tighter ending.

v101 notes follow.
v101 over v100: coins never overlap (spiral offset k + 0.6, drawn 0.95 wide), so early counts are unambiguous;
the 1.05% note leaves the moment day 21's payment starts; days 28-30 arrive like day 27, as a growing rim with a
labelled running total (no detached outer rings, nothing outside the frame: the camera fits each new disc); arriving
coins settle at the stack's full width and coin thickness; tighter ending.

v100 notes follow.
v100 over v99: the day-27 line now carries days 28-29 ("...passes a million and keeps doubling"); a silent hold after
"Day thirty" lets the planetary result land before the CTA; the next payment waits further out and is drawn as a
distinct, lighter, gold-rimmed formation until each coin joins; the million after the crossing is a translucent veil
with an engraved double contour (the copper disc stays visible under it); the last of the unspooling disc travels to
the top of the stack and merges (no dangling tail); the dive into the first penny keeps crisp engraving.

v99 notes follow.
v99 over v98: four payment states (A completed; B the next payment orbiting apart; C incorporation with a running
total that counts the coins as they join; D the new completed day), shared by the drawing and the HUD; grouped coins
account for the residual (the last drawn coin is sized to its exact value); both discs are whole discs (r = R x
sqrt(V / 1,000,000)), each with an exact rim; the finished disc unspools from its edge as one continuous ribbon of
coins into the stack (the disc stays whole and shrinks; no holes, no stray fragments); no empty interval in the
opening.

New growth architecture: a copper sunflower. Every cent (or, at larger scales, every grouped coin of 4^m cents) sits
on a Vogel phyllotaxis spiral: coin k at radius sqrt(k * n / pi), angle k * 137.5 degrees. The disc's area equals the
value held (AREA REPRESENTS DOLLAR VALUE: one unit of area = one cent), so each day's payment is a new outer ring
whose area equals everything inside it. The million is a concentric disc of exactly 100,000,000 units of area
(radius 5,641.9); the copper disc first covers it during day 27, at the instant the running total passes $1,000,000.
No empty cell is needed: k = 0 .. C(n) - 1 coins, exactly C(n) = 2^n - 1.

States per day (model in integer cents): A, the completed balance (only coins k < C(n-1) settled); B, the next
payment (coins C(n-1) .. C(n) - 1) gathered as a separate ring outside the disc, tagged and labelled "next payment";
C, the ring closes onto the disc and the HUD shows C(n). Day 27 arrives as an inward storm of coins whose landing
front sets the running total (floor(pi * r^2) cents), so "THE PENNY WINS." fires as the front crosses the ring.
Finale: the coins leave the disc in order (centre first, day 30's outer half last) and stream into one theoretical
stack (height proportional to the cents that have arrived), which stands on the Earth: 152 km and 1,632 km, about a
quarter of Earth's mean radius. Reuses v97's art (notes, cents, Earth, background) and sound. Studio only."""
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
import penny_art_v91 as A1  # noqa: E402
import penny_art_v94 as A  # noqa: E402
import penny_v97 as V  # noqa: E402   (patches the re-engraved banknote into A; registers the shared sounds)
from penny_v97 import (pay, total, usd, table, fine_grain, soft_halo, draw_earth, draw_stack, stack_art, strap,  # noqa: E402
                       fan_blade, MILLION_C, EARTH_KM, H_MIL_KM, H_ALL_KM, IVORY, GOLD, COPPER, CY, NCW, NCH, CTA)
import reel3 as R  # noqa: E402

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Each day pays double, and you keep every payment.",
                show="Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: about one percent of the million.", show="Day 20: about *1%* of the million."),
         R.Beat(say="Day twenty seven: it passes a million. Each payment still doubles.",
                show="Day 27: it *passes a million.* Each payment still doubles."),
         R.Beat(say="Day thirty: over ten million.", show="Day 30: over *10 million.*", think=.6),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]

ID = "studio-v102-penny"
PHI = math.pi * (3 - math.sqrt(5))                  # golden angle
TOKPX = 24.0                                         # smallest drawn coin, px


def rad(c):
    """radius (units) of a disc holding c cents of value"""
    return math.sqrt(max(c, 0) / math.pi)


R_M = rad(MILLION_C)
assert abs(math.pi * R_M ** 2 - MILLION_C) < 1e-3
assert rad(total(26)) < R_M < rad(total(27))
assert abs(rad(total(20)) / R_M - .1024) < 1e-3 and abs(rad(total(30)) / R_M - 3.277) < 1e-3
for _d in range(1, 31):
    assert total(_d) - total(_d - 1) == pay(_d) and total(_d) == 2 ** _d - 1

CX0 = 540.0
TH_CU, TH_EM = 3.0, 1.55                            # stack sites on the globe (degrees right of the top)


def ease_in(x):
    return x ** 1.7


# ---------------- timeline ----------------
def times(tl):
    q = [b["start"] for b in tl]
    T = dict(cta=q[5])
    L = {1: max(word_t(tl, 0, "penny") - .1, 1.6)}
    L[20] = q[2] - .02
    L[19] = L[20] - .75
    span, D0 = L[19] - L[1], .52
    lo, hi = .3, 1.2
    for _ in range(60):
        r = (lo + hi) / 2
        lo, hi = (r, hi) if D0 * (1 - r ** 18) / (1 - r) < span else (lo, r)
    for d in range(2, 19):
        L[d] = L[d - 1] + D0 * r ** (d - 2)
    C0 = q[3] - .05
    C1 = C0 + 1.0
    L[27] = C0
    L[26] = C0 - .22
    L[21] = L[20] + 1.0
    for d in range(22, 26):
        L[d] = L[21] + (L[26] - L[21]) * ((d - 21) / 5) ** .8
    L[30] = q[4] - .02
    L[28] = C1 + .55 * (L[30] - C1)
    L[29] = C1 + .8 * (L[30] - C1)
    T.update(L=L, C0=C0, C1=C1)
    for i in range(4001):
        tt = C0 + (C1 - C0) * i / 4000
        if front(tt, T) >= R_M:
            T["X"] = tt
            break
    T["M0"] = L[30] + .35
    T["R1"] = T["M0"] + .3 + .75 + .5
    T["P0"] = T["R1"] + .1
    T["km"] = T["R1"] - .1
    assert all(L[d] < L[d + 1] for d in range(1, 30)), L
    return T


def grow_window(T, d):
    return (T["C0"], T["C1"]) if d == 27 else pay_window(T, d)


def front_d(t, T, d):
    """the landing front (radius, units) of a payment that arrives as a growing rim (days 27-30)"""
    w0, w1 = grow_window(T, d)
    k = float(np.clip((t - w0) / (w1 - w0), 0, 1))
    return rad(total(d - 1)) + (rad(total(d)) - rad(total(d - 1))) * ease_in(k)


def front(t, T):
    return front_d(t, T, 27)


def pay_window(T, d):
    L = T["L"]
    D = L[d] - (T["C1"] if d == 28 else L[d - 1])
    F = .5 if d == 20 else .32 if d == 21 else min(.9 * D, .62 if d <= 8 else .5)
    return L[d] - F, L[d]


def closing(T, t, nd, ks):
    """state C, shared by the drawing and the HUD: how far each coin of day nd's payment has closed onto the disc"""
    b0, b1 = pay_window(T, nd)
    p = (t - b0) / (b1 - b0)
    frac = ((np.asarray(ks, np.float64) * PHI) / (2 * math.pi)) % 1
    c = np.clip((p - .5 - .2 * frac) / .3, 0, 1)
    return c * c * (3 - 2 * c), p


def incorporating(t, T):
    """(nd, running cents) while day nd's payment is joining the disc (state C), else None"""
    d = day_shown(t, T)
    nd = d + 1 if 1 <= d < 30 else None
    if nd is None or nd == 27 or not (pay_window(T, nd)[0] <= t < T["L"][nd]):
        return None
    if nd >= 28:                                      # a growing rim: the running total is the area inside the front
        return nd, int(min(total(nd), max(total(nd - 1), math.floor(math.pi * front_d(t, T, nd) ** 2))))
    n = 4 ** day_level(T, d)
    k0, k1 = int(total(nd - 1) // n), int(math.ceil(total(nd) / n))
    ks = np.arange(k0, k1)
    c, p = closing(T, t, nd, ks)
    if not (c > 0).any():
        return None
    # cents of the coins that have fully joined (each coin's exact share of the payment)
    lo = np.maximum(ks * n, total(nd - 1))
    hi = np.minimum((ks + 1) * n, total(nd))
    joined = int(((hi - lo) * (c >= 1)).sum())
    return nd, total(nd - 1) + joined


def day_shown(t, T):
    return max([d for d in range(1, 31) if T["L"][d] <= t], default=0)


def shown_cents(t, T):
    d = day_shown(t, T)
    if d == 27 and t < T["C1"]:
        return int(min(total(27), max(total(26), math.floor(math.pi * front(t, T) ** 2))))
    inc = incorporating(t, T)
    if inc:
        return inc[1]
    return total(d)


# ---------------- camera: one zoom about the disc centre ----------------
SEP = .6                                             # the next payment orbits this far outside the disc (x its radius)


def sep_of(nd):
    return max(SEP * rad(total(nd - 1)), 1.9)


def view_r(d):
    if d <= 19:
        return rad(total(d + 1)) + sep_of(d + 1) + .7
    if d <= 26:                                      # the million, and the next payment waiting outside the disc
        return max(R_M * 1.06, rad(total(d + 1)) + sep_of(d + 1) + rad(total(d)) * .08)
    return rad(total(min(d + 1, 30))) * 1.1 if d < 30 else rad(total(30)) * 1.08


def s_of(d):
    return 430.0 / view_r(max(d, 1))


def camera(t, T):
    """px per unit; the disc centre stays at (540, CY)"""
    L = T["L"]
    if t < L[1]:                                     # opening: dive from the whole million into the penny
        s0 = 430.0 / R_M
        k = M.prog(t, 1.25, L[1] - 1.25, (.7, 0, .3, 1))
        return math.exp(M.lerp(math.log(s0), math.log(s_of(1)), k))
    if t >= T["M0"]:
        return s_of(30)
    kf = T.get("_kf")
    if kf is None:
        kf = T["_kf"] = [(L[d], s_of(d)) for d in range(1, 21)] + [(L[26], s_of(26)), (T["C1"], s_of(27)),
                                                                  (L[28], s_of(28)), (L[29], s_of(29)), (L[30], s_of(30))]
    if t >= kf[-1][0]:
        return kf[-1][1]
    i = max(j for j in range(len(kf)) if kf[j][0] <= t)
    (t0, a), (t1, b) = kf[i], kf[i + 1]
    k = M.prog(t, t0, t1 - t0, M.CONTROL)
    s = math.exp(M.lerp(math.log(a), math.log(b), k))
    if t > T.get("X", 1e9):
        s *= 1 + .05 * math.exp(-(t - T["X"]) * 6) * math.sin(min(1, (t - T["X"]) * 10) * math.pi / 2)
    return s


def level(s):
    """grouped-coin level: one drawn coin = 4^m cents, drawn at least TOKPX wide"""
    u = math.log2(TOKPX / (.95 * s)) if s > 0 else 30
    return max(0, math.ceil(u))


def day_level(T, d):
    return level(s_of(d) if d >= 1 else s_of(1))


# ---------------- coins ----------------
_SPR = {}


def tok(px, var, age):
    """a drawn coin: the studio cent at px, one of 8 engraving rotations, patina by age (newest brightest)"""
    key = (px, var, max(-2, min(age, 4)))
    sp = _SPR.get(key)
    if sp is None:
        base = A.coin_sprite(128, var // 8 % 8, var % 8)
        img = cv2.resize(base, (px, px), interpolation=cv2.INTER_AREA).astype(np.float32)
        img[..., :3] *= (1.06 - .07 * max(-2, min(age, 4)))
        sp = (np.clip(img[..., :3], 0, 255), img[..., 3:4] / 255)
        _SPR[key] = sp
        if len(_SPR) > 4000:
            _SPR.clear()
    return sp


def blit(img, sp, x, y, alpha=1.0):
    rgb, a = sp
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(G.W, x0 + w), min(G.H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    aa = a[ya - y0:yb - y0, xa - x0:xb - x0] * alpha
    roi = img[ya:yb, xa:xb].astype(np.float32)
    img[ya:yb, xa:xb] = (roi + (rgb[ya - y0:yb - y0, xa - x0:xb - x0] - roi) * aa).astype(np.uint8)


def coin_day(c):
    return np.floor(np.log2(np.asarray(c, np.float64) + 1)) + 1


def positions(k, n, s, cx=CX0, cy=CY):
    r = np.sqrt((np.asarray(k, np.float64) + .6) * n / math.pi) * s
    th = np.asarray(k, np.float64) * PHI * (1 if n == 1 else 1.0)
    return cx + r * np.cos(th), cy - r * np.sin(th), np.asarray(k, np.float64) * PHI


def draw_disc(img, s, c_hi, m, dl, alpha=1.0, k_from=0, cx=CX0, cy=CY, skip=None, wave=None):
    """settled coins: cents [k_from*n, c_hi) as drawn coins of n = 4^m cents"""
    n = 4 ** m
    k1 = int(math.ceil(c_hi / n))
    if k1 <= k_from:
        return 0
    ks = np.arange(k_from, k1)
    x, y, _ = positions(ks, n, s, cx, cy)
    px = max(3, int(round(.95 * math.sqrt(n) * s)))
    if px > 1200:
        return k1 - k_from
    days = coin_day(ks * n)
    ages = np.clip(dl - days, 0, 4).astype(int)
    vis = (x > -px) & (x < G.W + px) & (y > -px) & (y < G.H + px)
    if skip is not None:
        vis &= ~skip(ks)
    last_val = c_hi - (k1 - 1) * n                     # the residual: the outermost drawn coin holds only this much
    for i in np.nonzero(vis)[0][::-1]:
        a = alpha
        if wave is not None:
            a *= wave(ks[i])
        pxi = px if ks[i] < k1 - 1 or last_val >= n else max(3, int(round(px * math.sqrt(last_val / n))))
        blit(img, tok(pxi, int(ks[i] * 7919 % 64), int(ages[i])), x[i], y[i], a)
    if n > 1 or c_hi > 30:                              # the exact rim of the whole disc: r = R * sqrt(V / $1,000,000)
        ov = img.copy()
        cv2.circle(ov, (int(cx), int(cy)), int(rad(c_hi) * s), (250, 206, 140), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, .55 * alpha, img, 1 - .55 * alpha, 0, img)
    return k1 - k_from


def incoming(img, T, t, s, nd, m, dl):
    """state B: the next payment gathers as its own ring outside the disc, then closes onto it at L[nd]"""
    n = 4 ** m
    k0, k1 = int(total(nd - 1) // n), int(math.ceil(total(nd) / n))
    ks = np.arange(k0, k1)
    close, p = closing(T, t, nd, ks)
    r = np.sqrt((ks + .6) * n / math.pi)
    a = M.prog(p, 0, .25, M.CONTROL)
    sep = sep_of(nd)
    th = ks * PHI + .9 * (1 - close) * (1 - p)          # the waiting ring orbits, then spirals in
    rr = (r + sep * (1 - close)) * s
    x, y = CX0 + rr * np.cos(th), CY - rr * np.sin(th)
    px = max(3, int(round(.95 * math.sqrt(n) * s)))
    if px > 1200:
        return
    # a faint guide ring under the waiting payment
    if a > 0 and p < .7:
        ov = img.copy()
        rg = (rad(total(nd)) + sep * .9) * s
        cv2.circle(ov, (int(CX0), int(CY)), int(rg), (240, 200, 130), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, .35 * a * (1 - M.prog(p, .5, .2)), img, 1 - .35 * a * (1 - M.prog(p, .5, .2)), 0, img)
    for i in range(len(ks) - 1, -1, -1):
        if -px < x[i] < G.W + px and -px < y[i] < G.H + px:
            if close[i] < 1:                               # still incoming: lighter, gold-rimmed, a little translucent
                if px >= 8 and a > .7:
                    cv2.circle(img, (int(x[i]), int(y[i])), int(px * .56), (255, 222, 150), max(1, px // 40), cv2.LINE_AA)
                blit(img, tok(px, int(ks[i] * 7919 % 64), -2), x[i], y[i], a * .82)
            else:
                blit(img, tok(px, int(ks[i] * 7919 % 64), 0), x[i], y[i], a)
    ta = a * (1 - M.prog(p, .45, .15))
    if ta > 0 and nd <= 12:
        V.frame.tag = (f"next payment: +{pay(nd):,} {'penny' if pay(nd) == 1 else 'pennies'}", CX0,
                       float(np.clip(CY - (rad(total(nd)) + sep) * s - px - 34, 515, 1300)), ta)


def storm(img, T, t, s, m, d=27):
    """days 27-30: the payment sweeps in from just outside; each coin lands as the front passes its radius"""
    n = 4 ** m
    k0, k1 = int(total(d - 1) // n), int(math.ceil(total(d) / n))
    ks = np.arange(k0, k1)
    r = np.sqrt((ks + .6) * n / math.pi)
    th = ks * PHI
    R26, R27 = rad(total(d - 1)), rad(total(d))
    w0, w1 = grow_window(T, d)
    x_ = np.clip((r - R26) / (R27 - R26), 0, 1) ** (1 / 1.7)
    tk = w0 + (w1 - w0) * x_
    fl = .45 if d == 27 else .25
    q = np.clip((t - (tk - fl)) / fl, 0, 1)
    shown = q > 0
    rr = r * (1 + (.7 if d == 27 else .12) * (1 - q) ** 2) * s
    sw = (1 - q) * .9
    x, y = CX0 + rr * np.cos(th + sw), CY - rr * np.sin(th + sw)
    px = max(3, int(round(.95 * math.sqrt(n) * s)))
    for i in np.nonzero(shown)[0][::-1]:
        if -px < x[i] < G.W + px and -px < y[i] < G.H + px:
            blit(img, tok(px, int(ks[i] * 7919 % 64), 0), x[i], y[i], float(min(1, q[i] * 2)))
    # the landing front: a thin bright ring
    ov = img.copy()
    cv2.circle(ov, (int(CX0), int(CY)), int(front_d(t, T, d) * s), (255, 226, 170), 3, cv2.LINE_AA)
    cv2.addWeighted(ov, .6, img, .4, 0, img)


# ---------------- the million ----------------
def draw_million(img, s, alpha=1.0, wash=.45, deep=0.0):
    """the $1,000,000 disc (area = value), textured with the re-engraved notes; centre (540, CY)"""
    Rp = R_M * s
    x0, y0 = max(0, int(CX0 - Rp - 2)), max(0, int(CY - Rp - 2))
    x1, y1 = min(G.W, int(CX0 + Rp + 3)), min(G.H, int(CY + Rp + 3))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    xs = (np.arange(x0, x1, dtype=np.float32) + .5 - CX0) / s
    ys = -(np.arange(y0, y1, dtype=np.float32) + .5 - CY) / s
    xx, yy = np.meshgrid(xs, ys)
    pyr = A.note_pyramid()

    def layer(ncw):
        px = ncw * s
        lvl = 0
        while lvl + 1 < len(pyr) and pyr[lvl + 1].shape[1] >= px:
            lvl += 1
        tex = pyr[lvl]
        th, tw = tex.shape[:2]
        u = (np.mod(xx.astype(np.float64) / ncw, 1) * tw).astype(np.float32)
        v = ((1 - np.mod(yy.astype(np.float64) / (ncw * NCH / NCW), 1)) * th).astype(np.float32)
        return cv2.remap(tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    nw = NCW * s
    if nw >= 120:
        col = layer(NCW)
    else:
        uu = math.log2(120 / nw)
        m_, f = math.floor(uu), uu - math.floor(uu)
        col = layer(NCW * 2 ** m_) * (1 - f) + layer(NCW * 2 ** (m_ + 1)) * f
    wg = float(np.clip((nw - 300) / 260, 0, 1))
    if wg > 0:
        gt = A.guilloche_tile()
        z = math.log2(s)
        f = z - math.floor(z)
        acc = 0
        for size, wt in ((380 * 2 ** f, 1 - f), (190 * 2 ** f, f)):
            gu = (np.mod(xx.astype(np.float64) * s / size, 1) * gt.shape[1]).astype(np.float32)
            gv = (np.mod(-yy.astype(np.float64) * s / size, 1) * gt.shape[0]).astype(np.float32)
            acc = acc + wt * cv2.remap(gt, gu, gv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        col = col * (1 - wg) + (acc * 1.12 + 6) * wg
    col = col * np.array((.78, .92, .86), np.float32)
    tint = np.array((40, 110, 84), np.float32) * (1 - deep) + np.array((20, 64, 52), np.float32) * deep
    col = col * (1 - wash) + tint * wash
    rr = np.hypot(xx, yy) * s
    m = np.clip(Rp - rr + .5, 0, 1) * alpha
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (col * m[..., None] + roi * (1 - m[..., None])).astype(np.uint8)


def million_ring(img, s, a=1.0, dashed=False, col=IVORY):
    Rp = int(R_M * s)
    if Rp > 6000 or a <= 0:
        return
    ov = img.copy()
    if dashed:
        n = max(24, int(Rp / 9))
        for i in range(0, n, 2):
            cv2.ellipse(ov, (int(CX0), int(CY)), (Rp, Rp), 0, 360 * i / n, 360 * (i + 1) / n, col, 3, cv2.LINE_AA)
    else:
        cv2.circle(ov, (int(CX0), int(CY)), Rp + 4, col, 3, cv2.LINE_AA)
        cv2.circle(ov, (int(CX0), int(CY)), Rp + 10, col, 1, cv2.LINE_AA)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)


def million_veil(img, s, a, scale=1.0, cx=CX0, cy=CY):
    Rp = R_M * s * scale
    if Rp < 1 or a <= 0:
        return
    ov = img.copy()
    cv2.circle(ov, (int(cx), int(cy)), int(Rp), (40, 120, 90), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, .26 * a, img, 1 - .26 * a, 0, img)
    ov = img.copy()
    cv2.circle(ov, (int(cx), int(cy)), int(Rp), (150, 230, 190), 2, cv2.LINE_AA)
    if Rp > 14:
        cv2.circle(ov, (int(cx), int(cy)), int(Rp - 6), (150, 230, 190), 1, cv2.LINE_AA)
    cv2.addWeighted(ov, .8 * a, img, 1 - .8 * a, 0, img)


# ---------------- opening ----------------
def opening(img, t, T):
    """the million as a fan of notes that opens into a full rosette around one small cent; then the camera dives
    into the cent, which becomes the first coin of the spiral"""
    L1 = T["L"][1]
    e1 = M.prog(t, 0, .45, M.CONTROL)
    e2 = M.prog(t, .75, .55, M.CONTROL)
    dive = camera(t, T) / (430.0 / R_M)
    fa = 1 - M.prog(t, 1.25, .35)
    if fa > 0:
        blade = fan_blade()
        sc = 1.0 * dive ** .5
        bh = blade.shape[0] * sc
        n = 24
        for i in range(n):
            th0 = -76 + 152 * (i % 15) / 14 if i < 15 else None
            full = -180 + 360 * i / n
            th = M.lerp(th0 if th0 is not None else 0, full, e2) * (e1 if th0 is not None else 1)
            al = fa if (i < 15 or e2 > 0) else 0
            if i >= 15:
                al *= e2
            r = math.radians(th)
            cx, cy = CX0 + bh / 2 * math.sin(r), CY - bh / 2 * math.cos(r)
            if al > 0 and sc < 6:
                G.over_center(img, blade, cx, cy, alpha=al, scale=sc, rot=-th)
        G.over_center(img, strap(), CX0, CY + 330 * sc, alpha=fa * e1 * (1 - e2 * .3), scale=min(2, sc))
    # the cent: small, tossed at once; it becomes coin 0 at the centre
    s = camera(t, T)
    toss = M.prog(t, .05, .9)
    lift = 80 * 4 * toss * (1 - toss)
    k = M.prog(t, 1.0, L1 - 1.0, M.CONTROL)
    Rr = max(40, .535 * s) if k > 0 else 40
    Rr = M.lerp(40, .535 * s_of(1), M.prog(t, 1.25, L1 - 1.25, (.7, 0, .3, 1))) if t >= 1.25 else 40
    y = M.lerp(CY - lift, CY, k)
    tilt = M.lerp(abs(math.cos(toss * 3 * math.pi)), 1.0, M.prog(t, .9, .4))
    G.shadow(img, CX0, y + Rr * .95, Rr * .9, Rr * .2, .45)
    A1.coin_3d(img, CX0, y, Rr, max(.08, tilt), edge_px=max(2, Rr * .1 * (1 - tilt) + 2))
    oa = 1 - M.prog(t, L1 - .1, .1)
    if oa > 0:
        Ty.put(img, "$1 million now.", 540, 200, 86, 900, GOLD, "mm", oa, tag="o1")
        Ty.put(img, "Or a penny that doubles", 540, 290, 46, 850, IVORY, "mm", oa, tag="o2")
        Ty.put(img, "daily for 30 days?", 540, 350, 46, 850, IVORY, "mm", oa, tag="o3")
        Ty.put(img, "You keep every payment.", 540, 1420, 34, 800, (214, 226, 218), "mm", oa, tag="o4")


# ---------------- frame ----------------
def frame(t, T, tl, end):
    L = T["L"]
    d = day_shown(t, T)
    img = table().copy()
    s = camera(t, T)
    X = T["X"]
    V.frame.tag = None
    frame.coins = None
    if t < T["M0"]:
        crossed = t >= X
        fa = 1.0 if t >= L[1] else M.prog(t, .8, .5)
        zoom_in = float(np.clip(math.log10(max(s / (430.0 / R_M), 1)) / 2.5, 0, 1))
        draw_million(img, s, fa, wash=.45 + .4 * zoom_in, deep=zoom_in)
        if not crossed:
            million_ring(img, s, fa)
        if t >= L[1]:
            cas = T["C0"] <= t < T["C1"]
            dl = 26 if cas else d
            m = day_level(T, dl)
            m_prev = day_level(T, dl - 1) if dl > 1 else m
            km = M.prog(t, L[dl], .18) if (m != m_prev and not cas) else 1.0
            wave = landing_wave(t, T, dl, m)
            if km < 1:                                # grouping: smaller coins merge into grouped coins
                draw_disc(img, s, total(dl), m_prev, dl, 1.0)
            settled = draw_disc(img, s, total(dl), m, dl, km, wave=wave)
            frame.coins = (min(total(dl), settled * 4 ** m), total(dl), m)
            nd = dl + 1 if dl < 30 else None
            if cas:
                storm(img, T, t, s, m)
            elif nd and nd >= 28 and pay_window(T, nd)[0] <= t < L[nd]:
                storm(img, T, t, s, m, nd)
            elif nd and nd != 27 and pay_window(T, nd)[0] <= t < L[nd]:
                incoming(img, T, t, s, nd, m, dl)
        if crossed:
            ra = M.prog(t, X, .35)
            million_veil(img, s, ra)
            million_ring(img, s, ra, dashed=True)
            Rp = R_M * s
            Ty.put(img, "$1,000,000", CX0, CY, int(np.clip(Rp / 4, 26, 60)), 900, IVORY, "mm", ra, tag="mref")
        if 20 <= d and t < X:
            la = M.prog(t, L[20] - .1, .3)
            Rp = R_M * s
            y = CY - Rp * .62
            soft_halo(img, CX0, y + 26, 240, 70, .55 * la)
            Ty.put(img, "$1,000,000", CX0, y, 62, 900, IVORY, "mm", la, tag="fname")
            Ty.put(img, "area = dollar value (whole discs)", CX0, y + 56, 30, 900, (232, 244, 236), "mm", la, tag="fsub")
        day20(img, t, T, s)
        if t < L[1]:
            opening(img, t, T)
    else:
        finale(img, t, T)
    tag = V.frame.tag
    if T["X"] <= t < T["C1"] + .8 or T["L"][20] <= t < T["L"][21]:
        tag = None
    hud(img, t, T, d)
    if tag:
        txt, tx, ty, ta = tag
        soft_halo(img, tx, ty, 260, 34, .7 * ta)
        Ty.put(img, txt, tx, ty, 32, 900, (255, 226, 176), "mm", ta, tag="inc")
    Ty.cta_block(img, CTA, 1450, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=40, px2=60, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1462, ink=IVORY, accent=GOLD, px=38, maxw=880)
        cap.hide = [(T["cta"] - .08, end + 1), (0, L[1] + .35)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1600, 26, 700, (176, 190, 200), "mm")
    img[:] = np.clip(img.astype(np.int16) + fine_grain(), 0, 255).astype(np.uint8)
    frame.state = (shown_cents(t, T), frame.coins)
    return img


def landing_wave(t, T, dl, m):
    """as a payment closes onto the disc, a light runs round its new ring"""
    if dl < 2:
        return None
    w = (t - T["L"][dl]) / .45
    if not (0 <= w < 1):
        return None
    n = 4 ** m
    k0 = total(dl - 1) / n

    def f(k):
        if k < k0:
            return 1.0
        ang = ((k * PHI) / (2 * math.pi)) % 1
        return 1.0 + .0 * ang
    return f


def day20(img, t, T, s):
    L = T["L"]
    b21 = pay_window(T, 21)[0]
    a = M.prog(t, L[20] + .02, .2) * (1 - M.prog(t, b21 - .12, .12))
    if a <= 0:
        return
    rc = rad(total(20)) * s
    ph = ((t - L[20]) * 1.6) % 1
    ov = img.copy()
    cv2.circle(ov, (int(CX0), int(CY)), int(rc + 8 + 50 * ph), (255, 214, 170), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, a * (1 - ph), img, 1 - a * (1 - ph), 0, img)
    x, y = CX0 + rc * .7 + 10, CY - rc * .7 - 10
    ov = img.copy()
    G.line(ov, (x, y + 20), (x + 60, y + 120), IVORY, 2)
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)
    soft_halo(img, x + 190, y + 162, 190, 64, .6 * a)
    Ty.put(img, "1.05%", x + 66, y + 150, 56, 900, (255, 214, 170), "lm", a, tag="p20")
    Ty.put(img, "of the million", x + 66, y + 198, 28, 800, IVORY, "lm", a, tag="p20b")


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
    incC = incorporating(t, T)
    cas = (d == 27 and t < T["C1"]) or incC is not None
    cents = shown_cents(t, T)
    X = T["X"]
    win = X <= t < min(T["C1"] + .75, L[28] - .05)
    nd = d + 1 if 1 <= d < 30 else None
    inc = nd is not None and nd != 27 and pay_window(T, nd)[0] <= t < L[nd]
    if k < .5:
        dd_ = incC[0] if incC else d
        lab = f"DAY {d}" if win else (f"Day {dd_}" if cas else f"Day {d} total")
        Ty.put(img, lab, 540, 206, 80 if win else 64, 900, GOLD if win else IVORY, "mm", 1 - 2 * k, tag="day")
        if win:
            wa = M.prog(t, X, .15)
            sc = 1 + .18 * (1 - M.prog(t, X, .45, M.CONTROL))
            Ty.put(img, "THE PENNY WINS.", 540, 392, int(56 * sc), 900, IVORY, "mm", wa, tag="win")
        elif d >= 28 and not cas:
            Ty.put(img, f"{total(d) / MILLION_C:.2f} times the million", 540, 384, 40, 900, (255, 220, 160), "mm",
                   (1 - 2 * k) * M.prog(t, L[d], .2), tag="ratio")
        elif cas:
            Ty.put(img, f"day {dd_} payment joining: +{usd(pay(dd_))}", 540, 392, 30, 800, COPPER, "mm", 1 - 2 * k, tag="today")
        elif inc:
            Ty.put(img, f"next payment: +{usd(pay(nd))}", 540, 372, 30, 900, (255, 214, 160), "mm", 1 - 2 * k, tag="today")
        else:
            Ty.put(img, f"paid today: +{usd(pay(d))}", 540, 372, 30, 800, COPPER, "mm", 1 - 2 * k, tag="today")
    if k > .5:
        Ty.put(img, "after 30 days", 540, 196, 34, 800, IVORY, "mm", 2 * k - 1, tag="aft")
    k2 = M.prog(k, .5, .5)
    if cas:
        Ty.put(img, "running total", 540, 276, 26, 800, COPPER, "mm", tag="run")
        Ty.put(img, usd(cents), 540, 334, 50, 900, (255, 214, 160) if cents >= MILLION_C else (236, 186, 130), "mm", tag="tot")
    else:
        pop = 1.0
        for t0 in (T["C1"], L[30]):
            if t0 <= t < t0 + .45:
                pop = 1 + .14 * (1 - M.prog(t, t0, .45, M.CONTROL))
        Ty.put(img, usd(cents), 540, M.lerp(316, 274, k2), int(M.lerp(56, 92, k2) * pop), 900,
               (255, 230, 150) if cents >= MILLION_C else GOLD, "mm", tag="tot")
    if k > 0:
        ra = M.prog(k, .5, .3) * (1 - M.prog(t, T["M0"] + .3, .2))
        Ty.put(img, f"{total(30) / MILLION_C:.2f} times the million", 540, 374, 40, 900, (255, 220, 160), "mm", ra, tag="ratio2")
        sa = M.prog(t, T["M0"] + .5, .2) * (1 - M.prog(t, T["M0"] + .95, .2))
        Ty.put(img, f"the same {total(30):,} pennies", 540, 364, 32, 800, COPPER, "mm", sa, tag="same")
        qa = M.prog(t, T["M0"] + 1.15, .3)
        Ty.put(img, "Theoretical stacks: 1.52 mm per penny.", 540, 350, 32, 800, (214, 222, 234), "mm", qa, tag="fq1")
        Ty.put(img, "Heights to scale, widths exaggerated.", 540, 394, 32, 800, (214, 222, 234), "mm", qa, tag="fq2")
    if k == 0 and not win and not cas and d < 28 and t >= L[1]:
        m = day_level(T, d)
        if m > 0:
            soft_halo(img, 540, 432, 270, 26, .6)
            Ty.put(img, f"each coin drawn = about {4 ** m:,} pennies", 540, 432, 28, 800, (236, 214, 178), "mm", tag="leg")


# ---------------- finale ----------------
def earth_view(t, T):
    e = M.prog(t, T["M0"] + .4, 1.3, M.CONTROL)
    k = M.prog(t, T["P0"], .85, M.CONTROL)
    Rp = math.exp(M.lerp(math.log(2900), math.log(420), k))
    top = M.lerp(1260, 570, k) + (1 - e) * 760
    li = tuple(np.array(M.lerp(np.array((-.75, -.35, .45)), np.array((-.35, -.55, .76)), k)))
    return 540.0, top + Rp, Rp, Rp / EARTH_KM, li, e, k


def bases(cx, cy, Rp):
    out = {}
    for kind, th in (("cu", TH_CU), ("em", TH_EM)):
        r = math.radians(th)
        out[kind] = (cx + Rp * math.sin(r), cy - Rp * math.cos(r))
    return out


DISC_C = (330.0, 790.0)                              # where the day-30 disc unspools


def unspool_times(T, N):
    """coins leave from the outermost inward, one continuous ribbon that accelerates"""
    rank = (N - 1 - np.arange(N)) / max(N - 1, 1)             # 0 for the outermost coin
    return T["M0"] + .3 + .75 * rank ** .75


def leave_time(T, k, n):
    """coins leave in the order they were paid: centre first, day 30's outer half last (the height doubles at the end)"""
    day = coin_day(np.asarray(k) * n)
    u = np.clip((day - 18) / 12, 0, 1)
    return T["M0"] + .3 + 1.25 * u ** 1.4 + (np.asarray(k) * 0.618 % 1) * .05


def finale(img, t, T):
    cx, cy, Rp, ppkm, light, e, kz = earth_view(t, T)
    dark = np.zeros_like(img)
    dark[:] = (3, 7, 16)
    st = getattr(finale, "stars", None)
    if st is None:
        finale.stars = st = G.stars(260, 11)
    G.draw_stars(dark, st, t)
    cv2.addWeighted(dark, e, img, 1 - e, 0, img)
    if e > 0:                                         # the planet keeps turning under the CTA
        draw_earth(img, cx, cy, Rp, t + 4.0 * max(0.0, t - T["P0"]), e, light)
    b = bases(cx, cy, Rp)
    wcu, wem = M.lerp(70, 24, kz), M.lerp(52, 18, kz)
    hcu, hem = H_ALL_KM * ppkm, H_MIL_KM * ppkm
    # the whole disc moves aside, then unspools from its edge as one continuous ribbon of coins into the stack:
    # the disc stays whole and shrinks, the stack grows by exactly the cents that have arrived
    mv = M.prog(t, T["M0"], .35, M.CONTROL)
    s = s_of(30) * M.lerp(1, .74, mv)
    dcx, dcy = M.lerp(CX0, DISC_C[0], mv), M.lerp(CY, DISC_C[1], mv)
    m = day_level(T, 30)
    n = 4 ** m
    N = int(math.ceil(total(30) / n))
    kall = np.arange(N)
    val = np.minimum((kall + 1) * n, total(30)) - kall * n           # exact cents per drawn coin (residual included)
    tl, fly = unspool_times(T, N), .55
    arrived = tl + fly <= t
    bxc, byc = b["cu"][0], 1260.0
    if t < T["R1"] + .05:
        remaining = int(np.searchsorted(-tl[::-1], -t)) if False else int((tl > t).sum())
        # coins leave from the outside in: the remaining disc is coins 0 .. remaining-1
        rem_c = int(min(total(30), remaining * n)) if remaining < N else total(30)
        got0 = int(val[arrived].sum())
        top_y = byc - hcu * got0 / total(30)
        fin = M.prog(t, T["M0"] + .3 + .75 * .72, .75 * .28 + .45, M.CONTROL)
        dcx, dcy = M.lerp(dcx, bxc, fin), M.lerp(dcy, top_y - rad(rem_c) * s, fin)
        if remaining > 0:                              # the last coins tighten to the stack's width as they arrive
            sr = s * M.lerp(1, min(1, wcu / max(1e-6, 2 * rad(rem_c) * s)), fin)
            dcy2 = M.lerp(dcy, top_y - rad(rem_c) * sr, fin)
            draw_disc(img, sr, rem_c, m, 30, 1.0, cx=dcx, cy=dcy2)
        # the million (a reference, not coins) folds into its own 152 km stack first
        vk = M.prog(t, T["M0"] + .1, .5, M.CONTROL)
        bx, by = b["em"][0], 1260.0
        if vk < 1:
            million_veil(img, s * (1 - vk) + 1e-6, 1 - vk * .3, 1.0, M.lerp(dcx, bx, vk), M.lerp(dcy, by - hem / 2, vk))
        if vk > 0:
            draw_stack(img, bx, by, wem, hem * vk, "em", cap=vk > .9)
        got = int(val[arrived].sum())
        if got > 0:
            draw_stack(img, bxc, byc, wcu, hcu * got / total(30), "cu", cap=True)
        fl = np.nonzero((tl <= t) & ~arrived)[0]
        if len(fl):
            q = (t - tl[fl]) / fly
            q = q * q * (3 - 2 * q)
            x0, y0, th = positions(kall[fl], n, s, dcx, dcy)
            # every coin follows the same path: off the disc's right edge, round and down onto the top of the stack
            ex = np.full(len(fl), bxc)
            arr_before = np.cumsum(val[::-1])[::-1]                    # cents of coins at or beyond k (they leave first)
            ey = byc - hcu * (arr_before[kall[fl]] / total(30))
            gx, gy = M.lerp(dcx + 260 * s / s_of(30), bxc, fin), M.lerp(dcy - 40, top_y - 20, fin)
            x = (1 - q) ** 2 * x0 + 2 * (1 - q) * q * gx + q * q * ex
            y = (1 - q) ** 2 * y0 + 2 * (1 - q) * q * gy + q * q * ey
            px0 = max(3, int(round(.95 * math.sqrt(n) * s)))
            for i in range(len(fl) - 1, -1, -1):
                pxi = max(3, int(round(M.lerp(px0, wcu, q[i]))))
                rgb, a = tok(pxi, int(kall[fl[i]] * 7919 % 64), 0)
                sq = .16 + .84 * abs(math.cos(q[i] * math.pi * 1.25)) * (1 - q[i] ** 3)   # tumbling coins
                h = max(2, int(pxi * sq))
                sp = (cv2.resize(rgb, (pxi, h), interpolation=cv2.INTER_AREA),
                      cv2.resize(a, (pxi, h), interpolation=cv2.INTER_AREA)[..., None])
                blit(img, sp, x[i], y[i])
        return
    draw_stack(img, b["em"][0], b["em"][1], wem, hem, "em")
    draw_stack(img, b["cu"][0], b["cu"][1], wcu, hcu, "cu", sweep=(t * .45) % 1)
    mx0, my0 = b["em"][0] - wem / 2, b["em"][1] - hem
    cx1, cy0 = b["cu"][0] + wcu / 2, b["cu"][1] - hcu
    la = M.prog(t, T["km"], .35)
    if la > 0:
        Ty.put(img, "1,632 km", cx1 + 20, cy0 + 22, 60, 900, IVORY, "lm", la, tag="fkm")
        Ty.put(img, "of pennies", cx1 + 20, cy0 + 78, 34, 800, (226, 232, 238), "lm", la, tag="fkm2")
        soft_halo(img, mx0 - 90, my0 + 4, 110, 26, .6 * la)
        Ty.put(img, "$1M: 152 km", mx0 - 12, my0 + 4, 34, 900, GOLD, "rm", la, tag="fm")
    ra = M.prog(kz, .62, .3)
    if ra > 0:
        bxc, byc = b["cu"]
        ov = img.copy()
        nseg = 40
        for i in range(0, nseg, 2):
            p0 = (M.lerp(cx, bxc, i / nseg), M.lerp(cy, byc, i / nseg))
            p1 = (M.lerp(cx, bxc, (i + 1) / nseg), M.lerp(cy, byc, (i + 1) / nseg))
            G.line(ov, p0, p1, IVORY, 3)
        for qq in (.25, .5, .75):
            qx, qy = M.lerp(cx, bxc, qq), M.lerp(cy, byc, qq)
            G.line(ov, (qx - 14, qy), (qx + 14, qy), IVORY, 3)
        G.circle(ov, (cx, cy), 5, IVORY)
        cv2.addWeighted(ov, ra, img, 1 - ra, 0, img)
        soft_halo(img, cx - 120, M.lerp(cy, byc, .55) + 18, 140, 50, .55 * ra)
        Ty.put(img, "Earth's radius", cx - 26, M.lerp(cy, byc, .55), 34, 900, IVORY, "rm", ra, tag="er1")
        Ty.put(img, "6,371 km", cx - 26, M.lerp(cy, byc, .55) + 42, 34, 800, (222, 230, 240), "rm", ra, tag="er2")
        Ty.put(img, "about a quarter of", cx1 + 20, cy0 + 124, 30, 800, (210, 222, 234), "lm", ra, tag="fr1")
        Ty.put(img, "Earth's radius", cx1 + 20, cy0 + 168, 30, 800, (210, 222, 234), "lm", ra, tag="fr2")


# ---------------- sound ----------------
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
        ev.append((_reg(f"r_gather{d}", lambda dur=b1 - b0, d=d: (V._flip(dur, d) * .55).astype(np.float32)), b0))
        ev.append((f"q_land{d}", b1 - .01))
    ev.append((_reg("r_rain", lambda dur=T["C1"] - T["C0"]: V._rain(dur)), T["C0"]))
    ev += [("q_low", L[20] - .03), ("q_slam", T["X"] - .02)]
    for i in range(11):
        ev.append((f"q_tick{i}", T["M0"] + .35 + 1.2 * (i / 10) ** .75 + .55))
    ev += [("q_swell", T["M0"] + .2), ("q_glass", T["P0"] + .2)]
    return ev


def display(t, T):
    shown, coins = getattr(frame, "state", (0, None))
    out = [("holdings shown = model", shown, shown_cents(t, T))]
    if coins:
        settled_cents, completed, m = coins
        out.append(("settled coins = completed total", settled_cents, completed))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["C0"] - .05, T["X"] + 1.6, .3), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.3, display=display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .5, 1.2, 1.5, T["L"][2] - .2, T["L"][4] - .15, T["L"][9],
                                                   T["L"][16], T["L"][20] + .3, T["L"][24], T["C0"] + .55, T["X"] + .2,
                                                   T["C1"] + .3, T["L"][29], T["L"][30] + .5, T["M0"] + .9,
                                                   T["M0"] + 1.6, T["P0"] + 1.0, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
