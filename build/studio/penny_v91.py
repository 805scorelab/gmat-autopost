"""805 Score Lab: The Penny That Doubles v91 (directive V9.1 under Master Prompt V10.8). One production timeline.

Model (authoritative; every label and quantitative graphic comes from it):
  day n pays 2^(n-1) cents; after n days the recipient holds 2^n - 1 cents (all payments kept).
Mechanism: every new day arrives as a CLONE of the whole stack so far plus one more coin (the payment always equals
everything before it + 1 cent). The camera zooms out to keep the top in view (live scale bar), so the past keeps
shrinking into the lower half. The $1,000,000 pile flies into a gauge that stays on screen: 1.05% full on day 20,
overflowing on day 27. The ground is the Earth's surface at every scale (radius 6,371 km), so the closing pull-back
reveals the planet with the stack standing on it: height to scale (US cent 1.52 mm), width not to scale.
Not queued."""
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
import penny_art_v91 as A  # noqa: E402

ID = "studio-v91-penny"
CENT_M, EVEREST_M, EARTH_R = 0.00152, 8848.86, 6_371_000.0
MILLION_C = 100_000_000


def pay(d):
    return 2 ** (d - 1)


def total(d):
    return 2 ** d - 1 if d > 0 else 0


def usd(c):
    return f"${c / 100:,.2f}"


# --- model checks (directive s.10, 14, 16) ---
assert [usd(pay(1)), usd(total(1)), usd(pay(10)), usd(total(10)), usd(pay(20)), usd(total(20)), usd(total(26)),
        usd(total(27)), usd(pay(30)), usd(total(30))] == ["$0.01", "$0.01", "$5.12", "$10.23", "$5,242.88", "$10,485.75",
                                                         "$671,088.63", "$1,342,177.27", "$5,368,709.12", "$10,737,418.23"]
assert all(pay(d) == total(d - 1) + 1 for d in range(1, 31))
assert total(30) == 1_073_741_823 and abs(total(30) * CENT_M - 1_632_087.57) < .01
assert abs(MILLION_C * CENT_M - 152_000) < 1e-6
assert round(total(30) * CENT_M / EVEREST_M) == 184 and abs(total(30) / MILLION_C - 10.737) < 1e-3
DAY_CROSS = next(d for d in range(1, 31) if total(d) > MILLION_C)
assert DAY_CROSS == 27 and abs(total(20) / MILLION_C - .0104857) < 1e-6
IVORY, GOLD, COPPER, MINT = (244, 236, 220), (246, 206, 118), (232, 156, 92), G.MINT
GY0, TOPY = 1280, 590                     # ground line and top of the stack view during growth

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Day one pays a cent. Each day pays double, and you keep every payment.",
                show="Day 1 pays a cent. Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: just over ten thousand dollars.", show="Day 20: just over *10 thousand* dollars."),
         R.Beat(say="Day twenty seven: it passes a million.", show="Day 27: it *passes a million.*"),
         R.Beat(say="Day thirty: over ten million.", show="Day 30: over *10 million.*"),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")


def times(tl):
    T = dict(penny=word_t(tl, 0, "penny"), b1=tl[1]["start"], b1e=tl[1]["end"], d20w=word_t(tl, 2, "20"), b2e=tl[2]["end"],
             passes=word_t(tl, 3, "passes"), b4=tl[4]["start"], d30w=word_t(tl, 4, "30"), cta=tl[5]["start"])
    d = {0: T["penny"] - .15}
    d[1] = d[0] + .55
    for k in range(2, 7):                                    # individual coins: a clone and one more coin each day
        d[k] = d[1] + (k - 1) * .62
    a, b = d[6], T["d20w"] - .05
    for k in range(7, 21):
        d[k] = a + (b - a) * (k - 6) / 14
    c, e = max(T["b2e"] - .1, d[20] + 1.2), T["passes"] - .05
    for k in range(21, 28):
        d[k] = c + (e - c) * (k - 20) / 7
    f, g = d[27] + 1.1, T["d30w"] + .05
    for k in range(28, 31):
        d[k] = f + (g - f) * (k - 27) / 3
    for k, v in d.items():
        T[f"d{k}"] = v
    T["earth"] = d[30] + .25
    return T


def D(T, k):
    return T[f"d{k}"]


def state(t, T):
    """(completed day, transition progress 0..1 toward the next day)"""
    if t < D(T, 1):
        return 0, M.prog(t, D(T, 0), D(T, 1) - D(T, 0))
    d = max(k for k in range(1, 31) if D(T, k) <= t)
    if d == 30:
        return 30, 0.0
    return d, M.prog(t, D(T, d), D(T, d + 1) - D(T, d))


