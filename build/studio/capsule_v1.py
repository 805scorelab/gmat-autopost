"""805 Score Lab: the capsule machine (studio-capsule-v1). Pillar C, probability and chance.

Question: six charms, one random charm in each capsule. How many capsules for all six? (The guess on screen: "6?")
Act 1 (signature): a capsule machine dispenses capsules from frame 0. Each capsule rolls out, pops, and its charm
flies either into its own slot on the wall shelf (a new charm: the slot's dim silhouette fills) or into the doubles jar.
The spent shells line up on the counter rail, gold-ringed when they brought a new charm. New charms come fast; with
5 of 6 found, doubles rain into the jar while the last silhouette waits. The sixth charm lands on "fifteen".
Second, bigger reveal in a new representation: the fifteen shells on the rail rise into six columns, one per new
charm (1, 1, 2, 2, 3, 6: the wait for each), under the charms themselves. Gold average bars 6/6 ... 6/1 grow over the
columns and the shells melt into them; the six bars fly into one tower of 14.7 capsules beside a grey bar of the guess,
6, which slides up and matches the tower's top block exactly: the last charm alone costs the whole guess.

One authoritative model: build/studio/capsule_model.py. Verified in docs/studio/verification/studio-capsule-v1.md.
Environment: a sweet shop counter at night: mint subway tiles, a warm pendant lamp, a walnut counter with a brass rail,
a red enamel capsule machine with a glass globe. All procedural.
"""
import functools
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402
import capsule_model as CM  # noqa: E402

