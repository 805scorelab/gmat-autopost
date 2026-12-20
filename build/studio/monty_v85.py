"""Monty Hall v85 (complete production): a monumental corridor of 100 doors in true perspective.
Opening: the camera glides into the corridor; 50 doors line each wall into the distance; one prize, placed at random.
Your door (near, left) holds 1 %; the other 99 doors are one mint group holding 99 % together. The host, who knows
where the prize is, opens 98 unchosen empty doors in a cascade down the corridor; each spills light onto the floor.
The corridor resolves to two closed doors, which lift out into a Stay / Switch comparison with 100-game dot grids:
staying wins in 1 of 100 games, switching in 99 (overall strategy rates, under the stated rules).
Maths: concepts_v81.py #2. Not queued."""
import functools
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S, space as SP  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
from fractions import Fraction as Fr

ID = "studio-v85-monty"
WALL, FLOOR, CEIL = 3.0, -2.0, 3.4
DWZ, DH, Z0, DZ = 1.25, 2.9, 3.0, 2.1                   # door width along the wall, height, first z, spacing
YOURS, OTHER = 0, 75                                      # door ids: side = id % 2 (0 left, 1 right), slot = id // 2
OPEN = [i for i in range(100) if i not in (YOURS, OTHER)]
assert len(OPEN) == 98 and Fr(1, 100) + Fr(99, 100) == 1
IVORY, MINT, AMBER, GOLD = G.IVORY, G.MINT, G.AMBER, (250, 214, 130)

beats = [R.Beat(say="One hundred doors, one prize. Your pick has a one percent chance.",
                show="100 doors, one prize. Your pick has a *1 percent* chance."),
         R.Beat(say="The host knows where it is, and shows you ninety eight empty doors.",
                show="The host knows where it is, and shows you *98 empty* doors.", think=0.3),
         R.Beat(say="Switching wins whenever your first pick was wrong: ninety nine percent of the time.",
                show="*Switching* wins whenever your first pick was wrong: *99 percent* of the time."),
         R.Beat(say="Send this to someone who would keep their original door.",
                show="Send this to someone who would keep their original door.")]
CTA = ("Send this to someone who would", "keep their original door.")


def door_pos(i):
    side, slot = i % 2, i // 2
    x = -WALL if side == 0 else WALL
    return side, x, Z0 + slot * DZ


