"""Monty Hall v86 architecture: original, deliberately designed corridor assets (V8.6 directive, production B).
Each wall bay is an elevation drawing (200 px per metre) mapped onto the wall in true perspective: half pilasters with
bases and capitals, ashlar stone, a moulded architrave and keystone round an arched opening, a plinth, a cornice and a
brass sconce. Doors are separate arched leaves with raised panels that swing on a hinge. Polished marble floor with
inlay borders (reflections are rendered from mirrored geometry), coffered ceiling with lamps, a grand arch at the end.
Three treatments: 'ivory' (V8.4 lineage: ivory stone, emerald doors, brass), 'deco' (emerald lacquer, gold stepped
frames, terrazzo), 'travertine' (warm travertine, bronze doors, vaulted rhythm)."""
import functools

import cv2
import numpy as np

from kit import gfx as G

PX = 200                              # pixels per metre on elevation textures
FLOOR, CEIL, WALL = -2.0, 3.4, 3.0
DZ, DWZ = 2.1, 1.25                   # bay length, door width
DOOR_H, ARCH_R = 3.0, DWZ / 2
BAY_W, BAY_H = int(DZ * PX), int((CEIL - FLOOR) * PX)
D0 = (DZ - DWZ) / 2                   # door starts this far into the bay

STYLES = {
    "ivory": dict(stone=(206, 196, 172), joint=(170, 160, 138), pil=(226, 218, 196), trim=(236, 228, 206),
                  shadow=(120, 112, 96), leaf=(22, 104, 70), leaf_trim=(214, 180, 104), metal=(222, 186, 108),
                  floor_a=(28, 46, 40), floor_b=(222, 214, 196), inlay=(170, 136, 70), ceil=(178, 170, 150),
                  coffer=(140, 132, 114), arch=True, fog=(14, 30, 26)),
    "deco": dict(stone=(16, 58, 46), joint=(12, 46, 36), pil=(24, 74, 58), trim=(214, 176, 96),
                 shadow=(6, 22, 18), leaf=(10, 36, 30), leaf_trim=(226, 190, 108), metal=(236, 198, 112),
                 floor_a=(222, 214, 196), floor_b=(30, 52, 44), inlay=(214, 176, 96), ceil=(20, 64, 50),
                 coffer=(12, 44, 36), arch=False, fog=(6, 20, 18)),
    "travertine": dict(stone=(214, 186, 150), joint=(176, 148, 112), pil=(228, 204, 170), trim=(238, 218, 186),
                       shadow=(130, 104, 76), leaf=(92, 62, 38), leaf_trim=(200, 160, 96), metal=(214, 170, 96),
                       floor_a=(120, 80, 54), floor_b=(226, 206, 176), inlay=(150, 110, 66), ceil=(196, 170, 136),
                       coffer=(160, 134, 102), arch=True, fog=(30, 24, 18)),
}


def _noise(h, w, seed, scale=24):
    rng = np.random.default_rng(seed)
    n = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def opening_mask(w, h, arch=True, ss=3):
    m = np.zeros((h * ss, w * ss), np.uint8)
    if arch:
        r = w * ss // 2
        cv2.circle(m, (r, r), r, 255, -1, cv2.LINE_AA)
        m[r:, :] = 255
    else:
        m[:] = 255
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)


def _shade(c, k):
    return tuple(int(min(255, max(0, v * k))) for v in c)


