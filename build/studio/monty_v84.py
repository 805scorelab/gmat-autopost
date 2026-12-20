"""Monty Hall v84 (complete production): 100 doors.
World: a night facade of ivory stone, ten floors of ten arched green doors, ledges and warm sconces.
Probability shown as a field: your door holds 1 % (amber); the other 99 doors are one group holding 99 % together
(mint). The host, who knows where the prize is, opens 98 empty doors in a sweep: the group's field contracts but its
total stays 99 % until it sits entirely in the one door left. Switching wins exactly when the first pick was wrong
(99 in 100, on average, not every time). Assumptions on screen. Maths: concepts_v81.py #2. Not queued."""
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
from fractions import Fraction as Fr

ID = "studio-v84-monty"
N, YOURS, OTHER = 100, 36, 81
P_YOURS, P_GROUP = Fr(1, N), Fr(N - 1, N)
assert P_YOURS + P_GROUP == 1 and P_GROUP == Fr(99, 100)
OPEN = [i for i in range(N) if i not in (YOURS, OTHER)]
CW, FH = 92, 128                                   # cell width, floor height
X0, Y0 = (1080 - 10 * CW) / 2, 340
DW, DH = 60, 96
IVORY, MINT, AMBER, GOLD = G.IVORY, G.MINT, G.AMBER, (250, 214, 130)
STONE = (214, 206, 186)

beats = [R.Beat(say="One hundred doors, one prize. Your pick has a one percent chance.",
                show="100 doors, one prize. Your pick has a *1 percent* chance."),
         R.Beat(say="The host knows where it is, and shows you ninety eight empty doors.",
                show="The host knows where it is, and shows you *98 empty* doors.", think=0.3),
         R.Beat(say="Switching wins whenever your first pick was wrong: ninety nine percent of the time.",
                show="*Switching* wins whenever your first pick was wrong: *99 percent* of the time."),
         R.Beat(say="Send this to someone who would keep their original door.",
                show="Send this to someone who would keep their original door.")]
CTA = ("Send this to someone who would", "keep their original door.")


def cell(i):
    r, c = divmod(i, 10)
    return X0 + c * CW, Y0 + r * FH


def door_xy(i):
    x, y = cell(i)
    return x + (CW - DW) / 2, y + FH - DH - 14


@functools.lru_cache(1)
def facade():
    """static night facade: stone wall with joints, arched door surrounds, floor ledges, sconces"""
    img = G.frame_from("linear", (10, 30, 26), (2, 10, 9), grain=4, vignette=.4)
    rng = np.random.default_rng(2)
    wall = np.zeros_like(img)
    x1, y1 = X0 + 10 * CW, Y0 + 10 * FH
    wall[int(Y0 - 30):int(y1 + 20), int(X0 - 20):int(x1 + 20)] = STONE
    n = cv2.resize(rng.random((60, 30)).astype(np.float32), (G.W, G.H), interpolation=cv2.INTER_CUBIC)
    shade = (0.6 + 0.08 * n)[..., None]
    m = (wall.sum(2) > 0)[..., None]
    img = np.where(m, (wall * shade).astype(np.uint8), img)
    for r in range(11):                               # ledges
        y = Y0 + r * FH
        G.rrect(img, (X0 - 26, y - 8, x1 + 26, y + 6), 3, (150, 144, 128))
        G.rrect(img, (X0 - 26, y - 8, x1 + 26, y - 4), 2, (196, 190, 170))
        img[int(y + 6):int(y + 18), int(X0 - 20):int(x1 + 20)] = (img[int(y + 6):int(y + 18), int(X0 - 20):int(x1 + 20)] * .75).astype(np.uint8)
    for i in range(N):                                # arched surrounds and sconces
        dx, dy = door_xy(i)
        G.rrect(img, (dx - 7, dy - 7 + DW / 2, dx + DW + 7, dy + DH + 2), 2, (176, 168, 148))
        G.circle(img, (dx + DW / 2, dy + DW / 2), DW / 2 + 7, (176, 168, 148))
        G.rrect(img, (dx, dy + DW / 2, dx + DW, dy + DH), 1, (8, 16, 14))
        G.circle(img, (dx + DW / 2, dy + DW / 2), DW / 2, (8, 16, 14))
        cx, cy = cell(i)
        if i % 10 != 9:
            G.circle(img, (cx + CW, cy + FH * .48), 4, (255, 220, 150))
    light = np.zeros_like(img)
    for i in range(N):
        cx, cy = cell(i)
        if i % 10 != 9:
            G.circle(light, (cx + CW, cy + FH * .48), 16, (60, 44, 18))
    G.glow(img, light, sigma=14, gain=1.2)
    return img