ID = "studio-capsule-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, DIM = (248, 242, 230), (255, 204, 96), (150, 160, 158)
CH_COL = [(250, 196, 70), (172, 152, 242), (240, 96, 112), (72, 192, 224), (246, 140, 52), (112, 204, 112)]
# machine, shelf, jar, rail
MX, GY, GR = 300.0, 640.0, 198.0                      # globe centre and radius
CHUTE = (300.0, 1086.0)
OPEN = (552.0, 1112.0)                                # where a capsule pops
COUNTER = 1162
SLOT = {c: (668 + 118 * (c % 3), 556 + 156 * (c // 3)) for c in range(6)}
JAR = (636, 872, 936, 1152)
RAIL_Y = 1300.0
CR = 24                                               # capsule radius on the rail
LIFE = dict(roll=.3, pop=.32, fly=.42, land=.8, shell=.95)
# act 2
COLX = [160 + 152 * c for c in range(6)]
BASE, U = 1244.0, 100.0
U2 = 54.0                                             # tower scale (capsules per px differ; each picture is to its own scale)
TX, TW, TBASE = 340.0, 156.0, 1330.0                  # tower centre x, width, base
GX, GW = 150.0, 96.0                                  # guess bar


beats = [R.Beat(say="Each capsule hides one of six charms at random. How many do you need for all six?",
                show="Each capsule hides one of 6 charms at *random.* *How many* do you need for all 6?"),
         R.Beat(say="New charms come fast. Then doubles pile up, waiting for the last one.",
                show="New charms come *fast.* Then *doubles* pile up, waiting for the last one."),
         R.Beat(say="This run took fifteen. The last charm alone took six.",
                show="This run took *15.* The last charm alone took *6.*"),
         R.Beat(say="On average, all six take fourteen point seven. The last one alone takes six, your whole guess.",
                show="On average, all 6 take *14.7.* The last one alone takes *6,* your whole guess."),
         R.Beat(say="Send this to someone who guessed six.",
                show="Send this to someone who guessed six.")]


# ---------------------------------------------------------------- timing and the one clock
def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["done"] = word_t(tl, 2, "15") + .05
    T["td0"] = -.22
    wts = [1.0 if j <= 8 else (.66 if j <= 13 else 1.15) for j in range(1, CM.CAPS)]   # the doubles rain faster
    span = T["done"] - LIFE["land"] - T["td0"]
    T["tds"] = [T["td0"]] + [T["td0"] + span * sum(wts[:j]) / sum(wts) for j in range(1, CM.CAPS)]
    T["go2"] = word_t(tl, 2, "last") - .15
    T["six2"] = word_t(tl, 2, "6")
    T["avg"] = T["six2"] + .3
    T["melt"] = word_t(tl, 3, "14.7") - .45
    T["stack"] = T["melt"] + .3
    T["docked"] = T["stack"] + .22 * 5 + .45
    T["cross"] = next(T["stack"] + i / 300 for i in range(900) if cont_total(T["stack"] + i / 300, T) >= 6)
    T["guess"] = word_t(tl, 3, "last") - .1
    T["cta"] = q[4]
    return T


def td(j, T):
    return T["tds"][j]


def popped(t, T):
    return sum(1 for j in range(CM.CAPS) if t >= td(j, T) + LIFE["pop"])


def landed(t, T):
    """charms found: new charms that have reached their slot"""
    return sum(1 for j in range(CM.CAPS) if CM.NEW[j] and t >= td(j, T) + LIFE["land"])


def last_phase(T):
    j5 = [j for j in range(CM.CAPS) if CM.NEW[j]][4]
    return td(j5, T) + LIFE["land"]


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def room():
    """mint subway tiles under a warm pendant lamp; walnut counter with a brass edge"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    lamp = np.exp(-((xx - 560) / 620) ** 2 - ((yy - 520) / 700) ** 2)
    tile = np.array((92, 150, 138), np.float32)
    img[:] = tile * (.36 + .62 * lamp[..., None])
    # tiles: 120 x 60 bricks, offset rows, bevel light on top edges
    th, tw = 60, 120
    row = (yy // th).astype(int)
    off = (row % 2) * (tw // 2)
    u = ((xx + off) % tw)
    v = yy % th
    grout = (u < 3) | (v < 3)
    bevel = np.clip(1 - v / 10, 0, 1) * .10 - np.clip((v - th + 10) / 10, 0, 1) * .08
    img *= (1 + bevel[..., None])
    img[grout] *= .55
    img += (_noise((H, W), 4, 40) * 8 + _noise((H, W), 5, 1.2) * 3)[..., None]
    # counter: walnut top (perspective strip) and front face
    wood = np.array((92, 58, 36), np.float32)
    grain = (np.sin(yy / 3.1 + 6 * _noise((H, W), 7, 60)) * .5 + .5) * .16 + _noise((H, W), 8, 2) * .06
    top = (yy >= COUNTER) & (yy < COUNTER + 96)
    front = yy >= COUNTER + 96
    k_top = (1.05 + .25 * lamp)[..., None]
    img[top] = (wood * k_top * (1 + grain[..., None]))[top]
    img[front] = (wood * .55 * (1 + grain[..., None]))[front]
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.rectangle(img, (0, COUNTER - 6), (W, COUNTER + 3), (196, 156, 84), -1)
    cv2.line(img, (0, COUNTER - 6), (W, COUNTER - 6), (252, 222, 150), 2, cv2.LINE_AA)
    cv2.rectangle(img, (0, COUNTER + 93), (W, COUNTER + 100), (150, 116, 60), -1)
    # wall shadow above the counter
    sh = np.clip((yy - (COUNTER - 120)) / 120, 0, 1) * (yy < COUNTER)
    img = np.clip(img * (1 - .25 * sh[..., None]), 0, 255).astype(np.uint8)
    # the rail: a brass tray for spent capsules
    G.rrect(img, (90, RAIL_Y + CR - 4, 990, RAIL_Y + CR + 12), 8, (150, 112, 56))
    G.line(img, (96, RAIL_Y + CR - 3), (984, RAIL_Y + CR - 3), (240, 206, 140), 2)
    return img


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.12 - .5 * np.hypot((xx - 540) / 780, (yy - 900) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# charms: enamel badges, supersampled RGBA sprites
def _shape_mask(c, n, ss):
    m = np.zeros((n * ss, n * ss), np.uint8)
    C = n * ss / 2
    s = n * ss * .42

    def P(pts):
        return np.array([[C + x * s, C + y * s] for x, y in pts], np.int32)
    if c == 0:                                          # star
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 1.0 if i % 2 == 0 else .45
            pts.append((r * math.cos(a), r * math.sin(a) + .06))
        cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA)
    elif c == 1:                                        # crescent moon
        cv2.circle(m, (int(C), int(C)), int(s * .92), 255, -1, cv2.LINE_AA)
        cv2.circle(m, (int(C + s * .42), int(C - s * .22)), int(s * .76), 0, -1, cv2.LINE_AA)
    elif c == 2:                                        # heart
        pts = []
        for i in range(120):
            a = 2 * math.pi * i / 120
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((x / 17, -y / 17 + .05))
        cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA)
    elif c == 3:                                        # drop
        pts = []
        for i in range(120):
            a = 2 * math.pi * i / 120
            x = .62 * math.sin(a) * (1 - math.cos(a)) * .9
            y = -math.cos(a)
            pts.append((x, -y * .95 + .0))
        pts = [(x, y + .05) for x, y in pts]
        cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA)
    elif c == 4:                                        # bolt
        pts = [(.15, -1), (-.55, .12), (-.02, .12), (-.2, 1), (.58, -.2), (.06, -.2), (.3, -1)]
        cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA)
    else:                                               # leaf
        pts = []
        for i in range(60):
            a = math.pi * i / 59
            pts.append((.55 * math.sin(a), -math.cos(a)))
        pts += [(-x, y) for x, y in reversed(pts)]
        ang = math.radians(35)
        pts = [(x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]
        cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA)
    return m


@functools.lru_cache(32)
def charm(c, size=96, ghost=False):
    ss = 3
    n = size
    m = _shape_mask(c, n, ss)
    m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    inner = cv2.erode((m > .5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    inner = cv2.GaussianBlur(inner, (0, 0), 1.2)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    base = np.array(CH_COL[c], np.float32)
    if ghost:
        rgb = np.zeros((n, n, 3), np.float32) + np.array((30, 46, 44), np.float32)
        edge = np.clip(m - inner, 0, 1)
        rgb += edge[..., None] * np.array((120, 150, 140), np.float32)
        a = np.clip(m * .75, 0, 1)
        return np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    shade = 1.15 - .45 * (yy / n) + .1 * (1 - xx / n)
    rgb = base[None, None] * shade[..., None]
    rim = np.clip(m - inner, 0, 1)[..., None]
    rgb = rgb * (1 - rim) + np.array((255, 236, 190), np.float32) * rim * .9 + base * rim * .1
    # glossy highlight
    hl = np.exp(-(((xx - n * .38) / (n * .16)) ** 2 + ((yy - n * .3) / (n * .09)) ** 2))
    rgb += 255 * .55 * hl[..., None] * inner[..., None]
    return np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)


@functools.lru_cache(16)
def capsule(r, part="both", gold=False):
    """a two-part capsule: smoky clear dome on top, ivory base, seam; part = both | top | bottom"""
    top = G.sphere(r, (170, 196, 206), spec=.7, shine=40, rim=.45, rim_col=(230, 244, 255), ambient=.35).astype(np.float32)
    bot = G.sphere(r, (236, 222, 200), spec=.35, shine=20, rim=.2, rim_col=(255, 240, 220), ambient=.3).astype(np.float32)
    n = top.shape[0]
    yy = np.arange(n)[:, None].astype(np.float32)
    up = np.clip((n / 2 - yy) + .5, 0, 1)[..., None]
    out = top * up + bot * (1 - up)
    out[..., 3] = np.where(up[..., 0] > .5, top[..., 3] * .92, bot[..., 3])
    if part == "top":
        out[..., 3] *= up[..., 0]
    elif part == "bottom":
        out[..., 3] *= 1 - up[..., 0]
    o = out.astype(np.uint8)
    if part != "top":
        cv2.line(o, (2, n // 2), (n - 3, n // 2), (120, 110, 96, 255), 1, cv2.LINE_AA)
    if gold:
        cv2.circle(o, (n // 2, n // 2), r - 1, (255, 204, 96, 255), 3, cv2.LINE_AA)
    return o


def _over4(dst, spr, cx, cy):
    """RGBA over RGBA, centred at (cx, cy)"""
    h, w = spr.shape[:2]
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    d = dst[y:y + h, x:x + w].astype(np.float32)
    s_ = spr.astype(np.float32)
    a = s_[..., 3:4] / 255
    d[..., :3] = s_[..., :3] * a + d[..., :3] * (1 - a)
    d[..., 3:4] = 255 * (a + d[..., 3:4] / 255 * (1 - a))
    dst[y:y + h, x:x + w] = d.astype(np.uint8)


@functools.lru_cache(1)
def machine():
    """the capsule machine as one RGBA sprite over the room: globe full of capsules, red enamel body, chrome"""
    img = np.zeros((H, W, 4), np.uint8)
    # body
    body = np.zeros((H, W), np.uint8)
    pts = np.array([[150, 838], [450, 838], [470, 1156], [130, 1156]], np.int32)
    cv2.fillPoly(body, [pts * 16], 255, cv2.LINE_AA, 4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    red = np.array((196, 40, 48), np.float32)
    shade = 1.2 - .5 * np.clip((xx - 130) / 340, 0, 1) + .18 * np.exp(-((xx - 205) / 26) ** 2)
    rgb = red[None, None] * shade[..., None]
    img[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    img[..., 3] = body
    # chrome collar under the globe and base
    for (y0, y1) in ((820, 852), (1140, 1162)):
        lay = np.zeros((H, W, 4), np.uint8)
        cv2.rectangle(lay, (140 if y0 < 1000 else 120, y0), (460 if y0 < 1000 else 480, y1), (210, 214, 222, 255), -1)
        cv2.line(lay, (145, y0 + 4), (455, y0 + 4), (255, 255, 255, 255), 2, cv2.LINE_AA)
        m = lay[..., 3:4].astype(np.float32) / 255
        img[...] = (img * (1 - m) + lay * m).astype(np.uint8)
    # chute door
    door = np.zeros((H, W, 4), np.uint8)
    G.rrect(door, (238, 1050, 362, 1122), 14, (28, 14, 16, 255))
    G.rrect(door, (246, 1058, 354, 1112), 10, (60, 26, 28, 255))
    m = door[..., 3:4].astype(np.float32) / 255
    img[...] = (img * (1 - m) + door * m).astype(np.uint8)
    # crank plate
    plate = np.zeros((H, W, 4), np.uint8)
    cv2.circle(plate, (300, 950), 56, (200, 204, 212, 255), -1, cv2.LINE_AA)
    cv2.circle(plate, (300, 950), 46, (150, 154, 164, 255), -1, cv2.LINE_AA)
    cv2.circle(plate, (288, 936), 30, (226, 230, 238, 255), 2, cv2.LINE_AA)
    m = plate[..., 3:4].astype(np.float32) / 255
    img[...] = (img * (1 - m) + plate * m).astype(np.uint8)
    # the globe's capsules are drawn per frame (they stir and leave); here only the glass and the cap
    gl_img = np.zeros((H, W, 4), np.uint8)
    d = np.hypot(xx - MX, yy - GY)
    inside = d < GR
    gl_img[inside] = (220, 240, 250, 0)
    alpha = np.clip((d - GR * .82) / (GR * .18), 0, 1) ** 2 * 120 * inside
    gl_img[..., 3] = alpha.astype(np.uint8)
    inside_tint = np.zeros((H, W, 4), np.uint8)
    inside_tint[inside] = (40, 60, 66, 60)                       # the dark inside of the globe
    m = inside_tint[..., 3:4].astype(np.float32) / 255
    img[...] = (img * (1 - m) + inside_tint * m).astype(np.uint8)
    img[..., 3] = np.maximum(img[..., 3], inside_tint[..., 3])
    cv2.ellipse(gl_img, (int(MX - 70), int(GY - 90)), (58, 92), 35, 200, 290, (255, 255, 255, 200), 10, cv2.LINE_AA)
    cv2.ellipse(gl_img, (int(MX + 96), int(GY + 60)), (40, 110), -20, 300, 360, (255, 255, 255, 110), 5, cv2.LINE_AA)
    cv2.circle(gl_img, (int(MX), int(GY)), int(GR), (230, 240, 248, 230), 3, cv2.LINE_AA)
    cv2.ellipse(gl_img, (int(MX), int(GY - GR + 6)), (54, 20), 0, 180, 360, (196, 40, 48, 255), -1, cv2.LINE_AA)
    cv2.rectangle(gl_img, (int(MX - 54), int(GY - GR + 6)), (int(MX + 54), int(GY - GR + 18)), (170, 30, 40, 255), -1)
    return img, gl_img


@functools.lru_cache(1)
def globe_slots():
    """a hexagonal pile in the lower part of the globe, lowest slot first (the neck end)"""
    d = 46.0
    pts = []
    for r in range(12):
        y = GY + GR - 30 - r * d * .87
        for c in range(-6, 7):
            x = MX + (c + (r % 2) * .5) * d
            if math.hypot(x - MX, y - GY) < GR - 28:
                pts.append((x, y))
    pts.sort(key=lambda p: (-p[1], abs(p[0] - MX)))
    return pts[:44]


@functools.lru_cache(8)
def globe_cap(i):
    tints = [(240, 120, 130), (120, 200, 230), (250, 210, 110), (170, 150, 240), (130, 210, 140), (246, 160, 90)]
    sp = G.sphere(27, tints[i % 6], spec=.6, shine=30, rim=.3, rim_col=(255, 255, 255), ambient=.35).copy()
    _over4(sp, capsule(27, "bottom"), sp.shape[1] / 2, sp.shape[0] / 2)
    return sp


def draw_globe(img, t, T, dx):
    """the capsules in the globe: each crank stirs them; the lowest leaves through the neck and the pile slides down"""
    slots = globe_slots()
    stir = 0.0
    m = 0.0
    for j in range(CM.CAPS):
        k = M.prog(t, td(j, T) - .32, .34, M.LINEAR)
        stir += math.sin(math.pi * k) * (1 if j % 2 == 0 else -1)
        m += M.prog(t, td(j, T) - .28, .26, M.NATURAL)
    n0 = len(slots)
    for c in range(n0 - 1, -1, -1):                        # top of the pile first, the lowest drawn last
        u = c - m
        if u <= -1:
            continue
        if u < 0:                                          # leaving: down through the neck
            g = -u
            a_ = slots[0]
            x2, y2 = a_[0] + (MX - a_[0]) * g, a_[1] + 40 * g
            al = 1 - g
        else:
            i0 = int(u)
            f = u - i0
            p0 = slots[min(i0, n0 - 1)]
            p1 = slots[min(i0 + 1, n0 - 1)]
            x2, y2 = p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
            al = 1.0
        ang = math.radians(4 * stir * (y2 - GY + GR) / (2 * GR))
        rx, ry = x2 - MX, y2 - (GY + GR)
        x3 = MX + rx * math.cos(ang) - ry * math.sin(ang)
        y3 = GY + GR + rx * math.sin(ang) + ry * math.cos(ang)
        put_sprite(img, globe_cap(c), x3 + dx, y3, al, .86)


def put_sprite(img, spr, x, y, alpha=1.0, scale=1.0, rot=0.0):
    G.over_center(img, spr, x, y, alpha, scale, rot)


def draw_machine(img, light, t, T, dx):
    spr, glass = machine()
    if dx <= -W:
        return
    G.shadow(img, MX + dx + 10, COUNTER + 4, 190, 16, .45)
    G.over(img, spr, dx, 0)
    draw_globe(img, t, T, dx)
    G.over(img, glass, dx, 0)
    # crank handle: a quarter turn before each capsule
    ang = 0.0
    for j in range(CM.CAPS):
        ang += 90 * M.prog(t, td(j, T) - .32, .28, M.CONTROL)
    a = math.radians(ang - 90)
    c = (300 + dx, 950)
    e = (c[0] + 40 * math.cos(a), c[1] + 40 * math.sin(a))
    G.line(img, c, e, (80, 84, 92), 14)
    G.line(img, c, e, (236, 238, 244), 9)
    G.circle(img, e, 13, (30, 30, 36))
    G.circle(img, e, 10, (250, 250, 246))
    G.circle(img, c, 12, (236, 238, 244))


def draw_shelf(img, light, t, T, dy, found_ids):
    x0, y0, x1, y1 = 600, 466 + dy, 968, 802 + dy
    if y1 < 0:
        return
    G.shadow(img, (x0 + x1) / 2 + 10, y1 + 8, 190, 14, .35)
    G.rrect(img, (x0, y0, x1, y1), 24, (70, 44, 30))
    G.rrect(img, (x0 + 8, y0 + 8, x1 - 8, y1 - 8), 18, (36, 50, 48))
    lastk = M.prog(t, last_phase(T), .3) * (1 - M.prog(t, T["done"] - .1, .2))
    for c in range(6):
        sx, sy = SLOT[c][0], SLOT[c][1] + dy
        G.circle(img, (sx, sy + 3), 52, (20, 30, 30))
        G.circle(img, (sx, sy), 50, (28, 40, 40))
        G.ring(img, (sx, sy), 50, (110, 96, 70), 2)
        if c not in found_ids:
            put_sprite(img, charm(c, 96, True), sx, sy)
            if lastk > 0:                               # the last missing slot breathes
                p = .5 + .5 * math.sin(2 * math.pi * 1.6 * (t - last_phase(T)))
                G.ring(img, (sx, sy), 54 + 4 * p, GOLD, 3)
                G.circle(light, (sx, sy), 60, tuple(int(v * .25 * lastk * (.6 + .4 * p)) for v in GOLD))


def jar_pos(i):
    rng = np.random.default_rng(100 + i)
    x = 690 + (i % 4) * 64 + rng.uniform(-6, 6)
    y = 1112 - (i // 4) * 50 + rng.uniform(-4, 4)
    return x, y, rng.uniform(-30, 30)


def draw_jar_back(img, dx):
    x0, y0, x1, y1 = JAR
    lay = img.copy()
    G.rrect(lay, (x0 + dx, y0, x1 + dx, y1), 34, (170, 210, 214))
    img[:] = G.mix(img, lay, .16)


def draw_jar_front(img, light, dx):
    x0, y0, x1, y1 = JAR
    lay = img.copy()
    G.rrect(lay, (x0 + dx + 18, y0 - 26, x1 + dx - 18, y0 + 8), 10, (190, 150, 90))      # brass lid ring
    G.line(lay, (x0 + dx + 30, y0 + 40), (x0 + dx + 30, y1 - 40), (255, 255, 255), 6)
    G.line(lay, (x1 + dx - 26, y0 + 60), (x1 + dx - 26, y1 - 60), (255, 255, 255), 3)
    img[:] = G.mix(img, lay, .45)
    G.shadow(img, (x0 + x1) / 2 + dx, y1 + 4, 150, 10, .3)


def rail_pos(j):
    return (128 + j * 59.0, RAIL_Y)


def col_pos(j):
    s = CM.stage_of(j)
    i = j - ([k for k in range(CM.CAPS) if CM.stage_of(k) == s][0])
    return (COLX[s], BASE - U * (i + .5))


def capsule_state(j, t, T):
    """(x, y, scale, rot, mode) of capsule j; mode: 'whole', 'open' (halves apart by k), 'gone'"""
    t0 = td(j, T)
    if t < t0:
        return None
    u = t - t0
    if u < LIFE["roll"]:                                 # out of the chute, drop and roll to the pop point
        k = u / LIFE["roll"]
        x = CHUTE[0] + (OPEN[0] - CHUTE[0]) * M.prog(k, 0, 1, M.NATURAL)
        y = CHUTE[1] + 10 * k + (OPEN[1] - CHUTE[1] - 10) * k - 30 * math.sin(math.pi * k) * (1 - k)
        return (x, y, .6 + .4 * min(1, k * 3), 360 * k * 1.2, "whole", 0)
    if u < LIFE["shell"]:
        k = min(1, (u - LIFE["roll"]) / .14) if u < .58 else max(0, 1 - (u - .58) / .16)
        return (OPEN[0], OPEN[1], 1.0, 0, "open", k)
    tf = u - LIFE["shell"]
    k = M.prog(tf, 0, .42, M.NATURAL)
    p = M.arc(OPEN, rail_pos(j), k, 120)
    return (p[0], p[1], 1.0 - .52 * k, 0, "fly", k)


def draw_capsules(img, light, t, T):
    """act 1: capsules in flight, opening, charms flying, shells flying to the rail; settled shells on the rail"""
    if t >= T["go2"]:
        return
    for j in range(CM.CAPS):
        st = capsule_state(j, t, T)
        if st is None:
            continue
        x, y, sc, rot, mode, k = st
        gold = CM.NEW[j] and t >= td(j, T) + LIFE["land"]
        if mode == "whole":
            G.shadow(img, x, OPEN[1] + 36, 40 * sc, 8, .35)
            put_sprite(img, capsule(50), x, y, 1.0, sc, rot)
        elif mode == "open":
            G.shadow(img, x, y + 36, 44, 8, .35)
            put_sprite(img, capsule(50, "bottom"), x + 10 * k, y + 16 * k, 1.0, 1.0, -14 * k)
            put_sprite(img, capsule(50, "top"), x - 12 * k, y - 46 * k, 1.0, 1.0, 22 * k)
        else:
            if k >= 1:
                continue                                   # settled: drawn by draw_rail
            put_sprite(img, capsule(50, "both", gold), x, y, 1.0, sc)
    # charms
    for j in range(CM.CAPS):
        t0 = td(j, T) + LIFE["pop"]
        if t < t0:
            continue
        c = CM.DRAWS[j]
        u = t - t0
        land = LIFE["land"] - LIFE["pop"]
        if CM.NEW[j]:
            dst = SLOT[c]
            if u >= land:
                continue                                   # in its slot (draw_slots)
        else:
            i = sum(1 for q in range(j) if not CM.NEW[q])
            dst = jar_pos(i)[:2]
            if u >= land:
                continue
        k = M.prog(u, .06, land - .06, M.NATURAL)
        p = M.arc((OPEN[0], OPEN[1] - 30), dst, k, 180 if CM.NEW[j] else 90)
        sc = .55 + .45 * min(1, u / .12)
        put_sprite(img, charm(c, 96), p[0], p[1], 1.0, sc * (1 - .12 * k) if CM.NEW[j] else sc * (1 - .4 * k), 200 * k if not CM.NEW[j] else 0)
        if CM.NEW[j]:
            G.circle(light, p, 50, tuple(int(v * .35) for v in CH_COL[c]))


def draw_slots(img, light, t, T, dy, scale_to_cols):
    """found charms in their slots (act 1); in act 2 they travel to the column bases"""
    for s, c in enumerate(CM.ORDER):
        j = [q for q in range(CM.CAPS) if CM.NEW[q]][s]
        tl = td(j, T) + LIFE["land"]
        if t < tl:
            continue
        k = scale_to_cols
        a = (SLOT[c][0], SLOT[c][1] + dy * (1 - k))
        b = (COLX[s], BASE + 62)
        kk = M.prog(k, 0, 1, M.NATURAL)
        p = M.arc(a, b, kk, 100) if kk > 0 else a
        sc = 1.0 - .3 * kk
        r = bar_rect(s, t, T) if t >= T["avg"] else None
        if r is not None and r[2] > 0:                    # ride into its own block of the tower
            (x0, y0, x1, y1), _, kf = r
            q = ((x0 + x1) / 2, (y0 + y1) / 2)
            p = (p[0] + (q[0] - p[0]) * kf, p[1] + (q[1] - p[1]) * kf)
            sc = sc + (.46 - sc) * kf
            if t >= T["docked"] + .3:                       # the charms hop in turn, bottom to top
                ph = ((t - T["docked"] - .3) / 1.2 - s / 6) % 1.0
                p = (p[0], p[1] - 8 * math.sin(math.pi * min(1, ph * 4)) * (ph < .25))
        pl = M.pulse(t, tl, .3)
        put_sprite(img, charm(c, 96), p[0], p[1], 1.0, sc * (1 + .18 * pl))
        if pl > 0:
            G.circle(light, p, 70, tuple(int(v * .6 * pl) for v in CH_COL[c]))


def draw_jar_charms(img, t, T, dx):
    for j in range(CM.CAPS):
        if CM.NEW[j] or t < td(j, T) + LIFE["land"]:
            continue
        i = sum(1 for q in range(j) if not CM.NEW[q])
        x, y, r = jar_pos(i)
        put_sprite(img, charm(CM.DRAWS[j], 96), x + dx, y, .95, .72, r)


def draw_rail(img, light, t, T):
    """settled shells: on the rail (act 1), rising into the columns (act 2), melting into the average bars"""
    kmelt = M.prog(t, T["melt"], .4)
    for j in range(CM.CAPS):
        arrive = td(j, T) + LIFE["shell"] + .42
        if t < arrive:
            continue
        gold = CM.NEW[j]
        a = rail_pos(j)
        b = col_pos(j)
        k = M.prog(t, T["go2"] + .03 * j, .6, M.NATURAL)
        p = M.arc(a, b, k, 70) if k > 0 else a
        sc = 0.48 + .46 * k
        if CM.stage_of(j) == 5 and t < T["avg"] + .3:        # the six of the last wait bounce in turn on "6"
            p = (p[0], p[1] - 22 * M.pulse(t, T["six2"] - .35 + .06 * (j - 9), .3))
        if kmelt > 0:
            s = CM.stage_of(j)
            bar_mid = BASE - U * float(CM.MEANS[s]) / 2
            p = (p[0], p[1] + (bar_mid - p[1]) * kmelt)
            sc *= 1 - .6 * kmelt
        al = 1 - kmelt
        put_sprite(img, capsule(50, "both", gold), p[0], p[1], al, sc)


def bar_rect(s, t, T):
    """average bar s: grows over its column from T['avg'], flies to the tower from T['stack']"""
    kg = M.prog(t, T["avg"] + .12 * s, .45, M.NATURAL)
    if kg <= 0:
        return None
    kf = M.prog(t, T["stack"] + .22 * s, .45, M.NATURAL)
    h = (U + (U2 - U) * kf) * float(CM.MEANS[s])
    below = float(sum(CM.MEANS[:s]))
    x0c, y1c = COLX[s], BASE
    x0t, y1t = TX, TBASE - U2 * below
    wc, wt = 118.0, TW
    cx = x0c + (x0t - x0c) * kf
    yb = y1c + (y1t - y1c) * kf - 90 * math.sin(math.pi * kf)
    w = wc + (wt - wc) * kf
    return (cx - w / 2, yb - h * kg, cx + w / 2, yb), kg, kf


def draw_bars(img, light, t, T):
    if t < T["avg"]:
        return
    kmelt = M.prog(t, T["melt"], .4)
    for s in range(6):
        r = bar_rect(s, t, T)
        if r is None:
            continue
        (x0, y0, x1, y1), kg, kf = r
        col = CH_COL[CM.ORDER[s]]
        lay = img.copy()
        fill = tuple(int(v * .85) for v in col)
        G.rrect(lay, (x0, y0, x1, y1), 8, fill)
        G.rrect(lay, (x0 + 5, y0 + 5, x0 + 16, y1 - 5), 4, tuple(min(255, int(v * 1.25)) for v in col))
        img[:] = G.mix(img, lay, .25 + .75 * kmelt)
        G.polyline(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], GOLD if s == 5 else IVORY, 3, closed=True)
        if kf >= 1:
            G.line(img, (x0, y1), (x1, y1), (30, 30, 34), 3)
        lbl = f"{float(CM.MEANS[s]):g}"
        if kf < .5:
            ka = kg * (1 - 2 * kf)
            ytop = min(y0, BASE - U * CM.WAITS[s] - CR) if kf < .05 else y0
            ly = ytop - 34
            wv = Ty.measure(lbl, 38, 900)[0]
            lay = img.copy()
            G.rrect(lay, ((x0 + x1) / 2 - wv / 2 - 14, ly - 24, (x0 + x1) / 2 + wv / 2 + 14, ly + 24), 14, (12, 14, 16))
            img[:] = G.mix(img, lay, .75 * ka)
            Ty.put(img, lbl, (x0 + x1) / 2, ly, 38, 900, GOLD, "mm", ka, tag=f"avg{s}")
            Ty.put(img, f"6/{6 - s}", (x0 + x1) / 2, BASE + 122, 30, 800, IVORY, "mm", ka, tag=f"frac{s}")
        else:
            ka = min(1.0, 2 * kf - 1)
            px = 40 if s == 5 else 30
            Ty.put(img, lbl, x1 + 14, (y0 + y1) / 2, px, 900, GOLD if s == 5 else IVORY, "lm", ka, tag=f"seg{s}")


def draw_glint(img, light, t, T):
    """after the tower is built a light sweep climbs it, block by block, and the top block breathes"""
    t0 = T["docked"]
    if t < t0:
        return
    top = TBASE - U2 * float(CM.TOTAL)
    ph = ((t - t0) / 1.3) % 1.0
    y = TBASE - (TBASE - top) * ph
    lay = img.copy()
    G.rrect(lay, (TX - TW / 2 + 3, max(top, y - 26), TX + TW / 2 - 3, min(TBASE, y + 26)), 6, (255, 246, 214))
    img[:] = G.mix(img, lay, .28 * math.sin(math.pi * ph))
    b = .5 + .5 * math.sin(2 * math.pi * (t - t0) / 1.1)
    G.rrect(light, (TX - TW / 2, top, TX + TW / 2, top + 6 * U2), 8, tuple(int(v * (.12 + .18 * b)) for v in GOLD))


def tower_total(t, T):
    return sum(CM.MEANS[s] for s in range(6) if t >= T["stack"] + .22 * s + .45)


def cont_total(t, T):
    """the live count: each block counts in proportion to how far it has travelled onto the tower"""
    return sum(float(CM.MEANS[s]) * M.prog(t, T["stack"] + .22 * s, .45, M.NATURAL) for s in range(6))


def draw_guess(img, light, t, T):
    """the guess, 6 capsules tall, stands on the floor beside the tower while the tower overtakes it; on "the last
    one alone" it lifts along the tower and matches the top block"""
    kin = M.prog(t, T["stack"] + .2, .3, M.NATURAL)
    if kin <= 0:
        return
    h = 6 * U2
    top_seg = TBASE - U2 * float(CM.TOTAL)                # top of tower
    ku = M.prog(t, T["guess"] + .05, .6, M.NATURAL)
    yb = TBASE + (top_seg + h - TBASE) * ku
    y0 = yb - h * kin
    x0, x1 = GX - GW / 2, GX + GW / 2
    lay = img.copy()
    G.rrect(lay, (x0, y0, x1, yb), 8, (110, 118, 120))
    img[:] = G.mix(img, lay, .55)
    for y in np.arange(yb - U2, y0 + 2, -U2):              # capsule ticks: 6 units
        G.line(img, (x0 + 8, y), (x1 - 8, y), (170, 176, 176), 2)
    kc = M.pulse(t, T["cross"], .5)
    rim = tuple(int(a + (b - a) * kc) for a, b in zip((200, 206, 206), GOLD))
    G.polyline(img, [(x0, y0), (x1, y0), (x1, yb), (x0, yb)], rim, 3 + 3 * kc, closed=True)
    if ku <= 0 and t >= T["cross"] - .05:                  # the rim of the guess, carried across to the tower
        kr = M.prog(t, T["cross"] - .05, .2) * (1 - ku)
        G.dashed(img, (x1 + 4, y0), (TX - TW / 2 - 4, y0), GOLD if kc > .1 else (200, 206, 206), 3, 10, 7, kr)
        G.rrect(light, (x0, y0 - 8, x1, y0 + 8), 6, tuple(int(v * .9 * kc) for v in GOLD))
    Ty.put(img, "guess: 6", GX, y0 - 30, 32, 900, (214, 220, 220), "mm", kin, tag="g1")
    if ku > 0:
        km = M.prog(t, T["guess"] + .55, .3)
        if km > 0:                                          # the match: bracket and glow
            for y in (top_seg, top_seg + h):
                G.dashed(img, (x1 + 4, y), (TX - TW / 2 - 4, y), GOLD, 3, 10, 7, km)
            G.rrect(light, (x0, y0, x1, yb), 8, tuple(int(v * .35 * km) for v in GOLD))
            G.rrect(light, (TX - TW / 2, top_seg, TX + TW / 2, top_seg + h), 8, tuple(int(v * .3 * km) for v in GOLD))


def draw_results(img, t, T):
    k = M.prog(t, T["stack"] + .45, .2)
    if k <= 0:
        return
    tot = cont_total(t, T)
    x = 760
    top = TBASE - U2 * tot
    km = M.prog(t, T["docked"], .45, M.NATURAL)            # the count rides the tower top, then moves across
    px_ = (TX + (x - TX) * km, top - 44 + (900 - (top - 44)) * km - 160 * math.sin(math.pi * km))
    done = t >= T["docked"]
    Ty.put(img, f"{tot:.1f}", px_[0], px_[1], 120, 900, GOLD if done else IVORY, "mm", k, scale=.55 + .45 * km,
           tag="res1")
    Ty.put(img, "capsules on average", x, 985, 36, 800, IVORY, "mm", km, tag="res2")
    km = M.prog(t, T["guess"] + .55, .3)
    if km > 0:
        Ty.put(img, "last charm alone", x, 620, 36, 800, GOLD, "mm", km, tag="res4")
        Ty.put(img, "= your whole guess", x, 664, 36, 800, GOLD, "mm", km, tag="res5")


def draw_col_labels(img, t, T):
    """act 2: wait counts above the run's columns"""
    k = M.prog(t, T["go2"] + .6, .3) * (1 - M.prog(t, T["avg"] - .15, .2))
    if k <= 0:
        return
    for s in range(6):
        y = BASE - U * CM.WAITS[s] - 30
        hot = s == 5 and t >= T["six2"] - .05
        Ty.put(img, str(CM.WAITS[s]), COLX[s], y, 44 if hot else 38, 900, GOLD if hot else IVORY, "mm", k, tag=f"w{s}")


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def hud_rows(t, T):
    if t >= T["docked"] - .02:
        return [("ALL 6: 14.7 CAPSULES ON AVERAGE", 56, GOLD), ("the last one alone takes 6 on average", 38, IVORY)], "tower"
    if t >= T["stack"]:
        return [("ADD UP THE AVERAGE WAITS", 58, IVORY), ("6/6 + 6/5 + 6/4 + 6/3 + 6/2 + 6/1", 40, GOLD)], "sum"
    if t >= T["avg"]:
        return [("AVERAGE WAIT FOR EACH NEW CHARM", 54, IVORY), ("6 divided by the charms still missing", 38, GOLD)], "avg"
    if t >= T["go2"]:
        return [("ONE SAMPLE RUN", 60, IVORY), ("wait for each new charm: 1, 1, 2, 2, 3, 6", 38, GOLD)], "cols"
    if t >= T["done"] - .02:
        return [("ALL 6 AFTER 15 CAPSULES", 60, GOLD), ("in this sample run; the last alone took 6", 38, IVORY)], "done"
    if t >= last_phase(T):
        nd = sum(1 for j in range(CM.CAPS) if j > 8 and not CM.NEW[j] and t >= td(j, T) + LIFE["land"])
        sub = "5 of 6 found: waiting for the last" if nd == 0 else f"waiting for the last: {nd} double{'s' if nd > 1 else ''} in a row"
        return [("ONLY 1 CAPSULE IN 6 IS NEW", 58, IVORY), (sub, 38, GOLD)], "last"
    if t >= T["q"][1]:
        return [("NEW CHARMS COME FAST", 60, IVORY), ("each capsule: 1 of 6 at random", 38, GOLD)], "run"
    return [("HOW MANY CAPSULES FOR ALL 6?", 56, IVORY), ("your guess: 6?", 42, GOLD)], "q"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    count = t < T["go2"]
    lay = img.copy()
    G.rrect(lay, (70, 250, 954, 480 if count else 420), 28, (10, 14, 16))
    img[:] = G.mix(img, lay, .8)
    y = 300
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 30
    n, f = popped(t, T), landed(t, T)
    if count:
        txt = f"capsules opened {n}   charms {f}/6"
        Ty.put(img, txt, SX, 440, 36, 800, (206, 214, 210), "mm", tag="count")
    hud.state = (rows, key, n, f)


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = room().copy()
    light = np.zeros_like(img)
    G.circle(light, (560, 300), 240, (60, 44, 20))          # pendant lamp pool
    out2 = M.prog(t, T["go2"], .7, M.CONTROL)              # act change: machine left, jar right, shelf up
    mdx = -560 * out2
    jdx = 520 * out2
    sdy = -1100 * out2
    found = {CM.DRAWS[j] for j in range(CM.CAPS) if CM.NEW[j] and t >= td(j, T) + LIFE["land"]}
    draw_shelf(img, light, t, T, sdy, found)
    draw_machine(img, light, t, T, mdx)
    if jdx < 520:
        draw_jar_back(img, jdx)
        draw_jar_charms(img, t, T, jdx)
        draw_jar_front(img, light, jdx)
    draw_capsules(img, light, t, T)
    draw_rail(img, light, t, T)
    draw_bars(img, light, t, T)
    draw_slots(img, light, t, T, sdy, M.prog(t, T["go2"] + .1, .7))
    draw_col_labels(img, t, T)
    draw_guess(img, light, t, T)
    draw_glint(img, light, t, T)
    if t >= T["done"] - .05 and t < T["go2"] + .3:
        kd = M.pulse(t, T["done"], .6)
        G.circle(light, SLOT[CM.ORDER[5]], 120 * (1 + kd), tuple(int(v * .5 * kd) for v in GOLD))
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    kz = M.prog(t, T["guess"] + .6, T["end"] - T["guess"] - .6, M.NATURAL)
    if kz > 0:
        z = 1 + .06 * kz                                   # push in about the tower base, which stays put
        img = G.camera(img, z, 540, 1330 - 370 / z)
    draw_results(img, t, T)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (8, 10, 12))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed six."), 1452, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key, n, f = getattr(hud, "state", ([], "", 0, 0))
    if t < T["go2"]:
        out.append(("capsules opened = model", str(n), str(popped(t, T))))
        out.append(("charms found = model", str(f), str(landed(t, T))))
        out.append(("charms found = distinct in opened", str(f), str(CM.found_after(n) if n and t >= td(n - 1, T) + LIFE["land"] else f)))
    if key == "tower":
        out.append(("tower total = 6 H6", "14.7", f"{float(CM.TOTAL):.1f}"))
    if key == "done":
        out.append(("capsules for all 6", "15", str(CM.CAPS)))
        out.append(("last wait", "6", str(CM.WAITS[-1])))
    return out


# ---------------------------------------------------------------- sound
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _tick(f, g, dur=.35, d=12):
    t = np.arange(int(dur * S.SR)) / S.SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * d) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * d * 1.6)
    return S._norm(x, g).astype(np.float32)


