"""Production A (V7.7): "Wrap a rope around Earth. Add just one meter. How far does it rise?"
World: deep space, an original stylised Earth (hand-placed coastlines, brand palette, clouds, atmosphere), a twisted
hemp rope around the equator (front and back halves occluded by the globe). Mechanism: a single model (r, h = 1 m / 2 pi)
drives every number and every pixel. Signature: the globe shrinks continuously from 6,371 km to a 12 cm ball while the
rope is drawn at TRUE scale, so the 15.9 cm gap is invisible at planetary scale and peels away as the sphere gets small.
Scale notes on screen: "true-scale detail" (loupe), "ball and gap drawn to scale"; idealisation stated.
Maths: concepts_v71.py #10 plus asserts below. Not queued.  Usage: source ~/voice-tools/env.sh && python3 studio/rope_v77.py [test]"""
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S, globe as GL  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v81-rope"
H_M = 1 / (2 * math.pi)                         # the single source of truth: extra radius for 1 m of extra rope
R_EARTH, R_BALL = 6_371_000.0, 0.12
CAN_H, CAN_W = 0.122, 0.066                     # a standard 355 ml can is about 12.2 cm tall, 6.6 cm wide
assert abs((2 * math.pi * (R_BALL + H_M)) - (2 * math.pi * R_BALL + 1)) < 1e-12
assert abs((2 * math.pi * (R_EARTH + H_M)) - (2 * math.pi * R_EARTH + 1)) < 1e-6
assert round(H_M * 100, 1) == 15.9 and CAN_H < H_M
CX, CY = 540, 880
RPX0, RPX1 = 400, 205                           # on-screen sphere radius: planet, ball
LAT0 = 22.0
IVORY, MINT, AMBER = G.IVORY, G.MINT, G.AMBER
HEMP, HEMP_D, HEMP_L = (214, 190, 140), (120, 96, 60), (246, 232, 196)
ST = G.stars(170, seed=11)

beats = [R.Beat(say="Wrap a rope around Earth. Add just one meter. How far does it rise?",
                show="Wrap a rope around Earth. Add just *1 meter.* How far does it rise?", think=0.25),
         R.Beat(say="About sixteen centimeters.", show="About *16 centimeters.*", think=0.35),
         R.Beat(say="On a basketball? Still sixteen centimeters.",
                show="On a basketball? Still *16 centimeters.*"),
         R.Beat(say="One meter over two pi. The size never matters.",
                show="1 meter over 2 pi. The size *never* matters."),
         R.Beat(say="Send this to someone who won't believe the answer.",
                show="Send this to someone who won't believe the answer.")]
CTA = ("Send this to someone who", "won't believe the answer.")


def times(tl):
    T = dict(add=word_t(tl, 0, "meter"), how=word_t(tl, 0, "how"), rise=word_t(tl, 0, "rise"), b1=tl[1]["start"],
             cm1=word_t(tl, 1, "centimeters"), b2=tl[2]["start"], ball=word_t(tl, 2, "basketball"),
             still=word_t(tl, 2, "still"), b3=tl[3]["start"], over=word_t(tl, 3, "over"), pi=word_t(tl, 3, "pi"),
             size=word_t(tl, 3, "size"), cta=tl[4]["start"])
    T["guess"] = T["rise"] + .15
    T["soda"] = T["cm1"] + .45
    T["loupe"] = T["b1"] - .1
    T["shrink"] = T["b2"] - .15
    T["shrink_dur"] = max(2.4, T["still"] - T["shrink"] + .25)
    return T


def model(t, T):
    """everything derives from here: physical radius, on-screen radius, true-scale gap in pixels, texture blend"""
    k = M.prog(t, T["shrink"], T["shrink_dur"], M.NATURAL)
    r_m = math.exp(M.lerp(math.log(R_EARTH), math.log(R_BALL), k))
    rpx = math.exp(M.lerp(math.log(RPX0), math.log(RPX1), k))
    gap = rpx * H_M / r_m                                    # TRUE scale: sub-pixel at Earth, 225 px at the ball
    blend = min(1, max(0, (3 - math.log10(r_m)) / 3.2))          # 1 km: Earth, 0.6 m: ball
    return k, r_m, rpx, gap, blend


def r_fmt(m):
    if m >= 1000:
        return f"{m / 1000:,.0f} km"
    if m >= 1:
        return f"{m:,.0f} m"
    return f"{m * 100:.0f} cm"


