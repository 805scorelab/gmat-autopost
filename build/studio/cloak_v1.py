"""805 Score Lab: the cloakroom (studio-cloak-v1). Pillar C, probability and chance.

Question: ten coats are handed back at random. What are the odds that no coat finds its owner? (Most guess almost
never.)
Act 1: a theatre cloakroom at night. Ten coats on numbered brass hooks fly to random hooks from frame 0; a coat that
lands on its own number lights gold. Each shuffle drops a brass token into a glass column for the number of coats that
went home (none, 1, 2, 3, 4+). Three slow shuffles (1, 2, then none home), then a flood: 1,000 shuffles. Column
"none" ends on 368 and the guess "almost never?" is struck out.
Signature: the 1,000 tokens regroup into a 50 x 20 board: 368 gold of 1,000 = 36.8%.
Second, bigger reveal in a new representation: the cloakroom becomes a room. The wall shrinks into a room of 10
panels (100 guests), then 99 copies of that room fly in (10,000), then 99 copies again (1,000,000). The chance stays
36.79% at every size: 1 / e.

One authoritative model: build/studio/cloak_model.py. Verified in docs/studio/verification/studio-cloak-v1.md.
Environment: midnight-blue velvet curtain, mahogany cloakroom board with brass rails, hooks and number plates, wool
coats in ten colours, a walnut counter with glass token columns. All procedural.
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
import cloak_model as CM  # noqa: E402

ID = "studio-cloak-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (248, 242, 230), (255, 206, 100), (206, 216, 230)
WARM = (255, 214, 150)
BRASS, BRASS_HI, BRASS_LO = (196, 152, 82), (240, 206, 140), (92, 66, 30)
MAHOG, MAHOG_HI, MAHOG_LO = (92, 38, 26), (132, 62, 40), (52, 20, 14)
RED = (236, 120, 110)
PEWTER, PEWTER_HI = (128, 140, 156), (196, 204, 214)
COATS = [(176, 132, 84), (58, 60, 66), (34, 46, 84), (118, 30, 42), (38, 78, 56),
         (196, 150, 44), (96, 110, 124), (86, 44, 88), (160, 76, 40), (214, 204, 182)]

# act 1 layout (screen px). The wall is the hall's panel cell (900 x 500) at scale 1 with its origin at CELL0.
CELL = (900.0, 500.0)
CELL0 = (90.0, 445.0)
PITCH = 170.0
RAIL_Y = (60.0, 310.0)                 # rail y inside the cell (rows 0 and 1)
TRAY_X0, COLW, COLG = 130.0, 140.0, 30.0
BASE_Y = 1348.0
TOK, TPITCH, PER_ROW = 4.6, 10.6, 13
GRID_C, GRID_R, GPITCH = 50, 20, 16.4
GRID_X0, GRID_Y0 = 540 - GRID_C * GPITCH / 2 + GPITCH / 2, 1046.0

beats = [R.Beat(say="Ten coats are handed back at random. Odds that no coat finds its owner?",
                show="Ten coats are handed back at random. Odds that *no coat* finds its *owner?*"),
         R.Beat(say="Shuffle them a thousand times.",
                show="Shuffle them a *thousand* times."),
         R.Beat(say="No coat goes home in three hundred sixty eight. About thirty seven percent.",
                show="No coat goes home in *368.* About *37 percent.*", think=.1),
         R.Beat(say="A hundred guests. Ten thousand. One million.",
                show="A *hundred* guests. Ten *thousand.* One *million.*"),
         R.Beat(say="Still thirty seven percent. One over e.",
                show="Still *37 percent.* One over *e.*", think=.2),
         R.Beat(say="Send this to someone who guessed almost never.",
                show="Send this to someone who guessed almost never.")]


# ---------------------------------------------------------------- model of the clock
def hook_xy(h):
    """hook h (0..9) inside the cell"""
    r, c = divmod(h, 5)
    return (450.0 + (c - 2) * PITCH, RAIL_Y[r])


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["done"] = word_t(tl, 2, "368") - .02          # the last token lands as the voice says 368
    T["grid"] = T["done"] + .38
    T["act2"] = q[3] - .45
    T["s1"] = word_t(tl, 3, "hundred") - .45
    T["s2"] = word_t(tl, 3, "thousand") - .55
    T["s3"] = word_t(tl, 3, "million") - .55
    T["e"] = q[4]
    T["e1"] = word_t(tl, 4, "One") - .1
    T["cta"] = q[5]
    # shuffle land times: three slow ones, five easing ones, then the flood to T["done"] - fly
    land = [.62, 2.02, 3.32]
    t = q[1] + .25
    for gap in (.0, .34, .28, .22, .17):
        t += gap
        land.append(t)
    fly_fast = .32
    t_end = T["done"] - fly_fast
    n_rest = CM.TRIALS - len(land)
    t0 = land[-1]
    for i in range(1, n_rest + 1):
        x = i / n_rest
        land.append(t0 + (t_end - t0) * (.18 * x + .82 * x ** .55) if i < n_rest else t_end)
    T["land"] = land
    T["fly"] = [.5 if j < 3 else .42 if j < 8 else fly_fast for j in range(CM.TRIALS)]
    # flights shown on the wall: (t_start, t_land, trial); start from all coats home
    shown = [(-.28, land[0], 0), (land[1] - .72, land[1], 1), (land[2] - .72, land[2], 2)]
    last = land[2]
    for j in range(3, CM.TRIALS):
        if land[j] - last >= .17 or j == CM.TRIALS - 1:
            dur = min(.5, max(.14, (land[j] - last) * .8))
            shown.append((land[j] - dur, land[j], j))
            last = land[j]
    T["shown"] = shown
    return T


def token_land(T, j):
    return T["land"][j] + T["fly"][j]


def landed(t, T):
    """number of shuffles whose token has landed by time t (tokens land in order)"""
    if "tland" not in T:
        T["tland"] = np.array([token_land(T, j) for j in range(CM.TRIALS)])
    return int(np.searchsorted(T["tland"], t, side="right"))


def coat_pos(t, T):
    """per coat: (x, y) in cell coords, rotation, and whether it rests on its own hook"""
    shown = T["shown"]
    prev = tuple(range(CM.N))
    cur_i = -1
    for i, (a, b, j) in enumerate(shown):
        if t >= a:
            cur_i = i
        else:
            break
    if cur_i < 0:
        return [(hook_xy(i), 0.0, True) for i in range(CM.N)], None
    a, b, j = shown[cur_i]
    if cur_i > 0:
        prev = CM.PERM[shown[cur_i - 1][2]]
    dest = CM.PERM[j]
    k = M.prog(t, a, b - a, M.NATURAL)
    out = []
    for i in range(CM.N):
        p0, p1 = hook_xy(prev[i]), hook_xy(dest[i])
        ki = min(1.0, max(0.0, (k * 1.12 - .12 * (i % 5) / 4)))
        if b - a < .3:
            ki = k
        lift = min(105.0, 45 + .09 * abs(p1[0] - p0[0]) + .1 * abs(p1[1] - p0[1]))
        p = M.arc(p0, p1, ki, lift) if ki < 1 else p1
        rot = 18 * math.sin(math.pi * ki) * (1 if p1[0] >= p0[0] else -1)
        out.append((p, rot, ki >= 1 and dest[i] == i))
    return out, (j if k >= 1 else None)


# ---------------------------------------------------------------- camera for act 2 (hall units = cell px at s=1)
ROOM_ORIGIN = [(0.0, 0.0), (0.0, -1000.0), (-7200.0, -11000.0), (-79200.0, -111000.0)]
ROOM_SIZE = [(900.0, 500.0), (1800.0, 2500.0), (18000.0, 25000.0), (180000.0, 250000.0)]
ROOM_S = [1.0, .4, .04, .004]
ANCH = [(CELL0[0] + 450.0, CELL0[1] + 250.0), (540.0, 905.0), (540.0, 905.0), (540.0, 905.0)]
STEP = .95


def center(k):
    o, s = ROOM_ORIGIN[k], ROOM_SIZE[k]
    return (o[0] + s[0] / 2, o[1] + s[1] / 2)


def cam(t, T):
    """(scale, anchor screen point, hall point at the anchor)"""
    starts = [T["s1"], T["s2"], T["s3"]]
    k, u = 0, 0.0
    for i, s0 in enumerate(starts):
        if t >= s0:
            k, u = i, M.prog(t, s0, STEP, M.CONTROL)
    if t < starts[0]:
        return ROOM_S[0], ANCH[0], center(0)
    ls = math.log(ROOM_S[k]) + (math.log(ROOM_S[k + 1]) - math.log(ROOM_S[k])) * u
    s = math.exp(ls)
    a = M.lerp(ANCH[k], ANCH[k + 1], u)
    c = M.lerp(center(k), center(k + 1), u)
    if k == 2 and u >= 1:                       # the room moves up to make room for the chart, then keeps drifting
        kq = M.prog(t, T["e"] - .1, .8, M.CONTROL)
        p = (t - T["e"]) / max(1e-3, T["end"] - T["e"])
        s = ROOM_S[3] * (.40 ** kq) * (.80 ** min(1.0, max(0.0, p)))
        a = M.lerp(ANCH[3], (540.0, 662.0), kq)
    return s, a, c


def to_screen(h, cm):
    s, a, c = cm
    return (a[0] + s * (h[0] - c[0]), a[1] + s * (h[1] - c[1]))


def step_of(t, T):
    """completed room index (0..3)"""
    return sum(t >= T[k] + STEP for k in ("s1", "s2", "s3"))


# ---------------------------------------------------------------- art
def _noise(shape, seed, sigma):
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sigma)
    return n / (np.abs(n).max() + 1e-6)


@functools.lru_cache(1)
def curtain():
    """midnight-blue velvet curtain with soft folds, a warm sconce glow upper right; walnut counter below"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    folds = .55 + .45 * np.sin(xx / 46.0 + 1.3 * np.sin(yy / 400.0)) ** 2
    folds = cv2.GaussianBlur(folds, (0, 0), 6)
    base = np.array((22, 30, 62), np.float32)
    lamp = np.exp(-((xx - 860) / 520) ** 2 - ((yy - 360) / 700) ** 2)
    img = base[None, None] * (.45 + .55 * folds[..., None]) * (.7 + .8 * lamp[..., None])
    img += (_noise((H, W), 4, 1.0) * 5)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def counter_top():
    """walnut counter front for the token columns (act 1 only), RGBA strip y 980..1420"""
    h = 440
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)
    grain = _noise((h, W), 21, 1.5) * 8 + np.sin(xx / 7.0 + _noise((h, W), 22, 30) * 9) * 5
    img = np.zeros((h, W, 4), np.float32)
    img[..., :3] = np.array((58, 36, 22), np.float32)[None, None] * (.8 + .3 * (1 - yy / h))[..., None] + grain[..., None]
    img[..., 3] = 255
    img[:6, :, :3] = (150, 112, 60)
    img[6:10, :, :3] = (34, 20, 12)
    return np.clip(img, 0, 255).astype(np.uint8)


