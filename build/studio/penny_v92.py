"""805 Score Lab: The Penny That Doubles v92 (directive V9.2, Master Prompt V11.3). One production timeline.

Model (authoritative): day n pays 2^(n-1) cents; after n days the recipient holds 2^n - 1 cents (every payment kept).
Graphic argument: the $1,000,000 alternative is converted into the same unit, a stack of 100,000,000 cents (152 km,
US cent 1.52 mm thick), standing beside the penny's stack on the same scale from the first seconds. Days 1-6 arrive as
falling coins (1, 2, 4, 8, 16, 32); later days arrive as one block of coins as tall as everything before it (plus one
coin). The camera keeps the penny stack's top in view; at day 20 it glances up the full million tower (1.05%); on day
27 the penny stack passes the million's top. The ground is the Earth's surface at every scale; the closing pull-back
shows both stacks standing on the planet: 152 km vs 1,632 km (height to scale; width not to scale; theoretical).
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
import penny_world_v92 as Wd  # noqa: E402

ID = "studio-v92-penny"
CENT_M, EVEREST_M, EARTH_R = 0.00152, 8848.86, 6_371_000.0
MILLION_C = 100_000_000
MILLION_M = MILLION_C * CENT_M


def pay(d):
    return 2 ** (d - 1) if d >= 1 else 0


def total(d):
    return 2 ** d - 1 if d > 0 else 0


def usd(c):
    return f"${c / 100:,.2f}"


assert [usd(total(1)), usd(total(10)), usd(total(20)), usd(total(26)), usd(total(27)), usd(total(30)), usd(pay(30))] == \
    ["$0.01", "$10.23", "$10,485.75", "$671,088.63", "$1,342,177.27", "$10,737,418.23", "$5,368,709.12"]
assert all(pay(d) == total(d - 1) + 1 for d in range(1, 31))
assert abs(MILLION_M - 152_000) < 1e-6 and abs(total(30) * CENT_M - 1_632_087.57) < .01
assert abs(total(30) / MILLION_C - 10.737) < 1e-3 and next(d for d in range(31) if total(d) > MILLION_C) == 27
assert abs(total(20) / MILLION_C - .0104857) < 1e-7
IVORY, GOLD, COPPER = (244, 236, 222), (240, 204, 120), (232, 156, 92)
GY0, TOPY = 1290, 610
XM0, XP0 = 400, 680                                      # the million stack and the penny stack (centres)
XM, XP = XM0, XP0

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Day one pays a cent. Each day pays double, and you keep every payment.",
                show="Day 1 pays a cent. Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: just over ten thousand dollars.", show="Day 20: just over *10 thousand* dollars."),
         R.Beat(say="Day twenty seven: it passes a million.", show="Day 27: it *passes a million.*"),
         R.Beat(say="Day thirty: over ten million.", show="Day 30: over *10 million.*"),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")


# ---------------- timeline ----------------
def times(tl):
    T = dict(penny=word_t(tl, 0, "penny"), b1=tl[1]["start"], d20w=word_t(tl, 2, "20"), b2e=tl[2]["end"],
             passes=word_t(tl, 3, "passes"), d30w=word_t(tl, 4, "30"), cta=tl[5]["start"])
    s = {}
    s[1] = max(T["penny"] - .35, 1.45)                     # day n's payment starts arriving at s[n] and has landed by s[n+1]
    for d, dur in zip(range(2, 7), (.5, .52, .56, .6, .66)):
        s[d] = s[d - 1] + (.55 if d == 2 else dur)
    a, b = s[6] + .7, T["d20w"] - .25
    for d in range(7, 21):
        s[d] = a + (b - a) * (d - 7) / 13
    s[21] = max(T["b2e"] - .05, s[20] + 1.9)              # day 20 glance happens in between
    c, e = s[21], T["passes"] - .55
    for d in range(22, 28):
        s[d] = c + (e - c) * (d - 21) / 6
    f, g = s[27] + 1.25, T["d30w"] - .2
    for d in range(28, 31):
        s[d] = f + (g - f) * (d - 28) / 2
    s[31] = s[30] + .5                                     # day 30 has landed
    for d, v in s.items():
        T[f"s{d}"] = v
    T["glance"] = s[20] + .6
    T["earth"] = s[31] + .05
    return T


def S_(T, d):
    return T[f"s{d}"]


def day_of(t, T):
    """the day whose payment is arriving or has arrived (labels lead the graphic: explicit transition)"""
    if t < S_(T, 1):
        return 0, 0.0
    d = max(k for k in range(1, 31) if S_(T, k) <= t)
    k = M.prog(t, S_(T, d), S_(T, d + 1) - S_(T, d))
    return d, k


def landed(t, T):
    """cents graphically in the penny stack (monotone; between two valid totals)"""
    d, k = day_of(t, T)
    if d == 0:
        return 0.0
    if d <= 6:
        n = pay(d)
        got = sum(1 for i in range(n) if k >= coin_land_k(i, n))
        return float(total(d - 1) + got)
    g = M.prog(k, .1, .55, M.CONTROL)
    return total(d - 1) + g * pay(d)


def coin_land_k(i, n):
    return .3 + .55 * (i / max(1, n - 1)) if n > 1 else .55


def camera(t, T):
    """ground line y and pixels per metre (log-smooth); glance at day 20; planetary pull-back at the end"""
    d, k = day_of(t, T)
    tgt = lambda dd: max(total(dd) * CENT_M / .78, .02)
    if d == 0:
        Hm = .02
    else:
        prev = tgt(d - 1) if d > 1 else .02
        Hm = math.exp(M.lerp(math.log(prev), math.log(tgt(d)), M.prog(k, 0, .7, M.CONTROL)))
    # the day-20 glance up the million tower and back
    gl = M.prog(t, T["glance"] - .1, .55, M.CONTROL) * (1 - M.prog(t, S_(T, 21) - .5, .5, M.CONTROL))
    if gl > 0:
        Hm = math.exp(M.lerp(math.log(Hm), math.log(MILLION_M / .86), gl))
    ppm = (GY0 - TOPY) / Hm
    e = M.prog(t, T["earth"], 2.2, M.CONTROL)
    drift = M.prog(t, T["earth"] + 2.2, 4.0)              # slow continuing pull-back while the result is read
    Rf = M.lerp(1500, 1150, drift)
    ppm_f = Rf / EARTH_R
    gy = GY0
    if e > 0:
        ppm = math.exp(M.lerp(math.log(ppm), math.log(ppm_f), e))
        gy = M.lerp(GY0, 1060 + (1500 - Rf) * .25, e)
    return gy, ppm, e, gl


# ---------------- stacks ----------------
@functools.lru_cache(8)
def face_ellipse(w, ry):
    f = A.cent_face()
    return cv2.resize(f, (max(2, int(w)), max(2, int(2 * ry))), interpolation=cv2.INTER_AREA)


def ridged(img, xc, w, y_top, y_bot, tint, ppm, seams=()):
    """a coin column at grouped scale: cylinder shading + coin-edge ridges every 4 px + gold day seams"""
    x0, x1 = xc - w / 2, xc + w / 2
    Y0, Y1 = int(max(0, y_top)), int(min(G.H, y_bot))
    if Y1 <= Y0:
        return
    col = np.array(tint, np.float32)
    A.band(img, x0, x1, Y0, Y1, col)
    reg = img[Y0:Y1, int(max(0, x0)):int(min(G.W, x1))].astype(np.float32)
    yy = np.arange(Y0, Y1, dtype=np.float32)[:, None, None]
    ridge = 1 - .16 * (((yy - y_bot) % 4.0) < 1.2)
    img[Y0:Y1, int(max(0, x0)):int(min(G.W, x1))] = np.clip(reg * ridge, 0, 255).astype(np.uint8)
    for sy in seams:
        if Y0 < sy < Y1:
            G.line(img, (x0, sy), (x1, sy), (250, 214, 150), 1)


def coin_column(img, xc, w, gy, n_cents, ppm, seam_days=None, tint=(204, 128, 70), top_face=True):
    """n_cents stacked from the ground: individual coins while a coin is >= 3 px thick, else a ridged column"""
    cpx = CENT_M * ppm
    h = n_cents * CENT_M * ppm
    top = gy - h
    if cpx >= 3:
        n_vis = int(min(n_cents, math.ceil((gy + 10) / cpx)))
        for i in range(n_vis):
            c1 = gy - i * cpx
            var = ((i * 2654435761) % 1000) / 1000 * .14 - .07
            jx = (((i * 40503) % 9) - 4) * min(1.0, cpx / 14)
            A.coin_edge(img, xc - w / 2 + jx, xc + w / 2 + jx, c1 - cpx + .4, c1 - .4, var)
    else:
        seams = []
        if seam_days:
            for dd in range(1, seam_days + 1):
                sy = gy - total(dd) * CENT_M * ppm
                if gy - sy > 5:
                    seams.append(sy)
        ridged(img, xc, w, top, gy, tint, ppm, seams)
    if top_face and top > -60 and n_cents >= 1:
        ry = max(3.0, w * .13)
        G.over_center(img, face_ellipse(int(w), int(ry)), xc, top)
    return top


def falling(img, t, T, gy, ppm, w):
    """days 1-6: the day's payment falls as individual spinning coins onto the stack"""
    d, k = day_of(t, T)
    if not 1 <= d <= 6:
        return
    n = pay(d)
    cpx = CENT_M * ppm
    base = total(d - 1)
    for i in range(n):
        lk = coin_land_k(i, n)
        if k >= lk:
            continue
        st = lk - .32
        f = M.prog(k, st, .32, M.ACCEL if hasattr(M, "ACCEL") else M.CONTROL)
        if f <= 0:
            continue
        y_land = gy - (base + i + 1) * cpx
        y = M.lerp(TOPY - 380, y_land, f)
        x = XP + (i % 4 - 1.5) * 26 * (1 - f) * (1 if n > 1 else 0)
        tilt = .15 + .55 * abs(math.cos((1 - f) * 7 + i))
        A.coin_3d(img, x, y + cpx / 2, w / 2, tilt, edge_px=max(2, cpx))


