"""805 Score Lab V9.0, production A: The Penny That Doubles (complete film).
Scenario (one, explicit): day 1 pays 1 cent and every daily payment doubles; the prize is the TOTAL of the 30 daily
payments, compared with $1,000,000. The hero is the running total as a stack of US pennies whose HEIGHT is to scale
(1.52 mm per cent, US Mint specification; the stack width is enlarged so it can be seen). The camera keeps the top in
view, so it zooms out by about a factor of two a day: for three weeks the stack is a desk toy, then it passes a person,
Everest (8,849 m), the height of $1,000,000 in pennies (152 km) on day 27, and ends 1,632 km tall.
Each day's layer is drawn in its own shade: it is always one cent taller than everything below it, which is the
transferable principle (each payment exceeds all earlier payments combined). Labels are discrete per completed day
and come from the model; only the stack's growth between two valid days is animated. Not queued."""
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-v90-penny"
CENT_M = 0.00152                                     # US cent thickness, 1.52 mm (US Mint)
EVEREST_M = 8849.0                                   # 8,848.86 m (2020 China-Nepal survey), rounded
DAYS = 30


def pay(d):                                           # cents paid on day d
    return 2 ** (d - 1)


def total(d):                                         # cents received after d days
    return 2 ** d - 1


def usd(c):
    return f"${c / 100:,.2f}"


# --- authoritative model checks ---
assert usd(pay(30)) == "$5,368,709.12" and usd(total(30)) == "$10,737,418.23"
assert all(pay(d) == total(d - 1) + 1 for d in range(1, 31))                  # each day > all earlier days combined
MILLION_C = 100_000_000
DAY_PASS_MILLION = next(d for d in range(1, 31) if total(d) > MILLION_C)
assert DAY_PASS_MILLION == 27 and total(26) < MILLION_C
assert usd(total(20)) == "$10,485.75"
MILLION_H = MILLION_C * CENT_M                                                  # 152 km
assert abs(MILLION_H - 152000) < 1 and abs(total(30) * CENT_M - 1_632_087.6) < 1
DAY_PASS_EVEREST = next(d for d in range(1, 31) if total(d) * CENT_M > EVEREST_M)
assert DAY_PASS_EVEREST == 23
GROUND_Y, TOP_Y = 1300, 540
COPPER = [(176, 104, 52), (214, 142, 78)]
IVORY, GOLD, MINT = G.IVORY, (250, 208, 110), G.MINT

beats = [R.Beat(say="A million dollars, or a penny that doubles every day for thirty days?",
                show="A million dollars, or a penny that doubles every day for 30 days?", think=0.0),
         R.Beat(say="Day one pays one cent. Each day pays double the day before.",
                show="Day 1 pays 1 cent. Each day pays *double* the day before."),
         R.Beat(say="After twenty days, all your pennies add up to about ten thousand dollars.",
                show="After 20 days, all your pennies add up to about 10 thousand dollars."),
         R.Beat(say="Ten days later, you have over ten million.",
                show="10 days later, you have over *10 million.*"),
         R.Beat(say="Send this to someone who would take the million.",
                show="Send this to someone who would take the million.")]
CTA = ("Send this to someone who would", "take the million.")


def times(tl):
    T = dict(start=word_t(tl, 1, "pays"), twenty=word_t(tl, 2, "20"), b3=tl[3]["start"], million=word_t(tl, 3, "million"),
             cta=tl[4]["start"], b1=tl[1]["start"])
    for k, v in day_times(T).items():
        T[f"d{k}"] = v
    T["end_days"] = T["d30"]
    return T


class _DT:
    """_DT(T)[k] reads T["d{k}"] (qc.json stores only scalar times)"""
    def __init__(self, T):
        self.T = T

    def __getitem__(self, k):
        return self.T[f"d{k}"]