def rope_points(cx, cy, rad, t, T, n=720):
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    bump = np.zeros(n)
    if T["add"] <= t < T["add"] + 1.6:                        # the slack travels both ways round and evens out
        dt = t - T["add"]
        for sgn in (1, -1):
            c = sgn * 2.4 * dt
            d = np.angle(np.exp(1j * (th - c)))
            bump += 16 * math.exp(-dt * 2.6) * np.exp(-(d / .33) ** 2)
    rr = rad + bump
    x = cx + rr * np.sin(th)
    y = cy + rr * math.sin(math.radians(LAT0)) * np.cos(th)
    z = np.cos(th)
    return np.stack([x, y], 1), z, th


def draw_rope(img, pts, thick=11, col=HEMP):
    """a twisted rope: dark core, body, top highlight, diagonal lay stripes every ~13 px"""
    if len(pts) < 2:
        return
    G.polyline(img, pts, HEMP_D, thick + 2)
    G.polyline(img, pts, col, thick)
    G.polyline(img, pts - (0, thick * .22), HEMP_L, max(1, thick * .25))
    seg = np.diff(pts, axis=0)
    L = np.hypot(seg[:, 0], seg[:, 1])
    acc = 0.0
    for i in range(len(seg)):
        acc += L[i]
        if acc >= 13 and L[i] > 0:
            acc = 0.0
            ux, uy = seg[i] / L[i]
            nx, ny = -uy, ux
            p = pts[i]
            a = (p[0] - nx * thick * .5 - ux * 3, p[1] - ny * thick * .5 - uy * 3)
            b = (p[0] + nx * thick * .5 + ux * 3, p[1] + ny * thick * .5 + uy * 3)
            G.line(img, a, b, HEMP_D, 2)


def split_runs(mask):
    runs, cur = [], []
    for i, m in enumerate(mask):
        if m:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        if runs and runs[0][0] == 0:
            runs[0] = cur + runs[0]
        else:
            runs.append(cur)
    return runs


def loupe(img, t, T, k_open, src):
    """true-scale detail at the equator: ground, the rope 15.9 cm up, a 12.2 cm can underneath"""
    lx, ly, lr = 740, 1335, 228
    r = lr * k_open
    if r < 4:
        return
    a = .5 * k_open
    # magnifier cone from the point on the globe
    G.line(img, src, (lx - r * .92, ly - r * .38), tuple(int(c * a) for c in MINT), 2)
    G.line(img, src, (lx + r * .25, ly - r * .97), tuple(int(c * a) for c in MINT), 2)
    sub = np.zeros((2 * lr, 2 * lr, 3), np.uint8)
    sub[:] = (9, 30, 34)
    ppc = 11.5                                              # pixels per cm inside the loupe
    gy = lr + 120
    sub[gy:] = (64, 108, 70)
    for i in range(0, 2 * lr, 9):                           # grass texture
        G.line(sub, (i, gy), (i + 3, gy - 6 - (i * 37 % 7)), (98, 150, 96), 2)
    G.line(sub, (0, gy), (2 * lr, gy), (120, 170, 110), 3)
    lift = M.prog(t, T["loupe"] + .15, .6, M.OUT_BACK)
    ry = gy - H_M * 100 * ppc * lift - 12                   # rope centre: its bottom sits h above the ground
    pts = np.array([(x, ry + 3 * math.sin(x / 60)) for x in range(-20, 2 * lr + 20, 6)], float)
    can_k = M.prog(t, T["soda"] - .15, .45, M.OUT_BACK)
    if can_k > 0:
        ch, cw = CAN_H * 100 * ppc, CAN_W * 100 * ppc
        cx0 = lr + 120 + (1 - can_k) * 260
        G.rrect(sub, (cx0 - cw / 2, gy - ch, cx0 + cw / 2, gy), 6, (210, 214, 206))
        G.rrect(sub, (cx0 - cw / 2, gy - ch * .72, cx0 + cw / 2, gy - ch * .28), 2, (1, 119, 77))
        G.rrect(sub, (cx0 - cw / 2 + 6, gy - ch + 4, cx0 - cw / 2 + 14, gy - 4), 3, (246, 246, 240))
        G.rrect(sub, (cx0 - cw / 2 - 1, gy - ch - 7, cx0 + cw / 2 + 1, gy - ch + 7), 7, (168, 172, 166))
        G.rrect(sub, (cx0 - cw / 2 + 5, gy - ch - 3, cx0 + cw / 2 - 5, gy - ch + 3), 3, (214, 218, 210))
        Ty.put(sub, "12.2 cm can", cx0, gy - ch - 32, 31, 800, (220, 230, 220), "mm", can_k)
    draw_rope(sub, pts, 26)
    dx = 70
    if lift > .3:
        G.line(sub, (dx, gy - 2), (dx, ry + 13), MINT, 3)
        G.poly(sub, [(dx, ry + 13), (dx - 8, ry + 27), (dx + 8, ry + 27)], MINT)
        G.poly(sub, [(dx, gy - 2), (dx - 8, gy - 16), (dx + 8, gy - 16)], MINT)
        Ty.put(sub, f"{H_M * 100:.1f} cm", dx + 18, (gy + ry) / 2, 46, 900, MINT, "lm", min(1, (lift - .3) * 2))
    Ty.put(sub, "magnified view, to scale", lr, gy + 42, 28, 700, (200, 230, 200), "mm", .95)
    m = np.zeros((2 * lr, 2 * lr), np.uint8)
    G.circle(m, (lr, lr), r - 2, 255)
    mm = (m.astype(np.float32) / 255)[..., None]
    x0, y0 = int(lx - lr), int(ly - lr)
    roi = img[y0:y0 + 2 * lr, x0:x0 + 2 * lr].astype(np.float32)
    img[y0:y0 + 2 * lr, x0:x0 + 2 * lr] = (sub * mm + roi * (1 - mm)).astype(np.uint8)
    G.circle(img, (lx, ly), r, (220, 232, 220), 5)
    G.circle(img, (lx, ly), r + 5, (40, 70, 60), 2)
    Ty.REG.append(("loupe", (lx - r, ly - r, lx + r, ly + r)))