@functools.lru_cache(4)
def door_sprite(kind="d"):
    w, h = 150, 330
    base = {"d": (18, 96, 64), "you": (28, 110, 72), "other": (30, 118, 78)}[kind]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    col = np.array(base, np.float32) * (1.12 - .3 * yy[..., None] / h)
    img = np.dstack([np.clip(col, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    G.rrect(rgb, (0, 0, w - 1, h - 1), 3, (196, 168, 96))
    G.rrect(rgb, (8, 8, w - 9, h - 9), 3, base)
    for a, b, c, d in ((20, 26, w - 20, 140), (20, 160, w - 20, h - 22)):
        G.rrect(rgb, (a, b, c, d), 4, tuple(int(v * .78) for v in base))
        G.rrect(rgb, (a, b, c, b + 3), 2, tuple(min(255, int(v * 1.5)) for v in base))
    G.circle(rgb, (w - 26, h * .52), 8, (226, 190, 108))
    G.circle(rgb, (w - 28, h * .52 - 2), 3, (255, 244, 200))
    img[..., :3] = rgb
    return img


def times(tl):
    T = dict(chance=word_t(tl, 0, "chance"), host=word_t(tl, 1, "host"), shows=word_t(tl, 1, "shows"),
             b2=tl[2]["start"], wrong=word_t(tl, 2, "wrong"), n99=word_t(tl, 2, "99"), cta=tl[3]["start"])
    T["field"] = T["chance"] - .35
    T["wave"] = T["shows"] - .15
    T["wave_end"] = T["wave"] + 1.9
    T["choice"] = tl[1]["end"] + .02
    T["lift"] = T["b2"] - .1
    T["grid"] = T["wrong"] - .4
    return T


def open_time(i, T):
    order = sorted(OPEN, key=lambda j: (j // 2, j % 2))
    return T["wave"] + (T["wave_end"] - T["wave"] - .5) * order.index(i) / 97


def cam_at(t, T):
    z = M.lerp(-7.5, -.6, M.prog(t, -0.6, 2.6, M.CONTROL)) + .16 * max(0.0, t - 2.0)
    return SP.Cam(x=0, y=-.35, z=z, f=720, cy=880)


def corridor(t, T, cam):
    img = np.zeros((G.H, G.W, 3), np.uint8)
    img[:] = (6, 14, 12)
    lit = M.prog(t, T["wave"], T["wave_end"] - T["wave"])
    zfar = Z0 + 50 * DZ + 4
    # floor, ceiling and walls (dim until the cascade lights them)
    def q(a): return cam.quad(a)
    zn = cam.z + .3
    SP.fill(img, q([(-WALL, FLOOR, zn), (WALL, FLOOR, zn), (WALL, FLOOR, zfar), (-WALL, FLOOR, zfar)]),
            tuple(int(c * (.55 + .45 * lit)) for c in (40, 58, 50)))
    SP.fill(img, q([(-WALL, CEIL, zn), (WALL, CEIL, zn), (WALL, CEIL, zfar), (-WALL, CEIL, zfar)]), (16, 30, 26))
    for side in (-1, 1):
        SP.fill(img, q([(side * WALL, FLOOR, zn), (side * WALL, FLOOR, zfar), (side * WALL, CEIL, zfar), (side * WALL, CEIL, zn)]),
                tuple(int(c * (.6 + .4 * lit)) for c in (150, 142, 122)))
    for k in range(0, 56):                                   # floor joints and ceiling lamps
        z = Z0 - 1 + k * DZ
        a, b = cam.p(-WALL, FLOOR, z), cam.p(WALL, FLOOR, z)
        if a and b:
            G.line(img, a, b, tuple(int(c * (.6 + .4 * lit)) for c in (28, 44, 38)), 2)
        on = M.prog(t, T["wave"] + (T["wave_end"] - T["wave"] - .5) * k / 52, .25)
        if z - cam.z < 7.5:
            continue
        lq = q([(-.5, CEIL - .02, z), (.5, CEIL - .02, z), (.5, CEIL - .02, z + .6), (-.5, CEIL - .02, z + .6)])
        SP.fill(img, lq, tuple(int(M.lerp(a_, b_, on)) for a_, b_ in zip((40, 52, 46), (255, 232, 170))))
    for side in (-1, 1):                                     # pilasters between doors
        for k in range(51):
            z = Z0 - .42 + k * DZ
            SP.fill(img, q([(side * WALL, FLOOR, z), (side * WALL, FLOOR, z + .22), (side * WALL, CEIL, z + .22), (side * WALL, CEIL, z)]),
                    tuple(int(c * (.6 + .4 * lit)) for c in (182, 172, 148)))
    return img


def frame(t, T, tl, end):
    cam = cam_at(t, T)
    img = corridor(t, T, cam)
    light = np.zeros_like(img)
    lift = M.prog(t, T["lift"], .9, M.CONTROL)
    tint = np.zeros_like(img)
    fk = M.prog(t, T["field"], .45)
    closed_group = 0
    for i in sorted(range(100), key=lambda j: -door_pos(j)[2]):       # far to near
        side, x, z = door_pos(i)
        s = -1 if side == 0 else 1
        k = min(1.0, M.prog(t, open_time(i, T), .45, (0.3, 0, 0.2, 1.1))) if i in OPEN else 0.0
        frame_q = cam.quad([(x, FLOOR, z), (x, FLOOR, z + DWZ), (x, FLOOR + DH, z + DWZ), (x, FLOOR + DH, z)])
        if frame_q is None:
            continue
        if side == 1:
            frame_q = frame_q[[1, 0, 3, 2]]
        if k > 0:                                                    # the empty lit room and its light on the floor
            SP.fill(img, frame_q, tuple(int(c * min(1, k * 1.6)) for c in (120, 98, 58)))
            fq = cam.quad([(x, FLOOR + .01, z), (x, FLOOR + .01, z + DWZ), (x - s * 1.7 * k, FLOOR + .01, z + DWZ + .4),
                           (x - s * 1.7 * k, FLOOR + .01, z - .4)])
            SP.fill(light, fq, tuple(int(c * k) for c in (60, 46, 20)))
            leaf = cam.quad([(x, FLOOR, z), (x + s * DWZ * math.sin(k * 1.4), FLOOR, z + DWZ * math.cos(k * 1.4)),
                             (x + s * DWZ * math.sin(k * 1.4), FLOOR + DH, z + DWZ * math.cos(k * 1.4)), (x, FLOOR + DH, z)])
            if leaf is not None and k < 1:
                SP.textured(img, door_sprite("d"), leaf[[0, 1, 2, 3]][[3, 2, 1, 0]] if False else np.array([leaf[3], leaf[2], leaf[1], leaf[0]]))
            elif leaf is not None:
                SP.fill(img, leaf, (12, 52, 36))
        else:
            if i in (YOURS, OTHER) and lift > 0:
                continue
            SP.textured(img, door_sprite("you" if i == YOURS else "d"), frame_q)
            if i != YOURS:
                closed_group += 1
                SP.fill(tint, frame_q, tuple(int(c * .26 * fk) for c in MINT))
    cv2.add(img, tint, dst=img)
    G.glow(img, light, sigma=26, gain=1.2)
    # your door: amber frame (being marked at frame 0), tag
    side, x, z = door_pos(YOURS)
    yq = cam.quad([(x, FLOOR, z), (x, FLOOR, z + DWZ), (x, FLOOR + DH, z + DWZ), (x, FLOOR + DH, z)])
    mk = M.prog(t, .2, .6)
    if yq is not None and lift < 1:
        a = mk * (1 - lift)
        G.polyline(img, list(yq) + [yq[0]], tuple(int(c * a) for c in AMBER), 6)
        top = yq[:, 1].min()
        cx_ = min(max(yq[:, 0].mean(), 150), 930)
        at = mk * (1 - M.prog(t, T["lift"] - .35, .3))
        if at > 0:
            Ty.put(img, "YOU 1%" if fk > 0 else "YOU", cx_, top - 34, 40, 900, AMBER, "mm", at, tag="you")
    # the other closed door: marked when the cascade has finished
    oside, ox, oz = door_pos(OTHER)
    oq = cam.quad([(ox, FLOOR, oz), (ox, FLOOR, oz + DWZ), (ox, FLOOR + DH, oz + DWZ), (ox, FLOOR + DH, oz)])
    ok = M.prog(t, T["wave_end"] - .2, .4) * (1 - lift)
    if oq is not None and ok > 0:
        halo = np.zeros_like(img)
        SP.fill(halo, oq, (60, 130, 96))
        G.glow(img, halo, sigma=18, gain=1.4 * ok)
        Ty.put(img, "99%", oq[:, 0].mean(), oq[:, 1].min() - 26, 34, 900, MINT, "mm", ok, tag="o99")
    # the comparison: both closed doors lift out of the corridor into Stay / Switch
    if lift > 0:
        img = (img * (1 - .6 * lift)).astype(np.uint8)
        for (label, kind, q0, xc, col, wins) in (("STAY", "you", yq, 305, AMBER, 1), ("SWITCH", "other", oq, 765, MINT, 99)):
            tgt = np.array([[xc - 125, 545], [xc + 125, 545], [xc + 125, 985], [xc - 125, 985]], np.float32)
            src = q0 if q0 is not None else tgt
            qq = src + (tgt - src) * lift
            qq = qq + np.float32([0, 6 * math.sin(t * 2.2 + (0 if kind == "you" else 1.6))]) * lift
            if kind == "other":
                halo = np.zeros_like(img)
                G.rrect(halo, (qq[:, 0].min() - 18, qq[:, 1].min() - 18, qq[:, 0].max() + 18, qq[:, 1].max() + 18), 20, (50, 110, 80))
                G.glow(img, halo, sigma=30, gain=lift * (1.1 + .35 * math.sin(t * 3.1)))
            SP.textured(img, door_sprite(kind), qq)
            G.polyline(img, list(qq) + [qq[0]], tuple(int(c * lift) for c in col), 5)
            Ty.put(img, label, xc, 498, 54, 900, col, "mm", lift, tag=f"lab{label}")
            gk = M.prog(t, T["grid"], 1.2, M.NATURAL)                 # 100 games each: wins lit
            for n in range(100):
                r_, c_ = divmod(n, 10)
                px, py = xc - 108 + c_ * 24, 1030 + r_ * 24
                won = (n < wins) and (n / 100 <= gk)
                tw = .82 + .18 * math.sin(t * 4 + n * 1.7) if won else 1
                G.circle(img, (px, py), 8, tuple(int(c * tw) for c in col) if won else (44, 60, 54))
            Ty.put(img, f"wins {wins} in 100 games", xc, 1300, 34, 850, col, "mm", M.prog(t, T["grid"] + .9, .3), tag=f"w{label}")
    # overlays: bands, headline, assumptions, question
    band = getattr(frame, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip((480 - yy_) / 200, 0, 1) * .82 + np.clip((yy_ - 1400) / 70, 0, 1) * .7)[:, None, None]
    img = (img * (1 - band)).astype(np.uint8)
    Ty.put(img, "100 doors. 1 prize.", 540, 262, 66, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Keep your door or switch?", 540, 336, 48, 800, MINT, "mm", tag="h2")
    a1 = M.prog(t, .6, .4) * (1 - M.prog(t, T["host"] - .3, .3))
    if a1 > 0:
        Ty.put(img, "The prize is placed at random.", 540, 410, 34, 800, (210, 228, 216), "mm", a1, tag="as1")
    a2 = M.prog(t, T["host"] + .05, .4) * (1 - M.prog(t, T["lift"] - .2, .3))
    if a2 > 0:
        Ty.put(img, "The host knows where it is, opens 98 unchosen", 540, 394, 32, 800, (210, 228, 216), "mm", a2, tag="as2")
        Ty.put(img, "empty doors and always offers the switch.", 540, 448, 32, 800, (210, 228, 216), "mm", a2, tag="as3")
    gl = M.prog(t, T["field"] + .2, .3) * (1 - M.prog(t, T["host"] - .3, .3))
    if gl > 0:
        Ty.put(img, f"the other {closed_group} doors: 99% together", 540, 1390, 38, 900, MINT, "mm", gl, tag="grp")
    a3 = M.prog(t, T["grid"] + .2, .4)
    if a3 > 0:
        Ty.put(img, "Switching wins exactly when your first pick was wrong.", 540, 420, 33, 850, MINT, "mm", a3, tag="why")
    Ty.cta_block(img, CTA, 1405, t, T["cta"] - .05, ink=IVORY, accent=MINT, px1=42, px2=56, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1452, ink=IVORY, accent=MINT, px=42, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1), (T["field"] + .1, T["host"] - .2), (T["grid"] + .8, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 190, 170), "mm")
    frame.group = closed_group
    return img


S.register("k_door", lambda: (S.wood(240) * .4).astype(np.float32))
S.register("k_lamp", lambda: S.snap() * .25)
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_rise", lambda: (S.riser(.9) * .5).astype(np.float32))
S.register("k_dot", lambda: S.glass(2600, .25) * .2)
S.register("k_chime", lambda: S.glass(1175, 2.0))


def events(T):
    ev = [("k_rise", 0.0), ("k_tick", .2), ("pen", T["field"])]
    last = -1
    for i in OPEN:
        x = open_time(i, T) + .08
        if x - last > .055:
            ev.append(("k_door", x))
            last = x
    ev += [("k_glass", T["wave_end"] - .1), ("k_rise", T["lift"]), ("k_chime", T["lift"] + .9)]
    ev += [("k_dot", T["grid"] + .012 * n) for n in range(0, 99, 6)]
    return ev


def display(t, T):
    return [("sum", float(Fr(1, 100) + Fr(99, 100)), 1.0)]


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["lift"], T["lift"] + 1, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(0, 2.6), (T["wave"] - .2, T["lift"] + 1.6)], tests_only=test,
                              stills=lambda T, e: [0, .6, 1.6, T["field"] + .5, T["wave"] + .5, T["wave"] + 1.2, T["wave_end"] + .2,
                                                   T["lift"] + .4, T["lift"] + 1.0, T["grid"] + 1.3, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
