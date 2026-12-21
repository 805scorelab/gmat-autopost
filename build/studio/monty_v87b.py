"""Monty Hall v87b (V8.7 release gate, limited correction): a restrained dark plate behind the host rules and the
"why" line, which were low-contrast against the ceiling lamps (5.7-7.3 s). Nothing else changes.
Monty Hall v87 (V8.7 directive, Part II): the v86 corridor with the reasoning made visible.
Gold belongs to your door only (persistent frame and plaque). Mint is the group of the other 99 doors; the one
survivor keeps that identity and becomes SWITCH. Opened rooms are visibly empty (an empty lit plinth inside, the leaf
swung in) and a model-driven counter runs to 98. Final doors are drawn the same size; only the bars carry probability.
v86 docstring follows.
Monty Hall v86 (V8.6 directive, production B): a designed architectural corridor of 100 arched doors.
Architecture from monty_arch_v86 (elevation drawings in true perspective, mirrored-geometry reflections in a polished
marble floor, coffered ceiling lamps, sconces, a grand end arch). Your door (left, third bay) holds a 1% chance; the
other 99 doors together hold 99%. The host, who knows where the prize is, opens the 98 unchosen empty doors as one
coordinated wave: leaves swing, rooms light, sconces and lamps follow, the camera rides the wave. The corridor then
dims back to the two closed doors, which rise into STAY and SWITCH with probability bars: 1% chance of winning versus
99% chance of winning. Data model asserted below. Not queued."""
import functools
import math
import sys
import pathlib
from fractions import Fraction as Fr

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S, space as SP  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import monty_arch_v86 as A  # noqa: E402
import monty_arch_v87 as A7  # noqa: E402

ID = "studio-v87b-monty"
STYLE = "ivory"
N = 100
Z0 = 1.0
YOURS = 6                                       # side 0 (left), slot 3: stays in view while the camera rides
rng = np.random.default_rng(2046)
PRIZE = int(rng.integers(0, N))                 # placed uniformly at random (seeded so the film is reproducible; this seed puts it at mid depth, where it can be seen)
OTHER = PRIZE if PRIZE != YOURS else int(rng.choice([i for i in range(N) if i != YOURS]))
OPEN = [i for i in range(N) if i not in (YOURS, OTHER)]
# --- data model checks (V9.5 section 5) ---
assert len(OPEN) == 98 and YOURS not in OPEN and PRIZE not in OPEN
assert Fr(sum(1 for p in range(N) if p == YOURS), N) == Fr(1, 100)          # stay wins iff the prize was behind your pick
assert Fr(sum(1 for p in range(N) if p != YOURS), N) == Fr(99, 100)         # switch wins iff it was not
P_STAY, P_SWITCH = Fr(1, 100), Fr(99, 100)
IVORY, MINT, AMBER, GOLD = G.IVORY, G.MINT, G.AMBER, (250, 214, 130)

beats = [R.Beat(say="One hundred doors, one prize. Your pick has a one percent chance.",
                show="100 doors, one prize. Your pick has a *1 percent* chance."),
         R.Beat(say="The host knows where it is, and shows you ninety eight empty doors.",
                show="The host knows where it is, and shows you *98 empty* doors.", think=0.3),
         R.Beat(say="Switching wins whenever your first pick was wrong. That is a ninety nine percent chance.",
                show="*Switching* wins whenever your first pick was wrong. That is a *99 percent* chance."),
         R.Beat(say="Send this to someone who would keep their original door.",
                show="Send this to someone who would keep their original door.")]
CTA = ("Send this to someone who would", "keep their original door.")


def door_z(i):
    side, slot = i % 2, i // 2
    z0 = Z0 + slot * A.DZ
    return side, z0


def times(tl):
    T = dict(chance=word_t(tl, 0, "chance"), host=word_t(tl, 1, "host"), shows=word_t(tl, 1, "shows"),
             b2=tl[2]["start"], wrong=word_t(tl, 2, "wrong"), n99=word_t(tl, 2, "99"), cta=tl[3]["start"])
    T["field"] = T["chance"] - .35
    T["wave"] = T["shows"] - .15
    T["wave_end"] = T["wave"] + 2.1
    T["dim"] = T["wave_end"] + .1
    T["lift"] = T["b2"] - .15
    T["bars"] = T["n99"] - .5
    return T


