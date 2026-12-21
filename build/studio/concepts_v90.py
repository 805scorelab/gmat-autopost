"""805 Score Lab V9.0, priority concepts B and C: opening tests, style frames and standalone signature animations
(silent motion tests, no narration). Production A (penny) is a complete film: penny_v90.py.

B. The Average Speed Trap. 60 miles out at 30 mph, 60 miles back at 60 mph. Average speed = total distance / total
   time = 120 / 3 = 40 mph, not 45. Signature: one road travelled twice under a synchronized clock (1 hour = 1 second
   of film); a time ribbon fills 2 hours for the slow leg and 1 hour for the fast leg; a speed needle lands on 40,
   the time-weighted value, while a ghost marks the tempting 45.
C. The Double Discount. $100, 20% off, then 20% off again: $80, then $64; total off $36 = 36%, not 40%. Signature: a
   price tag measured by a percentage ruler. After the first cut the ruler visibly CONTRACTS to fit the new $80 tag
   (100% now means $80), so the second 20% cut is shorter ($16). A ghost of the original tag and ruler stays as the
   reference state; a marker at 40% shows the $4 gap."""
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, av  # noqa: E402

OUT = pathlib.Path("/home/claude/scratch")
# ---------------- models ----------------
D, V1, V2 = 60, 30, 60
T1, T2 = D / V1, D / V2
AVG = 2 * D / (T1 + T2)
assert (T1, T2, AVG) == (2.0, 1.0, 40.0) and (V1 + V2) / 2 == 45
from fractions import Fraction as Fr
P0, R = Fr(100), Fr(1, 5)
P1, P2 = P0 * (1 - R), P0 * (1 - R) ** 2
assert (P1, P2, P0 - P2) == (80, 64, 36) and (P0 - P2) / P0 == Fr(36, 100)          # exact
P0, P1, P2 = float(P0), float(P1), float(P2)

STYLE_B = {"night": dict(bg0=(14, 24, 40), bg1=(4, 8, 16), road=(52, 60, 78), lane=(230, 220, 170), ink=G.IVORY,
                         slow=(246, 170, 90), fast=(120, 220, 190), accent=(250, 214, 120)),
           "paper": dict(bg0=(238, 230, 210), bg1=(214, 202, 176), road=(120, 110, 96), lane=(250, 246, 236), ink=(30, 34, 40),
                         slow=(208, 104, 40), fast=(20, 140, 110), accent=(170, 110, 20))}
STYLE_C = {"kraft": dict(bg0=(18, 64, 48), bg1=(6, 26, 20), tag=(206, 168, 116), tag_edge=(160, 120, 74), ink=G.IVORY,
                         cut=(250, 120, 96), ruler=(244, 236, 214), accent=(250, 214, 120)),
           "noir": dict(bg0=(20, 20, 26), bg1=(4, 4, 8), tag=(244, 242, 236), tag_edge=(190, 186, 178), ink=G.IVORY,
                        cut=(255, 90, 120), ruler=(120, 230, 255), accent=(255, 226, 120))}


def bg(c0, c1):
    return G.frame_from("radial", c0, c1, cy=.45, grain=4, vignette=.4)


# ---------------- B: average speed ----------------
ROAD_Y, RX0, RX1 = 700, 140, 940


def car(img, x, y, col, facing=1):
    G.rrect(img, (x - 46, y - 22, x + 46, y + 14), 12, col)
    G.rrect(img, (x - 24 * facing - 18, y - 40, x - 24 * facing + 22, y - 18), 10, tuple(int(c * .8) for c in col))
    for dx in (-28, 28):
        G.circle(img, (x + dx, y + 16), 11, (24, 24, 28))
        G.circle(img, (x + dx, y + 16), 4, (150, 150, 160))
    G.circle(img, (x + 44 * facing, y - 6), 5, (255, 244, 200))


