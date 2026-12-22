"""805 Score Lab: The Penny That Doubles v103 (directive V10.3, Master Prompt V16.8). Definitive release master.

v102 is the locked foundation (imported, not rebuilt). v103 changes three things and touches nothing else:
1. Material: once the camera is inside the million, the field is no longer a grid of repeated notes but one continuous
   engraved guilloche (two crossing families of logarithmic spirals around the disc centre, kit/engrave.py). A log
   spiral is self-similar under zoom, so the engraving keeps its density through the whole dive and every scale
   transition, never tiles and never pixelates; a soft key light and vignette give it depth. The notes stay where
   they read as notes: the opening and the whole-million views (days 20-26).
2. Terminal transformation: the day-30 disc no longer unspools as one bending ribbon. Coins leave in 16 compact
   patches of neighbours (outer band first, so the disc stays whole and shrinks from its rim). Each patch gathers
   into a short roll of rigid coins (each coin turns edge-on, constant thickness), the roll flies on a curved path while
   it rotates upright, and docks exactly where its share of the stack begins (kit/rigid.py). The stack grows only by
   docked rolls: height = 1,632 km x cents docked / 1,073,741,823 cents, so the quantity is conserved every frame.
3. Typography: the scale qualifiers move into a left column over the sky (36/34 px, visible from the build to the
   end); the results sit in a right column beside the stack top ("1,632 km" 64 px, "of pennies", and "about a quarter
   of Earth's radius" in gold at 38 px); "$1M: 152 km" and "Earth's radius 6,371 km" are 38 px. Day 29 and day 30 are
   framed at 1.2 x the day-30 radius (was 1.08-1.1), one shared scale for copper and the million.
"""
import inspect
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import penny_v102 as P  # noqa: E402
from kit import gfx as G, typo as Ty, motion as M  # noqa: E402
from kit import engrave as EN, rigid as RG  # noqa: E402
from kit.production import produce  # noqa: E402
import penny_art_v91 as A1  # noqa: E402

ID = "studio-v103-penny"
P.beats[4].think = .5                                 # trims the over-length hold by 0.1 s
total, pay, usd = P.total, P.pay, P.usd
IVORY, GOLD, COPPER = P.IVORY, P.GOLD, P.COPPER
CX0, CY, R_M = P.CX0, P.CY, P.R_M


# ---------------- 0. framing: days 29-30 with comfortable margins (shared scale) ----------------
_view_r102 = P.view_r


def view_r(d):
    if d >= 29:
        return P.rad(total(30)) * 1.2
    return _view_r102(d)


P.view_r = view_r


# ---------------- 1. the engraved field ----------------
FIELD_INK = np.array((26, 70, 54), np.float32)
FIELD_HI = np.array((168, 214, 186), np.float32)


def field_colour(s, deep):
    """the continuous guilloche inside the million, screen-sized RGB float"""
    l1, l2, lobe = EN.zoom_field(G.H, G.W, CX0, CY, s)
    lit = EN.light_map(G.H, G.W, 330.0, 560.0, 700.0)
    ground = (np.array((74, 124, 98), np.float32) * (1 - deep) + np.array((58, 106, 84), np.float32) * deep)
    yy = np.arange(G.H, dtype=np.float32)[:, None]
    xx = np.arange(G.W, dtype=np.float32)[None, :]
    rr = np.hypot(xx - CX0, yy - CY)
    local = (.62 + .38 * np.exp(-((rr - 560) / 520) ** 2))            # controlled local contrast around the stage
    shade = (.92 + .08 * lobe) * lit
    col = ground[None, None] * shade[..., None]
    a1 = (.52 * l1 * local)[..., None]
    col = col * (1 - a1) + FIELD_INK * a1
    a2 = (.30 * l2 * local)[..., None]
    col = col * (1 - a2) + FIELD_HI * shade[..., None] * a2
    return col