@functools.lru_cache(8)
def bay(style="ivory"):
    """RGBA wall bay, the door opening transparent"""
    S = STYLES[style]
    w, h = BAY_W, BAY_H
    img = np.empty((h, w, 3), np.uint8)
    n = _noise(h, w, 11, 18)
    img[:] = (np.array(S["stone"], np.float32) * (.9 + .16 * n[..., None])).clip(0, 255).astype(np.uint8)
    # ashlar coursing
    for k, y in enumerate(range(h - 100, 120, -90)):
        G.line(img, (0, y), (w, y), S["joint"], 2)
        off = 70 if k % 2 else 0
        for x in range(off, w, 140):
            G.line(img, (x, y), (x, y - 90), S["joint"], 2)
    # plinth and cornice
    G.rrect(img, (0, h - 100, w, h), 0, _shade(S["stone"], .78))
    G.rrect(img, (0, h - 104, w, h - 96), 0, S["trim"])
    for y0, y1, k in ((0, 40, .7), (40, 70, 1.12), (70, 84, .62), (84, 110, 1.0), (110, 118, .7)):
        G.rrect(img, (0, y0, w, y1), 0, _shade(S["trim"], k))
    for x in range(10, w, 30):                                        # dentils
        G.rrect(img, (x, 86, x + 16, 106), 0, _shade(S["trim"], .82))
    # half pilasters at each edge (two neighbouring bays make one pilaster)
    for x0, x1 in ((0, 30), (w - 30, w)):
        G.rrect(img, (x0, 118, x1, h - 100), 0, S["pil"])
        for fx in range(x0 + 6, x1, 9):
            G.line(img, (fx, 160), (fx, h - 140), _shade(S["pil"], .84), 2)
        G.rrect(img, (x0, 118, x1, 150), 0, _shade(S["trim"], 1.05))       # capital
        G.rrect(img, (x0, 146, x1, 154), 0, _shade(S["trim"], .7))
        G.rrect(img, (x0, h - 140, x1, h - 100), 0, _shade(S["trim"], .95))  # base
    G.rrect(img, (28, 118, 32, h - 100), 0, _shade(S["pil"], .6))
    G.rrect(img, (w - 32, 118, w - 28, h - 100), 0, _shade(S["pil"], .6))
    # door surround
    dx0, dx1 = int(D0 * PX), int((D0 + DWZ) * PX)
    top = h - int(DOOR_H * PX)
    r = (dx1 - dx0) // 2
    cx = (dx0 + dx1) // 2
    if S["arch"]:
        for pad, k in ((34, .74), (28, 1.08), (18, .86), (10, 1.15)):
            G.circle(img, (cx, top + r), r + pad, _shade(S["trim"], k))
            G.rrect(img, (dx0 - pad, top + r, dx1 + pad, h - 100), 0, _shade(S["trim"], k))
        G.poly(img, [(cx - 22, top - 34), (cx + 22, top - 34), (cx + 14, top + 8), (cx - 14, top + 8)], _shade(S["trim"], 1.12))
        G.poly(img, [(cx - 22, top - 34), (cx + 22, top - 34), (cx + 20, top - 28), (cx - 20, top - 28)], _shade(S["trim"], .8))
    else:
        for pad, k in ((44, .8), (34, 1.15), (26, .7), (16, 1.0), (8, .6)):
            G.rrect(img, (dx0 - pad, top - pad, dx1 + pad, h - 100), 0, _shade(S["trim"], k) if k != .6 else S["shadow"])
        for i, k in enumerate((1.1, .75, 1.0)):                          # stepped crown
            G.rrect(img, (cx - 70 + i * 22, top - 90 + i * 16, cx + 70 - i * 22, top - 60 + i * 16), 0, _shade(S["trim"], k))
    # sconce on the stone between pilaster and door (glow added at render time)
    sx, sy = 66, h - int(2.55 * PX)
    G.rrect(img, (sx - 5, sy, sx + 5, sy + 46), 2, _shade(S["metal"], .7))
    G.poly(img, [(sx - 18, sy - 34), (sx + 18, sy - 34), (sx + 10, sy + 2), (sx - 10, sy + 2)], S["metal"])
    G.rrect(img, (sx - 18, sy - 38, sx + 18, sy - 32), 2, _shade(S["metal"], 1.2))
    alpha = np.full((h, w), 255, np.uint8)
    hole = opening_mask(dx1 - dx0, h - 100 - top + 100, S["arch"])
    alpha[top:h, dx0:dx1] = 255 - hole[:h - top]
    return np.dstack([img, alpha])


SCONCE_UV = (66 / BAY_W, 2.55 + .08)          # u along the bay, height above floor (metres)


