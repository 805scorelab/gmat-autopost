"""V7.1 motion test 1 (opening + signature): "Add 1 meter to a rope around the Earth."
World: deep space in brand night green; a procedurally lit planet with a faint graticule; an ivory rope ring with
bloom; the +1 m splice in amber. Signature: the planet collapses into a 10 cm ball (radius x 1/63,710,000) while the
gap label stays locked at 15.9 cm; the equation shows r cancelling. Gap drawn enlarged (labelled).
Maths: studio/concepts_v71.py #10. Not queued.  Usage: source ~/voice-tools/env.sh && python3 studio/rope_v71.py"""
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v71-test-rope"
H_CM = 100 / (2 * math.pi)                  # 15.9 cm, asserted in concepts_v71.py
R_EARTH_M, R_BALL_M = 6371000.0, 0.10
GAP = 46                                     # px: the gap is drawn enlarged (labelled on screen)
R0, TOP0 = 2600, 1190                        # planet: radius and top of surface (px)
R1, TOP1 = 230, 900                          # ball
ST = G.stars(150)
IVORY, MINT, AMBER, NIGHT, FOREST = G.IVORY, G.MINT, G.AMBER, G.NIGHT, G.FOREST
PLANET = (0, 96, 62)

beats = [R.Beat(say="A rope hugs the Earth. Add one meter. How high does it lift?",
                show="A rope hugs the Earth. Add *1 meter.* How high does it lift?"),
         R.Beat(say="Planet or ball, the gap stays the same. One meter over two pi. About sixteen centimeters all around.",
                show="Planet or ball, the gap stays the same. 1 meter over 2 pi. About *16 centimeters* all around.")]


def times(tl):
    T = dict(add=word_t(tl, 0, "meter"), how=word_t(tl, 0, "how"), high=word_t(tl, 0, "high"),
             b1=tl[1]["start"], same=word_t(tl, 1, "same"), one=word_t(tl, 1, "1"), over=word_t(tl, 1, "over"),
             pi=word_t(tl, 1, "pi"), about=word_t(tl, 1, "about"), sixteen=word_t(tl, 1, "16"))
    T["lift"] = T["add"] + .25
    T["shrink"] = T["b1"] - .05
    T["shrink_dur"] = max(1.8, T["one"] - T["shrink"] - .05)
    return T


def r_fmt(m):
    if m >= 1000:
        return f"{m / 1000:,.0f} km"
    if m >= 1:
        return f"{m:,.0f} m"
    return f"{m * 100:.0f} cm"


def state(t, T):
    k = M.prog(t, T["shrink"], T["shrink_dur"], M.CONTROL)
    R_ = math.exp(M.lerp(math.log(R0), math.log(R1), k))
    top = M.lerp(TOP0, TOP1, k)
    gap = 0.0 if t < T["lift"] else max(0.0, M.spring(t, T["lift"], 0, GAP, freq=1.6, damp=4.2))
    r_m = math.exp(M.lerp(math.log(R_EARTH_M), math.log(R_BALL_M), k))
    return k, R_, top, gap, r_m