def day_times(T):
    """the time at which each day is complete (day 0 = before any payment)"""
    a, b = T["start"], T["twenty"] - .05
    out = {0: a - .01}
    for d in range(1, 21):                                  # slow at first: days 1-5 take 45% of the run
        u = d / 20
        f = .45 * min(u / .25, 1) + .55 * max(0.0, (u - .25) / .75)
        out[d] = a + (b - a) * f
    c, e = T["b3"] - .35, T["million"] + .35
    for d in range(21, 31):
        out[d] = c + (e - c) * (d - 20) / 10
    return out


def day_at(t, T):
    dt = _DT(T)
    d = max(k for k in range(31) if dt[k] <= t) if t >= dt[0] else 0
    return d


def height(t, T):
    """graphic: the stack grows monotonically from the last complete day to the next; never above the next day"""
    dt = _DT(T)
    d = day_at(t, T)
    if d >= 30:
        return total(30) * CENT_M, 30
    t0, t1 = dt[d], dt[d + 1]
    k = M.prog(t, t0, (t1 - t0) * .75, M.CONTROL)
    return (total(d) + k * pay(d + 1)) * CENT_M, d


def view(h):
    """metres shown between the ground and TOP_Y: keeps the stack top at about 80% of the view"""
    return max(h / .8, .045)


def sky(img, H):
    alt = math.log10(H)
    k = float(np.clip((alt - 3.0) / 2.6, 0, 1))                 # 1 km .. 400 km
    top = tuple(int(M.lerp(a, b, k)) for a, b in zip((52, 96, 150), (4, 6, 18)))
    bot = tuple(int(M.lerp(a, b, k)) for a, b in zip((150, 186, 210), (18, 30, 64)))
    yy = np.linspace(0, 1, GROUND_Y, dtype=np.float32)[:, None, None]
    img[:GROUND_Y] = (np.array(top, np.float32) * (1 - yy) + np.array(bot, np.float32) * yy).astype(np.uint8)
    if k > .3:
        st = getattr(sky, "stars", None)
        if st is None:
            rng = np.random.default_rng(4)
            sky.stars = st = [(rng.uniform(0, G.W), rng.uniform(0, GROUND_Y * .8), rng.uniform(.6, 1.8)) for _ in range(160)]
        for x, y, r in st:
            G.circle(img, (x, y), r, tuple(int(c * (k - .3) / .7) for c in (220, 226, 240)))


def everest(img, ppm):
    h = EVEREST_M * ppm
    if h < 3 or h > 4000:
        return None
    w = h * 2.4
    cx = 790
    pts = [(cx - w / 2, GROUND_Y), (cx - w * .12, GROUND_Y - h * .82), (cx, GROUND_Y - h), (cx + w * .1, GROUND_Y - h * .86),
           (cx + w / 2, GROUND_Y)]
    G.poly(img, pts, (70, 84, 104))
    G.poly(img, [(cx - w * .12, GROUND_Y - h * .82), (cx, GROUND_Y - h), (cx + w * .1, GROUND_Y - h * .86),
                 (cx + w * .04, GROUND_Y - h * .8), (cx - w * .05, GROUND_Y - h * .86)], (232, 238, 246))
    return (cx, GROUND_Y - h)


def person(img, ppm):
    h = 1.8 * ppm
    if h < 6 or h > 2400:
        return None
    x = 190
    r = h * .075
    G.circle(img, (x, GROUND_Y - h + r), r, (40, 52, 66))
    G.rrect(img, (x - h * .12, GROUND_Y - h + 2.1 * r, x + h * .12, GROUND_Y - h * .45), max(1, h * .05), (40, 52, 66))
    G.rrect(img, (x - h * .1, GROUND_Y - h * .47, x - h * .015, GROUND_Y), max(1, h * .03), (40, 52, 66))
    G.rrect(img, (x + h * .015, GROUND_Y - h * .47, x + h * .1, GROUND_Y), max(1, h * .03), (40, 52, 66))
    return (x, GROUND_Y - h)