@functools.lru_cache(16)
def coat_sprite(i, home=False, plain=False):
    """RGBA wool coat on a wooden hanger, 150 x 204 px, hook point at (75, 8); ticket with the coat's number
    (plain: an unnumbered ticket, for the big act 2 cloakrooms where every coat has its own number)"""
    w, h = 150, 204
    img = np.zeros((h, w, 3), np.uint8)
    m = np.zeros((h, w, 3), np.uint8)
    col = np.array(COATS[i], np.float32)
    dark = tuple(int(c) for c in col * .62)
    lite = tuple(int(min(255, c * 1.18 + 10)) for c in col)
    base = tuple(int(c) for c in col)
    for tgt, white in ((img, False), (m, True)):
        c_ = (255, 255, 255) if white else None
        G.line(tgt, (75, 2), (75, 22), c_ or (60, 44, 22), 4)                       # hanger wire
        G.poly(tgt, [(16, 38), (75, 20), (134, 38), (134, 46), (16, 46)], c_ or (128, 84, 48))   # wooden bar
        body = [(30, 40), (120, 40), (140, 70), (146, 200), (4, 200), (10, 70)]
        G.poly(tgt, body, c_ or base)
        if not white:
            G.poly(tgt, [(10, 70), (30, 52), (34, 184), (8, 188)], dark)           # sleeves
            G.poly(tgt, [(140, 70), (120, 52), (116, 184), (142, 188)], dark)
            G.poly(tgt, [(52, 40), (75, 112), (98, 40), (88, 40), (75, 80), (62, 40)], lite)  # lapels
            G.line(tgt, (75, 112), (75, 198), dark, 3)
            for by in (124, 148, 172):
                G.circle(tgt, (82, by), 4, (40, 30, 20))
            G.line(tgt, (32, 142), (60, 142), dark, 3)                               # pockets
            G.line(tgt, (90, 142), (118, 142), dark, 3)
    shade = np.linspace(1.08, .78, h)[:, None, None]
    img = np.clip(img.astype(np.float32) * shade, 0, 255).astype(np.uint8)
    tk = (32, 54, 72, 92)                                                           # paper ticket on the chest
    G.rrect(img, (tk[0] - 2, tk[1] - 2, tk[2] + 2, tk[3] + 2), 6, (60, 44, 22))
    G.rrect(img, tk, 5, GOLD if home and not plain else (238, 230, 210))
    G.rrect(m, (tk[0] - 2, tk[1] - 2, tk[2] + 2, tk[3] + 2), 6, (255, 255, 255))
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = img
    out[..., 3] = m[..., 0]
    if not plain:
        Ty.put(out[..., :3], str(i + 1), (tk[0] + tk[2]) / 2, (tk[1] + tk[3]) / 2, 34, 900, (40, 26, 12), "mm")
    return out