def stack_h(t, T):
    d, k = state(t, T)
    if d == 30:
        return total(30) * CENT_M
    grow = M.prog(k, .05, .8, M.CONTROL)
    return (total(d) + grow * pay(d + 1)) * CENT_M


def cam(t, T):
    """ground line and pixels per metre; the stack view keeps the top near 80% of the view, then the Earth reveal"""
    h = stack_h(t, T)
    Hs = max(h / .8, .016)
    ppm_s = (GY0 - TOPY) / Hs
    e = M.prog(t, T["earth"], 1.8, M.CONTROL)
    ppm_f = 700 / EARTH_R
    ppm = math.exp(M.lerp(math.log(ppm_s), math.log(ppm_f), e))
    gy = M.lerp(GY0, 610, e)
    return gy, ppm, e


# ---------------- environment ----------------
def background(img, ppm, gy, t):
    H = (GY0 - TOPY) / ppm                                    # metres of view
    k = float(np.clip((math.log10(H) - 3.3) / 1.8, 0, 1))     # 2 km .. 120 km: from editorial navy to space
    top = np.array([M.lerp(a, b, k) for a, b in zip((18, 30, 46), (2, 4, 12))], np.float32)
    bot = np.array([M.lerp(a, b, k) for a, b in zip((40, 58, 70), (10, 18, 40))], np.float32)
    yy = np.linspace(0, 1, G.H, dtype=np.float32)[:, None, None]
    img[:] = (top * (1 - yy) + bot * yy).astype(np.uint8)
    pool = getattr(background, "pool", None)
    if pool is None:
        Y, X = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
        background.pool = pool = np.exp(-(((X - 540) / 420) ** 2 + ((Y - 900) / 520) ** 2))[..., None] * np.array((60, 44, 26), np.float32)
    img[:] = np.clip(img + pool * (1 - k), 0, 255).astype(np.uint8)
    if k > .2:
        st = getattr(background, "stars", None)
        if st is None:
            rng = np.random.default_rng(11)
            background.stars = st = [(rng.uniform(0, G.W), rng.uniform(0, G.H), rng.uniform(.5, 1.7), rng.uniform(.4, 1)) for _ in range(260)]
        for x, y, r, b in st:
            G.circle(img, (x, y), r, tuple(int(c * b * (k - .2) / .8) for c in (230, 234, 246)))