def tower(img, h, d, ppm, t, T):
    """the stack: individual coins while a coin is at least 3 px thick, then one shaded band per day"""
    cpx = CENT_M * ppm
    w = min(320, max(130, 0.01905 * ppm))
    x0, x1 = 540 - w / 2, 540 + w / 2
    G.shadow(img, 540 + w * .2, GROUND_Y + 6, w * .7, 12, .45)
    n = int(round(h / CENT_M))
    top = GROUND_Y - h * ppm
    if cpx >= 3:
        for i in range(n):
            y1 = GROUND_Y - i * cpx
            y0 = y1 - cpx
            day = (i + 1).bit_length()                              # coin i (0-based) arrived on day bit_length(i+1)
            col = COPPER[day % 2]
            G.rrect(img, (x0, y0 + .5, x1, y1 - .5), min(4, cpx * .3), col)
            G.line(img, (x0 + 2, y1 - 1), (x1 - 2, y1 - 1), tuple(int(c * .7) for c in col), 1)
    else:
        for k in range(1, d + 2):
            lo, hi = total(k - 1) * CENT_M, min(total(k) * CENT_M, h)
            if hi <= lo:
                continue
            ya, yb = GROUND_Y - hi * ppm, GROUND_Y - lo * ppm
            if yb - ya < .4:
                continue
            col = COPPER[k % 2]
            G.rrect(img, (x0, max(ya, -10), x1, yb), 0, col)
            if yb - ya > 6:
                G.line(img, (x0, ya), (x1, ya), tuple(min(255, int(c * 1.25)) for c in col), 2)
    # lit edge and top cap
    G.rrect(img, (x0, max(top, -10), x0 + w * .16, GROUND_Y), 0, (226, 160, 96))
    G.rrect(img, (x1 - w * .12, max(top, -10), x1, GROUND_Y), 0, (120, 66, 30))
    if top > -10 and n > 0:                                         # the top coin's face
        ry = max(3, w * .12)
        import cv2 as _cv
        _cv.ellipse(img, (int(540), int(top)), (int(w / 2), int(ry)), 0, 0, 360, (206, 136, 74), -1, _cv.LINE_AA)
        _cv.ellipse(img, (int(540), int(top)), (int(w / 2 * .82), int(ry * .82)), 0, 0, 360, (228, 160, 96), -1, _cv.LINE_AA)
        G.ellipse_arc(img, (540, top), (w / 2, ry), 0, 0, 360, (246, 196, 136), 3)
    return x0, x1, top


def bracket(img, x, ya, yb, side, col, label, sub, alpha):
    if alpha <= 0 or yb - ya < 30:
        return
    c = tuple(int(v * alpha) for v in col)
    G.line(img, (x, ya), (x, yb), c, 3)
    G.line(img, (x, ya), (x - side * 14, ya), c, 3)
    G.line(img, (x, yb), (x - side * 14, yb), c, 3)
    xm = x + side * 18
    Ty.put(img, label, xm, (ya + yb) / 2 - 18, 28, 900, col, "lm" if side > 0 else "rm", alpha, tag=f"br{side}")
    Ty.put(img, sub, xm, (ya + yb) / 2 + 18, 26, 800, col, "lm" if side > 0 else "rm", alpha, tag=f"bs{side}")