@functools.lru_cache(2)
def board_sprite(plain=False):
    """the mahogany cloakroom board (cell 900 x 500) with two brass rails and ten numbered plates and hooks"""
    w, h = int(CELL[0]), int(CELL[1])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    grain = _noise((h, w), 31, 1.2) * 7 + np.sin(xx / 9.0 + _noise((h, w), 32, 25) * 10) * 6
    img = np.array(MAHOG, np.float32)[None, None] * (.75 + .35 * (1 - yy / h))[..., None] + grain[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    G.rrect(img, (6, 6, w - 6, h - 6), 14, MAHOG_LO)
    inner = img.copy()
    G.rrect(inner, (14, 14, w - 14, h - 14), 12, MAHOG)
    img = cv2.addWeighted(img, .35, inner, .65, 0)
    img = np.clip(img.astype(np.float32) + grain[..., None] * .6, 0, 255).astype(np.uint8)
    for ry in RAIL_Y:
        G.line(img, (30, ry), (w - 30, ry), BRASS_LO, 10)
        G.line(img, (30, ry), (w - 30, ry), BRASS, 7)
        G.line(img, (30, ry - 2), (w - 30, ry - 2), BRASS_HI, 2)
    for hh in range(CM.N):
        x, y = hook_xy(hh)
        G.rrect(img, (x - 30, y - 50, x + 30, y - 12), 8, BRASS_LO)
        G.rrect(img, (x - 28, y - 48, x + 28, y - 14), 7, BRASS)
        if not plain:
            Ty.put(img, str(hh + 1), x, y - 31, 34, 900, (54, 34, 14), "mm")
        G.circle(img, (x, y), 7, BRASS_LO)
        G.circle(img, (x, y), 5, BRASS_HI)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = img
    out[..., 3] = 255
    return out


@functools.lru_cache(8)
def panel_tex(variant):
    """the board with coats on hooks in a random order (variant 0 = the film's last shuffle), cell size"""
    img = board_sprite(True)[..., :3].copy()
    perm = CM.PERM[-1] if variant == 0 else tuple(np.random.default_rng(900 + variant).permutation(CM.N))
    for i in range(CM.N):
        x, y = hook_xy(perm[i])
        G.over(img, coat_sprite(i, False, True), x - 75, y - 8 + 6)
    return img


def _shrink(img, w, h):
    return cv2.resize(img, (max(1, int(round(w))), max(1, int(round(h)))), interpolation=cv2.INTER_AREA)


@functools.lru_cache(16)
def room_tex(k, variant):
    """room k as a 720 x 1000 image (k >= 1): room 1 = 2 x 5 panels; room k+1 = 10 x 10 copies of room k"""
    tw, th = 720, 1000
    img = np.zeros((th, tw, 3), np.uint8)
    img[:] = (18, 10, 8)
    if k == 1:
        cw, ch = tw / 2, th / 5
        for r in range(5):
            for c in range(2):
                v = 0 if (c, r) == (0, 2) and variant == 0 else 1 + (r * 2 + c + 3 * variant) % 7
                tile = _shrink(panel_tex(v), cw - 4, ch - 4)
                y0, x0 = int(round(r * ch + 2)), int(round(c * cw + 2))
                img[y0:y0 + tile.shape[0], x0:x0 + tile.shape[1]] = tile
        return img
    cw, ch = tw / 10, th / 10
    for r in range(10):
        for c in range(10):
            v = 0 if (c, r) == (4, 4) and variant == 0 else 1 + (r * 7 + c * 3 + variant) % 3
            tile = _shrink(room_tex(k - 1, v), cw, ch)
            y0, x0 = int(round(r * ch)), int(round(c * cw))
            img[y0:y0 + tile.shape[0], x0:x0 + tile.shape[1]] = tile[:th - y0, :tw - x0]
    # keep the woven colour of the coats visible at a distance: local contrast and saturation
    bl = cv2.GaussianBlur(img, (0, 0), 3)
    img = cv2.addWeighted(img, 1.7, bl, -.7, 0)
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    hsv[..., 2] = np.clip(hsv[..., 2] * 1.12, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def paste(img, tex, x0, y0, w, h, alpha=1.0):
    """draw tex scaled to w x h with its top-left at (x0, y0) (screen px), clipped; sub-pixel by warpAffine"""
    IH, IW = img.shape[:2]
    if w < 1 or h < 1 or x0 > IW or y0 > IH or x0 + w < 0 or y0 + h < 0:
        return
    X0, Y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
    X1, Y1 = min(IW, int(math.ceil(x0 + w))), min(IH, int(math.ceil(y0 + h)))
    if X1 <= X0 or Y1 <= Y0:
        return
    th, tw = tex.shape[:2]
    sx, sy = w / tw, h / th
    src = tex
    if sx < .5:                                   # pre-shrink by area so the warp never aliases
        f = max(sx, sy) * 2
        src = _shrink(tex, tw * f, th * f)
        sx, sy = w / src.shape[1], h / src.shape[0]
    Mx = np.float32([[sx, 0, x0 - X0], [0, sy, y0 - Y0]])
    roi = cv2.warpAffine(src, Mx, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT,
                         dst=img[Y0:Y1, X0:X1].copy())
    if alpha >= 1:
        img[Y0:Y1, X0:X1] = roi
    else:
        img[Y0:Y1, X0:X1] = cv2.addWeighted(img[Y0:Y1, X0:X1], 1 - alpha, roi, alpha, 0)


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .5 * np.hypot((xx - 540) / 760, (yy - 930) / 1050) ** 2, .45, 1.0)
    return v[..., None]


def glow_only(img, light, sigma, gain=1.0):
    small = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)