def frame(t, T, tl, end):
    img = G.frame_from("radial", (8, 40, 38), (1, 10, 9), cy=.44, grain=4, vignette=.4)
    G.draw_stars(img, ST, t, dim=.9)
    k, r_m, rpx, gap, blend = model(t, T)
    lon0 = -32 + 5.5 * t
    cinch = max(0.0, M.spring(t, 0, 64, 0, freq=1.5, damp=4.6)) if t < 1.6 else 0.0   # frame 0: rope pulling tight
    rpx *= M.lerp(.93, 1.0, M.prog(t, 0, .9, M.PRECISE))
    rad = rpx + gap + cinch
    pts, z, th = rope_points(CX, CY, rad, t, T)
    flash = max(M.pulse(t, T["add"] - .05, .7), .55 * math.sin(math.pi * min(1, max(0, blend))))   # rope glows while it carries the change
    col = tuple(int(M.lerp(a, b, flash)) for a, b in zip(HEMP, AMBER))
    for run in split_runs(z < 0):                              # back half first: the globe hides it
        draw_rope(img, pts[run], 11, col)
    tex_e, tex_b = GL.earth_texture(), GL.ball_texture()
    if blend < 1:
        GL.render(img, CX, CY, rpx, lon0, LAT0, tex_e, cloud_lon=3 * t, light=(-.42, -.48, .77), night=.2)
    if blend > 0:
        tmp = img.copy()
        GL.render(tmp, CX, CY, rpx, lon0 * 2, LAT0, tex_b, atmos_k=.15, spec=.18, light=(-.42, -.48, .77), night=.25)
        if blend >= 1:
            img[:] = tmp
        else:                                    # the ball spreads outward from the rope's line toward the poles
            yy = (np.arange(G.H, dtype=np.float32) - CY) / max(rpx, 1)
            m = np.clip((blend * 1.6 - np.abs(yy)) / .32, 0, 1)[:, None, None]
            img[:] = (tmp * m + img * (1 - m)).astype(np.uint8)
    for run in split_runs(z >= 0):
        draw_rope(img, pts[run], 11, col)
    # the +1 m piece: already sliding along the front at frame 0, merges at "meter"
    if t < T["add"] + .05:
        c = M.lerp(-1.0, 0.0, M.prog(t, 0, T["add"], M.NATURAL))
        sel = np.abs(np.angle(np.exp(1j * (th - c)))) < .13
        for run in split_runs(sel):
            draw_rope(img, pts[run], 13, AMBER)
        px_, py_ = CX + (rad + 50) * math.sin(c), CY + (rad + 50) * math.sin(math.radians(LAT0)) * math.cos(c) + 46
        Ty.put(img, "+1 m", px_, py_, 64, 900, AMBER, "mm", tag="splice")
    # the question while the viewer guesses: from space the rise is invisible
    gk = M.prog(t, T["guess"], .3) * (1 - M.prog(t, T["loupe"] - .3, .25))
    if gk > 0:
        Ty.put(img, "Your guess?", 540, 1340, 44, 800, IVORY, "mm", gk, tag="guess")
        for i, s in enumerate(("a hair", "1 mm", "1 cm")):
            kk = M.prog(t, T["guess"] + .07 * i, .2, M.OUT_BACK) * gk
            if kk > 0:
                x = 260 + 280 * i
                G.rrect(img, (x - 110, 1395, x + 110, 1475), 40, tuple(int(c * kk) for c in (16, 64, 58)))
                Ty.put(img, s, x, 1435, 46, 800, MINT, "mm", kk, tag=f"chip{i}")
    lk = M.prog(t, T["loupe"], .5, M.PRECISE) * (1 - M.prog(t, T["shrink"] - .1, .35, M.CONTROL))
    if lk > 0:
        sx, sy, _ = GL.project(lon0 + 38, 0, CX, CY, rpx, lon0, LAT0)
        loupe(img, t, T, lk, (sx, sy))
    # headline: the whole proposition at frame 0
    hk = M.prog(t, T["shrink"] - .2, .35)
    if hk < 1:
        Ty.put(img, "Wrap a rope around Earth.", 540, 200, 72, 900, IVORY, "mm", 1 - hk, tag="h1")
        Ty.put(img, "Add 1 m. How far does it rise?", 540, 292, 54, 750, MINT, "mm", 1 - hk, tag="h2")
    # the shrink: radius counter falls, the gap (true scale) peels away from the sphere
    sk = M.prog(t, T["shrink"] + .15, .3) * (1 - M.prog(t, T["b3"] - .35, .3))
    if sk > 0:
        Ty.put(img, f"r = {r_fmt(r_m)}", 540, 205, 84, 900, IVORY, "mm", sk, tag="rc")
        Ty.put(img, f"rope height h = {H_M * 100:.1f} cm", 540, 300, 50, 800, MINT, "mm", sk,
               scale=1 + .06 * M.pulse(t, T["still"], .4), tag="hc")
    if gap > 60:                                                # dimensions, drawn on the true-scale picture
        a = min(1, (gap - 60) / 60)
        y = CY
        G.line(img, (CX + rpx + 4, y), (CX + rad - 8, y), tuple(int(c * a) for c in MINT), 4)
        for xx, d in ((CX + rpx + 4, 1), (CX + rad - 8, -1)):
            G.poly(img, [(xx, y), (xx + d * 14, y - 8), (xx + d * 14, y + 8)], tuple(int(c * a) for c in MINT))
        Ty.put(img, f"{H_M * 100:.1f} cm", CX + rpx + gap / 2, y - 40, 42, 900, MINT, "mm", a, tag="dimh")
        G.dashed(img, (CX, CY), (CX - rpx, CY), tuple(int(c * a) for c in IVORY), 3, 12, 8)
        Ty.put(img, r_fmt(r_m), CX - rpx / 2, CY - 34, 38, 900, IVORY, "mm", a, tag="dimr")
        Ty.put(img, "ball and rope height drawn to scale", 540, CY + rad * .42 + 70, 30, 700, (170, 200, 185), "mm", a * .95, tag="scale")
    # the equation, then the principle and the idealisation
    e1 = M.prog(t, T["b3"] - .03, .4)
    if e1 > 0:
        y = 195
        parts = ["2\u03c0r", " + 2\u03c0h = ", "2\u03c0r", " + 1 m"]
        ws = [Ty.measure(p_, 64, 850)[0] for p_ in parts]
        x = 540 - sum(ws) / 2
        cancel = M.prog(t, T["over"] - .05, .35)
        for p_, w_ in zip(parts, ws):
            Ty.put(img, p_, x, y, 64, 850, IVORY, "lm", e1, tag="eq1")
            if p_ == "2\u03c0r" and cancel > 0:
                G.line(img, (x - 6, y + 24), (x - 6 + (w_ + 12) * cancel, y + 24 - 48 * cancel), AMBER, 7)
            x += w_
        e2 = M.prog(t, T["pi"] - .1, .4)
        Ty.type_on(img, f"h = 1 m \u00f7 2\u03c0 \u2248 {H_M * 100:.1f} cm", 540, 310, e2, 68, 900, MINT, tag="eq2")
        pk = M.prog(t, T["size"] - .2, .4)
        if pk > 0:
            Ty.put(img, "Extra height depends only on", 540, 1240, 48, 850, IVORY, "mm", pk, tag="p1")
            Ty.put(img, "extra rope, never on size.", 540, 1302, 48, 850, IVORY, "mm", pk, tag="p2")
            Ty.put(img, "Idealised: a perfect circle, rope raised evenly all round.", 540, 1368, 30, 650, (170, 200, 185),
                   "mm", pk * .95, tag="p3")
    Ty.cta_block(img, CTA, 1500, t, T["cta"] - .05, ink=IVORY, accent=MINT, px1=48, px2=62, gap=76)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1700, ink=IVORY, accent=MINT, px=50)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1845, 30, 700, (150, 190, 170), "mm")
    frame.state = (r_m, rpx, gap)
    return img