def block(img, t, T, gy, ppm, w):
    """days 7-30: the day's payment arrives as one block of coins, as tall as everything before (+1 coin)"""
    d, k = day_of(t, T)
    if d < 7:
        return None
    g = M.prog(k, .1, .55, M.CONTROL)
    if g >= 1:
        return None
    h_prev = total(d - 1) * CENT_M * ppm
    h_new = pay(d) * CENT_M * ppm
    y_bot_final = gy - h_prev
    y_bot = M.lerp(y_bot_final - max(h_new, 300) * 1.2, y_bot_final, g)
    ap = min(1, k * 6)
    lay = img.copy()
    ridged(lay, XP, w, y_bot - h_new, y_bot, (226, 150, 86), ppm)
    G.over_center(lay, face_ellipse(int(w), int(max(3, w * .13))), XP, y_bot - h_new)
    img[:] = (lay * ap + img * (1 - ap)).astype(np.uint8)
    return y_bot


# ---------------- frame ----------------
def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    gy, ppm, e, gl = camera(t, T)
    XM, XP = XM0 - 70 * e, XP0 - 110 * e                    # the finale shifts left to keep labels inside the safe area
    Hm = (GY0 - TOPY) / ppm
    kspace = Wd.sky(img, Hm, t)
    Rp = EARTH_R * ppm
    # environments by scale (true heights against the same ground)
    city = float(np.clip((7000 - Hm) / 3500, 0, 1)) * float(np.clip((Hm - 25) / 40, 0, 1))
    mnt = float(np.clip((Hm - 9000) / 7000, 0, 1)) * float(np.clip((900_000 - Hm) / 400_000, 0, 1))
    cld = float(np.clip((Hm - 1500) / 1500, 0, 1)) * float(np.clip((120_000 - Hm) / 60_000, 0, 1))
    pk = Wd.mountains(img, gy, ppm, mnt) if mnt > 0 else None
    tower = Wd.skyline(img, gy, ppm, city) if city > 0 else None
    Wd.clouds(img, gy, ppm, cld, t)
    if Rp < 60000:
        Wd.planet(img, 540, gy + Rp, Rp, t)
    pf = float(np.clip((2500 - Hm) / 1800, 0, 1))
    if Rp > 30000:
        a = float(np.clip((Rp - 30000) / 30000, 0, 1))
        Wd.plaza(img, gy, ppm, pf * a)
        Wd.terrain(img, gy, ppm, (1 - pf) * a)
    w = float(np.clip(.01905 * ppm, 130, 260)) if e == 0 else M.lerp(130, 70, e)
    # the million stack (100,000,000 cents) appears out of the cash pile
    mk = M.prog(t, .9, .7, M.CONTROL)
    if mk > 0:
        n_m = MILLION_C if mk >= 1 else MILLION_C * mk
        lay = img.copy() if mk < 1 else img
        mtop = coin_column(lay, XM, w, gy, n_m, ppm, tint=(196, 150, 96))
        if mk < 1:
            img[:] = (lay * mk + img * (1 - mk)).astype(np.uint8)
    else:
        mtop = None
    # the penny stack
    n_p = landed(t, T)
    ptop = coin_column(img, XP, w, gy, n_p, ppm, seam_days=day_of(t, T)[0] - (0 if day_of(t, T)[1] >= .65 else 1), top_face=n_p >= 1) if n_p >= 1 else gy
    falling(img, t, T, gy, ppm, w)
    block(img, t, T, gy, ppm, w)
    # the opening: the cash pile (fully in frame) and the single penny
    if t < 1.7:
        out_k = M.prog(t, .85, .75, M.CONTROL)
        pile = A.cash_pile()
        sc = .86 * (1 + .02 * t)
        spr = cv2.resize(pile, (int(pile.shape[1] * sc), int(pile.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        spr[..., 3] = (spr[..., 3] * (1 - out_k)).astype(np.uint8)
        G.shadow(img, 330, GY0 + 6, 280, 22, .5 * (1 - out_k))
        G.over_center(img, spr, 330, GY0 - spr.shape[0] / 2 + 30 + 260 * out_k)
    if t < S_(T, 1) + .35:
        pk_ = M.prog(t, S_(T, 1) - .1, .45, M.CONTROL)
        cx_, cy_ = M.lerp(830, XP, pk_), M.lerp(GY0 - 40, gy - CENT_M * ppm * .5, pk_)
        A.coin_3d(img, cx_, cy_, M.lerp(54, w / 2, pk_), M.lerp(.4 + .25 * math.sin(t * 3), .14, pk_), edge_px=None if pk_ < 1 else max(2, CENT_M * ppm))
    oa = 1 - M.prog(t, .95, .3)
    if oa > 0:
        Ty.put(img, "Which would you take?", 540, 300, 52, 900, IVORY, "mm", oa, tag="o0")
        Ty.put(img, "$1,000,000", 330, 520, 70, 900, GOLD, "mm", oa, tag="o1")
        Ty.put(img, "right now", 330, 582, 34, 800, (214, 206, 190), "mm", oa, tag="o2")
        Ty.put(img, "1\u00a2", 800, 1050, 60, 900, COPPER, "mm", oa, tag="o3")
        Ty.put(img, "doubled daily for 30 days", 770, 1110, 27, 800, (226, 196, 170), "mm", oa, tag="o4")
    # day 27: the crossover
    x27 = M.prog(t, S_(T, 27) + .3, .9)
    if 0 < x27 < 1 and mtop is not None and e == 0:
        r = 40 + 420 * x27
        light = np.zeros_like(img)
        cv2.ellipse(light, (XM, int(mtop)), (int(r), int(r * .28)), 0, 0, 360, (150, 116, 40), 6, cv2.LINE_AA)
        G.line(light, (0, mtop), (G.W, mtop), (110, 86, 30), 8)
        G.glow(img, light, sigma=10, gain=2.2 * (1 - x27))
        rng = np.random.default_rng(27)
        for i in range(36):                               # copper sparks thrown off the crossing point
            a = rng.uniform(-math.pi, 0)
            sp = rng.uniform(120, 420)
            px, py = XP + math.cos(a) * sp * x27, mtop + math.sin(a) * sp * x27 + 300 * x27 ** 2
            G.circle(img, (px, py), 3 * (1 - x27) + 1, (255, 206, 130))
    # labels on the stacks
    mlab = M.prog(t, 1.3, .35) * (1 - M.prog(e, 0, .3))
    if mlab > 0 and mtop is not None:
        gw = M.prog(t, T["glance"] - .45, .2) * (1 - M.prog(t, S_(T, 21) - .1, .25))
        mlab = mlab * (1 - gw) if mtop < 520 else mlab
        if mlab <= 0:
            pass
        elif mtop < 420:
            Ty.put(img, "$1,000,000 in pennies \u2191 152 km", XM - w / 2 - 14, 700, 26, 900, (232, 210, 160), "rm", mlab, tag="mup") if False else None
            G.rrect(img, (XM - 148, 448, XM + 148, 512), 30, tuple(int(c * mlab) for c in (14, 18, 28)))
            Ty.put(img, "$1M in pennies \u2191", XM, 480, 30, 900, (238, 214, 160), "mm", mlab, tag="mup")
        elif mtop > 520:
            Ty.put(img, "$1M: 152 km", XM, mtop - 32, 30, 900, (238, 214, 160), "mm", mlab, tag="mtop")
    # HUD (synchronised with the arriving payment), on a soft dark band so it reads over the copper tower
    d, k = day_of(t, T)
    band = getattr(frame, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip(1 - np.abs(yy_ - 318) / 150, 0, 1) ** .8 * .62)[:, None, None]
    ba = (M.prog(t, S_(T, 1) - .2, .3) * (1 - M.prog(e, 0, .4))) if d >= 1 else 0
    if ba > 0:
        img[:] = (img * (1 - band * ba)).astype(np.uint8)
    if d >= 1 and e < .4:
        ha = 1 - M.prog(e, 0, .4)
        Ty.put(img, f"Day {d}", 540, 254, 76, 900, IVORY, "mm", ha, tag="day")
        Ty.put(img, f"total {usd(total(d))}", 540, 330, 46, 900, GOLD if d < 27 else (255, 230, 150), "mm", ha, tag="tot")
        Ty.put(img, f"today +{usd(pay(d))}", 540, 384, 30, 800, COPPER, "mm", ha, tag="today")
    a20 = M.prog(t, T["glance"] + .25, .3) * (1 - M.prog(t, S_(T, 21) - .45, .3))
    if a20 > 0:
        G.rrect(img, (150, 430, 930, 496), 33, tuple(int(c * a20) for c in (44, 22, 18)))
        Ty.put(img, "20 of 30 days: 1% of the million", 540, 463, 34, 900, (255, 196, 170), "mm", a20, tag="m20")
        Ty.put(img, "1.05%", XP + w / 2 + 16, gy - 26, 32, 900, (255, 196, 170), "lm", a20, tag="p20")
    a27 = M.prog(t, S_(T, 27) + .3, .25) * (1 - M.prog(t, S_(T, 28) - .1, .3))
    if a27 > 0:
        G.rrect(img, (100, 426, 980, 500), 37, tuple(int(c * a27) for c in (62, 46, 14)))
        Ty.put(img, "Day 27: the penny passes the million", 540, 463, 36, 900, (255, 230, 150), "mm", a27, tag="m27")
    # references with true heights
    if tower and city > .6 and 60 < gy - tower[1] < 900:
        Ty.put(img, "300 m", tower[0], tower[1] - 24, 26, 800, (210, 220, 232), "mm", city, tag="r300")
    if pk and mnt > .6 and 40 < gy - pk[1] < 900:
        Ty.put(img, "Everest 8,849 m", min(max(pk[0], 200), 880), pk[1] - 26, 26, 800, (214, 224, 236), "mm", mnt, tag="rev")
    # scale bar (height is the proportional dimension)
    if d >= 1 and e < .15:
        Lraw = .28 * Hm
        ex = 10 ** math.floor(math.log10(Lraw))
        L = max(m * ex for m in (1, 2, 5) if m * ex <= Lraw)
        px = L * ppm
        G.line(img, (70, gy), (70, gy - px), (222, 228, 236), 3)
        for yy_ in (gy, gy - px):
            G.line(img, (61, yy_), (79, yy_), (222, 228, 236), 3)
        lab = f"{L * 1000:g} mm" if L < .01 else f"{L * 100:g} cm" if L < 1 else f"{L:g} m" if L < 1000 else f"{L / 1000:,.0f} km"
        adv, capx = Ty.measure(lab, 25, 900)
        for (lx, ly) in ((84, gy - px / 2), (84, gy - px - 20)):
            box = (lx, ly - capx, lx + adv, ly + capx)
            if not any(a0 < box[2] and box[0] < a1 and b0 < box[3] and box[1] < b1 for _, (a0, b0, a1, b1) in Ty.REG):
                Ty.put(img, lab, lx, ly, 25, 900, (222, 228, 236), "lm", tag="sbar")
                break
    sn = M.prog(t, S_(T, 3), .4) * (1 - M.prog(e, 0, .2))
    if sn > 0:
        Ty.put(img, "height to scale (1.52 mm per cent); width not to scale", 540, gy + 42, 24, 700, (176, 192, 196), "mm", sn, tag="sn")
    # the planetary result
    if e > 0:
        fa = M.prog(e, .55, .35)
        sh = total(30) * CENT_M * ppm
        mh = MILLION_M * ppm
        top_p = gy - sh
        if fa > 0:
            xb = XP + w / 2 + 24
            c = tuple(int(v * fa) for v in IVORY)
            G.line(img, (xb, top_p), (xb, gy), c, 3)
            for yy_ in (top_p, gy):
                G.line(img, (xb - 10, yy_), (xb + 10, yy_), c, 3)
            Ty.put(img, "1,632 km", xb + 16, top_p + sh * .4, 52, 900, IVORY, "lm", fa, tag="fkm")
            Ty.put(img, "of pennies", xb + 16, top_p + sh * .4 + 54, 30, 800, (218, 226, 236), "lm", fa, tag="fkm2")
            Ty.put(img, "152 km", XM - w / 2 - 14, gy - mh - 4, 30, 900, (238, 214, 160), "rm", fa, tag="fm")
            Ty.put(img, "the million", XM - w / 2 - 14, gy - mh + 30, 24, 800, (220, 206, 176), "rm", fa, tag="fm2")
        ta = M.prog(e, .35, .35)
        if ta > 0:
            Ty.put(img, "$10,737,418.23", 540, 252, 82, 900, GOLD, "mm", ta, tag="ftot")
            Ty.put(img, "theoretical stack height; width not to scale", 540, 326, 25, 700, (180, 194, 210), "mm", ta, tag="fq")
    if t >= T["cta"] - .3:
        pa = M.prog(t, T["cta"] - .3, .4)
        G.rrect(img, (110, 1336, 970, 1490), 40, tuple(int(c * pa * .78) for c in (6, 8, 16)))
    Ty.cta_block(img, CTA, 1396, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=58, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1436, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (170, 186, 196), "mm")
    frame.state = (d, k, n_p)
    return img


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


def _slab(f0=180, seed=0):
    n = int(S.SR * .9)
    tt = np.arange(n) / S.SR
    body = np.sin(2 * np.pi * f0 * tt) * np.exp(-6 * tt) + .5 * np.sin(2 * np.pi * f0 * 2.7 * tt) * np.exp(-9 * tt)
    ring = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-d * tt) for f, a, d in ((1900, .25, 7), (2900, .15, 9), (4100, .08, 12)))
    return ((body * .7 + ring) * .45).astype(np.float32)


def _crossing():
    n = int(S.SR * 3.4)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for f, a in ((130.8, 1), (196.0, .8), (261.6, .7), (329.6, .5), (392.0, .45), (523.3, .3)):
        x += (a * np.sin(2 * np.pi * f * tt) * np.exp(-.9 * tt)).astype(np.float32)
    shimmer = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)
    for i in range(40):
        c = _coin(rng.uniform(2400, 3800), .3, i, .25)
        o = int(rng.uniform(0, 1.2) * S.SR)
        shimmer[o:o + len(c)] += c[:n - o]
    return (x / np.abs(x).max() * .55 + shimmer * .5).astype(np.float32)