def frame(t, T, tl, end):
    img = G.frame_from("radial", (6, 46, 30), NIGHT, cy=.42, grain=4, vignette=.35)
    G.draw_stars(img, ST, t)
    k, Rr, top, gap, r_m = state(t, T)
    cx, cy = 540, top + Rr
    light = np.zeros_like(img)
    # atmosphere glow (fades as the planet becomes a ball)
    G.ring(light, (cx, cy), Rr + 10, tuple(int(c * .22 * (1 - k)) for c in MINT), 14)
    G.sphere_view(img, cx, cy, Rr, PLANET, spec=M.lerp(.18, .55, k), shine=M.lerp(14, 40, k), rim=M.lerp(.45, .25, k),
                  lines=0, ambient=.16)
    # the rope ring
    flash = M.pulse(t, T["add"] - .05, .5)
    rope = tuple(int(M.lerp(c, a, flash)) for c, a in zip(IVORY, AMBER))
    G.ring(light, (cx, cy), Rr + gap, rope, 6)
    # the +1 m splice travelling along the rope to the top (already moving at frame 0)
    if t < T["add"] + .05:
        a = M.lerp(-82, -90, M.prog(t, 0, T["add"], M.NATURAL))
        L = 170 / Rr * 180 / math.pi
        G.ellipse_arc(light, (cx, cy), (Rr + 1, Rr + 1), 0, a - L / 2, a + L / 2, AMBER, 9)
        ax, ay = cx + (Rr + 52) * math.cos(math.radians(a)), cy + (Rr + 52) * math.sin(math.radians(a))
        Ty.put(img, "+1 m", min(ax, 930), ay - 34, 72, 900, AMBER, "mm", tag="splice")
    G.glow(img, light, sigma=22, gain=1.4)
    # dimension marker at the top of the sphere
    if gap > 2:
        y0, y1 = top, top - gap
        G.line(img, (cx, y0 - 2), (cx, y1 + 2), MINT, 3)
        for yy, d in ((y0, -1), (y1, 1)):
            G.poly(img, [(cx, yy + d * 2), (cx - 9, yy + d * 16), (cx + 9, yy + d * 16)], MINT)
    reveal = M.prog(t, T["shrink"], .35)
    q = M.prog(t, T["high"] - .1, .3) * (1 - reveal)
    lab_y = top - GAP - 58
    if q > 0:
        Ty.put(img, "h = ?", cx + 40, lab_y, 64, 850, MINT, "lm", q, tag="h")
    if reveal > 0:
        lock = M.pulse(t, T["same"], .4)
        Ty.put(img, f"h = {H_CM:.1f} cm", cx + 40, lab_y, 64, 850, MINT, "lm", reveal, scale=1 + .08 * lock, tag="h")
        Ty.put(img, "gap drawn larger", cx + 42, lab_y + 54, 34, 600, (150, 190, 170), "lm", reveal * .9, tag="h")
    # radius: a line toward the centre and a counter that falls by a factor of 63,710,000
    if t >= T["shrink"] - .3:
        a = math.radians(M.lerp(-100, -150, k))
        sx, sy = cx + Rr * math.cos(a), cy + Rr * math.sin(a)
        ln = min(Rr, 380)
        al = M.prog(t, T["shrink"] - .3, .3)
        G.dashed(img, (sx, sy), (sx - ln * math.cos(a), sy - ln * math.sin(a)), tuple(int(c * al) for c in IVORY), 3, 14, 10)
        lx, ly = M.lerp(330, 540, k), M.lerp(1330, TOP1 + R1 + 95, k)          # on the sphere, clear of the radius line
        Ty.put(img, f"r = {r_fmt(r_m)}", lx, ly, 50, 800, IVORY, "mm", al, tag="r")
    # headline (complete at frame 0), then the equation
    hk = M.prog(t, T["b1"] - .2, .4)
    if hk < 1:
        Ty.put(img, "Add 1 meter of rope.", 540, 300 - 40 * hk, 76, 850, IVORY, "mm", 1 - hk, tag="head")
        if t >= T["how"] - .1:
            Ty.type_on(img, "How high does it lift?", 540, 410 - 40 * hk, M.prog(t, T["how"] - .1, .5), 56, 700, MINT,
                       tag="head2", alpha=1 - hk)
    e1 = M.prog(t, T["one"] - .15, .5)
    if e1 > 0:
        cancel = M.prog(t, T["over"] + .05, .4)
        y = 290
        parts = ["2\u03c0r", " + 2\u03c0h = ", "2\u03c0r", " + 1"]
        widths = [Ty.measure(p_, 66, 800)[0] for p_ in parts]
        x = 540 - sum(widths) / 2
        for p_, w_ in zip(parts, widths):
            Ty.put(img, p_, x, y, 66, 800, IVORY, "lm", e1, tag="eq1")
            if cancel > 0 and p_ == "2\u03c0r":          # the same 2 pi r on both sides: strike it
                G.line(img, (x - 6, y + 24), (x - 6 + (w_ + 12) * cancel, y + 24 - 48 * cancel), AMBER, 7)
            x += w_
        e2 = M.prog(t, T["pi"] - .1, .5)
        if e2 > 0:
            big = M.prog(t, T["sixteen"] - .1, .35)
            Ty.type_on(img, f"h = 1 m \u00f7 2\u03c0 \u2248 {H_CM:.1f} cm", 540, 440, e2, 70, 850, MINT, tag="eq2")
            if big > 0:
                Ty.put(img, "whatever the radius", 540, 520, 40, 700, AMBER, "mm", big, tag="eq3")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1690, ink=IVORY, accent=MINT, px=52)
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1840, 30, 700, (150, 190, 170), "mm")
    return img


def events(T):
    return [("k_snap", T["add"] - .02), ("k_stretch", T["lift"]), ("k_riser", T["shrink"]), ("lock", T["same"]),
            ("pen", T["one"] - .1), ("k_strike", T["over"] + .05), ("k_glass", T["sixteen"])]


S.register("k_snap", S.snap)
S.register("k_stretch", lambda: S.stretch(.55, 260, 480))
S.register("k_riser", lambda: S.riser(1.0)[::-1].copy() * .8)       # a falling sweep for the collapse
S.register("k_strike", lambda: S.stretch(.2, 900, 1400) * .5)
S.register("k_glass", lambda: S.glass(1568))


def display(t, T):
    return [("h", f"{H_CM:.1f}", "15.9")] + ([("r0", r_fmt(R_EARTH_M), "6,371 km"), ("r1", r_fmt(R_BALL_M), "10 cm")] if t == 0 else [])


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["shrink"], T["shrink"] + 1.2, .35)],
                              lead=0.0, gap=.3, tail=.9, display=display,
                              stills=lambda T, e: [0, .5, T["add"], T["lift"] + .3, T["high"] + .3, T["shrink"] + .2,
                                                   T["shrink"] + .7, T["shrink"] + 1.2, T["shrink"] + T["shrink_dur"],
                                                   T["over"] + .3, T["sixteen"] + .2, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words")})