S.register("k_creak", lambda: S.stretch(.7, 110, 160) * .55)
S.register("k_snap", S.snap)
S.register("k_ripple", lambda: S.stretch(.6, 240, 420) * .6)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_thud", S.thud)
S.register("k_fall", lambda: (S.riser(1.6)[::-1] * .55).astype(np.float32))
for i in range(9):
    S.register(f"k_tick{i}", (lambda f: (lambda: S.wood(f)))(300 * 1.12 ** i))
S.register("k_chime", lambda: S.glass(1175, 2.0))


def events(T):
    ev = [("k_creak", 0.0), ("k_ripple", 0.02), ("k_snap", T["add"] - .03), ("k_ripple", T["add"] + .02), ("k_glass", T["loupe"] + .12),
          ("k_thud", T["soda"] + .2), ("k_fall", T["shrink"]), ("lock", T["still"]), ("pen", T["b3"] - .05),
          ("k_snap", T["over"] - .03), ("k_chime", T["size"] - .1)]
    for i in range(3):
        ev.append((f"k_tick{i}", T["guess"] + .07 * i))
    # a tick each time the radius passes a power of ten (6,371 km -> 12 cm crosses 10^6 ... 10^0, 10^-0.92)
    n = 0
    for step in range(600):
        t = T["shrink"] + T["shrink_dur"] * step / 600
        t2 = T["shrink"] + T["shrink_dur"] * (step + 1) / 600
        a = math.log10(math.exp(M.lerp(math.log(R_EARTH), math.log(R_BALL), M.prog(t, T["shrink"], T["shrink_dur"], M.NATURAL))))
        b = math.log10(math.exp(M.lerp(math.log(R_EARTH), math.log(R_BALL), M.prog(t2, T["shrink"], T["shrink_dur"], M.NATURAL))))
        if math.floor(a) != math.floor(b):
            ev.append((f"k_tick{min(8, 2 + n)}", t2))
            n += 1
    return ev


def display(t, T):
    r_m, rpx, gap = frame.state
    out = [("gap px = rpx * h / r", round(gap, 4), round(rpx * H_M / r_m, 4))]
    if t >= T["shrink"] + T["shrink_dur"]:
        out += [("final r label", r_fmt(r_m), "12 cm"), ("ring/sphere", round((rpx + gap) / rpx, 4), round((R_BALL + H_M) / R_BALL, 4))]
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["shrink"], T["shrink"] + 1.4, .4), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(0, T["guess"] + .6), (T["shrink"] - .3, T["shrink"] + T["shrink_dur"] + .4)],
                              tests_only=test,
                              stills=lambda T, e: [0, T["add"] + .3, T["guess"] + .5, T["loupe"] + .7, T["soda"] + .5,
                                                   T["shrink"] + .6, T["shrink"] + 1.2, T["shrink"] + 1.7, T["still"] + .3,
                                                   T["over"] + .4, T["size"] + .4, e - .05])
    if rep:
        print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
    else:
        print("motion test:", mp4, T)