ORDER = sorted(OPEN, key=lambda j: (j // 2, j % 2))


def open_time(i, T):
    return T["wave"] + (T["wave_end"] - T["wave"] - .55) * ORDER.index(i) / 97


def cam_at(t, T):
    z = M.lerp(-2.2, -.4, M.prog(t, -0.4, 3.0, M.CONTROL))
    z += 1.3 * M.prog(t, T["wave"] - .1, T["wave_end"] - T["wave"] + .3, M.CONTROL)         # ride the wave (your door stays in frame)
    z += .12 * max(0.0, t - 2.2)
    sway = .12 * math.sin(t * .7)
    return SP.Cam(x=sway, y=-.25, z=z, f=760, cy=900)


def fog(cam, z):
    return float(np.clip(1.15 - (z - cam.z) / 85, .18, 1))


def wall_quad(cam, side, z0, z1, y0=A.FLOOR, y1=A.CEIL, mirror=False):
    x = -A.WALL if side == 0 else A.WALL
    Y0, Y1 = (2 * A.FLOOR - y0, 2 * A.FLOOR - y1) if mirror else (y0, y1)
    if side == 0:
        return cam.quad([(x, Y1, z0), (x, Y1, z1), (x, Y0, z1), (x, Y0, z0)])
    return cam.quad([(x, Y1, z1), (x, Y1, z0), (x, Y0, z0), (x, Y0, z1)])


def leaf_angle(i, t, T):
    if i not in OPEN:
        return 0.0
    k = M.prog(t, open_time(i, T), .55, M.CONTROL)           # monotone, no overshoot
    return k * math.radians(96)


def draw_bays(img, cam, t, T, mirror=False, lift=0.0):
    """walls, interiors, leaves, far to near"""
    st = STYLE
    for slot in range(49, -1, -1):
        for side in (0, 1):
            i = slot * 2 + side
            _, z0 = door_z(i)
            if z0 + A.DZ < cam.z + .2:
                continue
            fa = fog(cam, z0)
            x = -A.WALL if side == 0 else A.WALL
            s = 1 if side == 0 else -1
            dz0, dz1 = z0 + A.D0, z0 + A.D0 + A.DWZ
            th = leaf_angle(i, t, T)
            if th > 0:                                            # the lit empty room; the leaf swings inward on its near hinge
                SP.textured(img, A7.interior(st), wall_quad(cam, side, dz0, dz1, A.FLOOR, A.FLOOR + A.DOOR_H, mirror), fa)
                hx, hz = x, dz0
                fx, fz = x - s * A.DWZ * math.sin(th), dz0 + A.DWZ * math.cos(th)
                y0, y1 = A.FLOOR, A.FLOOR + A.DOOR_H
                if mirror:
                    y0, y1 = 2 * A.FLOOR - y0, 2 * A.FLOOR - y1
                q = cam.quad([(hx, y1, hz), (fx, y1, fz), (fx, y0, fz), (hx, y0, hz)])
                SP.textured(img, A.leaf(st), q, fa * .85)
            elif not (i in (YOURS, OTHER) and lift > .02):
                SP.textured(img, A.leaf(st), wall_quad(cam, side, dz0, dz1, A.FLOOR, A.FLOOR + A.DOOR_H, mirror), fa)
            SP.textured(img, A.bay(st), wall_quad(cam, side, z0, z0 + A.DZ, mirror=mirror), fa)


def scene(t, T, lift):
    cam = cam_at(t, T)
    S_ = A.STYLES[STYLE]
    img = np.empty((G.H, G.W, 3), np.uint8)
    img[:] = S_["fog"]
    zfar = Z0 + 50 * A.DZ
    # reflections: mirrored geometry at half size, blurred, under a semi-transparent polished floor
    half = SP.Cam(cam.x, cam.y, cam.z, cam.f / 2, cam.cx / 2, cam.cy / 2)
    ref = np.empty((G.H // 2, G.W // 2, 3), np.uint8)
    ref[:] = S_["fog"]
    draw_bays(ref, half, t, T, mirror=True, lift=lift)
    ref = cv2.GaussianBlur(ref, (0, 0), 2.2)
    ref = cv2.resize(ref, (G.W, G.H), interpolation=cv2.INTER_LINEAR)
    hz = int(cam.cy - cam.f * (A.FLOOR - cam.y) / 1e3) if False else int(cam.cy)
    img[hz:] = ref[hz:]
    for k in range(50, -1, -1):                                  # floor and ceiling, far to near
        z0 = Z0 + k * A.DZ
        if z0 + A.DZ < cam.z + .2:
            continue
        z0c = max(z0, cam.z + .3)
        fa = fog(cam, z0)
        qf = cam.quad([(-A.WALL, A.FLOOR, z0c + 0), (A.WALL, A.FLOOR, z0c), (A.WALL, A.FLOOR, z0 + A.DZ), (-A.WALL, A.FLOOR, z0 + A.DZ)])
        if qf is not None:
            qf = qf[[3, 2, 1, 0]]                                 # texture top = far edge
            SP.textured(img, A.floor_tile(STYLE, k % 2), qf, fa * .82)
        qc = cam.quad([(-A.WALL, A.CEIL, z0 + A.DZ), (A.WALL, A.CEIL, z0 + A.DZ), (A.WALL, A.CEIL, z0c), (-A.WALL, A.CEIL, z0c)])
        SP.textured(img, A.ceil_tile(STYLE), qc, fa)
    SP.textured(img, A.end_wall(STYLE), cam.quad([(-A.WALL, A.CEIL, zfar), (A.WALL, A.CEIL, zfar), (A.WALL, A.FLOOR, zfar), (-A.WALL, A.FLOOR, zfar)]), .5)
    draw_bays(img, cam, t, T, lift=lift)
    return img, cam


def lights(img, cam, t, T, dim):
    """sconces, ceiling lamps and spill from opened rooms; warm progression with the wave"""
    light = np.zeros_like(img)
    wave = M.prog(t, T["wave"], T["wave_end"] - T["wave"])
    for slot in range(50):
        z0 = Z0 + slot * A.DZ
        if z0 < cam.z + .4:
            continue
        on = M.prog(t, T["wave"] + (T["wave_end"] - T["wave"] - .55) * slot / 49, .35) * (1 - dim)
        base = .25
        lev = base + .75 * on
        d = z0 - cam.z
        for side in (0, 1):
            x = -A.WALL + .05 if side == 0 else A.WALL - .05
            zs = z0 + (A.SCONCE_UV[0] * A.DZ if side == 0 else A.DZ * (1 - A.SCONCE_UV[0]))
            p = cam.p(x, A.FLOOR + A.SCONCE_UV[1], zs)
            if p:
                G.circle(light, p, min(26, max(1.5, 110 / d)), tuple(int(c * lev) for c in (80, 60, 28)))
            i = slot * 2 + side
            if i in OPEN:
                k = M.prog(t, open_time(i, T), .5) * (1 - .7 * dim)
                if k > 0:
                    xs = -A.WALL if side == 0 else A.WALL
                    iq = wall_quad(cam, side, z0 + A.D0, z0 + A.D0 + A.DWZ, A.FLOOR, A.FLOOR + A.DOOR_H)
                    SP.fill(light, iq, tuple(int(c * k * .25) for c in (120, 100, 60)))
                    sgn = 1 if side == 0 else -1
                    q = cam.quad([(xs, A.FLOOR + .01, z0 + A.D0), (xs, A.FLOOR + .01, z0 + A.D0 + A.DWZ),
                                  (xs + sgn * 2.0, A.FLOOR + .01, z0 + A.D0 + A.DWZ + .5), (xs + sgn * 2.0, A.FLOOR + .01, z0 + A.D0 - .5)])
                    SP.fill(light, q, tuple(int(c * k * .7) for c in (90, 68, 34)))
        lq = cam.quad([(A.LAMP[0], A.CEIL - .01, z0 + A.LAMP[2]), (A.LAMP[1], A.CEIL - .01, z0 + A.LAMP[2]),
                       (A.LAMP[1], A.CEIL - .01, z0 + A.LAMP[3]), (A.LAMP[0], A.CEIL - .01, z0 + A.LAMP[3])])
        SP.fill(img, lq, tuple(int(M.lerp(a, b, on)) for a, b in zip((70, 74, 66), (255, 236, 186))))
        if on > 0:
            SP.fill(light, lq, tuple(int(c * on * .5) for c in (110, 90, 50)))
    G.glow(img, light, sigma=12, gain=.75)                    # restrained bloom: geometry stays readable
    return wave


@functools.lru_cache(4)
def unit(kind):
    """flat elevation of a closed door in its surround, for STAY / SWITCH"""
    b = A.bay(STYLE)
    lf = A.leaf(STYLE, "d" if kind == "you" else "o")
    x0 = int(A.D0 * A.PX) - 44
    x1 = int((A.D0 + A.DWZ) * A.PX) + 44
    top = A.BAY_H - int(A.DOOR_H * A.PX) - 44
    crop = b[top:A.BAY_H - 96, x0:x1].copy()
    out = crop.copy()
    dx = int(A.D0 * A.PX) - x0
    dy = A.BAY_H - int(A.DOOR_H * A.PX) - top
    h = min(lf.shape[0], out.shape[0] - dy)
    a = lf[:h, :, 3:4].astype(np.float32) / 255
    reg = out[dy:dy + h, dx:dx + lf.shape[1]]
    reg[..., :3] = (lf[:h, :, :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
    reg[..., 3] = np.maximum(reg[..., 3], lf[:h, :, 3])
    return out


def bbox(q):
    return np.array([[q[:, 0].min(), q[:, 1].min()], [q[:, 0].max(), q[:, 1].min()],
                     [q[:, 0].max(), q[:, 1].max()], [q[:, 0].min(), q[:, 1].max()]], np.float32)


def grade(img, warm):
    """global lighting progression: cool moonlit emerald -> warm"""
    lut = getattr(grade, "lut", None)
    if lut is None:
        x = np.arange(256, dtype=np.float32)
        cool = np.stack([x * .82, x * .96, x * .9], 1)
        hot = np.stack([np.minimum(255, x * 1.04 + 4), x * .97, x * .86], 1)
        grade.lut = lut = (cool, hot)
    c, h = lut
    m = (c * (1 - warm) + h * warm).clip(0, 255).astype(np.uint8)
    return cv2.merge([cv2.LUT(img[..., j], m[:, j]) for j in range(3)])


def frame(t, T, tl, end):
    lift = M.prog(t, T["lift"], .9, M.CONTROL)
    img, cam = scene(t, T, lift)
    dim = M.prog(t, T["dim"], .7)
    wave = lights(img, cam, t, T, dim)
    img = grade(img, .55 * wave * (1 - .4 * dim))
    fk = M.prog(t, T["field"], .45)
    # group tint on the closed unchosen doors (99 % together), then on the last one
    tint = np.zeros_like(img)
    closed = 0
    for i in range(N):
        if i == YOURS or leaf_angle(i, t, T) > 0:
            continue
        closed += 1
        side, z0 = door_z(i)
        q = wall_quad(cam, side, z0 + A.D0, z0 + A.D0 + A.DWZ, A.FLOOR, A.FLOOR + A.DOOR_H)
        if q is not None and not (i == OTHER and lift > .02):
            SP.fill(tint, q, tuple(int(c * .3 * fk) for c in MINT))
    cv2.add(img, tint, dst=img)
    frame.closed = closed
    side, z0 = door_z(YOURS)
    yq = wall_quad(cam, side, z0 + A.D0, z0 + A.D0 + A.DWZ, A.FLOOR, A.FLOOR + A.DOOR_H)
    oside, oz0 = door_z(OTHER)
    oq = wall_quad(cam, oside, oz0 + A.D0, oz0 + A.D0 + A.DWZ, A.FLOOR, A.FLOOR + A.DOOR_H)
    mk = M.prog(t, .2, .6) * (1 - M.prog(t, T["lift"] + .15, .25))
    if yq is not None and mk > 0:                                      # gold = your door, and nothing else
        G.polyline(img, list(yq) + [yq[0]], tuple(int(c * mk) for c in (60, 40, 0)), 14)
        G.polyline(img, list(yq) + [yq[0]], tuple(int(c * mk) for c in GOLD), 7)
        cx_ = min(max(yq[:, 0].mean(), 215), 865)
        ty = max(480, yq[:, 1].min() - 44)
        G.rrect(img, (cx_ - 150, ty - 30, cx_ + 150, ty + 30), 30, tuple(int(c * mk) for c in (48, 36, 8)))
        G.rrect(img, (cx_ - 150, ty - 30, cx_ + 150, ty - 26), 2, tuple(int(c * mk) for c in GOLD))
        Ty.put(img, "YOUR DOOR  1%" if fk > 0 else "YOUR DOOR", cx_, ty, 36, 900, GOLD, "mm", mk, tag="you")
        frame.your_visible = float(yq[:, 0].max()) > 60
    ok = M.prog(t, T["wave_end"] - .25, .4) * (1 - M.prog(t, T["lift"] - .3, .3))
    if oq is not None and ok > 0:
        halo = np.zeros_like(img)
        SP.fill(halo, oq, (70, 150, 110))
        G.glow(img, halo, sigma=12, gain=.9 * ok)
        G.polyline(img, list(oq) + [oq[0]], tuple(int(c * ok) for c in MINT), 4)
        Ty.put(img, "last of the 99", oq[:, 0].mean(), oq[:, 1].min() - 28, 32, 900, MINT, "mm", ok, tag="o99")
    if lift > 0:
        img = (img * (1 - .62 * lift)).astype(np.uint8)
        for label, kind, q0, xc, col, p in (("STAY", "you", yq, 300, GOLD, P_STAY), ("SWITCH", "other", oq, 780, MINT, P_SWITCH)):
            spr = unit(kind)
            hgt = 470
            wid = hgt * spr.shape[1] / spr.shape[0]
            tgt = np.array([[xc - wid / 2, 560], [xc + wid / 2, 560], [xc + wid / 2, 560 + hgt], [xc - wid / 2, 560 + hgt]], np.float32)
            src = bbox(q0) if q0 is not None else tgt
            qq = src + (tgt - src) * lift
            qq = qq + np.float32([0, 5 * math.sin(t * 2.0 + (0 if kind == "you" else 1.7))]) * lift
            if kind == "other":
                halo = np.zeros_like(img)
                G.rrect(halo, (qq[:, 0].min() - 16, qq[:, 1].min() - 16, qq[:, 0].max() + 16, qq[:, 1].max() + 16), 22, (50, 110, 80))
                G.glow(img, halo, sigma=20, gain=lift * (.6 + .15 * math.sin(t * 3.1)))
            SP.textured(img, spr, qq, min(1, lift * 1.6))
            G.polyline(img, list(qq) + [qq[0]], tuple(int(c * min(1, lift * 1.6)) for c in col), 6)   # identity carried into the comparison
            Ty.put(img, label, xc, 510, 54, 900, col, "mm", lift, tag=f"lab{label}")
            bk = M.prog(t, T["bars"], .9, M.CONTROL)                       # authoritative value, monotone fill
            x0, x1, y0 = xc - 140, xc + 140, 1086
            tk = M.prog(t, T["bars"] - .3, .3)
            if tk > 0:
                reg = img[y0:y0 + 27, x0:x1 + 1].copy()
                G.rrect(reg, (0, 0, x1 - x0, 26), 13, (40, 52, 48))
                img[y0:y0 + 27, x0:x1 + 1] = (reg * tk + img[y0:y0 + 27, x0:x1 + 1] * (1 - tk)).astype(np.uint8)
            wfill = (x1 - x0) * float(p) * bk
            if wfill > 0:
                G.rrect(img, (x0, y0, x0 + max(wfill, 4), y0 + 26), 13, col)
            Ty.put(img, f"{int(p * 100)}% chance", xc, 1150, 38, 900, col, "mm", M.prog(t, T["bars"] + .2, .3), tag=f"p{label}")
            Ty.put(img, "of winning", xc, 1196, 32, 800, col, "mm", M.prog(t, T["bars"] + .2, .3), tag=f"q{label}")
    band = getattr(frame, "band", None)
    if band is None:
        yy_ = np.arange(G.H, dtype=np.float32)
        frame.band = band = (np.clip((480 - yy_) / 200, 0, 1) * .8 + np.clip((yy_ - 1380) / 80, 0, 1) * .72)[:, None, None]
    img = (img * (1 - band)).astype(np.uint8)
    Ty.put(img, "100 doors. 1 prize.", 540, 262, 66, 900, IVORY, "mm", tag="h1")
    Ty.put(img, "Would you switch?", 540, 336, 50, 800, MINT, "mm", tag="h2")
    a1 = M.prog(t, .6, .4) * (1 - M.prog(t, T["host"] - .3, .3))
    a2 = M.prog(t, T["host"] + .05, .4) * (1 - M.prog(t, T["lift"] - .2, .3))
    pl = max(a1, a2, M.prog(t, T["wrong"] - .2, .4))
    if pl > 0:                                                        # readability plate (restrained, soft-edged)
        mask = getattr(frame, "plate", None)
        if mask is None:
            import cv2 as _cv
            m = np.zeros((G.H, G.W), np.float32)
            _cv.rectangle(m, (70, 362), (1010, 480), 1.0, -1)
            frame.plate = mask = _cv.GaussianBlur(m, (0, 0), 14)[..., None]
        img = (img * (1 - .62 * pl * mask)).astype(np.uint8)
    if a1 > 0:
        Ty.put(img, "The prize is placed at random.", 540, 410, 34, 800, (236, 242, 236), "mm", a1, tag="as1")
    a2 = M.prog(t, T["host"] + .05, .4) * (1 - M.prog(t, T["lift"] - .2, .3))
    if a2 > 0:
        Ty.put(img, "The host knows where it is, opens 98 unchosen", 540, 394, 32, 800, (236, 242, 236), "mm", a2, tag="as2")
        Ty.put(img, "empty doors and always offers the switch.", 540, 448, 32, 800, (236, 242, 236), "mm", a2, tag="as3")
    gl = M.prog(t, T["field"] + .2, .3) * (1 - M.prog(t, T["host"] - .3, .3))
    if gl > 0:
        Ty.put(img, f"the other {closed} doors: 99% together", 540, 1390, 38, 900, MINT, "mm", gl, tag="grp")
    oc = sum(1 for i in OPEN if leaf_angle(i, t, T) >= math.radians(48))      # model-driven count, monotone
    frame.opened = oc
    ca = M.prog(t, T["wave"] + .1, .25) * (1 - M.prog(t, T["lift"] - .3, .3))
    if ca > 0:
        G.rrect(img, (230, 1262, 850, 1338), 38, tuple(int(c * ca) for c in (22, 26, 24)))
        Ty.put(img, f"opened: {oc} of 98   all empty", 540, 1300, 36, 900, (232, 230, 220), "mm", ca, tag="cnt")
    a3 = M.prog(t, T["wrong"] - .2, .4)
    if a3 > 0:
        Ty.put(img, "Switching wins whenever your first pick was wrong.", 540, 420, 31, 850, MINT, "mm", a3, tag="why")
    Ty.cta_block(img, CTA, 1400, t, T["cta"] - .05, ink=IVORY, accent=MINT, px1=42, px2=56, gap=60)
    cap = getattr(frame, "cap", None)
    if cap is None or cap.end_t != end:
        frame.cap = cap = Ty.Caption(tl, end, y=1452, ink=IVORY, accent=MINT, px=42, maxw=860)
        cap.hide = [(T["cta"] - .08, end + 1), (T["field"] + .1, T["host"] - .2), (T["bars"] + .1, end + 1)]
    cap.draw(img, t)
    Ty.put(img, "@805scorelab", 540, 1560, 26, 700, (150, 190, 170), "mm")
    return img


S.register("k_door", lambda: (S.wood(240) * .4).astype(np.float32))
S.register("k_tick", lambda: S.wood(520) * .55)
S.register("k_glass", lambda: S.glass(1568))
S.register("k_rise", lambda: (S.riser(.9) * .5).astype(np.float32))
S.register("k_chime", lambda: S.glass(1175, 2.0))
S.register("k_low", lambda: (S.thud() * .28).astype(np.float32))


def events(T):
    ev = [("k_rise", 0.0), ("k_tick", .2), ("pen", T["field"])]
    last = -1
    for i in ORDER:
        x = open_time(i, T) + .1
        if x - last > .06:
            ev.append(("k_door", x))
            last = x
    ev += [("k_glass", T["wave_end"] - .1), ("k_low", T["dim"]), ("k_rise", T["lift"]), ("k_chime", T["lift"] + .9)]
    return ev


def display(t, T):
    out = [("p sum", float(P_STAY + P_SWITCH), 1.0)]
    c = getattr(frame, "closed", None)
    if c is not None and t < T["wave"] - .05:
        out.append(("closed unchosen", c, 99))
    if c is not None and T["wave_end"] + .2 < t < T["lift"]:
        out.append(("closed unchosen", c, 1))
    oc = getattr(frame, "opened", None)
    if oc is not None:
        out.append(("opened never above 98", oc <= 98, True))
        if T["wave_end"] + .2 < t:
            out.append(("opened after cascade", oc, 98))
    if T["field"] < t < T["lift"] - .4:
        out.append(("your door on screen", getattr(frame, "your_visible", False), True))
    return out


if __name__ == "__main__":
    test = len(sys.argv) > 1 and sys.argv[1] == "test"
    mp4, rep, tl, T = produce(ID, beats, times, frame, events, dips=lambda T: [(T["lift"], T["lift"] + 1, .45), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.1, tail=.6, display=display,
                              tests=lambda T: [(T["wave"] - .3, T["lift"] + 1.4)], tests_only=test,
                              stills=lambda T, e: [0, .6, 1.6, T["field"] + .5, T["wave"] + .5, T["wave"] + 1.2, T["wave_end"] + .2,
                                                   T["dim"] + .5, T["lift"] + 1.0, T["bars"] + 1.0, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