def clock(img, cx, cy, r, hours, S_):
    G.circle(img, (cx, cy), r + 8, tuple(int(c * .6) for c in S_["road"]))
    G.circle(img, (cx, cy), r, S_["bg1"])
    for k in range(12):
        a = math.radians(k * 30 - 90)
        G.line(img, (cx + (r - 16) * math.cos(a), cy + (r - 16) * math.sin(a)),
               (cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a)), S_["ink"], 3 if k % 3 == 0 else 2)
    # elapsed sectors: slow leg (amber) then fast leg (mint)
    for h0, h1, col in ((0, min(hours, T1), S_["slow"]), (T1, max(T1, hours), S_["fast"])):
        if h1 > h0:
            a0, a1 = h0 * 30 - 90, h1 * 30 - 90
            pts = [(cx, cy)] + [(cx + (r - 24) * math.cos(math.radians(a)), cy + (r - 24) * math.sin(math.radians(a)))
                                for a in np.linspace(a0, a1, 24)]
            G.poly(img, pts, tuple(int(c * .75) for c in col))
    a = math.radians(hours * 30 - 90)
    G.line(img, (cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)), S_["ink"], 6)
    G.circle(img, (cx, cy), 8, S_["ink"])


def speed_frame(t, style="night", opening_only=False):
    S_ = STYLE_B[style]
    img = bg(S_["bg0"], S_["bg1"])
    Ty.put(img, "30 mph there. 60 mph back.", 540, 262, 54, 900, S_["ink"], "mm")
    Ty.put(img, "Average speed?", 540, 330, 50, 900, S_["accent"], "mm")
    # the road: same 60 miles both ways
    G.rrect(img, (RX0 - 20, ROAD_Y - 36, RX1 + 20, ROAD_Y + 36), 30, S_["road"])
    for x in range(RX0, RX1, 60):
        G.rrect(img, (x, ROAD_Y - 3, x + 30, ROAD_Y + 3), 2, S_["lane"])
    for x, lab in ((RX0, "home"), (RX1, "60 miles")):
        G.circle(img, (x, ROAD_Y), 14, S_["accent"])
        Ty.put(img, lab, x, ROAD_Y + 62, 30, 850, S_["ink"], "mm")
    # 1 hour of travel = 1 second of film, from t0
    t0 = 1.4 if not opening_only else 99
    hours = float(np.clip(t - t0, 0, T1 + T2))
    if hours <= T1:
        x, facing, col = RX0 + (RX1 - RX0) * hours / T1, 1, S_["slow"]
    else:
        x, facing, col = RX1 - (RX1 - RX0) * (hours - T1) / T2, -1, S_["fast"]
    car(img, x, ROAD_Y - 54, col, facing)
    if opening_only:
        for i, lab in enumerate(("45 mph?", "40 mph?", "50 mph?")):
            cx = 300 + 240 * i
            G.rrect(img, (cx - 100, 880, cx + 100, 940), 30, tuple(int(c * .6) for c in S_["road"]))
            Ty.put(img, lab, cx, 910, 34, 900, S_["ink"], "mm")
        return img
    clock(img, 540, 1000, 150, hours, S_)
    Ty.put(img, f"{hours:.1f} h" if hours < T1 + T2 else "3 hours", 540, 1196, 34, 900, S_["ink"], "mm")
    # time ribbon: 1 hour = 220 px
    y = 1260
    for h0, h1, col, lab in ((0, min(hours, T1), S_["slow"], "out at 30 mph: 2 h"), (T1, hours, S_["fast"], "back at 60: 1 h")):
        if h1 > h0:
            G.rrect(img, (210 + 220 * h0, y, 210 + 220 * h1 - 4, y + 44), 10, col)
            Ty.put(img, lab, 210 + 110 * (h0 + h1), y + 72, 26, 850, col, "mm", M.prog(t, t0 + h1 - .2 + (0 if h1 < T1 + T2 else 0), .3))
    fin = M.prog(t, t0 + T1 + T2 + .3, .5)
    if fin > 0:
        G.rrect(img, (150, 420, 930, 560), 30, tuple(int(c * fin) for c in S_["bg1"]))
        Ty.put(img, "120 miles \u00f7 3 hours = 40 mph", 540, 466, 46, 900, S_["accent"], "mm", fin)
        Ty.put(img, "not 45: the slow leg lasts twice as long", 540, 520, 30, 850, S_["ink"], "mm", fin)
    return img


