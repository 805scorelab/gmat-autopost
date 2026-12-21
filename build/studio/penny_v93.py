"""805 Score Lab: The Penny That Doubles v93 (directive V9.3, Master Prompt V11.9). One production timeline.

Model (authoritative): day n pays 2^(n-1) cents; after n days the recipient holds 2^n - 1 cents (all payments kept).
Signature mechanism: every day the whole stack so far is copied and swung over its own top on a hinge (in the picture
plane), landing on itself; one more coin drops on top. The copy is exactly the previous total, so the new payment
equals everything before plus one cent: the stack doubles. The $1,000,000 is converted into the same unit, 100,000,000
cents = a 152 km stack; it is drawn as a fixed gold altitude line (with an indicator while it is above the frame).
Day 20: the camera glances up to the line (1.05%). Day 27: the swinging copy carries the stack through the line.
The ground is the Earth's surface at every scale (radius 6,371 km; the studio's stylised map, kit.globe); the finale
shows the stack on the planet with altitude rings at 152 km and 1,632 km. Height to scale (US cent 1.52 mm thick);
width not to scale; a theoretical stack. Not queued."""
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
import penny_art_v91 as A  # noqa: E402
import penny_world_v92 as Wd  # noqa: E402

ID = "studio-v93-penny"
CENT_M, EARTH_R = 0.00152, 6_371_000.0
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
assert all(pay(d) == total(d - 1) + 1 for d in range(1, 31))                  # the copy + one coin = the day's payment
assert abs(MILLION_M - 152_000) < 1e-6 and abs(total(30) * CENT_M - 1_632_087.57) < .01
assert abs(total(30) / MILLION_C - 10.737) < 1e-3 and next(d for d in range(31) if total(d) > MILLION_C) == 27
assert total(26) * CENT_M < MILLION_M < total(27) * CENT_M
IVORY, GOLD, COPPER, EMERALD = (246, 238, 222), (242, 206, 122), (234, 158, 94), (14, 58, 46)
GY0, TOPY, XS = 1300, 520, 540
SITE = (12.5, 41.9)                                    # the stack stands at this (lon, lat) on the stylised map

