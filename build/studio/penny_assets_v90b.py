"""Penny v90b assets (Master Prompt V10.5, sections 5 and 10): an original premium cent (not a reproduction of
any real coin design: no portrait, original typography), cylinder-shaded stack coins, and the $1,000,000 alternative
drawn as an object: 100 bundles of 100 x $100 notes (generic, invented note design), stacked 5 x 5 x 4."""
import functools
import math

import cv2
import numpy as np

from kit import gfx as G, typo as Ty

COPPER_HI, COPPER, COPPER_LO = (246, 190, 132), (204, 128, 70), (118, 62, 30)


@functools.lru_cache(4)
def coin_face(R=170):
    s = 2 * R + 8
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - s / 2
    r = np.hypot(xx, yy) / R
    ang = np.arctan2(yy, xx)
    base = np.array(COPPER, np.float32)
    sheen = .82 + .28 * np.cos(2 * ang - .9) * (1 - r * .3) + .12 * (-(xx + yy) / (2 * R))     # brushed metal + key light
    img = (base * sheen[..., None]).clip(0, 255)
    rim = (r > .86) & (r <= 1)
    bevel = np.clip(-(xx + yy) / (1.6 * R), -1, 1)[..., None]
    img[rim] = (np.array(COPPER, np.float32) * 1.1 + 60 * bevel[rim]).clip(0, 255)
    groove = (r > .8) & (r <= .86)
    img[groove] = np.array(COPPER_LO, np.float32) * 1.1
    out = np.ascontiguousarray(img.astype(np.uint8))
    for k in range(48):                                           # bead ring
        a = 2 * math.pi * k / 48
        G.circle(out, (s / 2 + .74 * R * math.cos(a), s / 2 + .74 * R * math.sin(a)), R * .018, COPPER_HI)
    for dx, dy, col in ((3, 3, COPPER_LO), (-2, -2, COPPER_HI), (0, 0, (176, 104, 52))):   # embossed lettering
        Ty.put(out, "1\u00a2", s / 2 + dx, s / 2 - R * .1 + dy, int(R * .62), 900, col, "mm")
        Ty.put(out, "ONE CENT", s / 2 + dx * .6, s / 2 + R * .42 + dy * .6, int(R * .15), 900, col, "mm")
    a = np.clip((1 - r) * R * 1.5 + .5, 0, 1) * 255
    return np.dstack([out, a.astype(np.uint8)])


def spinning_coin(img, cx, cy, R, theta):
    """a 3D-looking spin: the face foreshortened by |cos theta| over a visible milled edge"""
    face = coin_face(170)
    sy = max(.08, abs(math.cos(theta)))
    th = max(4, R * .16 * (1 - sy) + 4)
    for k in range(int(th), 0, -1):                               # the edge (plain edge, as on a cent)
        cv2.ellipse(img, (int(cx), int(cy + k)), (int(R), int(R * sy)), 0, 0, 360, (150, 82, 38) if k % 3 else (126, 66, 28), -1, cv2.LINE_AA)
    sp = cv2.resize(face, (int(2 * R), max(2, int(2 * R * sy))), interpolation=cv2.INTER_AREA)
    G.over_center(img, sp, cx, cy)


def cylinder(w):
    """horizontal shading across a coin stack: dark edges, highlight at 30% from the left"""
    u = np.linspace(-1, 1, max(2, int(w)), dtype=np.float32)
    shade = .55 + .55 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .25 * np.exp(-((u + .4) / .18) ** 2)
    return shade[None, :, None]


def band(img, x0, x1, y0, y1, col):
    y0, y1 = int(max(0, math.floor(y0))), int(min(img.shape[0], math.ceil(y1)))
    if y1 <= y0:
        return
    x0, x1 = int(x0), int(x1)
    img[y0:y1, x0:x1] = (np.array(col, np.float32)[None, None, :] * cylinder(x1 - x0)).clip(0, 255).astype(np.uint8)


@functools.lru_cache(2)
def money_block():
    """100 bundles (each 100 x $100 = $10,000) as a 5 x 5 x 4 isometric block = $1,000,000"""
    W, H = 520, 470
    img = np.zeros((H, W, 4), np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    a = np.zeros((H, W), np.uint8)
    bw, bd, bh = 62, 30, 26                                        # bundle: width, iso depth, height (px)
    ox, oy = 70, 330
    count = 0
    for z in range(4):                                             # layers bottom to top
        for j in range(4, -1, -1):                                 # back to front
            for i in range(5):
                x = ox + i * bw + j * bd
                y = oy - z * bh - j * bd * .55
                top = [(x, y), (x + bw, y), (x + bw + bd * .0, y), (x + bw, y)]
                front = [(x, y), (x + bw, y), (x + bw, y + bh), (x, y + bh)]
                side = [(x + bw, y), (x + bw + 0, y), (x + bw, y + bh), (x + bw, y + bh)]
                topq = [(x, y), (x + bw, y), (x + bw + bd * .0, y), (x, y)]
                # top face as a parallelogram towards the back
                tq = [(x, y), (x + bw, y), (x + bw + bd, y - bd * .55), (x + bd, y - bd * .55)]
                sq = [(x + bw, y), (x + bw + bd, y - bd * .55), (x + bw + bd, y - bd * .55 + bh), (x + bw, y + bh)]
                G.poly(rgb, sq, (64, 104, 78))
                G.poly(rgb, front, (214, 222, 200))
                for k in range(1, 6):                              # paper edges
                    G.line(rgb, (x + 2, y + k * bh / 6), (x + bw - 2, y + k * bh / 6), (176, 188, 168), 1)
                G.poly(rgb, tq, (96, 150, 108))
                G.poly(rgb, [(x + bw * .42, y), (x + bw * .58, y), (x + bw * .58 + bd, y - bd * .55), (x + bw * .42 + bd, y - bd * .55)],
                       (238, 226, 190))                            # paper band
                G.rrect(rgb, (x + bw * .42, y, x + bw * .58, y + bh), 0, (226, 214, 178))
                for q in (sq, front, tq):
                    cv2.fillPoly(a, [np.round(np.array(q)).astype(np.int32)], 255, cv2.LINE_AA)
                count += 1
    assert count == 100
    img[..., :3] = rgb
    img[..., 3] = a
    return img
