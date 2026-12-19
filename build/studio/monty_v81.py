"""V8.1 concept test (opening + signature): Monty Hall with 100 doors.
World: an orthographic hall of 100 lacquered green doors with brass knobs. Rules on screen: the host knows where the
prize is and always opens empty doors. Signature: 98 doors swing open in a ripple from your choice; then the chance
that was spread over the 99 doors you did not pick flows, one percent at a time, into the single door left (1 % -> 99 %),
while your door stays at 1 %. Maths: concepts_v81.py #2 (exact: switch wins 99/100). Not queued."""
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

ID = "studio-v81-test-monty"
N = 100
YOURS, OTHER = 36, 81
DW, DH, GX, GY = 80, 114, 18, 16
X0, Y0 = (1080 - (10 * DW + 9 * GX)) / 2, 350
IVORY, MINT, AMBER, GOLD = G.IVORY, G.MINT, G.AMBER, (246, 206, 120)
OPEN = [i for i in range(N) if i not in (YOURS, OTHER)]
assert len(OPEN) == 98

beats = [R.Beat(say="You pick one door out of one hundred. Then the host shows you ninety eight empty doors.",
                show="You pick one door out of 100. Then the host shows you 98 empty doors.", think=0.35),
         R.Beat(say="Switch, and you win ninety nine times out of one hundred.",
                show="*Switch,* and you win *99* times out of 100.")]


def pos(i):
    r, c = divmod(i, 10)
    return X0 + c * (DW + GX), Y0 + r * (DH + GY)


_S = {}


def door_sprite(hl=False):
    key = "hl" if hl else "d"
    if key not in _S:
        spr = G.block(DW, DH, (20, 104, 68) if not hl else (24, 118, 78), bevel=6, radius=6, top_light=.22).copy()
        inset = G.block(DW - 22, DH - 34, (14, 86, 56), bevel=4, radius=4, top_light=-.1)
        rgb = np.ascontiguousarray(spr[..., :3])
        G.over(rgb, inset, 11, 12)
        G.circle(rgb, (DW - 15, DH * .56), 5, (220, 186, 104))
        G.circle(rgb, (DW - 16, DH * .56 - 1.5), 2, (255, 240, 190))
        spr[..., :3] = rgb
        _S[key] = spr
    return _S[key]


def times(tl):
    T = dict(pick=word_t(tl, 0, "pick"), host=word_t(tl, 0, "host"), rev=word_t(tl, 0, "then"), hundred=word_t(tl, 0, "100"), b1=tl[1]["start"],
             switch=word_t(tl, 1, "switch"), n99=word_t(tl, 1, "99"))
    T["wave"] = T["rev"] - .05
    T["choice"] = tl[0]["end"] + .02
    T["flow"] = T["switch"] - .05
    T["flow_end"] = T["n99"] + .25
    return T


def open_time(i, T):
    """ripple outward from your door"""
    r0, c0 = divmod(YOURS, 10)
    r, c = divmod(i, 10)
    return T["wave"] + .13 * math.hypot(r - r0, c - c0)


def flow_times(T):
    return M.accel_times(98, T["flow"], T["flow_end"] - T["flow"] - .25, power=1.7)