beats = [R.Beat(say="A million dollars now, or a penny that doubles every day for thirty days?",
                show="A million dollars now, or a penny that doubles every day for 30 days?"),
         R.Beat(say="Day one pays a cent. Each day pays double, and you keep every payment.",
                show="Day 1 pays a cent. Each day pays *double,* and you keep every payment."),
         R.Beat(say="Day twenty: just over ten thousand dollars.", show="Day 20: just over *10 thousand* dollars."),
         R.Beat(say="Day twenty seven: it passes a million.", show="Day 27: it *passes a million.*"),
         R.Beat(say="Day thirty: over ten million.", show="Day 30: over *10 million.*"),
         R.Beat(say="Send this to someone who would take the million.", show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")


# ---------------- timeline (labels lead; narration says the day the screen shows) ----------------
def times(tl):
    T = dict(penny=word_t(tl, 0, "penny"), b1=tl[1]["start"], b2=tl[2]["start"], b3=tl[3]["start"], b4=tl[4]["start"],
             cta=tl[5]["start"], b3e=tl[3]["end"])
    s = {1: max(T["penny"] - .25, 1.7)}
    for d in range(2, 7):
        s[d] = s[d - 1] + [0, 0, .62, .6, .58, .56, .56][d]
    a, b = s[6] + .62, T["b2"] - .05
    for d in range(7, 21):
        s[d] = a + (b - a) * (d - 7) / 13
    s[27] = T["b3"] - .05
    c = s[20] + 1.75                                       # day 20 holds for its glance
    for d in range(21, 27):
        s[d] = c + (s[27] - c) * (d - 21) / 6
    s[30] = T["b4"] - .05
    s[28] = s[27] + .5 * (s[30] - s[27])
    s[29] = s[28] + .5 * (s[30] - s[28])
    s[31] = s[30] + .62
    for d, v in s.items():
        T[f"s{d}"] = v
    T["glance"] = s[20] + .45
    T["earth"] = s[31]
    return T


def S_(T, d):
    return T[f"s{d}"]


def day_of(t, T):
    if t < S_(T, 1):
        return 0, 0.0
    d = max(k for k in range(1, 31) if S_(T, k) <= t)
    return d, float(np.clip((t - S_(T, d)) / (S_(T, d + 1) - S_(T, d)), 0, 1))      # linear: phases() shapes the motion


def phases(k):
    """swing of the copy (0..1) and the extra coin's drop (0..1) within a day's transition"""
    return M.prog(k, .04, .62, M.CONTROL), M.prog(k, .62, .26, M.CONTROL)


def stack_cents(t, T):
    """cents standing in the stack (the copy counts once it has landed)"""
    d, k = day_of(t, T)
    if d == 0:
        return 0
    sw, cn = phases(k)
    if d == 1:
        return 1 if cn >= 1 else 0
    return total(d - 1) * (2 if sw >= 1 else 1) + (1 if cn >= 1 else 0)


def crossing_time(T):
    """the exact instant the swinging day-27 copy's tip reaches 152 km (solved from the model, not eyeballed)"""
    s, e = S_(T, 27), S_(T, 28)
    base_m = total(26) * CENT_M
    for i in range(4001):
        tt = s + (e - s) * i / 4000
        sw, _ = phases((tt - s) / (e - s))
        tip_alt = base_m + base_m * -math.cos(math.pi * sw)       # copy hangs from the top (pointing down) and swings up
        if tip_alt >= MILLION_M:
            return tt
    raise AssertionError("no crossing")


def camera(t, T):
    d, k = day_of(t, T)
    view = lambda dd: max(total(dd) * CENT_M / .72, .03)
    if d == 0:
        Hm = .03
    else:
        prev = view(d - 1) if d > 1 else .03
        Hm = math.exp(M.lerp(math.log(prev), math.log(view(d)), M.prog(k, 0, .75, M.CONTROL)))
    gl = M.prog(t, T["glance"], .5, M.CONTROL) * (1 - M.prog(t, S_(T, 21) - .55, .5, M.CONTROL))
    if gl > 0:
        Hm = math.exp(M.lerp(math.log(Hm), math.log(MILLION_M / .8), gl))
    ppm = (GY0 - TOPY) / Hm
    e = M.prog(t, T["earth"], 2.1, M.CONTROL)
    drift = M.prog(t, T["earth"] + 2.1, 4.5)
    Rf = M.lerp(1180, 1000, drift)
    gy = GY0
    if e > 0:
        ppm = math.exp(M.lerp(math.log(ppm), math.log(Rf / EARTH_R), e))
        gy = M.lerp(GY0, 1130, e)
    return gy, ppm, e


# ---------------- the stack (editorial 2.5D) ----------------
@functools.lru_cache(16)
def face(w):
    f = A.cent_face()
    return cv2.resize(f, (max(2, int(w)), max(2, int(w * .26))), interpolation=cv2.INTER_AREA)


def column_sprite(n_cents, ppm, w, seam_days):
    """RGBA sprite of a stack of n cents (bottom = row -1): individual coins at >= 3 px per coin, else a ridged column
    with gold seams at each day boundary. Returns (sprite, height_px)."""
    cpx = CENT_M * ppm
    h = max(1.0, n_cents * cpx)
    H_ = int(min(4000, math.ceil(h))) + 2
    Wd_ = int(w) + 4
    rgb = np.zeros((H_, Wd_, 3), np.uint8)
    a = np.zeros((H_, Wd_), np.uint8)
    if cpx >= 3:
        for i in range(int(n_cents)):
            c1 = H_ - 1 - i * cpx
            if c1 < 0:
                break
            var = ((i * 2654435761) % 1000) / 1000 * .14 - .07
            jx = (((i * 40503) % 9) - 4) * min(1.0, cpx / 16)
            A.coin_edge(rgb, 2 + jx, 2 + w + jx, c1 - cpx + .4, c1 - .4, var)
    else:
        A.band(rgb, 2, 2 + w, H_ - 1 - min(h, H_ - 2), H_ - 1, np.array((206, 128, 68), np.float32))
        yy = np.arange(H_, dtype=np.float32)[:, None, None]
        ridge = 1 - .15 * (((yy - H_) % 4.0) < 1.2)
        rgb[:] = np.clip(rgb * ridge, 0, 255).astype(np.uint8)
        for dd in range(1, seam_days + 1):
            sy = H_ - 1 - total(dd) * cpx
            if 6 < H_ - sy < h - 2:
                G.line(rgb, (2, sy), (2 + w, sy), (252, 216, 150), 1)
    a[rgb.max(2) > 0] = 255
    a[H_ - 1 - int(min(h, H_ - 2)):, 2:int(2 + w)] = 255
    return np.dstack([rgb, a]), h


def paste(img, spr, x, y_bottom):
    """composite an RGBA sprite with its bottom-centre at (x, y_bottom)"""
    G.over_center(img, spr, x, y_bottom - spr.shape[0] / 2 + 1)


def rotated(img, spr, pivot, theta, alpha=1.0):
    """the copy: sprite hanging from its top-centre at `pivot`, rotated by theta (radians) in the picture plane"""
    hs, ws = spr.shape[:2]
    if hs * ws > 6e6:
        return
    big = max(hs, ws) * 2 + 8
    canvas = np.zeros((big, big, 4), np.uint8)
    cx = big // 2
    canvas[cx:cx + hs, cx - ws // 2:cx - ws // 2 + ws] = spr                    # top-centre at the canvas centre
    Mrot = cv2.getRotationMatrix2D((cx, cx), math.degrees(theta), 1.0)
    out = cv2.warpAffine(canvas, Mrot, (big, big), flags=cv2.INTER_LINEAR)
    x0, y0 = int(pivot[0] - cx), int(pivot[1] - cx)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(G.W, x0 + big), min(G.H, y0 + big)
    if X1 <= X0 or Y1 <= Y0:
        return
    sub = out[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    aa = sub[..., 3:4].astype(np.float32) / 255 * alpha
    img[Y0:Y1, X0:X1] = (sub[..., :3] * aa + img[Y0:Y1, X0:X1] * (1 - aa)).astype(np.uint8)


def stack_and_swing(img, t, T, gy, ppm, w, xs):
    d, k = day_of(t, T)
    if d == 0:
        return gy, None
    sw, cn = phases(k)
    base = total(d - 1)
    cpx = CENT_M * ppm
    seam = max(0, d - 1)
    standing = base * (2 if (sw >= 1 and d > 1) else 1)
    if standing > 0:
        spr, h = column_sprite(standing, ppm, w, seam if sw < 1 else seam + 0)
        paste(img, spr, xs, gy)
        if sw >= 1 and d > 1:                                  # the landed copy gets its own gold seam
            G.line(img, (xs - w / 2, gy - base * cpx), (xs + w / 2, gy - base * cpx), (252, 216, 150), 2)
    top = gy - standing * cpx
    tip = None
    if d > 1 and 0 < sw < 1:
        spr, h = column_sprite(base, ppm, w, max(0, d - 2))
        pivot = (xs, gy - base * cpx)
        theta = math.pi * sw * (1 if d % 2 else -1)              # alternate the swing side every day
        for gk, ga in ((.06, .16), (.03, .28)):                   # motion trail
            if sw > gk:
                rotated(img, spr, pivot, math.pi * (sw - gk) * (1 if d % 2 else -1), ga)
        rotated(img, spr, pivot, theta, 1.0)
        L = base * cpx
        ang = theta
        tip = (pivot[0] + L * math.sin(ang), pivot[1] + L * math.cos(ang))   # the far end of the copy
    # the extra coin
    if (0 < cn < 1 or (d == 1 and cn < 1)) and cpx >= .5:
        top_target = gy - (standing if sw >= 1 else standing) * cpx
        yc = M.lerp(min(TOPY - 40, top_target - 160), top_target, cn)
        A.coin_3d(img, xs, yc - max(2, cpx) / 2, w / 2, .14 + .5 * abs(math.cos(cn * 9)), edge_px=max(2, cpx))
    n_now = stack_cents(t, T)
    top = gy - n_now * cpx
    if n_now >= 1 and top > -60:
        G.over_center(img, face(int(w)), xs, top)
    return top, tip


# ---------------- opening: a monumental million ----------------
@functools.lru_cache(1)
def cash_wall():
    """an original wall of banknote bundles, 6 wide x 7 high, with depth rows (schematic: labelled by value)"""
    W_, H_ = 980, 760
    rgb = np.zeros((H_, W_, 3), np.uint8)
    mask = np.zeros((H_, W_), np.uint8)
    bw, bd, bh = 150, 46, 46
    for j in range(2, -1, -1):
        for r in range(7):
            n = 6 if r < 6 else 4
            off = (6 - n) * bw / 2
            for i in range(n):
                x = 20 + off + i * bw + j * bd * .7
                y = 700 - r * bh - j * bd * .55
                A.bundle(rgb, x, y, bw - 6, bd, bh, mask=mask)
    Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32)
    light = np.clip(1.2 - .5 * (X / W_) * .5 - .45 * (Y / H_), .7, 1.2)
    rgb = np.clip(rgb * light[..., None], 0, 255).astype(np.uint8)
    return np.dstack([rgb, mask])


def opening(img, t, T):
    out = M.prog(t, 1.25, .7, M.CONTROL)                     # the million rises away and becomes the gold altitude line
    wall = cash_wall()
    if out < 1:
        sc = .98 + .02 * min(t, 1.2)
        spr = cv2.resize(wall, (int(wall.shape[1] * sc), int(wall.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        a = 1 - out
        spr[..., 3] = (spr[..., 3] * a).astype(np.uint8)
        y = 1140 - spr.shape[0] / 2 - 900 * out ** 1.6
        G.shadow(img, 540, 1186, 470, 26, .55 * a)
        G.over_center(img, spr, 540, y)
    # the single penny on its plinth, tossed at once
    toss = M.prog(t, .15, .85)
    h = 260 * 4 * toss * (1 - toss)
    pk = M.prog(t, S_(T, 1) - .45, .45, M.CONTROL)
    px = M.lerp(870, XS, pk)
    py = M.lerp(1236 - h, GY0 - 120, pk)
    if t < S_(T, 1) + .05:
        G.rrect(img, (812, 1252, 928, 1292), 10, tuple(int(c * (1 - pk)) for c in (26, 70, 56)))
        A.coin_3d(img, px, py, M.lerp(40, 70, pk), .2 + .6 * abs(math.cos(toss * 12)))
    oa = 1 - M.prog(t, 1.2, .35)
    if oa > 0:
        Ty.put(img, "$1 million now.", 540, 300, 78, 900, GOLD, "mm", oa, tag="o1")
        Ty.put(img, "Or a penny that doubles", 540, 382, 46, 850, IVORY, "mm", oa, tag="o2")
        Ty.put(img, "daily for 30 days?", 540, 450, 46, 850, IVORY, "mm", oa, tag="o3")
        Ty.put(img, "You keep every payment.", 540, 1350, 30, 800, (200, 214, 206), "mm", oa, tag="o4")


# ---------------- frame ----------------
_TEX = None


def tex():
    global _TEX
    if _TEX is None:
        _TEX = GL.earth_texture()
    return _TEX


def ground_planet(img, gy, ppm, t, e):
    Rp = EARTH_R * ppm
    if Rp > 4200:
        return False
    lat0 = SITE[1] - 90 + 6 * e                              # the stack site sits on the top limb, tilting slightly into view
    cy = gy + Rp * math.cos(math.radians(6 * e))
    GL.render(img, XS, cy, Rp, SITE[0], lat0, tex(), light=(-.45, -.55, .7), atmos=(110, 170, 240), atmos_k=1.1,
              cloud_lon=t * 2.0, night=.08)
    return True


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    gy, ppm, e = camera(t, T)
    Hm = (GY0 - TOPY) / ppm
    Wd.sky(img, Hm, t)
    city = float(np.clip((6000 - Hm) / 3000, 0, 1)) * float(np.clip((Hm - 30) / 50, 0, 1))
    mnt = float(np.clip((Hm - 9000) / 7000, 0, 1)) * float(np.clip((900_000 - Hm) / 400_000, 0, 1))
    cld = float(np.clip((Hm - 1500) / 1500, 0, 1)) * float(np.clip((140_000 - Hm) / 60_000, 0, 1))
    pk = Wd.mountains(img, gy, ppm, mnt) if mnt > 0 else None
    tower = Wd.skyline(img, gy, ppm, city) if city > 0 else None
    Wd.clouds(img, gy, ppm, cld, t)
    planet_on = ground_planet(img, gy, ppm, t, e)
    Rp = EARTH_R * ppm
    pf = float(np.clip((2500 - Hm) / 1800, 0, 1))
    if Rp > 3000:
        a = float(np.clip((Rp - 3000) / 1200, 0, 1)) if planet_on else 1.0
        Wd.plaza(img, gy, ppm, pf * a)
        Wd.terrain(img, gy, ppm, (1 - pf) * a)
    w = float(np.clip(.01905 * ppm, 140, 280)) if e == 0 else M.lerp(140, 64, e)
    xs = XS
    # the million: a fixed gold altitude line at 152 km (the same scale as the stack)
    my = gy - MILLION_M * ppm
    d, k = day_of(t, T)
    crossed_t = crossing_time(T)
    after = t >= crossed_t
    if my > 140 and e < .08:
        col = GOLD if not after else (255, 238, 186)
        for x in range(0, G.W, 30):
            G.line(img, (x, my), (x + 18, my), col, 3)
    quiet = T["glance"] - .15 < t < S_(T, 21) - .1             # the day-20 glance owns this space
    if t >= 1.65 and e < .3 and not quiet:
        if my <= 440:                                          # above the frame: an elegant indicator
            ia = M.prog(t, 1.65, .4) * (1 if my <= 140 else 0)
            if ia > 0:
                tri = img.copy()
                G.poly(tri, [(140, 486), (158, 462), (176, 486)], GOLD)
                cv2.addWeighted(tri, ia, img, 1 - ia, 0, img)
            if ia > 0:
                Ty.put(img, "$1 million in pennies: 152 km up", 196, 476, 28, 900, GOLD, "lm", ia, tag="mind")
        elif my > 470:
            Ty.put(img, "$1,000,000 = 152 km", 70, my - 26, 28, 900, GOLD if not after else (255, 238, 186), "lm", tag="mlab")
    top, tip = stack_and_swing(img, t, T, gy, ppm, w, xs)
    if t < S_(T, 1) + .1:
        opening(img, t, T)
    # day 27: the crossing (flash, shock ring, sparks, the line breaks into light)
    x27 = M.prog(t, crossed_t, 1.0)
    if 0 < x27 < 1:
        light = np.zeros_like(img)
        r = 30 + 520 * x27
        cv2.ellipse(light, (xs, int(my)), (int(r), int(r * .3)), 0, 0, 360, (160, 124, 46), 8, cv2.LINE_AA)
        G.line(light, (0, my), (G.W, my), (140, 110, 40), 14)
        G.glow(img, light, sigma=12, gain=2.6 * (1 - x27))
        rng = np.random.default_rng(27)
        for i in range(60):
            a_ = rng.uniform(-math.pi, math.pi)
            sp = rng.uniform(80, 520)
            px, py = xs + math.cos(a_) * sp * x27, my + math.sin(a_) * sp * x27 * .5 + 260 * x27 ** 2
            G.circle(img, (px, py), 3.5 * (1 - x27) + .8, (255, 214, 140))
        img[:] = np.clip(img.astype(np.int16) + int(60 * (1 - x27) ** 3), 0, 255).astype(np.uint8)
    # HUD on a soft band (no boxes)
    band = getattr(frame, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip(1 - np.abs(yy_ - 318) / 170, 0, 1) ** .7 * .6)[:, None, None]
    ba = M.prog(t, S_(T, 1) - .2, .3) * (1 - M.prog(e, 0, .35)) if d >= 1 else 0
    if ba > 0:
        img[:] = (img * (1 - band * ba)).astype(np.uint8)
    if d >= 1 and e < .35:
        ha = 1 - M.prog(e, 0, .35)
        won = after
        Ty.put(img, f"Day {d}", 540, 248, 80, 900, IVORY, "mm", ha, tag="day")
        Ty.put(img, usd(total(d)), 540, 330, 54, 900, (255, 230, 150) if won else GOLD, "mm", ha, tag="tot")
        Ty.put(img, f"today +{usd(pay(d))}", 540, 388, 30, 800, COPPER, "mm", ha, tag="today")
    # day 20: the glance (the stack is a sliver under the line)
    a20 = M.prog(t, T["glance"] + .3, .3) * (1 - M.prog(t, S_(T, 21) - .5, .3))
    if a20 > 0:
        Ty.put(img, "20 of 30 days: 1% of the way", 540, 470, 40, 900, (255, 206, 176), "mm", a20, tag="m20")
        Ty.put(img, "1.05%", xs + w / 2 + 14, gy - 24, 34, 900, (255, 206, 176), "lm", a20, tag="p20")
    a27 = M.prog(t, crossed_t, .2) * (1 - M.prog(t, S_(T, 28) + .1, .35))
    if a27 > 0:
        sc = 1 + .12 * (1 - M.prog(t, crossed_t, .5))
        Ty.put(img, "THE PENNY WINS", 540, 478, int(58 * sc), 900, (255, 236, 170), "mm", a27, tag="m27")
        Ty.put(img, "more than $1,000,000", 540, 538, 34, 850, IVORY, "mm", a27, tag="m27b")
    if tower and city > .6 and 60 < gy - tower[1] < 900:
        Ty.put(img, "300 m", tower[0], tower[1] - 24, 26, 800, (214, 222, 234), "mm", city, tag="r300")
    if pk and mnt > .6 and 40 < gy - pk[1] < 900:
        Ty.put(img, "Everest 8,849 m", min(max(pk[0], 200), 880), pk[1] - 26, 26, 800, (214, 224, 236), "mm", mnt, tag="rev")
    if d >= 1 and e < .15:                                    # scale bar: height is the proportional dimension
        Lraw = .26 * Hm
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
        Ty.put(img, "height to scale (1.52 mm per cent); width not to scale", 540, gy + 40, 24, 700, (180, 196, 200), "mm", sn, tag="sn")
    # finale: altitude rings around the planet, the stack reaching the outer one
    if e > 0:
        Rp = EARTH_R * ppm
        cy = gy + Rp * math.cos(math.radians(6 * e))
        ra = M.prog(e, .45, .5)
        if ra > 0:
            for alt, col, lab in ((MILLION_M, GOLD, "152 km"), (total(30) * CENT_M, COPPER, "1,632 km")):
                rr = Rp + alt * ppm
                sweep = 360 * ra
                cv2.ellipse(img, (int(XS), int(cy)), (int(rr), int(rr)), -90, -sweep / 2, sweep / 2, tuple(int(c * .9) for c in col), 2, cv2.LINE_AA)
        fa = M.prog(e, .6, .35)
        sh = total(30) * CENT_M * ppm
        top_p = gy - sh
        if fa > 0:
            Ty.put(img, "1,632 km", XS + w / 2 + 24, top_p + 30, 56, 900, IVORY, "lm", fa, tag="fkm")
            Ty.put(img, "of pennies", XS + w / 2 + 24, top_p + 88, 32, 800, (222, 230, 238), "lm", fa, tag="fkm2")
            Ty.put(img, "$1M line: 152 km", XS - w / 2 - 22, gy - MILLION_M * ppm, 26, 900, GOLD, "rm", fa, tag="fm")
        ta = M.prog(e, .35, .35)
        if ta > 0:
            Ty.put(img, "$10,737,418.23", 540, 250, 88, 900, GOLD, "mm", ta, tag="ftot")
            Ty.put(img, "a theoretical stack; width not to scale", 540, 326, 25, 700, (184, 198, 214), "mm", ta, tag="fq")
    # CTA on the planet's night side: a soft vignette, no box
    if t >= T["cta"] - .3:
        pa = M.prog(t, T["cta"] - .3, .5)
        vg = getattr(frame, "vg", None)
        if vg is None:
            Y, X = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
            frame.vg = vg = np.exp(-(((X - 540) / 520) ** 2 + ((Y - 1412) / 110) ** 2))[..., None] * .75
        img[:] = (img * (1 - vg * pa)).astype(np.uint8)
    Ty.cta_block(img, CTA, 1396, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=60, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1436, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1), (0, 1.35)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (176, 190, 200), "mm")
    frame.state = (d, k, stack_cents(t, T))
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


def _swing(f_lo, dur, seed):
    """a metallic swing: a gliding resonant tone whose pitch falls as the stacks grow"""
    n = int(S.SR * dur)
    tt = np.arange(n) / S.SR
    f = f_lo * (1.6 - .6 * tt / dur)
    ph = 2 * np.pi * np.cumsum(f) / S.SR
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    x = (np.sin(ph) + .4 * np.sin(2.76 * ph) + .2 * np.sin(5.4 * ph)) * env
    return (x * .22).astype(np.float32)


def _land(f0, seed):
    n = int(S.SR * .8)
    tt = np.arange(n) / S.SR
    body = np.sin(2 * np.pi * f0 * tt) * np.exp(-7 * tt)
    ring = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-d_ * tt) for f, a, d_ in ((2100, .25, 8), (3100, .15, 10), (4300, .08, 13)))
    return ((body * .7 + ring) * .42).astype(np.float32) + _coin(2900, .8, seed, .25)


def _crossing():
    n = int(S.SR * 3.6)
    tt = np.arange(n) / S.SR
    x = np.zeros(n, np.float32)
    for f, a in ((130.8, 1), (196.0, .8), (261.6, .75), (329.6, .5), (392.0, .45), (523.3, .32), (659.3, .2)):
        x += (a * np.sin(2 * np.pi * f * tt) * np.exp(-.8 * tt)).astype(np.float32)
    rng = np.random.default_rng(3)
    sh = np.zeros(n, np.float32)
    for i in range(54):
        c = _coin(rng.uniform(2400, 4000), .3, i, .25)
        o = int(rng.uniform(0, 1.4) * S.SR)
        sh[o:o + len(c)] += c[:n - o]
    return (x / np.abs(x).max() * .55 + sh * .45).astype(np.float32)


def _swell():
    n = int(S.SR * 3.2)
    tt = np.arange(n) / S.SR
    env = np.sin(np.pi * np.clip(tt / 3.2, 0, 1)) ** 2
    x = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((55.0, 1), (82.4, .6), (110.0, .45), (164.8, .3), (220.0, .15)))
    return (x * env / 2.5 * .62).astype(np.float32)


S.register("q_coin", lambda: _coin(2700, .45, 3))
for _i in range(30):
    S.register(f"q_sw{_i}", lambda _i=_i: _swing(900 * (.93 ** _i), .5, _i))
    S.register(f"q_ld{_i}", lambda _i=_i: _land(220 * (.95 ** _i) + 60, _i))
S.register("q_low", lambda: (S.pluck(98, 1.6, .25) * .5).astype(np.float32))
S.register("q_cross", _crossing)
S.register("q_swell", _swell)


def events(T):
    ev = [("q_coin", S_(T, 1) + .62 * (S_(T, 2) - S_(T, 1)) + .26 * (S_(T, 2) - S_(T, 1)))]
    for d in range(2, 31):
        dur = S_(T, d + 1) - S_(T, d)
        ev.append((f"q_sw{d - 1}", S_(T, d) + .05 * dur))
        if d != 27:
            ev.append((f"q_ld{d - 1}", S_(T, d) + .62 * dur))
    cross = crossing_time(T)
    ev += [("q_low", T["glance"]), ("q_cross", cross - .02), ("q_swell", T["earth"] - .1)]
    return ev


def display(t, T):
    d, k, n = getattr(frame, "state", (0, 0, 0))
    out = []
    if d >= 1:
        out.append(("standing cents between valid totals", total(d - 1) - 1e-9 <= n <= total(d) + 1e-9, True))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(S_(T, 27), S_(T, 27) + 1.8, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.6, display=display, allow=("sbar",),
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .6, 1.5, S_(T, 3) + .3, S_(T, 6) + .3, S_(T, 12) + .2, S_(T, 17) + .2,
                                                   T["glance"] + .7, S_(T, 24) + .2, S_(T, 27) + .4, S_(T, 27) + .7, S_(T, 29) + .2,
                                                   T["earth"] + 1.0, T["earth"] + 2.4, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