def frame(t, T, tl, end):
    img = np.empty((G.H, G.W, 3), np.uint8)
    h, d = height(t, T)
    H = view(h)
    ppm = (GROUND_Y - TOP_Y) / H
    sky(img, H)
    img[GROUND_Y:] = (24, 36, 30)
    img[GROUND_Y:GROUND_Y + 4] = (60, 86, 70)
    everest(img, ppm)
    pp = person(img, ppm)
    if pp:
        Ty.put(img, "1.8 m", pp[0], pp[1] - 22, 26, 800, (220, 230, 240), "mm", M.prog(t, .3, .4), tag="pm")
    # the $1 million line (152 km of pennies)
    my = GROUND_Y - MILLION_H * ppm
    ml = M.prog(my, 0, 300) if my > -40 else 0
    passed = d >= DAY_PASS_MILLION
    if my > 120:
        col = GOLD if not passed else (255, 236, 170)
        for x in range(60, 1020, 34):
            G.line(img, (x, my), (x + 20, my), col, 3)
        frame.mil = (my, col, min(1.0, ml + .3))
    else:
        frame.mil = None
    ev = None
    if 3 < EVEREST_M * ppm < 2500:
        ev = (790, GROUND_Y - EVEREST_M * ppm)
        if ev[1] > 560:
            Ty.put(img, "Everest 8,849 m", 950, min(ev[1] + 40, GROUND_Y - 24), 26, 800, (226, 234, 244), "rm", 1, tag="ev")
    x0, x1, top = tower(img, h, d, ppm, t, T)
    if getattr(frame, "mil", None) and frame.mil[0] > 560:
        my_, col_, a_ = frame.mil
        G.rrect(img, (62, my_ - 50, 470, my_ - 8), 20, (14, 18, 30))
        Ty.put(img, "$1 million in pennies: 152 km", 76, my_ - 29, 26, 900, col_, "lm", a_, tag="mil")
    if t < _DT(T)[0] + .02:                                     # the hero penny before it lands on day 1
        k = M.prog(t, .2, _DT(T)[0] - .2, M.CONTROL)
        y = M.lerp(820, GROUND_Y - 160 * CENT_M / CENT_M * .1, k)
        import cv2 as _cv
        rx, ry = 150, int(150 * abs(math.cos(t * 2.2)) + 18)
        _cv.ellipse(img, (540, int(y)), (rx, ry), 0, 0, 360, (150, 86, 40), -1, _cv.LINE_AA)
        _cv.ellipse(img, (540, int(y) - 6), (rx, ry), 0, 0, 360, (214, 142, 78), -1, _cv.LINE_AA)
        _cv.ellipse(img, (540, int(y) - 6), (int(rx * .82), int(ry * .82)), 0, 0, 360, (236, 172, 104), 2, _cv.LINE_AA)
        Ty.put(img, "1¢", 540, y - 6, 64, 900, (120, 64, 26), "mm", min(1, ry / 60), tag="pen")
    # brackets: the newest day's layer vs everything before it (one cent shorter)
    if 6 <= d < DAY_PASS_MILLION and t < T["cta"] - .2:          # after day 27 the $1 million line carries the comparison
        lo = total(d - 1) * CENT_M
        ba = M.prog(t, _DT(T)[6], .4)
        bracket(img, x1 + 24, GROUND_Y - min(h, total(d) * CENT_M) * ppm, GROUND_Y - lo * ppm, 1, GOLD, f"day {d}", "alone", ba)
        bracket(img, x0 - 24, GROUND_Y - lo * ppm, GROUND_Y, -1, (200, 220, 236), f"days 1 to {d - 1}", "together", ba)
    # HUD: discrete, from the model
    started = t >= _DT(T)[0]
    q = M.prog(t, T["b1"] - .2, .3)
    if not started or d == 0:
        Ty.put(img, "$1,000,000", 290, 300, 60, 900, GOLD, "mm", tag="o1")
        Ty.put(img, "or", 540, 300, 40, 800, IVORY, "mm", tag="o2")
        Ty.put(img, "1\u00a2 doubled daily", 790, 288, 40, 900, (236, 170, 110), "mm", tag="o3")
        Ty.put(img, "for 30 days", 800, 336, 34, 800, (236, 170, 110), "mm", tag="o4")
        Ty.put(img, "Which would you take?", 540, 410, 38, 900, IVORY, "mm", M.prog(t, .5, .4), tag="o5")
    else:
        Ty.put(img, f"Day {d}", 540, 262, 70, 900, IVORY, "mm", tag="day")
        Ty.put(img, f"today: {usd(pay(d))}", 540, 336, 36, 850, (236, 170, 110), "mm", tag="today")
        Ty.put(img, f"total so far: {usd(total(d))}", 540, 384, 40, 900, GOLD if d < DAY_PASS_MILLION else (255, 236, 170), "mm", tag="tot")
        dots_y = 430
        for k in range(1, 31):
            x = 540 + (k - 15.5) * 26
            G.circle(img, (x, dots_y), 6 if k <= d else 4, (236, 170, 110) if k <= d else (90, 100, 120))
    gk = M.prog(t, _DT(T)[20] + .15, .4) * (1 - M.prog(t, T["b3"] - .5, .3))
    if gk > 0:                                                       # the day-20 hold: how far from the million?
        share = total(20) / MILLION_C                                 # 1.05%
        assert abs(share - .0104857) < 1e-6
        G.rrect(img, (150, 470, 930, 560), 26, tuple(int(c * gk) for c in (16, 22, 34)))
        Ty.put(img, "after 20 of 30 days: about 1% of the million", 540, 494, 28, 900, IVORY, "mm", gk, tag="g20")
        x0, x1 = 190, 890
        G.rrect(img, (x0, 524, x1, 542), 9, tuple(int(c * gk) for c in (60, 70, 90)))
        G.rrect(img, (x0, 524, x0 + max(6, (x1 - x0) * share * gk), 542), 9, tuple(int(c * gk) for c in GOLD))
    sc = M.prog(t, _DT(T)[3], .4) * (1 - M.prog(t, T["cta"] - .4, .3))
    if sc > 0:
        Ty.put(img, "stack height to scale (1.52 mm per cent); width enlarged", 540, GROUND_Y + 40, 25, 700, (170, 196, 180), "mm", sc, tag="scale")
    fin = M.prog(t, T["end_days"] + .3, .5)
    if fin > 0:
        G.rrect(img, (90, 470, 990, 640), 30, tuple(int(c * fin) for c in (16, 20, 30)))
        Ty.put(img, "All 30 payments: $10,737,418.23", 540, 516, 40, 900, GOLD, "mm", fin, tag="f1")
        Ty.put(img, "day 30 alone pays $5,368,709.12", 540, 566, 30, 800, (236, 170, 110), "mm", fin, tag="f2")
        Ty.put(img, "Each day pays more than all earlier days combined.", 540, 610, 28, 800, IVORY, "mm", fin, tag="f3")
    Ty.cta_block(img, CTA, 1400, t, T["cta"] - .05, ink=IVORY, accent=GOLD, px1=42, px2=58, gap=62)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1436, ink=IVORY, accent=GOLD, px=38, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (160, 180, 170), "mm")
    frame.state = (d, h)
    return img