def frame(t, T, tl, end):
    img = G.frame_from("linear", (16, 60, 44), (4, 22, 16), grain=4, vignette=.35)
    sweep = M.prog(t, -0.4, 1.4, M.NATURAL)
    sweep_l = np.zeros_like(img) if 0 < sweep < 1 else None
    for i in range(N):
        x, y = pos(i)
        G.rrect(img, (x - 4, y - 4, x + DW + 4, y + DH + 4), 8, (8, 34, 24))
        k = M.prog(t, open_time(i, T), .45, (0.3, 0, 0.2, 1.2)) if i in OPEN else 0.0
        k = min(1.0, k)
        if k > 0:                                 # the empty room behind
            G.rrect(img, (x, y, x + DW, y + DH), 4, (12, 26, 20))
            G.rrect(img, (x + 6, y + DH - 18, x + DW - 6, y + DH - 4), 3, (26, 52, 40))
        spr = door_sprite(i in (YOURS, OTHER) and t > T["choice"])
        if k < 1:
            ang = math.radians(84 * k)
            wr = DW * math.cos(ang)
            dh = 14 * math.sin(ang)
            src = np.float32([[0, 0], [DW, 0], [DW, DH], [0, DH]])
            dst = np.float32([[0, dh], [wr, -dh * .4], [wr, DH + dh * .4], [0, DH - dh]])
            dst[:, 1] += 10
            Mx = cv2.getPerspectiveTransform(src, dst)
            warped = cv2.warpPerspective(spr, Mx, (DW, DH + 20), borderValue=(0, 0, 0, 0))
            G.over(img, warped, x, y - 10)
            if k < .2:
                Ty.put(img, str(i + 1), x + wr / 2, y + 16, 22, 800, (200, 232, 210), "mm")
        # the light sweep across the hall at the start
        cnt = M.pulse(t, T["hundred"] - .1 + i * .011, .3)          # counting: all 100 light up in order
        if cnt > 0 and k < 1:
            if sweep_l is None:
                sweep_l = np.zeros_like(img)
            G.rrect(sweep_l, (x, y, x + DW * (1 - k), y + DH), 4, tuple(int(c * cnt) for c in (40, 80, 54)))
        if sweep_l is not None and 0 < sweep < 1:
            band = abs((x + y * .3) / 1500 - sweep)
            if band < .08:
                G.rrect(sweep_l, (x, y, x + DW * (1 - k), y + DH), 4, tuple(int(c * (1 - band / .08)) for c in (30, 64, 44)))
    if sweep_l is not None:
        cv2.add(img, sweep_l, dst=img)
    # your choice: an amber frame drawing itself (in progress at frame 0)
    yx, yy = pos(YOURS)
    ck = M.prog(t, -0.25, .8, M.PRECISE)
    pts = [(yx - 8, yy - 8), (yx + DW + 8, yy - 8), (yx + DW + 8, yy + DH + 8), (yx - 8, yy + DH + 8), (yx - 8, yy - 8)]
    L = ck * 4
    for s in range(4):
        if L <= 0:
            break
        a, b = pts[s], pts[s + 1]
        G.line(img, a, M.lerp(a, b, min(1, L)), AMBER, 6)
        L -= 1
    Ty.put(img, "YOU", yx + DW / 2, yy - 30, 28, 900, AMBER, "mm", ck, tag="you")
    # the flow: 98 one-percent glints travel from the opened doors into the last door
    ft = flow_times(T)
    arrived = 0
    if t >= T["flow"] - .1:
        ox, oy = pos(OTHER)
        target = (ox + DW / 2, oy + DH / 2)
        light = np.zeros_like(img)
        for j, i in enumerate(OPEN):
            st = ft[j]
            if t < st:
                continue
            u = min(1, (t - st) / .45)
            x, y = pos(i)
            p = M.arc((x + DW / 2, y + DH / 2), target, M.bezier(M.PRECISE)(u), lift=80)
            if u < 1:
                G.circle(light, p, 7, GOLD)
            else:
                arrived += 1
        glow_k = arrived / 98
        G.rrect(light, (ox - 10, oy - 10, ox + DW + 10, oy + DH + 10), 10, tuple(int(c * glow_k * .55) for c in GOLD))
        G.glow(img, light, sigma=22, gain=1.1)
        G.over(img, door_sprite(True), ox, oy)                 # the door stays a door inside its glow
        if arrived:
            G.rrect(img, (ox - 8, oy - 8, ox + DW + 8, oy - 2), 3, GOLD)
            G.rrect(img, (ox - 8, oy + DH + 2, ox + DW + 8, oy + DH + 8), 3, GOLD)
            G.rrect(img, (ox - 8, oy - 8, ox - 2, oy + DH + 8), 3, GOLD)
            G.rrect(img, (ox + DW + 2, oy - 8, ox + DW + 8, oy + DH + 8), 3, GOLD)
    if t > T["choice"] - .1:
        a = M.prog(t, T["choice"] - .1, .3)
        ox, oy = pos(OTHER)
        Ty.put(img, f"{1 + arrived}%", ox + DW / 2, oy - 30, 40 + 18 * arrived / 98, 900, GOLD, "mm", a, tag="pO")
        Ty.put(img, "1%", yx + DW / 2, yy + DH + 34, 40, 900, AMBER, "mm", a, tag="pY")
        frame.arrived = arrived
    gk = M.prog(t, T["choice"], .25) * (1 - M.prog(t, T["flow"] - .2, .2))
    if gk > 0:
        Ty.put(img, "Stay or switch?", 540, 1660, 52, 900, IVORY, "mm", gk, tag="q")
    Ty.put(img, "100 doors. 1 prize.", 540, 150, 72, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "You pick one.", 540, 232, 52, 800, MINT, "mm", tag="h2")
    Ty.put(img, "The host knows where the prize is and always opens empty doors.", 540, 300, 28, 650,
           (160, 205, 178), "mm", .95, tag="rule")
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1740, ink=IVORY, accent=GOLD, px=48)
        cap.hide = [(T["choice"], T["flow"] - .2)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1862, 28, 700, (150, 200, 170), "mm")
    return img


S.register("k_door", lambda: S.wood(260) * .45)
S.register("k_ping", lambda: S.glass(2093, .6) * .35)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_tick", lambda: S.wood(520) * .6)


def events(T):
    ev = [("k_tick", 0.0)]
    ots = sorted(open_time(i, T) + .12 for i in OPEN)
    last = -1
    for x in ots:
        if x - last > .06:
            ev.append(("k_door", x))
            last = x
    last = -1
    for x in flow_times(T):
        if x + .45 - last > .07:
            ev.append(("k_ping", x + .45))
            last = x + .45
    return ev + [("k_glass", T["flow_end"])]


def display(t, T):
    if t >= T["flow_end"] + .2:
        return [("other door", 1 + frame.arrived, 99)]
    return []


if __name__ == "__main__":
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, lead=0.0, gap=.12, tail=1.0, display=display,
                              stills=lambda T, e: [0, .4, T["pick"] + .3, T["wave"] + .4, T["wave"] + .9, T["choice"] + .2,
                                                   T["flow"] + .5, T["flow"] + 1.1, T["flow_end"] + .1, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