@functools.lru_cache(1)
def _earth_tex():
    """original procedural geography (not a map of the real Earth): land masses from layered noise"""
    rng = np.random.default_rng(805)
    h, w = 720, 1440
    n = np.zeros((h, w), np.float32)
    for cell, amp in ((180, 1), (80, .5), (32, .25), (12, .12), (5, .06)):
        g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
        n += amp * cv2.resize(g, ((w // cell + 3) * cell, (h // cell + 3) * cell), interpolation=cv2.INTER_CUBIC)[:h, :w]
    n = (n - n.min()) / (n.max() - n.min())
    sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)
    landk = sm(.54, .57, n)[..., None]
    dryk = sm(.66, .76, n)[..., None]
    ocean = np.array((18, 54, 96), np.float32) * (.8 + .4 * sm(.3, .56, n))[..., None]   # shelves lighter near coasts
    land = np.array((64, 100, 60), np.float32) * (1 - dryk) + np.array((146, 124, 84), np.float32) * dryk
    tex = ocean * (1 - landk) + land * landk
    lat = np.abs(np.linspace(-1, 1, h, dtype=np.float32))[:, None, None]
    ice = sm(.93, .97, lat) * 0
    tex = tex * (1 - ice) + np.array((226, 232, 238), np.float32) * ice
    # thin cloud streaks
    cl = np.zeros((h, w), np.float32)
    for cell, amp in ((60, 1), (20, .5)):
        g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
        cl += amp * cv2.resize(g, ((w // cell + 3) * cell, (h // cell + 3) * cell), interpolation=cv2.INTER_CUBIC)[:h, :w]
    cl = cv2.GaussianBlur(cl, (0, 0), 3, sigmaY=1)
    ck = sm(1.05, 1.35, cl)[..., None] * .35
    return tex * (1 - ck) + np.array((236, 240, 246), np.float32) * ck


def earth(img, cx, cy, Rp, t, alpha=1.0):
    """an orthographic Earth of radius Rp px centred (cx, cy), lit from the upper left, with atmosphere"""
    y0 = int(max(0, cy - Rp * 1.03))
    if y0 >= G.H:
        return
    ys = np.arange(y0, G.H, dtype=np.float32)[:, None]
    xs = np.arange(G.W, dtype=np.float32)[None, :]
    dx, dy = (xs - cx) / Rp, (ys - cy) / Rp
    rr = dx * dx + dy * dy
    inside = rr < 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    lat = np.arcsin(np.clip(dx * .55 + z * .0, -1, 1))       # texture poles sit at the left and right limbs
    lon = np.arctan2(-dy, z) + t * .12                        # slow rotation
    tex = _earth_tex()
    u = ((lon / (2 * math.pi)) % 1) * (tex.shape[1] - 1)
    v = (.5 - lat / math.pi) * (tex.shape[0] - 1)
    col = cv2.remap(tex, u.astype(np.float32).repeat(1, 0) if u.shape[0] == len(ys) else np.broadcast_to(u, rr.shape).astype(np.float32),
                    np.broadcast_to(v, rr.shape).astype(np.float32), cv2.INTER_LINEAR)
    L = np.array([-.55, .62, .56])
    L = L / np.linalg.norm(L)
    nd = np.clip(dx * L[0] + (-dy) * L[1] + z * L[2], 0, 1)
    shade = (.10 + .95 * nd)[..., None]
    rim = np.clip(1 - z, 0, 1) ** 3.0
    atm = np.array((70, 130, 210), np.float32)
    surf = col * shade * (1 - .35 * rim[..., None]) + atm * rim[..., None] * (.12 + .35 * nd[..., None])
    out = img[y0:].astype(np.float32)
    ring = (~inside) & (rr < 1.045 ** 2)
    glow = np.clip(1 - (np.sqrt(rr) - 1) / .045, 0, 1) * ring * (.25 + .75 * np.clip(dx * L[0] + (-dy) * L[1] + .3, 0, 1))
    a = inside[..., None] * alpha
    out = out * (1 - a) + surf * a
    out = out + atm * (glow[..., None] * .9 * alpha)
    img[y0:] = np.clip(out, 0, 255).astype(np.uint8)


def ground(img, gy, ppm, t, e):
    """the Earth's surface at every scale: flat ground while the curvature is below a pixel, then the planet"""
    Rp = EARTH_R * ppm
    if Rp < 60000:
        earth(img, 540, gy + Rp, Rp, t, 1.0)
    if Rp > 30000:
        a = float(np.clip((Rp - 30000) / 30000, 0, 1))
        g = img[int(gy):].astype(np.float32)
        yy = np.linspace(0, 1, g.shape[0], dtype=np.float32)[:, None, None]
        tone = np.array((26, 44, 40), np.float32) * (1 - .45 * yy)
        img[int(gy):] = (g * (1 - a) + tone * a).astype(np.uint8)
        img[int(gy):int(gy) + 3] = (np.array((70, 100, 88)) * a + img[int(gy):int(gy) + 3] * (1 - a)).astype(np.uint8)


# ---------------- landmarks ----------------
def person(img, gy, ppm):
    h = 1.8 * ppm
    if not 14 < h < 3000:
        return None
    x = 250
    r = h * .07
    c = (34, 46, 60)
    G.circle(img, (x, gy - h + r), r, c)
    G.rrect(img, (x - h * .12, gy - h + 2.2 * r, x + h * .12, gy - h * .46), max(1, h * .05), c)
    G.rrect(img, (x - h * .1, gy - h * .48, x - h * .015, gy), max(1, h * .03), c)
    G.rrect(img, (x + h * .015, gy - h * .48, x + h * .1, gy), max(1, h * .03), c)
    return x, gy - h


def tower(img, gy, ppm):
    h = 50 * ppm                                              # a 50 m building (illustrative reference height)
    if not 10 < h < 3000:
        return None
    w = h * .32
    x0 = 110
    G.rrect(img, (x0, gy - h, x0 + w, gy), 0, (40, 52, 70))
    G.rrect(img, (x0 + w * .82, gy - h, x0 + w, gy), 0, (28, 38, 52))
    if h > 60:
        for fy in range(1, 16):
            y = gy - h * fy / 16
            for fx in range(3):
                G.rrect(img, (x0 + w * (.12 + fx * .25), y + h / 64, x0 + w * (.27 + fx * .25), y + h / 32), 0, (226, 196, 130) if (fx + fy) % 3 else (90, 98, 110))
    return x0 + w / 2, gy - h


def everest(img, gy, ppm):
    h = EVEREST_M * ppm
    if not 4 < h < 1100:
        return None
    w = h * 2.6
    cx = 790
    pts = [(cx - w / 2, gy), (cx - w * .15, gy - h * .78), (cx, gy - h), (cx + w * .12, gy - h * .84), (cx + w / 2, gy)]
    G.poly(img, pts, (58, 70, 90))
    G.poly(img, [(cx - w * .15, gy - h * .78), (cx, gy - h), (cx + w * .12, gy - h * .84), (cx + w * .05, gy - h * .76),
                 (cx - w * .06, gy - h * .83)], (226, 232, 242))
    return cx, gy - h


# ---------------- the stack ----------------
SHADES = [np.array(c, np.float32) for c in ((206, 128, 68), (226, 152, 90), (188, 112, 56), (216, 140, 80))]


def stack(img, t, T, gy, ppm):
    """the coins / day layers, the clone in flight and the extra coin; returns geometry for labels"""
    d, k = state(t, T)
    cpx = CENT_M * ppm
    wpx = float(np.clip(.01905 * ppm, 150, 300))
    x0, x1 = 540 - wpx / 2, 540 + wpx / 2
    base_d = d
    clone = d < 30 and d >= 1 and k > 0
    G.shadow(img, 560, gy + 4, wpx * .75, 10, .5)

    def layer(day, y_bottom_m, y_top_m, dx=0.0, dy=0.0, a=1.0):
        yb, yt = gy - y_bottom_m * ppm + dy, gy - y_top_m * ppm + dy
        if yb < -20 or yt > G.H:
            return
        col = SHADES[day % 4]
        if cpx >= 3:                                          # individual coins
            n0, n1 = int(round(y_bottom_m / CENT_M)), int(round(y_top_m / CENT_M))
            for i in range(n0, n1):
                c1 = gy - i * cpx + dy
                c0 = c1 - cpx
                if c1 < -5 or c0 > G.H:
                    continue
                var = ((i * 2654435761) % 1000) / 1000 * .14 - .07
                jx = (((i * 40503) % 9) - 4) * min(1.0, cpx / 12)
                if a >= .999:
                    A.coin_edge(img, x0 + jx + dx, x1 + jx + dx, c0 + .4, c1 - .4, var + (.05 if day % 2 else -.03))
                else:
                    tmp = img[int(max(0, c0 - 2)):int(min(G.H, c1 + 2))].copy()
                    A.coin_edge(img, x0 + jx + dx, x1 + jx + dx, c0 + .4, c1 - .4, var)
                    img[int(max(0, c0 - 2)):int(min(G.H, c1 + 2))] = (img[int(max(0, c0 - 2)):int(min(G.H, c1 + 2))] * a + tmp * (1 - a)).astype(np.uint8)
        else:
            A.band(img, x0 + dx, x1 + dx, max(yt, -20), yb, col, lines=cpx * 6 if cpx * 6 >= 3 else 0)
            if yb - yt > 5:
                G.line(img, (x0 + dx, yt), (x1 + dx, yt), tuple(int(min(255, c * 1.3)) for c in col), 2)

    for day in range(1, base_d + 1):
        layer(day, total(day - 1) * CENT_M, total(day) * CENT_M)
    geo = dict(d=d, x0=x0, x1=x1, top=gy - total(d) * CENT_M * ppm)
    if clone:
        nd = d + 1
        old_h = total(d) * CENT_M
        # phase 1: the clone of everything so far appears beside the stack; phase 2: it rises onto the top
        p1 = M.prog(k, 0, .35, M.CONTROL)
        p2 = M.prog(k, .3, .45, M.CONTROL)
        p3 = M.prog(k, .72, .25, M.CONTROL)                     # the one extra coin
        dx = M.lerp(wpx * 1.15, 0, p2)
        dy = -M.lerp(0, old_h * ppm, p2) - 90 * math.sin(math.pi * p2)
        if cpx >= 3:
            for day in range(1, d + 1):
                layer(nd, total(day - 1) * CENT_M, total(day) * CENT_M, dx=dx, dy=dy, a=p1)
        else:
            A.band(img, x0 + dx, x1 + dx, gy - old_h * ppm + dy, gy + dy, SHADES[nd % 4] * (.75 + .25 * p1), lines=0)
        # extra coin
        ytop = gy - old_h * 2 * ppm
        yc = M.lerp(ytop - 160, ytop, p3)
        if p3 > 0 and cpx >= 1.2:
            A.coin_edge(img, x0, x1, yc - cpx, yc, .12) if cpx >= 3 else A.band(img, x0, x1, yc - max(cpx, 1.5), yc, SHADES[nd % 4])
        geo["clone"] = (dx, dy, p2, nd)
    # top face of the stack (the last coin's face, seen slightly from above)
    top_y = gy - stack_h(t, T) * ppm if not clone else geo["top"]
    if top_y > -40 and (d >= 1):
        ry = max(3, wpx * .1)
        cv2.ellipse(img, (540, int(top_y)), (int(wpx / 2), int(ry)), 0, 0, 360, (214, 140, 80), -1, cv2.LINE_AA)
        cv2.ellipse(img, (540, int(top_y)), (int(wpx / 2 * .86), int(ry * .86)), 0, 0, 360, (236, 168, 104), -1, cv2.LINE_AA)
    return geo


# ---------------- gauge: the $1,000,000 alternative stays on screen ----------------
GX0, GX1, GY_TOP, GY_BOT = 900, 944, 640, 1140


def gauge(img, t, T, alpha):
    if alpha <= 0:
        return
    if alpha < .999:                                          # fade by blending a fully drawn gauge
        layer = img.copy()
        _gauge(layer, t, T, 1.0)
        img[:] = (layer.astype(np.float32) * alpha + img.astype(np.float32) * (1 - alpha)).astype(np.uint8)
        return
    _gauge(img, t, T, 1.0)


def _gauge(img, t, T, alpha):
    d, _ = state(t, T)
    ratio = total(d) / MILLION_C
    c = lambda col, a=1.0: tuple(int(v * alpha * a) for v in col)
    G.rrect(img, (GX0 - 6, GY_TOP - 6, GX1 + 6, GY_BOT + 6), 14, c((10, 14, 22)))
    G.rrect(img, (GX0, GY_TOP, GX1, GY_BOT), 10, c((34, 44, 58)))
    fill = min(ratio, 1.0) * (GY_BOT - GY_TOP)
    if fill > 0:
        G.rrect(img, (GX0 + 4, GY_BOT - max(fill, 3), GX1 - 4, GY_BOT - 2), 7, c(COPPER))
    G.line(img, (GX0 - 12, GY_TOP), (GX1 + 12, GY_TOP), c(GOLD), 3)
    icon = getattr(gauge, "icon", None)
    if icon is None:
        p = A.cash_pile()
        gauge.icon = icon = cv2.resize(p, (110, 98), interpolation=cv2.INTER_AREA)
    ic = icon.copy()
    ic[..., 3] = (ic[..., 3] * alpha).astype(np.uint8)
    G.over_center(img, ic, (GX0 + GX1) / 2, GY_TOP - 64)
    Ty.put(img, "$1M", (GX0 + GX1) / 2, GY_TOP - 126, 30, 900, GOLD, "mm", alpha, tag="g1m")
    if 15 <= d < DAY_CROSS:
        pct = 100 * ratio
        lab = f"{pct:.2f}%" if pct < 10 else f"{pct:.1f}%"
        Ty.put(img, lab, GX0 - 14, GY_BOT - max(fill, 3), 30, 900, COPPER, "rm", alpha, tag="gpct")
    if d >= DAY_CROSS:
        Ty.put(img, f"{ratio:.2f}\u00d7" if ratio < 10 else f"{ratio:.1f}\u00d7", GX0 - 14, GY_TOP + 40, 40, 900, GOLD, "rm", alpha, tag="gx")


# ---------------- frame ----------------
def put_free(img, s, x, y, px, w, col, anchor, tag, a=1.0):
    adv, cap = Ty.measure(s, px, w)
    x0 = x - adv if anchor[0] == "r" else x - adv / 2 if anchor[0] == "m" else x
    box = (x0, y - cap, x0 + adv, y + cap)
    if not any(a0 < box[2] and box[0] < a1 and b0 < box[3] and box[1] < b1 for _, (a0, b0, a1, b1) in Ty.REG):
        Ty.put(img, s, x, y, px, w, col, anchor, a, tag=tag)


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    gy, ppm, e = cam(t, T)
    background(img, ppm, gy, t)
    ground(img, gy, ppm, t, e)
    d, k = state(t, T)
    # landmarks (true heights)
    pp = person(img, gy, ppm)
    tw = tower(img, gy, ppm)
    ev = everest(img, gy, ppm)
    # the $1,000,000 line in the scene (152 km of pennies)
    my = gy - MILLION_C * CENT_M * ppm
    crossed = d >= DAY_CROSS
    if -10 < my < gy - 6 and d >= 22 and e < .3:
        flash = M.pulse(t, D(T, DAY_CROSS), .9) if hasattr(M, "pulse") else 0
        col = GOLD if not crossed else (255, 240, 190)
        for x in range(70, 1010, 30):
            G.line(img, (x, my), (x + 18, my), col, 3 + int(3 * flash))
        if flash > 0:
            light = np.zeros_like(img)
            G.line(light, (0, my), (G.W, my), (120, 90, 30), 18)
            G.glow(img, light, sigma=16, gain=2.0 * flash)
    if d >= 1 or t >= D(T, 0):
        geo = stack(img, t, T, gy, ppm)
    # the opening: the cash pile and the hero penny
    if t < D(T, 1) + .05:
        fly = M.prog(t, D(T, 0) - .25, .7, M.CONTROL)            # the pile flies into the gauge
        p = A.cash_pile()
        sc = M.lerp(1.0 + .03 * min(t, 2.0), .16, fly)
        px, py = M.lerp(310, (GX0 + GX1) / 2, fly), M.lerp(840, GY_TOP - 64, fly)
        spr = cv2.resize(p, (int(p.shape[1] * sc), int(p.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        if fly < 1:
            G.shadow(img, px + 10, py + 300 * sc, 300 * sc, 24 * sc, .45 * (1 - fly))
            G.over_center(img, spr, px, py)
        land = M.prog(t, D(T, 0), D(T, 1) - D(T, 0), M.CONTROL)
        cx_, cy_ = M.lerp(800, 540, land), M.lerp(1000, gy - 20, land)
        Rr = M.lerp(118, 150, land)
        tilt = M.lerp(.42 + .2 * math.sin(t * 2.6), .16, land)
        if land < 1:
            A.coin_3d(img, cx_, cy_, Rr, tilt)
        ok = 1 - M.prog(t, D(T, 0) - .3, .35)
        if ok > 0:
            Ty.put(img, "$1,000,000", 300, 470, 64, 900, GOLD, "mm", ok, tag="o1")
            Ty.put(img, "right now", 300, 528, 34, 800, (226, 216, 196), "mm", ok, tag="o2")
            Ty.put(img, "1\u00a2", 800, 470, 64, 900, COPPER, "mm", ok, tag="o3")
            Ty.put(img, "doubling daily, 30 days", 800, 528, 30, 800, (226, 196, 170), "mm", ok, tag="o4")
            Ty.put(img, "Which would you take?", 540, 300, 50, 900, IVORY, "mm", ok, tag="o5")
    gauge(img, t, T, M.prog(t, D(T, 0) + .3, .3) * (1 - M.prog(t, T["earth"], .45)))
    # brackets: today's layer vs everything before (days 2-26)
    if 'geo' in locals() and 2 <= d < DAY_CROSS and k < .25 and e == 0:
        lo_y = gy - total(d - 1) * CENT_M * ppm
        top_y = gy - total(d) * CENT_M * ppm
        ba = min(M.prog(t, D(T, 2), .4), 1 - M.prog(t, T["d20w"] - .3, .3) if d >= 20 else 1)
        if ba > 0 and lo_y - top_y > 40:
            xr = geo["x1"] + 22
            c = tuple(int(v * ba) for v in GOLD)
            for (ya, yb, x, s_, lab, col) in ((top_y, lo_y, xr, 1, f"day {d}", GOLD), (lo_y, gy, geo["x0"] - 22, -1, "all days before", (200, 214, 230))):
                cc = tuple(int(v * ba) for v in col)
                G.line(img, (x, ya + 2), (x, yb - 2), cc, 3)
                G.line(img, (x, ya + 2), (x - s_ * 12, ya + 2), cc, 3)
                G.line(img, (x, yb - 2), (x - s_ * 12, yb - 2), cc, 3)
                Ty.put(img, lab, x + s_ * 14, (ya + yb) / 2, 28, 900, col, "lm" if s_ > 0 else "rm", ba, tag=f"br{s_}")
            if d <= 6:
                Ty.put(img, "+ 1\u00a2", xr + 14, top_y - 4, 26, 900, GOLD, "lm", ba, tag="plus")
    # HUD
    if d >= 1 and e < .5:
        ha = 1 - M.prog(e, 0, .5)
        Ty.put(img, f"Day {d}", 540, 262, 76, 900, IVORY, "mm", ha, tag="day")
        Ty.put(img, usd(total(d)), 540, 340, 50, 900, GOLD if d < DAY_CROSS else (255, 232, 160), "mm", ha, tag="tot")
        Ty.put(img, f"today: {usd(pay(d))}", 540, 392, 30, 800, COPPER, "mm", ha, tag="today")
    # day 20 and day 27 moments
    a20 = M.prog(t, D(T, 20) + .1, .3) * (1 - M.prog(t, D(T, 21) - .15, .2))
    if a20 > 0:
        G.rrect(img, (130, 432, 950, 498), 33, tuple(int(c * a20) for c in (40, 22, 18)))
        Ty.put(img, "20 of 30 days gone: barely 1% of the million", 540, 465, 31, 900, (255, 196, 170), "mm", a20, tag="m20")
    a27 = M.prog(t, D(T, 27) - .05, .25) * (1 - M.prog(t, D(T, 28) - .1, .25))
    if a27 > 0:
        G.rrect(img, (110, 428, 970, 502), 37, tuple(int(c * a27) for c in (60, 46, 14)))
        Ty.put(img, "Day 27: the penny passes $1,000,000", 540, 465, 36, 900, (255, 230, 150), "mm", a27, tag="m27")
        vig = getattr(frame, "vig", None)
        if vig is None:
            Y, X = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
            frame.vig = vig = (np.clip(np.hypot((X - 540) / 540, (Y - 960) / 960) - .55, 0, 1) ** 1.5)[..., None] * np.array((90, 70, 20), np.float32)
        img[:] = np.clip(img + vig * M.pulse(t, D(T, 27), 1.0), 0, 255).astype(np.uint8)
    # landmark labels (true heights)
    if pp and 40 < (gy - pp[1]) < 900:
        put_free(img, "1.8 m", pp[0], pp[1] - 22, 26, 800, (214, 222, 232), "mm", "lp")
    if tw and 40 < (gy - tw[1]) < 900:
        put_free(img, "50 m building", max(tw[0], 150), tw[1] - 22, 26, 800, (214, 222, 232), "mm", "lt")
    if ev and 30 < (gy - ev[1]) < 900:
        put_free(img, "Everest 8,849 m", 950, max(ev[1] - 26, 560), 26, 800, (214, 222, 232), "rm", "le")
    if 480 < my < gy - 30 and d >= 22 and e < .3:
        G.rrect(img, (62, my - 48, 470, my - 8), 20, (10, 14, 24))
        Ty.put(img, "$1,000,000 in pennies: 152 km", 76, my - 28, 26, 900, GOLD, "lm", tag="lmil")
    # live scale bar (proportional dimension: height)
    if d >= 1 and e < .2:
        Hm = (GY0 - TOPY) / ppm
        Lraw = .3 * Hm
        ex = 10 ** math.floor(math.log10(Lraw))
        L = max(m * ex for m in (1, 2, 5) if m * ex <= Lraw)
        px = L * ppm
        xb = 74
        G.line(img, (xb, gy), (xb, gy - px), (226, 232, 240), 3)
        for yy_ in (gy, gy - px):
            G.line(img, (xb - 9, yy_), (xb + 9, yy_), (226, 232, 240), 3)
        lab = f"{L * 1000:g} mm" if L < .01 else f"{L * 100:g} cm" if L < 1 else f"{L:g} m" if L < 1000 else f"{L / 1000:,.0f} km"
        adv, capx = Ty.measure(lab, 26, 900)
        for (lx, ly) in ((xb + 14, gy - px / 2), (xb + 14, gy - px - 22)):
            box = (lx, ly - capx, lx + adv, ly + capx)
            if not any(a0 < box[2] and box[0] < a1 and b0 < box[3] and box[1] < b1 for _, (a0, b0, a1, b1) in Ty.REG):
                Ty.put(img, lab, lx, ly, 26, 900, (226, 232, 240), "lm", tag="sbar")
                break
    sn = M.prog(t, D(T, 3), .4) * (1 - M.prog(t, T["earth"], .3))
    if sn > 0:
        Ty.put(img, "height to scale (1.52 mm per cent); width not to scale", 540, gy + 40, 25, 700, (176, 194, 188), "mm", sn, tag="sn")
    # the planetary finale
    if e > 0:
        Rp = EARTH_R * ppm
        sh = total(30) * CENT_M * ppm
        top = gy - sh
        fa = M.prog(e, .6, .3)
        if fa > 0:
            xb = 540 + 150 / 2 + 26
            cc = tuple(int(v * fa) for v in IVORY)
            G.line(img, (xb, top), (xb, gy), cc, 3)
            for yy_ in (top, gy):
                G.line(img, (xb - 10, yy_), (xb + 10, yy_), cc, 3)
            Ty.put(img, "1,632 km", xb + 18, top + sh * .45, 46, 900, IVORY, "lm", fa, tag="fkm")
            Ty.put(img, "of pennies", xb + 18, top + sh * .45 + 52, 28, 800, (214, 222, 232), "lm", fa, tag="fkm2")
            m_y = gy - MILLION_C * CENT_M * ppm
            G.line(img, (540 - 150 / 2 - 34, m_y), (540 - 150 / 2 - 6, m_y), tuple(int(v * fa) for v in GOLD), 3)
            Ty.put(img, "$1M: 152 km", 540 - 150 / 2 - 42, m_y, 26, 900, GOLD, "rm", fa, tag="fm")
        ta = M.prog(e, .4, .35)
        if ta > 0:
            Ty.put(img, "$10,737,418.23", 540, 262, 76, 900, GOLD, "mm", ta, tag="ftot")
            Ty.put(img, "every payment kept, 30 days", 540, 330, 30, 800, (226, 216, 196), "mm", ta, tag="fsub")
            Ty.put(img, "theoretical stack height; width not to scale", 540, 380, 25, 700, (176, 190, 204), "mm", ta, tag="fq")
    # CTA, captions, handle
    if t >= T["cta"] - .3:
        pa = M.prog(t, T["cta"] - .3, .4)
        G.rrect(img, (110, 1340, 970, 1490), 40, tuple(int(c * pa * .8) for c in (8, 10, 18)))
    Ty.cta_block(img, CTA, 1398, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=58, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1436, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (170, 186, 196), "mm")
    frame.state = (d, k, stack_h(t, T))
    return img


# ---------------- sound: copper ----------------
def _coin(f0=2600, dur=.32, seed=0):
    rng = np.random.default_rng(seed)
    n = int(S.SR * dur)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for ratio, amp, dec in ((1.0, 1, 14), (1.52, .6, 18), (2.13, .45, 22), (2.79, .3, 28), (3.41, .2, 34)):
        f = f0 * ratio * (1 + rng.uniform(-.01, .01))
        x += (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)
    click = rng.normal(0, 1, n).astype(np.float32) * np.exp(-tt * 400)
    return (x * .5 + click * .25) * .5


def _cascade(count, spread=.12, seed=1):
    out = np.zeros(int(S.SR * (spread + .4)), np.float32)
    rng = np.random.default_rng(seed)
    for i in range(count):
        c = _coin(rng.uniform(2300, 3100), .3, seed + i) * rng.uniform(.5, 1)
        o = int(rng.uniform(0, spread) * S.SR)
        out[o:o + len(c)] += c[:len(out) - o]
    return out / max(1, np.abs(out).max()) * .7


def _bell():
    n = int(S.SR * 3.2)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for f, a in ((261.6, 1), (392.0, .7), (523.3, .6), (659.3, .35), (1046.5, .2)):
        x += (a * np.sin(2 * np.pi * f * tt) * np.exp(-1.1 * tt)).astype(np.float32)
    return x / np.abs(x).max() * .55


def _swell():
    n = int(S.SR * 2.6)
    tt = np.arange(n) / S.SR
    env = np.sin(np.pi * np.clip(tt / 2.6, 0, 1)) ** 2
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((65.4, 1), (98.0, .6), (130.8, .4), (196.0, .2)))
    return (x * env / 2.2 * .6).astype(np.float32)


S.register("cu_one", lambda: _coin(2700, .4, 3))
for _n in range(1, 7):
    S.register(f"cu_{_n}", lambda _n=_n: _cascade(min(2 ** (_n - 1), 12), .05 + .03 * _n, _n))
S.register("cu_tick", lambda: _coin(3300, .18, 9) * .4)
S.register("cu_low", lambda: (S.pluck(98, 1.4, .3) * .5).astype(np.float32))
S.register("cu_bell", _bell)
S.register("cu_swell", _swell)


def events(T):
    ev = [("cu_one", D(T, 1) - .03)]
    for k in range(2, 7):
        ev.append((f"cu_{k}", D(T, k) - .12))
    for k in range(7, 31):
        if k != DAY_CROSS:
            ev.append(("cu_tick", D(T, k) - .02))
    ev += [("cu_low", D(T, 20)), ("cu_bell", D(T, DAY_CROSS) - .02), ("cu_swell", T["earth"] - .2)]
    return ev


def display(t, T):
    d, k, h = getattr(frame, "state", (0, 0, 0))
    out = []
    if d >= 1:
        out.append(("stack inside its two valid days", total(d) * CENT_M - 1e-9 <= h <= total(min(d + 1, 30)) * CENT_M + 1e-9, True))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(D(T, DAY_CROSS) - .1, D(T, DAY_CROSS) + 1.4, .5), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.55, display=display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, 1.0, D(T, 1) + .1, D(T, 3) - .25, D(T, 6) + .1, D(T, 11), D(T, 15), D(T, 20) + .4,
                                                   D(T, 23), D(T, 27) + .2, D(T, 29), T["earth"] + 1.2, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