S.register("c_tick", lambda: S.glass(2093, .15) * .22)
S.register("c_coin", lambda: (S.wood(900) * .45).astype(np.float32))
S.register("c_gold", lambda: S.glass(1318, 1.6))
S.register("c_rise", lambda: (S.riser(1.2) * .45).astype(np.float32))


def events(T):
    ev = [("c_coin", _DT(T)[d] - .05) for d in range(1, 6)]
    ev += [("c_tick", _DT(T)[d] - .02) for d in range(6, 31)]
    ev += [("c_rise", T["b3"] - .4), ("c_gold", _DT(T)[DAY_PASS_MILLION]), ("c_gold", T["end_days"] + .3)]
    return ev


def display(t, T):
    d, h = getattr(frame, "state", (0, 0))
    out = []
    if d:
        out.append(("stack never above the next valid day", h <= total(min(d + 1, 30)) * CENT_M + 1e-9, True))
        out.append(("stack never below the last complete day", h >= total(d) * CENT_M - 1e-9, True))
    return out


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["cta"], T["end"], .7)],
                              lead=0.0, gap=.08, tail=.6, display=display,
                              tests=lambda T: [(T["start"] - .3, T["end_days"] + 1.2)], tests_only=test,
                              stills=lambda T, e: [0, 1.0, _DT(T)[3], _DT(T)[10], _DT(T)[20], _DT(T)[24],
                                                   _DT(T)[27], T["end_days"] + .8, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync", "day_t")} if rep else ("motion test", T))