# ---------------------------------------------------------------- act 1: the wall and the tokens
def draw_wall(img, light, t, T, cm):
    """the live board with flying coats, at camera cm (scale 1 in act 1)"""
    s, a, c = cm
    org = to_screen((0.0, 0.0), cm)
    plain = t >= T["act2"] + .25
    if s >= .999:
        G.over(img, board_sprite(plain), org[0], org[1])
    else:
        paste(img, board_sprite(plain)[..., :3], org[0], org[1], CELL[0] * s, CELL[1] * s)
    pos, landed_j = coat_pos(min(t, T["act2"]), T)
    order = sorted(range(CM.N), key=lambda i: (pos[i][1] != 0, i))  # coats in flight on top
    for i in order:
        p, rot, home = pos[i]
        x, y = to_screen(p, cm)
        home = home and not plain
        sp = coat_sprite(i, home, plain)
        if rot or s < .999:
            spr = G.transform(sp, s, rot)
            G.over_center(img, spr, x, y + (101 - 2) * s)
        else:
            G.over(img, sp, x - 75, y - 2)
        if home:
            hx, hy = to_screen((p[0], p[1] - 31), cm)
            G.circle(light, (hx, hy), 34 * s, (150, 110, 40))
            G.circle(light, (x, y + 75 * s), 46 * s, (110, 80, 30))
            lay = img.copy()
            G.rrect(lay, (hx - 28 * s, hy - 17 * s, hx + 28 * s, hy + 17 * s), 7 * s, GOLD)
            img[:] = G.mix(img, lay, .85)
            if s > .6:
                Ty.put(img, str(i + 1), hx, hy, 34 * s, 900, (54, 34, 14), "mm")


def col_x(c):
    return TRAY_X0 + c * (COLW + COLG)


def slot_xy(c, n):
    r, k = divmod(n, PER_ROW)
    return (col_x(c) + 6.8 + k * TPITCH, BASE_Y - 6 - r * TPITCH)


def grid_xy(idx):
    r, c = divmod(idx, GRID_C)
    return (GRID_X0 + c * GPITCH, GRID_Y0 + r * GPITCH)


@functools.lru_cache(1)
def grid_order():
    """board order of every shuffle's token: the 368 'none' tokens first (gold), then the rest by column"""
    js = sorted(range(CM.TRIALS), key=lambda j: (CM.COL[j], j))
    return {j: i for i, j in enumerate(js)}


def token(img, p, r, gold):
    G.circle(img, p, r + 1.2, (50, 34, 14))
    G.circle(img, p, r, GOLD if gold else PEWTER)
    if r > 3.5:
        G.circle(img, (p[0] - r * .3, p[1] - r * .3), r * .4, (255, 236, 180) if gold else PEWTER_HI)


def tray(img, light, t, T):
    """walnut counter, glass columns, labels and tokens; falls away when act 2 starts"""
    kf = M.prog(t, T["act2"], .55, (0.5, 0, 0.9, 0.6))
    if kf >= 1:
        return
    dy = 700 * kf
    if kf > 0:                                      # the counter slides down behind the caption band
        keep = img[1430:].copy()
        _tray(img, light, t, T, kf, dy)
        img[1430:] = keep
        return
    _tray(img, light, t, T, kf, dy)