# ---------------- C: double discount ----------------
TAG_X0, TAG_W, TAG_Y = 140, 800, 760


def tag(img, x0, w, y, S_, alpha=1.0, price=None):
    col = tuple(int(c * alpha) for c in S_["tag"])
    G.rrect(img, (x0, y - 120, x0 + w, y + 120), 18, col)
    G.circle(img, (x0 + 50, y), 18, tuple(int(c * alpha * .5) for c in S_["bg1"]))
    if price:
        Ty.put(img, price, x0 + w / 2 + 20, y, 96, 900, (40, 30, 20) if S_["tag"][0] > 150 else S_["ink"], "mm", alpha)


def ruler(img, x0, w, y, S_, alpha=1.0, label=None):
    col = tuple(int(c * alpha) for c in S_["ruler"])
    G.line(img, (x0, y), (x0 + w, y), col, 3)
    for k in range(11):
        x = x0 + w * k / 10
        G.line(img, (x, y), (x, y + (22 if k % 5 == 0 else 12)), col, 3 if k % 5 == 0 else 2)
        if k % 5 == 0:
            Ty.put(img, f"{k * 10}%", x, y + 44, 26, 850, S_["ruler"], "mm", alpha)
    if label:
        Ty.put(img, label, x0 + w, y - 26, 26, 850, S_["ruler"], "rm", alpha)