def _ratchet(g=.14):
    t = np.arange(int(.3 * S.SR)) / S.SR
    rng = np.random.default_rng(3)
    x = np.zeros(len(t))
    for k in range(4):
        i = int((.02 + .07 * k) * S.SR)
        n = S._bp(rng.standard_normal(int(.02 * S.SR)), 1800, 6000) * np.exp(-np.arange(int(.02 * S.SR)) / 200)
        x[i:i + len(n)] += n
    return S._norm(x, g).astype(np.float32)


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def events(T):
    ev = []
    reg("cp_rat", lambda: _ratchet())
    reg("cp_drop", lambda: (S.wood(520.0) * .35).astype(np.float32))
    reg("cp_pop", lambda: (S.snap() * .35).astype(np.float32))
    reg("cp_dup", lambda: (S.glass(2349.0, .5) * .12).astype(np.float32))
    scale = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    for k in range(6):
        reg(f"cp_new{k}", lambda k=k: (S.pluck(scale[k], .9) * .4).astype(np.float32))
    s = 0
    for j in range(CM.CAPS):
        t0 = td(j, T)
        if t0 - .3 >= 0:
            ev.append(("cp_rat", t0 - .3))
        if t0 + .18 >= 0:
            ev.append(("cp_drop", t0 + .18))
        ev.append(("cp_pop", max(0.0, t0 + LIFE["pop"])))
        if CM.NEW[j]:
            ev.append((f"cp_new{s}", t0 + LIFE["land"]))
            s += 1
        else:
            ev.append(("cp_dup", t0 + LIFE["land"]))
    reg("cp_thud", lambda: (S.thud() * .6).astype(np.float32))
    reg("cp_glass", lambda: (S.glass(1568.0, 1.4) * .3).astype(np.float32))
    ev += [("cp_thud", T["done"]), ("cp_glass", T["done"] + .02)]
    reg("cp_sw", lambda: _whoosh(.7, .22, 250, 2600))
    ev.append(("cp_sw", T["go2"]))
    reg("cp_tk", lambda: _tick(1318.5, .12, .25, 14))
    for j in range(CM.CAPS):
        ev.append(("cp_tk", T["go2"] + .03 * j + .6))
    reg("cp_rise", lambda: (S.riser(.6) * .25).astype(np.float32))
    ev.append(("cp_rise", T["avg"]))
    for k in range(6):
        ev.append((f"cp_new{k}", T["stack"] + .22 * k + .45))
    reg("cp_shim", lambda: (S.glass(2093.0, 1.6) * .25).astype(np.float32))
    ev += [("cp_shim", T["guess"] + .55), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.2)


def stills(T, end):
    q = T["q"]
    return [0, .5, 1.2, 2.2, q[1] - .2, q[1] + 1, last_phase(T) + .3, T["done"] - .3, T["done"] + .1, T["go2"] + .3,
            T["go2"] + .7, T["six2"] + .2, T["avg"] + .5, T["melt"] + .3, T["stack"] + .5, T["stack"] + 1.3,
            T["guess"] + .4, T["guess"] + .9, T["cta"] + .3, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("q",)},
              [round(b["start"], 2) for b in tl], [b["heard"] for b in tl], round(end, 2))
        import time
        sel = [float(a) for a in sys.argv[2:] if a.replace(".", "").isdigit()]
        for t in (sel or stills(T, end)):
            t0 = time.time()
            Ty.REG.clear()
            Ty.TEXT.clear()
            im = frame(t, T, tl, end)
            cv2.imwrite(str(out / f"dbg_{t:05.2f}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            print(f"{t:.2f} {time.time() - t0:.2f}s", Ty.collisions(), [d for d in display(t, T) if d[1] != d[2]])
        sys.exit()
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["done"], T["done"] + .8, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8365,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