def _tray(img, light, t, T, kf, dy):
    kg = M.prog(t, T["grid"], .1)                 # columns fade as the board forms
    G.over(img, counter_top(), 0, 980 + dy)
    lay = img.copy()
    for c in range(5):
        x0 = col_x(c)
        G.rrect(lay, (x0, 1034 + dy, x0 + COLW, BASE_Y + 6 + dy), 10, (30, 38, 52))
    img[:] = G.mix(img, lay, .55 * (1 - kg))
    for c in range(5):
        x0 = col_x(c)
        G.line(img, (x0 - 4, BASE_Y + 8 + dy), (x0 + COLW + 4, BASE_Y + 8 + dy), BRASS, 5)
    n = landed(t, T)
    cnt = CM.counts(n)
    labs = ["none", "1", "2", "3", "4+"]
    for c in range(5):
        Ty.put(img, labs[c], col_x(c) + COLW / 2, 1384 + dy, 34, 800, GOLD if c == 0 else IVORY, "mm",
               1 - kg, tag=f"lab{c}")
        if n and cnt[c]:
            Ty.put(img, f"{cnt[c]}", col_x(c) + COLW / 2, 1010 + dy, 34, 900,
                   GOLD if c == 0 else IVORY, "mm", 1 - kg, tag=f"cnt{c}")
    # tokens: landed ones in their columns (moving to the board after T['grid']), flying ones on arcs
    go = grid_order()
    src = to_screen((450.0, 470.0), (1.0, ANCH[0], center(0)))
    for j in range(CM.TRIALS):
        tl_ = T["land"][j]
        if t < tl_:
            break
        c = CM.COL[j]
        tk = token_land(T, j)
        gold = c == 0
        dst = slot_xy(c, CM.stack_index(j))
        if t < tk:
            k = (t - tl_) / T["fly"][j]
            p = M.arc(src, dst, M.prog(k, 0, 1, M.NATURAL), 160 if j < 8 else 60)
            r = (11 if j < 8 else 7) * (1 - k) + TOK * k
            token(img, (p[0], p[1] + dy), r, gold)
            if j < 8:
                G.circle(light, p, 20, (120, 90, 30))
            continue
        p = dst
        if kg > 0:
            gi = go[j]
            ki = M.prog(t, T["grid"] + .95 * (gi / CM.TRIALS) + .05 * (c > 0), .7, M.PRECISE)
            gp = grid_xy(gi)
            p = M.arc(dst, gp, ki, 40) if ki < 1 else gp
            r = TOK + (6.2 - TOK) * ki
        else:
            r = TOK
        token(img, (p[0], p[1] + dy), r, gold)
        if gold and kg > 0 and t > T["grid"] + 1.4:            # a light sweep runs over the 368 gold tokens
            sw = 130 + (t - T["grid"] - 1.4) * 900
            if abs(p[0] - sw + (p[1] - GRID_Y0) * .6) < 70:
                G.circle(light, (p[0], p[1] + dy), 9, (150, 116, 40))
                G.circle(img, (p[0] - 1.5, p[1] - 1.5 + dy), 2.6, (255, 246, 210))
    if t >= T["done"] - .02 and t < T["act2"] + .4:
        kh = M.prog(t, T["done"], .3)
        if kg <= 0:
            x0 = col_x(0)
            top = slot_xy(0, CM.NONE - 1)[1]
            lay = img.copy()
            G.rrect(lay, (x0 - 6, top - 10 + dy, x0 + COLW + 6, BASE_Y + 10 + dy), 12, (255, 206, 100))
            fl = 1 + 1.2 * max(0.0, 1 - (t - T["done"]) / .5)
            G.rrect(light, (x0 - 6, top - 10, x0 + COLW + 6, BASE_Y + 10), 12,
                    tuple(int(c_ * .22 * kh * fl) for c_ in GOLD))
            img[:] = G.mix(img, lay, .12 * kh)
        else:
            kb = M.prog(t, T["grid"] + 1.0, .35)
            if kb > 0:
                y0 = GRID_Y0 - GPITCH / 2 - 8 + dy
                y1 = GRID_Y0 + (GRID_R - .5) * GPITCH + 8 + dy
                G.rrect(img, (GRID_X0 - GPITCH / 2 - 10, y1 + 6, GRID_X0 + (GRID_C - .5) * GPITCH + 10, y1 + 10), 2,
                        BRASS)
                Ty.put(img, "368 of 1,000 shuffles: no coat home", 540, y1 + 40, 34, 800, GOLD, "mm",
                       kb * (1 - M.prog(t, T["act2"], .15)),
                       tag="gridlab")


# ---------------------------------------------------------------- act 2: rooms
def rooms(img, light, t, T, cm):
    s, a, c = cm
    done = step_of(t, T)
    starts = [T["s1"], T["s2"], T["s3"]]
    if done >= 1:
        o = to_screen(ROOM_ORIGIN[done], cm)
        sz = ROOM_SIZE[done]
        paste(img, room_tex(done, 0), o[0], o[1], sz[0] * s, sz[1] * s)
    else:
        draw_wall(img, light, t, T, cm)
    if done < 3 and t >= starts[done]:          # copies fly in for the next room
        k = done
        nk = k + 1
        no = ROOM_ORIGIN[nk]
        if nk == 1:
            slots = [(cc, r) for r in range(5) for cc in range(2) if (cc, r) != (0, 2)]
            cw, ch = 900.0, 500.0
        else:
            slots = [(cc, r) for r in range(10) for cc in range(10) if (cc, r) != (4, 4)]
            cw, ch = ROOM_SIZE[k]
        ctr = to_screen(center(nk), cm)
        n = len(slots)
        for i, (cc, r) in enumerate(sorted(slots, key=lambda q: -math.hypot(q[0] - (0 if nk == 1 else 4),
                                                                              q[1] - (2 if nk == 1 else 4)))):
            t0 = starts[k] + .05 + .38 * (i / max(1, n - 1))
            kk = M.prog(t, t0, .5, M.PRECISE)
            if kk <= 0:
                continue
            ho = (no[0] + cc * cw, no[1] + r * ch)
            fin = to_screen(ho, cm)
            d = (fin[0] + cw * s / 2 - ctr[0], fin[1] + ch * s / 2 - ctr[1])
            dn = math.hypot(*d) or 1
            far = 900
            st = (fin[0] + d[0] / dn * far, fin[1] + d[1] / dn * far)
            p = M.lerp(st, fin, kk)
            if nk == 1:
                pad = 2 * s
                tex = panel_tex(1 + (r * 2 + cc) % 7)
                paste(img, tex, p[0] + pad, p[1] + pad, cw * s - 2 * pad, ch * s - 2 * pad)
            else:
                v = 1 + (r * 7 + cc * 3) % 3
                paste(img, room_tex(k, v), p[0], p[1], cw * s, ch * s)
    # outline of the counted room (bright once built), and of the room being built (faint)
    boxes = []
    if done >= 1:
        boxes.append((done, 1.0))
    for kk_, alpha in boxes:
        o = to_screen(ROOM_ORIGIN[kk_], cm)
        sz = ROOM_SIZE[kk_]
        box = (o[0] - 8, o[1] - 8, o[0] + sz[0] * s + 8, o[1] + sz[1] * s + 8)
        pts = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
        lay = img.copy()
        G.polyline(lay, pts, GOLD, 4, closed=True)
        img[:] = G.mix(img, lay, alpha)
        if kk_ == done:
            fl = max(0.0, 1 - (t - (starts[done - 1] + STEP)) / .6)
            G.polyline(light, pts, tuple(int(c_ * (.3 + .6 * fl)) for c_ in GOLD), 8, closed=True)