def _swell():
    n = int(S.SR * 3.0)
    tt = np.arange(n) / S.SR
    env = np.sin(np.pi * np.clip(tt / 3.0, 0, 1)) ** 2
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((55.0, 1), (82.4, .6), (110.0, .45), (164.8, .25)))
    return (x * env / 2.3 * .6).astype(np.float32)


S.register("p_coin", lambda: _coin(2700, .4, 3))
for _i in range(8):
    S.register(f"p_c{_i}", lambda _i=_i: _coin(2500 + 110 * _i, .3, _i + 10, .42))
S.register("p_slab", lambda: _slab(160, 1))
S.register("p_slab2", lambda: _slab(120, 2))
S.register("p_low", lambda: (S.pluck(98, 1.6, .25) * .5).astype(np.float32))
S.register("p_cross", _crossing)
S.register("p_swell", _swell)


def events(T):
    ev = [("p_coin", S_(T, 1) + .2)]
    for d in range(2, 7):
        n = pay(d)
        dur = S_(T, d + 1) - S_(T, d)
        for i in range(min(n, 8)):
            j = int(i * (n - 1) / max(1, min(n, 8) - 1)) if n > 1 else 0
            ev.append((f"p_c{(d + i) % 8}", S_(T, d) + coin_land_k(j, n) * dur - .01))
    for d in range(7, 31):
        dur = S_(T, d + 1) - S_(T, d)
        if d != 27:
            ev.append(("p_slab" if d < 24 else "p_slab2", S_(T, d) + .62 * dur))
    ev += [("p_low", T["glance"]), ("p_cross", S_(T, 27) + .3), ("p_swell", T["earth"] - .1)]
    return ev


def display(t, T):
    d, k, n = getattr(frame, "state", (0, 0, 0))
    out = []
    if d >= 1:
        out.append(("penny stack between valid totals", total(d - 1) - 1e-9 <= n <= total(d) + 1e-9, True))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(S_(T, 27), S_(T, 27) + 1.6, .5), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.6, display=display, allow=("sbar",),
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .9, 1.5, S_(T, 2) + .3, S_(T, 4) + .3, S_(T, 6) + .4, S_(T, 12), S_(T, 17),
                                                   S_(T, 20) + .2, T["glance"] + .7, S_(T, 24), S_(T, 27) + .5, S_(T, 29),
                                                   T["earth"] + 1.2, T["earth"] + 2.5, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