def discount_frame(t, style="kraft", opening_only=False):
    S_ = STYLE_C[style]
    img = bg(S_["bg0"], S_["bg1"])
    Ty.put(img, "20% off, then another 20% off.", 540, 262, 50, 900, S_["ink"], "mm")
    Ty.put(img, "Is that 40% off?", 540, 330, 54, 900, S_["accent"], "mm")
    px = TAG_W / P0                                                  # 8 px per dollar
    if opening_only:
        tag(img, TAG_X0, TAG_W, TAG_Y, S_, price="$100")
        ruler(img, TAG_X0, TAG_W, TAG_Y + 170, S_, label="100% = $100")
        return img
    c1 = M.prog(t, 1.0, .5, M.CONTROL)                                # first cut: 20% of $100
    k1 = M.prog(t, 2.0, .9, M.CONTROL)                                # ruler contracts: 100% now = $80
    c2 = M.prog(t, 3.3, .5, M.CONTROL)                                # second cut: 20% of $80
    fin = M.prog(t, 4.4, .5)
    w_now = TAG_W - (P0 - P1) * px * c1 - (P1 - P2) * px * c2
    # ghost reference: original tag outline and original ruler
    gk = M.prog(t, 1.6, .4)
    if gk > 0:
        G.polyline(img, [(TAG_X0, TAG_Y - 120), (TAG_X0 + TAG_W, TAG_Y - 120), (TAG_X0 + TAG_W, TAG_Y + 120), (TAG_X0, TAG_Y + 120)],
                   tuple(int(c * .45 * gk) for c in S_["ink"]), 2, closed=True)
    price = "$100" if c1 < .5 else ("$80" if c2 < .5 else "$64")
    tag(img, TAG_X0, w_now, TAG_Y, S_, price=price)
    # falling pieces
    for c, lo, hi, lab in ((c1, P1, P0, "$20"), (c2, P2, P1, "$16")):
        if c > 0:
            drop = M.prog(t, (1.5 if lab == "$20" else 3.8), .8, M.ACCEL if hasattr(M, "ACCEL") else M.CONTROL)
            x0 = TAG_X0 + lo * px
            yy = TAG_Y + drop * 520
            G.rrect(img, (x0 + 10 * drop, yy - 120, TAG_X0 + hi * px + 10 * drop, yy + 120), 12, S_["cut"])
            Ty.put(img, lab, (x0 + TAG_X0 + hi * px) / 2 + 10 * drop, yy, 52, 900, (40, 10, 10), "mm")
    # the ruler: 100% spans the current base; it contracts after the first cut
    base_w = TAG_W - (P0 - P1) * px * k1
    if t > 2.0:
        ruler(img, TAG_X0, TAG_W, TAG_Y + 170, S_, alpha=.3, label=None)
    ruler(img, TAG_X0, base_w, TAG_Y + 230 if t > 2.0 else TAG_Y + 170, S_,
          label="100% = $100" if k1 < .5 else "100% = $80 now")
    a1 = M.prog(t, 1.1, .3) * (1 - M.prog(t, 2.0, .3))
    if a1 > 0:
        Ty.put(img, "20% of $100 = $20", 540, 470, 40, 900, S_["cut"], "mm", a1)
    a2 = M.prog(t, 2.2, .3) * (1 - fin)
    if a2 > 0:
        Ty.put(img, "the base shrank: 20% of $80 = $16", 540, 470, 40, 900, S_["cut"], "mm", a2)
    if fin > 0:
        x40 = TAG_X0 + TAG_W * .6
        G.line(img, (x40, TAG_Y - 150), (x40, TAG_Y + 150), tuple(int(c * fin) for c in S_["accent"]), 3)
        Ty.put(img, "40% off would be $60", x40, TAG_Y - 172, 28, 850, S_["accent"], "mm", fin)
        G.rrect(img, (150, 430, 930, 560), 30, tuple(int(c * fin) for c in S_["bg1"]))
        Ty.put(img, "Total off: $36, so 36%", 540, 470, 46, 900, S_["accent"], "mm", fin)
        Ty.put(img, "the second 20% came off a smaller price", 540, 522, 30, 850, S_["ink"], "mm", fin)
    return img


def render(fn, path, dur, **kw):
    e = av.Encoder(path)
    for i in range(int(dur * 30)):
        e.write(fn(i / 30, **kw))
    e.close()


if __name__ == "__main__":
    # opening tests and style frames
    fr = [speed_frame(0, s, opening_only=True) for s in STYLE_B] + [speed_frame(5.6, s) for s in STYLE_B]
    av.sheet(fr, OUT / "v90-speed-style-frames.jpg", [f"{s} opening" for s in STYLE_B] + [f"{s} resolution" for s in STYLE_B], cols=4, wd=300)
    fr = [discount_frame(0, s, opening_only=True) for s in STYLE_C] + [discount_frame(5.4, s) for s in STYLE_C]
    av.sheet(fr, OUT / "v90-discount-style-frames.jpg", [f"{s} opening" for s in STYLE_C] + [f"{s} resolution" for s in STYLE_C], cols=4, wd=300)
    render(speed_frame, OUT / "v90-speed-signature-test.mp4", 6.6, style="night")
    render(discount_frame, OUT / "v90-discount-signature-test.mp4", 6.2, style="kraft")
    ts = (0.5, 1.4, 2.4, 3.3, 4.6, 6.0)
    av.sheet([speed_frame(t, "night") for t in ts], OUT / "v90-speed-signature-sheet.jpg", [f"{t}s" for t in ts], cols=6, wd=260)
    ts = (0.5, 1.4, 2.5, 3.6, 4.4, 5.8)
    av.sheet([discount_frame(t, "kraft") for t in ts], OUT / "v90-discount-signature-sheet.jpg", [f"{t}s" for t in ts], cols=6, wd=260)
    print("ok")