LOUPE_S = .3                      # px per hall unit inside the loupe (a panel is 270 x 150 px)
LOUPE_R = 196


@functools.lru_cache(8)
def panel_small(v):
    return _shrink(panel_tex(v), CELL[0] * LOUPE_S, CELL[1] * LOUPE_S)


def loupe_path(t, T):
    t0 = T["s3"] + STEP - .25
    u = (t - t0) / max(1e-3, T["end"] - t0)
    x = 380 + 300 * u + 40 * math.sin(2.4 * u)
    y = 760 + 360 * math.sin(math.pi * .5 * min(1.0, u * 1.2))
    return (x, y), M.prog(t, t0, .55, M.OUT_BACK)


def loupe(img, light, t, T, cm):
    """a brass loupe glides over the million-coat room and shows its coats at full detail"""
    if t < T["s3"] + STEP - .25:
        return
    (cx, cy), k = loupe_path(t, T)
    if k <= 0:
        return
    r = LOUPE_R * k
    s, a, c = cm
    hc = (c[0] + (cx - a[0]) / s, c[1] + (cy - a[1]) / s)      # hall point under the loupe centre
    R0 = int(LOUPE_R)
    can = np.zeros((2 * R0, 2 * R0, 3), np.uint8)
    can[:] = (18, 10, 8)
    org = ROOM_ORIGIN[3]
    pw, ph = CELL[0] * LOUPE_S, CELL[1] * LOUPE_S
    gx0 = math.floor((hc[0] - R0 / LOUPE_S - org[0]) / CELL[0])
    gy0 = math.floor((hc[1] - R0 / LOUPE_S - org[1]) / CELL[1])
    for gy in range(gy0, gy0 + int(2 * R0 / ph) + 3):
        for gx in range(gx0, gx0 + int(2 * R0 / pw) + 3):
            if not (0 <= gx < 200 and 0 <= gy < 500):
                continue
            hx, hy = org[0] + gx * CELL[0], org[1] + gy * CELL[1]
            x0 = R0 + (hx - hc[0]) * LOUPE_S
            y0 = R0 + (hy - hc[1]) * LOUPE_S
            v = 1 + (gx * 31 + gy * 17) % 7
            paste(can, panel_small(v), x0 + 1, y0 + 1, pw - 2, ph - 2)
    yy, xx = np.mgrid[0:2 * R0, 0:2 * R0].astype(np.float32)
    d = np.hypot(xx - R0 + .5, yy - R0 + .5)
    mask = np.clip(r - d, 0, 1)[..., None]
    # a curved-glass sheen
    sheen = np.clip(1 - np.hypot(xx - R0 * .62, yy - R0 * .55) / (R0 * .9), 0, 1)[..., None] * 38
    can = np.clip(can.astype(np.float32) * (1.05 - .25 * (d / R0) ** 2)[..., None] + sheen, 0, 255)
    X0, Y0 = int(round(cx - R0)), int(round(cy - R0))
    xa, ya = max(0, X0), max(0, Y0)
    xb, yb = min(W, X0 + 2 * R0), min(H, Y0 + 2 * R0)
    if xb <= xa or yb <= ya:
        return
    sub = img[ya:yb, xa:xb].astype(np.float32)
    cm_ = can[ya - Y0:yb - Y0, xa - X0:xb - X0]
    mk = mask[ya - Y0:yb - Y0, xa - X0:xb - X0]
    img[ya:yb, xa:xb] = (sub * (1 - mk) + cm_ * mk).astype(np.uint8)
    ang = math.radians(48)
    h0 = (cx + (r + 10) * math.cos(ang), cy + (r + 10) * math.sin(ang))
    h1 = (cx + (r + 150 * k) * math.cos(ang), cy + (r + 150 * k) * math.sin(ang))
    G.line(img, h0, h1, (40, 24, 14), 30)
    G.line(img, h0, h1, (88, 52, 30), 24)
    G.line(img, (h0[0] - 4, h0[1] + 4), (h1[0] - 4, h1[1] + 4), (130, 84, 50), 4)
    G.ring(img, (cx, cy), r + 6, BRASS_LO, 16)
    G.ring(img, (cx, cy), r + 6, BRASS, 11)
    G.ring(img, (cx, cy), r + 2, BRASS_HI, 2)
    G.ring(light, (cx, cy), r + 6, (90, 66, 30), 10)


CH_X0, CH_W, CH_BASE, CH_SCALE = 132.0, 64.0, 1318.0, 560.0     # chart: slot width, base y, px per 100%
CH_NS = list(range(1, 11)) + [1_000_000]


def bar_target(n):
    return float(CM.p_none(n) if n <= 400 else CM.p_limit()) * CH_SCALE


def bar_times(T):
    return [T["e"] + .4 + .13 * i for i in range(10)] + [T["e1"] + .1]


def chart_heights(t, T):
    out = []
    for n, t0 in zip(CH_NS, bar_times(T)):
        if t >= t0 + .3:
            out.append((n, bar_target(n)))
    return out