def draw_million(img, s, alpha=1.0, wash=.45, deep=0.0):
    """the $1,000,000 disc (area = value): re-engraved notes while they read as notes (small), the continuous
    guilloche once the camera is inside the million"""
    Rp = R_M * s
    x0, y0 = max(0, int(CX0 - Rp - 2)), max(0, int(CY - Rp - 2))
    x1, y1 = min(G.W, int(CX0 + Rp + 3)), min(G.H, int(CY + Rp + 3))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    nw = P.NCW * s
    wf = float(np.clip(math.log(max(nw, 1e-6) / 14) / math.log(36 / 14), 0, 1))   # 0 at 14 px notes, 1 at 36 px
    wf = wf * wf * (3 - 2 * wf)
    xs = (np.arange(x0, x1, dtype=np.float32) + .5 - CX0) / s
    ys = -(np.arange(y0, y1, dtype=np.float32) + .5 - CY) / s
    xx, yy = np.meshgrid(xs, ys)
    col = None
    if wf < 1:
        pyr = P.A.note_pyramid()

        def layer(ncw):
            px = ncw * s
            lvl = 0
            while lvl + 1 < len(pyr) and pyr[lvl + 1].shape[1] >= px:
                lvl += 1
            tex = pyr[lvl]
            th, tw = tex.shape[:2]
            u = (np.mod(xx.astype(np.float64) / ncw, 1) * tw).astype(np.float32)
            v = ((1 - np.mod(yy.astype(np.float64) / (ncw * P.NCH / P.NCW), 1)) * th).astype(np.float32)
            return cv2.remap(tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        if nw >= 120:
            col = layer(P.NCW)
        else:
            uu = math.log2(120 / nw)
            m_, f = math.floor(uu), uu - math.floor(uu)
            col = layer(P.NCW * 2 ** m_) * (1 - f) + layer(P.NCW * 2 ** (m_ + 1)) * f
        col = col * np.array((.78, .92, .86), np.float32)
        tint = np.array((40, 110, 84), np.float32) * (1 - deep) + np.array((20, 64, 52), np.float32) * deep
        col = col * (1 - wash) + tint * wash
    if wf > 0:
        fc = field_colour(s, deep)[y0:y1, x0:x1]
        col = fc if col is None else col * (1 - wf) + fc * wf
    rr = np.hypot(xx, yy) * s
    m = np.clip(Rp - rr + .5, 0, 1) * alpha
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (col * m[..., None] + roi * (1 - m[..., None])).astype(np.uint8)


P.draw_million = draw_million


# ---------------- 2. rigid rolls of coins ----------------
def coin_body(w, h, kind="cu"):
    """a cylinder of stacked coins seen from the side: reeded edges every 3 px, cylinder shading (no seams)"""
    w, h = max(4, int(w)), max(2, int(h))
    xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    shade = .55 + .55 * np.clip(1 - (xx + .35) ** 2, 0, 1) ** .7
    base = np.array((206, 120, 62) if kind == "cu" else (52, 128, 98), np.float32)
    ridge = 1 - .16 * (np.mod(yy, 3.0) < 1.0)
    return np.clip(base * (shade * ridge)[..., None], 0, 255)


_ROLL = {}


def roll_sprite(w, h):
    """a short roll of coins at full stack width: body plus the top coin's face (ellipse 0.3 w), centred on the body"""
    w, h = max(6, int(round(w))), max(3, int(round(h)))
    key = (w, h)
    sp = _ROLL.get(key)
    if sp is None:
        ch = max(2, int(round(w * .3)))
        H = h + ch
        rgb = np.zeros((H, w, 3), np.float32)
        a = np.zeros((H, w), np.float32)
        body = coin_body(w, h)
        rgb[ch // 2:ch // 2 + h] = body
        a[ch // 2:ch // 2 + h] = 1
        bot = np.zeros((ch, w), np.uint8)                       # the bottom coin's rounded edge
        cv2.ellipse(bot, (w // 2, 0), (w // 2, ch // 2), 0, 0, 180, 255, -1, cv2.LINE_AA)
        bot = bot[:H - (ch // 2 + h)].astype(np.float32) / 255
        rgb[ch // 2 + h:] = body[-1:] * .85
        a[ch // 2 + h:] = bot[:H - (ch // 2 + h)]
        face = A1.cent_face()
        c = cv2.resize(face, (w, ch), interpolation=cv2.INTER_AREA).astype(np.float32)
        ca = c[..., 3:4] / 255
        rgb[:ch] = rgb[:ch] * (1 - ca) + c[..., :3] * ca
        a[:ch] = np.maximum(a[:ch], ca[..., 0])
        sp = (rgb, a[..., None])
        _ROLL[key] = sp
    return sp


SEAMS = [1 - (2 ** (30 - k) - 1) / (2 ** 30 - 1) for k in range(1, 5)]   # outer band first: day 30 is the bottom half


def draw_stack(img, xc, base, w, h_now, h_full, kind, cap=True, sweep=None):
    if h_now < 1:
        return
    H_ = int(max(3, round(h_now)))
    art = coin_body(w, H_, kind).astype(np.uint8)
    if kind == "cu":
        for f in SEAMS:
            hy = h_full * f
            if hy < h_now - 2:
                y = int(round(H_ - hy))
                art[max(0, y - 1):y + 1] = (250, 214, 150)
    X0, Y0 = int(round(xc - art.shape[1] / 2)), int(round(base - H_))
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


GROUP, BAND_GROUPS = 16, 8
GATHER, FLY, SPREAD = .16, .42, .66


def plan(T):
    """the hand-off plan, from the one model: drawn coins of n = 4^m cents (last one holds the residual), grouped
    into compact patches, outer band first; per group its exact cents and where its share of the stack begins"""
    pl = T.get("_plan")
    if pl is not None:
        return pl
    m = P.day_level(T, 30)
    n = 4 ** m
    N = int(math.ceil(total(30) / n))
    k = np.arange(N)
    val = np.minimum((k + 1) * n, total(30)) - k * n
    assert int(val.sum()) == total(30)
    s1 = P.s_of(30) * .74
    x, y, _ = P.positions(k, n, s1, *P.DISC_C)
    groups = RG.group_by_band(x, y, P.DISC_C[0], P.DISC_C[1], GROUP, BAND_GROUPS)
    assert sorted(np.concatenate(groups).tolist()) == k.tolist()
    gv = [int(val[g].sum()) for g in groups]
    below = np.concatenate([[0], np.cumsum(gv)[:-1]])
    Gn = len(groups)
    t0 = [T["M0"] + .3 + SPREAD * (i / (Gn - 1)) ** .9 for i in range(Gn)]
    launch = np.zeros(N)
    for i, g in enumerate(groups):
        launch[g] = t0[i]
    pl = T["_plan"] = dict(m=m, n=n, N=N, k=k, val=val, s1=s1, x=x, y=y, groups=groups, gv=gv, below=below, t0=t0,
                           launch=launch, px=max(3, int(round(.95 * math.sqrt(n) * s1))))
    assert abs(t0[-1] + GATHER + FLY - T["R1"]) < .06, (t0[-1] + GATHER + FLY, T["R1"])
    return pl


def docked_cents(t, T):
    pl = plan(T)
    return sum(v for v, t0 in zip(pl["gv"], pl["t0"]) if t >= t0 + GATHER + FLY)


def handoff(img, t, T, s, dcx, dcy, bxc, byc, wcu, hcu):
    """the disc's coins: settled (not yet launched), gathering into rolls, rolls in flight; the stack (docked rolls)"""
    pl = plan(T)
    n, px = pl["n"], pl["px"]
    moved = M.prog(t, T["M0"], .35, M.CONTROL) >= 1
    x, y, _ = P.positions(pl["k"], n, s, dcx, dcy) if not moved else (pl["x"], pl["y"], None)
    waiting = np.nonzero(pl["launch"] > t)[0]
    days = P.coin_day(pl["k"] * n)
    for i in waiting[::-1]:
        P.blit(img, P.tok(px, int(pl["k"][i] * 7919 % 64), int(np.clip(30 - days[i], 0, 4))), x[i], y[i])
    if len(waiting) == pl["N"]:                           # the exact rim while the disc is still whole
        ov = img.copy()
        cv2.circle(ov, (int(dcx), int(dcy)), int(P.rad(total(30)) * s), (250, 206, 140), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, .55, img, .45, 0, img)
    got = docked_cents(t, T)
    draw_stack(img, bxc, byc, wcu, hcu * got / total(30), hcu, "cu", cap=got > 0)
    sc0 = px / wcu
    for gi in range(len(pl["groups"]) - 1, -1, -1):        # later groups underneath, the next to dock on top
        t0 = pl["t0"][gi]
        if not (t0 <= t < t0 + GATHER + FLY):
            continue
        g = pl["groups"][gi]
        hg = hcu * pl["gv"][gi] / total(30)
        ax, ay = float(x[g].mean()), float(y[g].mean())
        ux, uy = ax - dcx, ay - dcy
        ul = math.hypot(ux, uy) + 1e-6
        ax, ay = ax + 14 * ux / ul, ay + 14 * uy / ul    # the roll forms just outside its patch
        ex, ey = bxc, byc - hcu * pl["below"][gi] / total(30) - hg / 2
        lean = 26.0 if ex > ax else -26.0                 # the roll leans into its flight, then rights itself
        if t < t0 + GATHER:                               # coins turn edge-on and slide into one roll
            q = M.prog(t, t0, GATHER, M.CONTROL)
            rh = hg * sc0
            order = g[np.argsort(-y[g])]                  # lowest coin at the bottom of the roll
            L = len(order)
            for j, i in enumerate(order):
                off = (j - (L - 1) / 2) * rh / max(L - 1, 1)
                tx = ax - math.sin(math.radians(lean * q)) * off
                ty = ay - math.cos(math.radians(lean * q)) * off
                cx_, cy_ = M.lerp(x[i], tx, q), M.lerp(y[i], ty, q)
                rgb, a = P.tok(px, int(pl["k"][i] * 7919 % 64), 0)
                hq = max(2, int(round(px * M.lerp(1, .3, q))))   # rotation about the horizontal axis: rigid
                r2 = cv2.resize(rgb, (px, hq), interpolation=cv2.INTER_AREA)
                a2 = cv2.resize(a, (px, hq), interpolation=cv2.INTER_AREA)[..., None]
                if abs(lean * q) > .5:
                    r2, a2 = RG.rotated(r2, a2, lean * q)
                RG.blit(img, r2, a2, cx_, cy_)
            continue
        q = (t - t0 - GATHER) / FLY
        qp = q ** 1.45                                     # falls onto the stack: faster at the end, a short settle
        c1 = ((ax + ex) / 2, min(ay, ey) - 150)
        fx, fy = RG.bezier2((ax, ay), c1, (ex, ey), qp)
        sc = M.lerp(sc0, 1.0, M.ease(q) if hasattr(M, "ease") else q * q * (3 - 2 * q))
        rot = lean * (1 - q * q * (3 - 2 * q))
        rgb, a = roll_sprite(wcu, hg)
        w2, h2 = max(3, int(round(a.shape[1] * sc))), max(3, int(round(a.shape[0] * sc)))
        r2 = cv2.resize(rgb, (w2, h2), interpolation=cv2.INTER_AREA)
        a2 = cv2.resize(a, (w2, h2), interpolation=cv2.INTER_AREA)[..., None]
        if abs(rot) > .5:
            r2, a2 = RG.rotated(r2, a2, rot)
        RG.blit(img, r2, a2, fx, fy)
    return got


# ---------------- 3. finale with the new hand-off and typography ----------------
QCOL = (220, 228, 238)


LATER = []                                              # finale typography, drawn after the HUD's shading band


def put(*a, **k):
    LATER.append((Ty.put, a, k))


def halo(*a, **k):
    LATER.append((P.soft_halo, a, k))


def qualifiers(img, a):
    if a <= 0:
        return
    x = 64
    put(img, "Theoretical stacks,", x, 372, 36, 900, IVORY, "lm", a, tag="fq1")
    put(img, "1.52 mm per penny.", x, 418, 34, 800, QCOL, "lm", a, tag="fq2")
    put(img, "Heights to scale,", x, 466, 34, 800, QCOL, "lm", a, tag="fq3")
    put(img, "widths exaggerated.", x, 512, 34, 800, QCOL, "lm", a, tag="fq4")


def finale(img, t, T):
    cx, cy, Rp, ppkm, light, e, kz = P.earth_view(t, T)
    dark = np.zeros_like(img)
    dark[:] = (3, 7, 16)
    st = getattr(finale, "stars", None)
    if st is None:
        finale.stars = st = G.stars(260, 11)
    G.draw_stars(dark, st, t)
    cv2.addWeighted(dark, e, img, 1 - e, 0, img)
    if e > 0:
        P.draw_earth(img, cx, cy, Rp, t + 4.0 * max(0.0, t - T["P0"]), e, light)
    b = P.bases(cx, cy, Rp)
    wcu, wem = M.lerp(70, 24, kz), M.lerp(52, 18, kz)
    hcu, hem = P.H_ALL_KM * ppkm, P.H_MIL_KM * ppkm
    qualifiers(img, M.prog(t, T["M0"] + 1.2, .3))
    if t < T["R1"] + .05:
        mv = M.prog(t, T["M0"], .35, M.CONTROL)
        s = P.s_of(30) * M.lerp(1, .74, mv)
        dcx, dcy = M.lerp(CX0, P.DISC_C[0], mv), M.lerp(CY, P.DISC_C[1], mv)
        bxc, byc = b["cu"][0], 1260.0
        vk = M.prog(t, T["M0"] + .1, .5, M.CONTROL)       # the million (a reference, not coins) folds into its stack
        bx, by = b["em"][0], 1260.0
        if vk > 0:
            draw_stack(img, bx, by, wem, hem * vk, hem, "em", cap=vk > .9)
        handoff(img, t, T, s, dcx, dcy, bxc, byc, wcu, hcu)
        if vk < 1:
            P.million_veil(img, s * (1 - vk) + 1e-6, 1 - vk * .3, 1.0, M.lerp(dcx, bx, vk), M.lerp(dcy, by - hem / 2, vk))
        return
    draw_stack(img, b["em"][0], b["em"][1], wem, hem, hem, "em")
    draw_stack(img, b["cu"][0], b["cu"][1], wcu, hcu, hcu, "cu", sweep=(t * .45) % 1)
    mx0, my0 = b["em"][0] - wem / 2, b["em"][1] - hem
    cx1, cy0 = b["cu"][0] + wcu / 2, b["cu"][1] - hcu
    la = M.prog(t, T["km"], .35)
    if la > 0:
        halo(img, cx1 + 170, cy0 - 40, 190, 60, .55 * la)
        put(img, "1,632 km", cx1 + 20, cy0 - 84, 62, 900, IVORY, "lm", la, tag="fkm")
        put(img, "of pennies", cx1 + 20, cy0 - 20, 38, 800, (230, 236, 242), "lm", la, tag="fkm2")
        halo(img, mx0 - 110, my0 + 2, 130, 28, .65 * la)
        put(img, "$1M: 152 km", mx0 - 12, my0 + 2, 38, 900, GOLD, "rm", la, tag="fm")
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
        ym = M.lerp(cy, byc, .55)
        halo(img, cx - 150, ym + 20, 160, 56, .6 * ra)
        put(img, "Earth's radius", cx - 26, ym, 38, 900, IVORY, "rm", ra, tag="er1")
        put(img, "6,371 km", cx - 26, ym + 46, 38, 800, (226, 234, 242), "rm", ra, tag="er2")
        halo(img, cx1 + 190, cy0 + 54, 200, 46, .55 * ra)
        put(img, "about a quarter of", cx1 + 20, cy0 + 30, 38, 900, GOLD, "lm", ra, tag="fr1")
        put(img, "Earth's radius", cx1 + 20, cy0 + 80, 38, 900, GOLD, "lm", ra, tag="fr2")


P.finale = finale

# the HUD keeps everything except the old two-line qualifier block (now the left column above)
_src = inspect.getsource(P.hud)
_cut = [ln for ln in _src.splitlines() if "fq1" in ln or "fq2" in ln or "qa = M.prog(t, T[\"M0\"] + 1.15" in ln]
assert len(_cut) == 3, _cut
for ln in _cut:
    _src = _src.replace(ln + "\n", "")
exec(compile(_src, P.__file__, "exec"), P.__dict__)
_hud_base = P.hud


def hud(img, t, T, d):
    _hud_base(img, t, T, d)
    for fn, a, k in LATER:
        fn(*a, **k)
    LATER.clear()


P.hud = hud


def display(t, T):
    out = P.display(t, T)
    if t >= T["M0"]:
        pl = plan(T)
        got = docked_cents(t, T)
        flying = sum(v for v, t0 in zip(pl["gv"], pl["t0"]) if t0 <= t < t0 + GATHER + FLY)
        waiting = int(pl["val"][pl["launch"] > t].sum())
        out.append(("disc + rolls + stack = all pennies", waiting + flying + got, total(30)))
    return out


def events(T):
    ev = [e for e in P.events(T) if not e[0].startswith("q_tick")]
    pl = plan(T)
    for i, t0 in enumerate(pl["t0"]):                     # one coin clink per docked roll
        if i % 2 == 0 or i == len(pl["t0"]) - 1:
            ev.append((f"q_tick{min(i // 2, 10)}", t0 + GATHER + FLY - .01))
    return ev


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, P.beats, P.times, P.frame, events,
                              dips=lambda T: [(T["C0"] - .05, T["X"] + 1.6, .3), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.3, display=display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .5, 1.2, 1.5, T["L"][2] - .2, T["L"][4] - .15, T["L"][9],
                                                   T["L"][13], T["L"][16], T["L"][18], T["L"][20] + .3, T["C0"] + .55,
                                                   T["X"] + .2, T["L"][29], T["L"][30] + .3, T["M0"] + .5,
                                                   T["M0"] + .8, T["M0"] + 1.1, T["M0"] + 1.45, T["P0"] + .5, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
