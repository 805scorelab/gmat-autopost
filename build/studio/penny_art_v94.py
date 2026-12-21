"""Original editorial assets for Penny v94: a portrait banknote of the studio's own design (no real currency imitated),
a seamless engraved guilloche tile, a varied coin-mosaic tile built from the studio cent (penny_art_v91.cent_face),
and a printed-paper grain. Palette: deep emerald, midnight navy, warm ivory, rich copper."""
import functools
import math
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402
import penny_art_v91 as A  # noqa: E402

EMER, EMER_D, IVORY, NAVY, COPPER, GOLD = (24, 92, 70), (10, 46, 36), (246, 238, 222), (12, 20, 38), (196, 112, 58), (232, 196, 120)
NW, NH = 640, 1000                       # banknote level-0 size (portrait; 80 x 125 cells in the field)


def _waves(h, w, fams, seed=0):
    """engraved line field: sum of thin sine-line families (periodic in both axes when frequencies are integers)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    acc = np.zeros((h, w), np.float32)
    for kx, ky, amp, m, ph in fams:
        u = 2 * np.pi * (kx * xx / w + ky * yy / h) + amp * np.sin(2 * np.pi * m * (yy / h if kx else xx / w) + ph)
        acc = np.maximum(acc, np.clip(1 - np.abs(np.sin(u)) * 6, 0, 1))
    return acc


@functools.lru_cache(1)
def guilloche_tile(S=512):
    """seamless emerald engraving: interlaced wave families; returns uint8 RGB"""
    lines = _waves(S, S, [(0, 24, 2.2, 3, 0.0), (0, 24, 2.2, 3, math.pi), (24, 0, 1.6, 2, .7), (17, 17, 1.0, 4, 0)])
    base = np.array(EMER_D, np.float32) * 1.05
    ink = np.array((58, 138, 104), np.float32)
    img = base * (1 - lines[..., None] * .55) + ink * (lines[..., None] * .55)
    return np.clip(img, 0, 255).astype(np.uint8)


def _rosette(img, cx, cy, R, col, n=36, k=7, w=1):
    for j in range(n):
        ph = 2 * math.pi * j / n
        pts = []
        for i in range(361):
            a = 2 * math.pi * i / 360
            r = R * (.62 + .38 * math.cos(k * a + ph) ** 2)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        cv2.polylines(img, [np.array(pts, np.int32)], True, col, w, cv2.LINE_AA)


@functools.lru_cache(1)
def banknote():
    """an original portrait 100 note: ivory paper, emerald engraved panel, rosettes, numerals; RGB uint8 (NH, NW)"""
    rng = np.random.default_rng(805)
    img = np.empty((NH, NW, 3), np.float32)
    img[:] = IVORY
    img *= (0.95 + 0.05 * A._noise(NH, NW, 4, 6)[..., None])
    img = np.clip(img, 0, 255).astype(np.uint8)
    m = 34
    panel = (m, m, NW - m, NH - m)
    tile = cv2.resize(guilloche_tile(), (NW, NH))
    lighter = np.clip(tile.astype(np.int16) + 40, 0, 255).astype(np.uint8)
    img[m:NH - m, m:NW - m] = lighter[m:NH - m, m:NW - m]
    # fine border frame with microtext band
    for i, (o, col, wd) in enumerate(((m, EMER_D, 3), (m + 10, IVORY, 2), (m + 18, EMER_D, 1))):
        cv2.rectangle(img, (o, o), (NW - o, NH - o), col, wd, cv2.LINE_AA)
    for y in (m + 5, NH - m - 5):
        Ty.put(img, "805 SCORE LAB  " * 6, NW / 2, y, 9, 700, IVORY, "mm")
    # central oval medallion with rosette and monogram
    cx, cy = NW / 2, NH * .47
    cv2.ellipse(img, (int(cx), int(cy)), (200, 250), 0, 0, 360, IVORY, -1, cv2.LINE_AA)
    _rosette(img, cx, cy, 190, (96, 150, 124), n=30, k=6)
    _rosette(img, cx, cy, 120, (40, 104, 80), n=24, k=5)
    cv2.ellipse(img, (int(cx), int(cy)), (200, 250), 0, 0, 360, EMER_D, 4, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy)), (186, 236), 0, 0, 360, (70, 128, 100), 1, cv2.LINE_AA)
    cv2.circle(img, (int(cx), int(cy)), 78, IVORY, -1, cv2.LINE_AA)
    cv2.circle(img, (int(cx), int(cy)), 78, EMER_D, 3, cv2.LINE_AA)
    Ty.put(img, "100", cx, cy + 2, 74, 900, EMER_D, "mm")
    # corner numerals and legend
    for (x, y, px) in ((118, 108, 70), (NW - 118, NH - 112, 70)):
        cv2.circle(img, (x, y), 58, IVORY, -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), 58, EMER_D, 2, cv2.LINE_AA)
        Ty.put(img, "100", x, y, px - 22, 900, EMER_D, "mm")
    Ty.put(img, "ONE HUNDRED", NW / 2, NH * .82, 40, 900, EMER_D, "mm")
    Ty.put(img, "SL 08050100", NW * .70, NH * .12, 22, 800, (150, 64, 40), "mm")
    Ty.put(img, "SL 08050100", NW * .30, NH * .89, 22, 800, (150, 64, 40), "mm")
    G.line(img, (m + 40, NH * .76), (NW - m - 40, NH * .76), EMER_D, 2)
    return img


@functools.lru_cache(1)
def note_pyramid():
    lv = [banknote()]
    while lv[-1].shape[1] > 6:
        lv.append(cv2.pyrDown(lv[-1]))
    return lv


@functools.lru_cache(1)
def coin_params(n=8):
    """per-cell variation shared by the tile and the large-coin sprites (rotation, tone, jitter)"""
    rng = np.random.default_rng(1)
    return [[(rng.uniform(-35, 35), rng.uniform(.88, 1.08), rng.uniform(-.035, .035), rng.uniform(-.035, .035))
             for i in range(n)] for j in range(n)]


@functools.lru_cache(64)
def coin_sprite(c, j, i):
    """the coin of tile cell (row j, col i) on a c x c RGBA cell (contact shadow included)"""
    rot, tone, jx, jy = coin_params()[j][i]
    face = A.cent_face(R=220)
    R = c * .47
    d = min(int(2 * R + 4), c)
    sp = cv2.resize(face, (d, d), interpolation=cv2.INTER_AREA)
    M = cv2.getRotationMatrix2D((d / 2, d / 2), rot, 1.0)
    sp = cv2.warpAffine(sp, M, (d, d))
    cell = np.zeros((c, c, 4), np.float32)
    x0 = int(round((c - d) / 2 + jx * c))
    y0 = int(round((c - d) / 2 + jy * c))
    x0, y0 = max(0, min(x0, c - d)), max(0, min(y0, c - d))
    a = sp[..., 3].astype(np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), max(.8, c / 45))
    o = max(1, int(c * .025))
    hh, ww = cell[y0 + o:y0 + o + d, x0 + o:x0 + o + d].shape[:2]
    cell[y0 + o:y0 + o + hh, x0 + o:x0 + o + ww, 3] = sh[:hh, :ww] * .5
    col = sp[..., :3].astype(np.float32) * np.array((tone, tone * .97, tone * .93))
    reg = cell[y0:y0 + d, x0:x0 + d]
    reg[..., :3] = reg[..., :3] * (1 - a[..., None]) + col * a[..., None]
    reg[..., 3] = np.maximum(reg[..., 3], a)
    cell[..., 3] *= 255
    return np.clip(cell, 0, 255).astype(np.uint8)


@functools.lru_cache(1)
def coin_tile(n=8, c=128):
    """n x n cells of varied cents lying on paper: RGBA uint8, seamless (each coin inside its own cell)"""
    return np.vstack([np.hstack([coin_sprite(c, j, i) for i in range(n)]) for j in range(n)])


@functools.lru_cache(1)
def coin_pyramid():
    t = coin_tile().astype(np.float32)
    pm = t[..., :3] * (t[..., 3:4] / 255)                     # premultiplied for correct downsampling
    lv = [np.dstack([pm, t[..., 3]])]
    while lv[-1].shape[0] > 8:
        lv.append(cv2.pyrDown(lv[-1]))
    return lv                                                  # float32 premultiplied RGBA


@functools.lru_cache(1)
def paper_grain(h=1920, w=1080):
    """printed-paper grain and faint halftone, an additive int16 field"""
    rng = np.random.default_rng(9)
    g = rng.normal(0, 1, (h, w)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), .7) * 5 + (A._noise(h, w, 1, 60) - .5) * 10
    return g.astype(np.int16)[..., None]


def fan_note(w):
    n = banknote()
    return cv2.resize(n, (int(w), int(w * NH / NW)), interpolation=cv2.INTER_AREA)