@functools.lru_cache(8)
def leaf(style="ivory", kind="d"):
    """RGBA arched door leaf with raised panels and a brass pull"""
    S = STYLES[style]
    w, h = int(DWZ * PX), int(DOOR_H * PX)
    base = S["leaf"] if kind == "d" else _shade(S["leaf"], 1.18)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    col = np.array(base, np.float32) * (1.18 - .4 * yy[..., None] / h) * (1.04 - .14 * xx[..., None] / w)
    img = np.ascontiguousarray(col.clip(0, 255).astype(np.uint8))
    trim = S["leaf_trim"]
    r = w // 2
    G.line(img, (w // 2, r * .4), (w // 2, h - 20), _shade(base, .6), 3)       # meeting stile of a double leaf look
    for x0, x1 in ((22, w // 2 - 12), (w // 2 + 12, w - 22)):
        for y0, y1 in ((r + 30, r + 200), (r + 230, h - 34)):
            G.rrect(img, (x0, y0, x1, y1), 6, _shade(base, .74))
            G.rrect(img, (x0 + 8, y0 + 8, x1 - 8, y1 - 8), 5, _shade(base, 1.12))
            G.rrect(img, (x0 + 8, y0 + 8, x1 - 8, y0 + 12), 2, _shade(trim, .9))
    if S["arch"]:
        G.circle(img, (r, r), r - 22, _shade(base, .74))
        G.circle(img, (r, r), r - 32, _shade(base, 1.1))
        for a in np.linspace(np.pi, 2 * np.pi, 7)[1:-1]:                         # fanlight bars
            G.line(img, (r, r), (r + (r - 32) * np.cos(a), r + (r - 32) * np.sin(a)), _shade(trim, .85), 3)
    G.rrect(img, (w // 2 - 30, int(h * .55), w // 2 - 20, int(h * .55) + 70), 4, S["metal"])
    G.rrect(img, (w // 2 + 20, int(h * .55), w // 2 + 30, int(h * .55) + 70), 4, S["metal"])
    m = opening_mask(w, h, S["arch"])
    edge = cv2.erode(m, np.ones((9, 9), np.uint8))
    rim = (m.astype(np.int16) - edge > 60)
    img[rim] = trim
    return np.dstack([img, m])


@functools.lru_cache(4)
def interior(style="ivory"):
    """the lit empty room behind an open door"""
    S = STYLES[style]
    w, h = int(DWZ * PX), int(DOOR_H * PX)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :, None]
    warm = np.array((255, 214, 150), np.float32)
    img = warm * (.55 + .4 * (1 - yy)) * (1 - .35 * xx ** 2)
    img[int(h * .78):] *= .72                                                    # floor of the empty room
    img = img.clip(0, 255).astype(np.uint8)
    G.line(img, (0, int(h * .78)), (w, int(h * .78)), (170, 130, 80), 3)
    return np.dstack([img, opening_mask(w, h, S["arch"])])


@functools.lru_cache(8)
def floor_tile(style="ivory", var=0):
    S = STYLES[style]
    w, h = 600, 210                                                              # 6 m across, one bay deep
    img = np.empty((h, w, 3), np.uint8)
    n = _noise(h, w, 40 + var, 30)
    a, b = np.array(S["floor_a"], np.float32), np.array(S["floor_b"], np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    tile = (((xx - 60) // 105 + yy // 105 + var) % 2).astype(np.float32)[..., None]
    img[:] = (a * (1 - tile) + b * tile * .92 + 0).clip(0, 255).astype(np.uint8)
    img[:] = (img * (.88 + .2 * n[..., None])).clip(0, 255).astype(np.uint8)
    rng = np.random.default_rng(7 + var)
    for _ in range(14):                                                          # veins
        x, y = rng.uniform(60, w - 60), rng.uniform(0, h)
        pts = [(x, y)]
        for _ in range(6):
            x, y = x + rng.normal(0, 18), y + rng.normal(14, 8)
            pts.append((x, y))
        G.polyline(img, pts, _shade(tuple(int(v) for v in b), .8) if rng.random() < .5 else (240, 236, 226), 1)
    for x0, x1 in ((0, 60), (w - 60, w)):                                        # borders with inlay
        img[:, x0:x1] = _shade(S["floor_a"], .8)
        G.rrect(img, (x0 + 22, 0, x1 - 22, h), 0, S["inlay"])
    return np.dstack([img, np.full((h, w), 215, np.uint8)])


@functools.lru_cache(4)
def ceil_tile(style="ivory"):
    S = STYLES[style]
    w, h = 600, 210
    img = np.empty((h, w, 3), np.uint8)
    img[:] = S["ceil"]
    G.rrect(img, (0, 0, w, 18), 0, _shade(S["ceil"], .8))
    G.rrect(img, (40, 34, w - 40, h - 16), 8, _shade(S["coffer"], .9))
    G.rrect(img, (60, 50, w - 60, h - 32), 6, S["coffer"])
    G.rrect(img, (220, 80, 380, 130), 6, _shade(S["coffer"], .6))               # lamp housing (lit at render time)
    return np.dstack([img, np.full((h, w), 255, np.uint8)])


LAMP = (-.8, .8, .8, 1.3)                       # lamp rectangle in a bay: x0, x1, z0 offset, z1 offset (metres)


@functools.lru_cache(4)
def end_wall(style="ivory"):
    S = STYLES[style]
    w, h = 1200, int((CEIL - FLOOR) * 200)
    img = np.empty((h, w, 3), np.uint8)
    img[:] = _shade(S["stone"], .9)
    cx, top, r = w // 2, 160, 300
    for pad, k in ((50, .7), (36, 1.1), (20, .85)):
        G.circle(img, (cx, top + r), r + pad, _shade(S["trim"], k))
        G.rrect(img, (cx - r - pad, top + r, cx + r + pad, h - 60), 0, _shade(S["trim"], k))
    sky = np.linspace(0, 1, h)[:, None]
    win = np.zeros_like(img)
    win[:] = (np.array((60, 110, 100)) * (1 - sky)[..., None] + np.array((16, 40, 36)) * sky[..., None]).astype(np.uint8)
    m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (cx, top + r), r, 255, -1, cv2.LINE_AA)
    m[top + r:h - 60, cx - r:cx + r] = 255
    img[m > 0] = win[m > 0]
    for x in range(cx - r, cx + r, 100):
        G.line(img, (x, top + 40), (x, h - 60), _shade(S["metal"], .7), 4)
    return np.dstack([img, np.full((h, w), 255, np.uint8)])