def chart(img, light, t, T):
    """chance that no coat goes home for 1 to 10 guests and for a million, from D(n) / n!; the 1/e line"""
    if t < T["e"] + .1:
        return
    kin = M.prog(t, T["e"] + .1, .5)
    yb = CH_BASE + 50 * (1 - kin)
    x_of = lambda i: CH_X0 + i * CH_W + (CH_W * .55 if i == 10 else 0)
    lay = img.copy()
    G.rrect(lay, (96, 892 + 50 * (1 - kin), 984, yb + 74), 22, (12, 14, 22))
    img[:] = G.mix(img, lay, .78 * kin)
    G.line(img, (x_of(0) - 26, yb), (x_of(10) + 30, yb), BRASS, 4)
    ly = yb - bar_target(1_000_000)
    kl = M.prog(t, T["e"] + .25, .6)
    xa, xb = x_of(0) - 26, x_of(10) + 30
    ph = (t * 40) % 23                                  # the dashes march along the line
    x = xa - 23 + ph
    while x < xa + (xb - xa) * kl:
        x0, x1 = max(xa, x), min(xa + (xb - xa) * kl, x + 14)
        if x1 > x0:
            G.line(img, (x0, ly), (x1, ly), GOLD, 3)
        x += 23
    if kl > 0:
        G.line(light, (x_of(0) - 26, ly), (x_of(0) - 26 + (x_of(10) + 56 - x_of(0)) * kl, ly), (90, 70, 24), 6)
        Ty.put(img, "1 / e = 36.79%", 560, ly - 196, 36, 900, GOLD, "mm", kl * kin, tag="chline")
        G.line(img, (560, ly - 176), (560, ly - 8), (150, 120, 60), 2)
    sw = ((t - T["e1"]) % 1.3) * 760
    for i, (n, t0) in enumerate(zip(CH_NS, bar_times(T))):
        k = M.prog(t, t0, .3, M.OUT_BACK if n > 1 else M.PRECISE)
        x = x_of(i)
        lab = "1M" if n == 1_000_000 else str(n)
        Ty.put(img, lab, x, yb + 36, 34, 800, GOLD if n >= 7 else IVORY, "mm", kin, tag=f"chn{i}")
        if k <= 0:
            continue
        hpx = bar_target(n) * min(1.0, k) if t < t0 + .3 else bar_target(n)
        hpx = max(hpx, 2.0)
        col = GOLD if n >= 7 else (226, 186, 110)
        G.rrect(img, (x - 21, yb - hpx, x + 21, yb), 5, (60, 40, 16))
        G.rrect(img, (x - 18, yb - hpx + 2, x + 18, yb), 4, col)
        G.rrect(img, (x - 18, yb - hpx + 2, x - 10, yb), 3, (255, 232, 170))
        if t > T["e1"] and abs(x - 100 - sw) < 60:
            G.rrect(light, (x - 22, yb - hpx, x + 22, yb), 5, (140, 110, 40))


# ---------------------------------------------------------------- HUD
def _fit(s, px, weight=900, maxw=840):
    while px > 30 and Ty.measure(s, px, weight)[0] > maxw:
        px -= 2
    return px


def live(t, T):
    n = landed(t, T)
    if t < T["q"][1]:
        sh = [j for a, b, j in T["shown"] if b <= t + 1e-9]
        if not sh:
            return "shuffle 1: coats in the air"
        j = sh[-1]
        m = CM.MATCH[j]
        return f"shuffle {j + 1}: " + ("no coat home" if m == 0 else f"{m} coat{'s' if m > 1 else ''} home")
    return f"shuffles done: {n:,}"


def guests(t, T):
    """the room the narration names: switches as the word is spoken, while its copies dock"""
    return CM.ROOMS[sum(t >= T[k] + .45 for k in ("s1", "s2", "s3"))]


def hud_rows(t, T):
    if t >= T["e1"]:
        return [("IT IS 1 / e = 36.79%", 60, GOLD), ("from 7 guests on, every room rounds to 36.79%", 36, IVORY)], "e"
    if t >= T["e"]:
        return [("STILL 36.79%", 62, GOLD), ("chance no coat goes home, by number of guests", 36, IVORY)], "e0"
    if t >= T["s1"] + .45:
        g = guests(t, T)
        return [(f"{g:,} GUESTS: 36.79%", 62, IVORY), (f"one cloakroom of {g:,} coats", 38, GOLD)], f"g{g}"
    if t >= T["act2"]:
        return [("MORE GUESTS?", 62, IVORY), ("10 coats: no coat home 36.79% of the time", 38, GOLD)], "more"
    if t >= T["done"] - .02:
        return [("NO COAT HOME IN 368", 62, GOLD), ("of 1,000 shuffles: 36.8%", 42, IVORY)], "none"
    if t >= T["q"][1]:
        return [("SHUFFLE 1,000 TIMES", 62, IVORY), ("each token: how many coats went home", 38, GOLD)], "shuf"
    return [("NO COAT FINDS ITS OWNER?", 60, IVORY), ("your guess: almost never?", 40, RED)], "q"


def rule(t, T):
    if t >= T["done"] - .02:
        return ""
    return live(t, T)


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 248, 954, 452 if rule(t, T) else 384), 28, (10, 12, 18))
    img[:] = G.mix(img, lay, .8)
    y = 294
    for i, (txt, px, col) in enumerate(rows):
        px = _fit(txt, px)
        Ty.put(img, txt, SX, y + 10 * (1 - k), px, 900 if i == 0 else 800, col, "mm", .55 + .45 * k,
               tag="val" if i == 1 else "h0")
        y += px * .7 + 26
    r = rule(t, T)
    hud.state = (rows, key)
    if r:
        Ty.put(img, r, SX, 426, _fit(r, 34, 700, 860), 700, (196, 204, 214), "mm", .95, tag="rule")


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=44, maxw=860, cx=SX, dim=0.2)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = curtain().copy()
    light = np.zeros_like(img)
    cm = cam(t, T)
    if t < T["s1"]:
        draw_wall(img, light, t, T, cm)
    else:
        rooms(img, light, t, T, cm)
        chart(img, light, t, T)
        if t >= T["e"] + .72:
            o = to_screen(ROOM_ORIGIN[3], cm)
            sz = ROOM_SIZE[3]
            bx, by = o[0] + sz[0] * cm[0] / 2, o[1] + sz[1] * cm[0]
            kr = M.prog(t, T["e"] + .72, .3)
            lay = img.copy()
            G.rrect(lay, (bx - 150, by - 26, bx + 150, by + 22), 14, (14, 12, 18))
            img[:] = G.mix(img, lay, .85 * kr)
            Ty.put(img, "1,000,000 coats", bx, by - 2, 34, 800, GOLD, "mm", kr, tag="roomlab")
    tray(img, light, t, T)
    f = img.astype(np.float32) * vignette()
    img = np.clip(f, 0, 255).astype(np.uint8)
    glow_only(img, light, 22, 1.0)
    cv2.add(img, (light * .3).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (60, 1436, 964, 1600), 30, (10, 10, 14))
    img[:] = G.mix(img, lay, .62)
    hud(img, t, T)
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to someone", "who guessed almost never."), 1450, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=36, px2=50, gap=52)
    Ty.put(img, "@805scorelab", SX, 1576, 24, 700, (196, 192, 186), "mm", tag="handle")
    return img