@functools.lru_cache(4)
def door_sprite(kind="d"):
    """arched door leaf with panels and a brass knob (RGBA)"""
    w, h = DW, DH
    base = {"d": (18, 98, 64), "you": (26, 112, 72), "other": (26, 112, 72)}[kind]
    m = np.zeros((h * 3, w * 3), np.uint8)
    cv2.circle(m, (w * 3 // 2, w * 3 // 2), w * 3 // 2, 255, -1, cv2.LINE_AA)
    m[w * 3 // 2:, :] = 255
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    col = np.array(base, np.float32) * (1.15 - .35 * yy[..., None] / h) * (1 - .12 * xx[..., None] / w)
    img = np.dstack([np.clip(col, 0, 255), m]).astype(np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    for (a, b, c, d) in ((9, 36, w - 9, 60), (9, 66, w - 9, h - 8)):
        G.rrect(rgb, (a, b, c, d), 3, tuple(int(v * .8) for v in base))
        G.rrect(rgb, (a, b, c, b + 2), 1, tuple(min(255, int(v * 1.4)) for v in base))
    G.circle(rgb, (w - 11, h * .58), 4, (226, 190, 110))
    G.circle(rgb, (w - 12, h * .58 - 1.2), 1.5, (255, 244, 200))
    img[..., :3] = rgb
    return img


def times(tl):
    T = dict(chance=word_t(tl, 0, "chance"), host=word_t(tl, 1, "host"), shows=word_t(tl, 1, "shows"),
             b2=tl[2]["start"], wrong=word_t(tl, 2, "wrong"), n99=word_t(tl, 2, "99"), cta=tl[3]["start"])
    T["field"] = T["chance"] - .3
    T["wave"] = T["shows"] - .1
    T["choice"] = tl[1]["end"] + .02
    T["reveal"] = T["b2"] - .05
    return T


def open_time(i, T):
    """the host's sweep: floor by floor from the top, a fast cascade"""
    r, c = divmod(i, 10)
    return T["wave"] + .1 * r + .035 * (c if r % 2 == 0 else 9 - c)


def frame(t, T, tl, end):
    img = facade().copy()
    light = np.zeros_like(img)
    closed_group = []
    for i in range(N):
        dx, dy = door_xy(i)
        k = min(1.0, M.prog(t, open_time(i, T), .5, (0.3, 0, 0.2, 1.15))) if i in OPEN else 0.0
        if k > 0:                                       # lit empty room behind the door
            room = tuple(int(c * min(1, k * 1.5)) for c in (54, 42, 24))
            G.rrect(img, (dx, dy + DW / 2, dx + DW, dy + DH), 1, room)
            G.circle(img, (dx + DW / 2, dy + DW / 2), DW / 2, room)
            G.rrect(img, (dx + 4, dy + DH - 14, dx + DW - 4, dy + DH - 2), 1, tuple(int(c * min(1, k * 1.5)) for c in (130, 104, 60)))
            G.rrect(light, (dx + 8, dy + 30, dx + DW - 8, dy + DH - 6), 6, tuple(int(c * k) for c in (22, 16, 6)))
        if k < 1:
            spr = door_sprite("you" if i == YOURS else "other" if i == OTHER and t > T["reveal"] else "d")
            ang = math.radians(80 * k)
            wr = DW * math.cos(ang)
            dh = 12 * math.sin(ang)
            src = np.float32([[0, 0], [DW, 0], [DW, DH], [0, DH]])
            dst = np.float32([[0, 10 + dh], [wr, 10 - dh * .4], [wr, 10 + DH + dh * .4], [0, 10 + DH - dh]])
            warped = cv2.warpPerspective(spr, cv2.getPerspectiveTransform(src, dst), (DW, DH + 20), borderValue=(0, 0, 0, 0))
            G.over(img, warped, dx, dy - 10)
        if i != YOURS and k < .5:
            closed_group.append(i)
    G.glow(img, light, sigma=16, gain=1.2)
    # probability field: your door 1 %; the other doors one group holding 99 % together (its total never changes)
    fk = M.prog(t, T["field"], .45)
    if fk > 0:
        tint = np.zeros_like(img)
        share = 1.0 / max(1, len(closed_group))
        for i in closed_group:
            dx, dy = door_xy(i)
            a = min(1.0, .55 + 3.5 * share) * fk
            G.rrect(tint, (dx - 6, dy - 6, dx + DW + 6, dy + DH + 4), 8, tuple(int(c * a * .28) for c in MINT))
        cv2.add(img, tint, dst=img)
        yx, yy = door_xy(YOURS)
        G.rrect(img, (yx - 9, yy - 9, yx + DW + 9, yy - 3), 2, AMBER)
        G.rrect(img, (yx - 9, yy + DH + 1, yx + DW + 9, yy + DH + 7), 2, AMBER)
        G.rrect(img, (yx - 9, yy - 9, yx - 3, yy + DH + 7), 2, AMBER)
        G.rrect(img, (yx + DW + 3, yy - 9, yx + DW + 9, yy + DH + 7), 2, AMBER)
        G.rrect(img, (yx - 30, yy - 46, yx + DW + 30, yy - 10), 18, tuple(int(c * fk) for c in (20, 26, 22)))
        Ty.put(img, "YOU 1%", yx + DW / 2, yy - 28, 32, 900, AMBER, "mm", fk, tag="you")
    # your choice already being marked at frame 0
    ck = M.prog(t, -0.3, .7, M.PRECISE)
    if fk <= 0 and ck > 0:
        yx, yy = door_xy(YOURS)
        G.rrect(img, (yx - 9, yy - 9, yx - 9 + (DW + 18) * ck, yy - 3), 2, AMBER)
    # the group label: always 99 % together
    gl = M.prog(t, T["field"] + .2, .35) * (1 - M.prog(t, T["choice"] - .25, .25))
    if gl > 0:
        Ty.put(img, f"the other {len(closed_group)} door{'s' if len(closed_group) != 1 else ''}: 99% together", 540, Y0 - 52,
               36, 900, MINT, "mm", gl, tag="grp")
    # the reveal: the 99 % now sits in one door
    rk = M.prog(t, T["reveal"], .5, M.OUT_BACK)
    if rk > 0:
        ox, oy = door_xy(OTHER)
        halo = np.zeros_like(img)
        G.rrect(halo, (ox - 16, oy - 16, ox + DW + 16, oy + DH + 16), 16, (70, 120, 90))
        G.glow(img, halo, sigma=34, gain=1.3 * min(1, rk))
        G.over(img, door_sprite("other"), ox, oy)
        G.rrect(img, (ox - 34, oy - 64, ox + DW + 34, oy - 8), 26, tuple(int(c * min(1, rk)) for c in (14, 30, 24)))
        Ty.put(img, "99%", ox + DW / 2, oy - 36, 50 * (1 + .12 * M.pulse(t, T["reveal"], .5)), 900, MINT, "mm", min(1, rk), tag="o99")

    # camera: frame 0 is a close-up of your door pulling back to reveal all 100; at the reveal it leans in on the
    # two closed doors (yours and the last one)
    yx, yy = door_xy(YOURS)
    ox, oy = door_xy(OTHER)
    k0 = M.prog(t, 0, 1.8, M.CONTROL)
    kr = M.prog(t, T["reveal"] - .1, 1.0, M.CONTROL)
    z = M.lerp(2.4, 1.0, k0) * M.lerp(1.0, 1.32, kr)
    cx = M.lerp(yx + DW / 2, 540, k0) * (1 - kr) + kr * ((yx + ox) / 2 + DW / 2)
    cy = M.lerp(yy + DH / 2, 960, k0) * (1 - kr) + kr * ((yy + oy) / 2 + DH / 2 + 40)
    if abs(z - 1) > 1e-3 or kr > 0:
        img = G.camera(img, z, cx, cy)
        Ty.REG.clear()
    band = getattr(frame, "band", None)                 # dark bands keep the overlay text readable over the doors
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip((300 - yy_) / 110, 0, 1) * .9 + np.clip((yy_ - 1585) / 70, 0, 1) * .92)[:, None, None]
    img = (img * (1 - band)).astype(np.uint8)
    wk = M.prog(t, T["wrong"] - .2, .3)
    if wk > 0:
        panel = img[258:372, 90:990].astype(np.float32)
        img[258:372, 90:990] = (panel * (1 - .78 * wk) + np.array((6, 18, 14), np.float32) * .78 * wk).astype(np.uint8)
        Ty.put(img, "Switching wins exactly when your first pick", 540, 292, 34, 850, MINT, "mm", wk, tag="why")
        Ty.put(img, "was wrong: 99 times in 100 on average.", 540, 336, 34, 850, MINT, "mm", wk, tag="why2")
    # question while the viewer decides
    q = M.prog(t, T["choice"], .2) * (1 - M.prog(t, T["reveal"] - .1, .2))
    if q > 0:
        Ty.put(img, "Stay or switch?", 540, Y0 - 52, 50, 900, IVORY, "mm", q, tag="q")
    hk = 1.0
    Ty.put(img, "100 doors. 1 prize.", 540, 140, 68, 900, IVORY, "mm", hk, tag="h1")
    Ty.put(img, "Would you switch?", 540, 214, 50, 800, MINT, "mm", hk, tag="h2")
    Ty.put(img, "Prize placed at random. The host knows where it is, always opens", 540, 1650, 26, 650, (170, 200, 184), "mm", .95, tag="rule1")
    Ty.put(img, "98 empty doors and always offers the switch.", 540, 1690, 26, 650, (170, 200, 184), "mm", .95, tag="rule2")
    Ty.cta_block(img, CTA, 1745, t, T["cta"] - .05, ink=IVORY, accent=MINT, px1=40, px2=54, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1770, ink=IVORY, accent=MINT, px=44, maxw=900)
        cap.hide = [(T["cta"] - .08, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1880, 26, 700, (150, 190, 170), "mm")
    frame.group_n = len(closed_group)
    return img


S.register("k_door", lambda: (S.wood(240) * .4 + np.pad(S.stretch(.12, 500, 300) * .2, (0, 16800 - 5760))).astype(np.float32))
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_chime", lambda: S.glass(1175, 2.0))


def events(T):
    ev = [("k_tick", 0.0), ("pen", T["field"])]
    last = -1
    for x in sorted(open_time(i, T) + .1 for i in OPEN):
        if x - last > .055:
            ev.append(("k_door", x))
            last = x
    return ev + [("k_glass", T["reveal"]), ("k_chime", T["n99"])]


def display(t, T):
    return [("probabilities sum", float(P_YOURS + P_GROUP), 1.0)]


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["reveal"], T["reveal"] + 1.0, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(0, T["field"] + .8), (T["wave"] - .2, T["reveal"] + 1.4)], tests_only=test,
                              stills=lambda T, e: [0, .4, T["field"] + .5, T["wave"] + .4, T["wave"] + .9, T["wave"] + 1.4,
                                                   T["choice"] + .2, T["reveal"] + .5, T["wrong"] + .3, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