def display(t, T):
    out = []
    rows, key = getattr(hud, "state", ([], ""))
    n = landed(t, T)
    exp = CM.counts(n)
    if t < T["grid"]:
        for c in range(5):
            shown = [x for k_, x in Ty.TEXT if k_ == f"cnt{c}"]
            if shown:
                out.append((f"column {c} count", shown[0], str(exp[c])))
    if key == "shuf":
        out.append(("shuffles done = model", live(t, T), f"shuffles done: {n:,}"))
    if key in ("none",):
        out.append(("none = model", CM.NONE, CM.counts(CM.TRIALS)[0]))
        out.append(("all tokens landed", n, CM.TRIALS))
    if key.startswith("g"):
        g = guests(t, T)
        out.append(("guests = room named", rows[0][0], f"{g:,} GUESTS: {CM.p_none_pct(g)}"))
    if t >= T["e"]:
        for n, hpx in chart_heights(t, T):
            out.append((f"bar {n} = exact", round(hpx, 6), round(bar_target(n), 6)))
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


def _whoosh(dur=.45, g=.2, lo=400, hi=3200):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g).astype(np.float32)


def _rain(offsets, g=.22):
    """one brass click per landed token, at its own time (offsets in s from the buffer start)"""
    dur = max(offsets) + .2
    x = np.zeros(int(dur * S.SR), np.float32)
    rng = np.random.default_rng(3)
    clk = [_tick(f, 1.0, .06, 70) for f in (2200, 2500, 2800, 3100)]
    for o in offsets:
        c = clk[rng.integers(0, 4)] * rng.uniform(.4, 1.0)
        i = int(o * S.SR)
        x[i:i + len(c)] += c[:len(x) - i]
    return S._norm(x, g).astype(np.float32)


def events(T):
    ev = []
    shown = T["shown"]
    reg("ck_sw", lambda: _whoosh(.55, .18))
    reg("ck_hang", lambda: (S.wood(420.0) * .45).astype(np.float32))
    reg("ck_home", lambda: (S.glass(1318.5, 1.0) * .28).astype(np.float32))
    reg("ck_tok", lambda: _tick(1760.0, .22, .3, 14))
    reg("ck_gold", lambda: (S.glass(1046.5, 1.4) * .32).astype(np.float32))
    for a, b, j in shown[:8]:
        ev += [("ck_sw", max(0.0, a)), ("ck_hang", b)]
        for m in range(CM.MATCH[j] if j < 3 else 0):
            ev.append(("ck_home", b + .06 + .12 * m))
    for j in range(8):
        ev.append(("ck_gold" if CM.COL[j] == 0 else "ck_tok", token_land(T, j)))
    t0 = token_land(T, 8)
    offs = [token_land(T, j) - t0 for j in range(8, CM.TRIALS)]
    reg("ck_rain", lambda: _rain(offs))
    ev.append(("ck_rain", t0))
    reg("ck_thud", lambda: (S.thud() * .7).astype(np.float32))
    reg("ck_bell", lambda: (S.glass(1568.0, 1.6) * .3).astype(np.float32))
    ev += [("ck_thud", T["done"]), ("ck_bell", T["done"] + .02)]
    reg("ck_riser", lambda: (S.riser(.7) * .3).astype(np.float32))
    ev.append(("ck_riser", T["grid"]))
    reg("ck_fall", lambda: _whoosh(.6, .2, 250, 2000))
    ev.append(("ck_fall", T["act2"]))
    reg("ck_dock", lambda: (S.wood(300.0) * .5).astype(np.float32))
    reg("ck_shim", lambda: (S.glass(2093.0, 1.4) * .22).astype(np.float32))
    for k, f in (("s1", 784.0), ("s2", 880.0), ("s3", 987.8)):
        ev += [("ck_fall", T[k] + .02), ("ck_dock", T[k] + .56), ("ck_home", T[k] + STEP - .05)]
    ev += [("ck_shim", T["e1"]), ("outro_swell", T["cta"])]
    return ev


def end_at(T, tl):
    return max(tl[-1]["end"] + .5, T["cta"] + 2.4)


def stills(T, end):
    q = T["q"]
    return [0, .3, .62, 1.0, 1.6, 2.1, 3.4, 3.8, q[1] + .5, q[1] + 1.4, T["done"] - .6, T["done"] + .1,
            T["done"] + .6, T["grid"] + .4, T["grid"] + 1.0, T["act2"] + .3, T["s1"] + .4, T["s1"] + 1.0,
            T["s2"] + .4, T["s2"] + 1.0, T["s3"] + .4, T["s3"] + 1.0, T["s3"] + 1.3, T["e"] + .6, T["e"] + 1.2, T["e1"] + .3, T["cta"] + .4, end - .05]


if __name__ == "__main__":
    if "frames" in sys.argv[1:]:
        out = pathlib.Path(__file__).resolve().parents[1] / "out" / ID
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = .05
        tl, parts = R.narrate(beats, out, lead_in=0.0, cta=None)
        T = times(tl)
        end = end_at(T, tl)
        T["end"] = end
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items()
               if k not in ("q", "land", "fly", "shown")},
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
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=8221,
                              stills=stills, allow=())
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")})
