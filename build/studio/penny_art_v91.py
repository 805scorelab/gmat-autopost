"""Penny v91 art: original premium assets (V10.8 s.6; penny directive V9.1 s.6-7).
- cent face: copper relief with an original laurel wreath, bead ring, embossed 1-cent mark, surface variation,
  anisotropic reflections (no real coin design reproduced; no portrait);
- stack coin edge: cylinder-shaded plain edge with bevel highlight and per-coin copper variation;
- cash: bundles of generic, invented notes (guilloche field, oval medallion, frame) with visible bill edges and a
  paper band, built into a lit pyramid. The pile is schematic: it is labelled by value, not by bundle count."""
import functools
import math

import cv2
import numpy as np

from kit import gfx as G, typo as Ty

CU = np.array((204, 128, 70), np.float32)


def _noise(h, w, seed, cell):
    rng = np.random.default_rng(seed)
    n = rng.random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


@functools.lru_cache(2)
def cent_face(R=220):
    s = 2 * R + 8
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - s / 2
    r = np.hypot(xx, yy) / R
    ang = np.arctan2(yy, xx)
    n = _noise(s, s, 3, 9) * .6 + _noise(s, s, 8, 40) * .4
    key = np.clip(-(xx * .7 + yy * .7) / R, -1, 1)
    aniso = .5 + .5 * np.cos(2 * ang - 1.1)
    base = (.70 + .22 * key + .16 * aniso + .10 * (n - .5))
    img = CU[None, None, :] * base[..., None]
    # raised rim with bevel, recessed field
    rim = (r > .87) & (r <= 1.0)
    img[rim] = (CU * 1.05)[None, :] + (70 * key[rim])[:, None]
    inner_bevel = (r > .84) & (r <= .87)
    img[inner_bevel] = (CU * .62)[None, :]
    img = np.clip(img, 0, 255)
    out = np.ascontiguousarray(img.astype(np.uint8))
    hi, lo, mid = (250, 200, 146), (112, 58, 26), (182, 108, 54)

    def relief(draw):                                          # light from top-left: shadow, highlight, face
        for dx, dy, col in ((2.5, 2.5, lo), (-1.5, -1.5, hi), (0, 0, mid)):
            draw(dx, dy, col)
    for k in range(60):                                         # bead ring
        a = 2 * math.pi * k / 60
        relief(lambda dx, dy, col, a=a: G.circle(out, (s / 2 + .79 * R * math.cos(a) + dx * .5, s / 2 + .79 * R * math.sin(a) + dy * .5), R * .014, col))
    for side in (-1, 1):                                        # original laurel wreath, two branches
        for k in range(11):
            a = math.pi / 2 + side * (.35 + k * .2)
            rr = .64 * R
            cx_, cy_ = s / 2 + rr * math.cos(a), s / 2 + rr * math.sin(a)
            for off, sc in ((-1, .9), (1, .9)):
                la = a + side * math.pi / 2 + off * .55
                ex, ey = cx_ + R * .05 * math.cos(la), cy_ + R * .05 * math.sin(la)

                def leaf(dx, dy, col, ex=ex, ey=ey, la=la):
                    cv2.ellipse(out, (int(ex + dx), int(ey + dy)), (int(R * .062), int(R * .024)), math.degrees(la), 0, 360, col, -1, cv2.LINE_AA)
                relief(leaf)
    relief(lambda dx, dy, col: Ty.put(out, "1", s / 2 - R * .09 + dx, s / 2 - R * .06 + dy, int(R * .62), 900, col, "mm"))
    relief(lambda dx, dy, col: Ty.put(out, "\u00a2", s / 2 + R * .2 + dx, s / 2 - R * .01 + dy, int(R * .36), 900, col, "mm"))
    relief(lambda dx, dy, col: Ty.put(out, "ONE CENT", s / 2 + dx * .5, s / 2 + R * .4 + dy * .5, int(R * .12), 900, col, "mm"))
    relief(lambda dx, dy, col: Ty.put(out, "805", s / 2 + dx * .5, s / 2 - R * .52 + dy * .5, int(R * .11), 900, col, "mm"))
    # specular streak
    spec = np.clip(1 - np.abs((xx + yy) / R + .55) * 3.2, 0, 1) * (r < .98)
    out = np.clip(out.astype(np.float32) + 46 * spec[..., None], 0, 255).astype(np.uint8)
    a = np.clip((1 - r) * R * 1.4 + .5, 0, 1) * 255
    return np.dstack([out, a.astype(np.uint8)])


def coin_3d(img, cx, cy, R, tilt, edge_px=None):
    """the cent seen at an angle: foreshortened face over its plain edge"""
    face = cent_face()
    sy = max(.06, min(1.0, tilt))
    th = edge_px if edge_px is not None else max(3, R * .13 * (1 - sy) + 3)
    for k in range(int(th), -1, -1):
        shade = .52 + .25 * (k / max(1, th))
        cv2.ellipse(img, (int(cx), int(cy + k)), (int(R), int(R * sy)), 0, 0, 360, tuple(int(c * shade) for c in CU), -1, cv2.LINE_AA)
    sp = cv2.resize(face, (max(2, int(2 * R)), max(2, int(2 * R * sy))), interpolation=cv2.INTER_AREA)
    G.over_center(img, sp, cx, cy)


@functools.lru_cache(64)
def _cyl(w):
    u = np.linspace(-1, 1, max(2, int(w)), dtype=np.float32)
    return (.48 + .5 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .32 * np.exp(-((u + .45) / .16) ** 2))[None, :, None]


def band(img, x0, x1, y0, y1, col, lines=0.0):
    """a cylinder-shaded slab of coin edges; `lines` > 0 adds faint coin seams every `lines` px"""
    Y0, Y1 = int(max(0, math.floor(y0))), int(min(img.shape[0], math.ceil(y1)))
    X0, X1 = int(max(0, x0)), int(min(img.shape[1], x1))
    if Y1 <= Y0 or X1 <= X0:
        return
    cyl = _cyl(int(x1) - int(x0))[:, X0 - int(x0):X1 - int(x0)]
    slab = np.array(col, np.float32)[None, None, :] * cyl
    if lines >= 2.5:
        yy = np.arange(Y0, Y1, dtype=np.float32)[:, None, None]
        seam = 1 - .22 * (np.abs(((yy - y1) % lines)) < 1.0)
        slab = slab * seam
    img[Y0:Y1, X0:X1] = np.clip(slab, 0, 255).astype(np.uint8)


def coin_edge(img, x0, x1, y0, y1, var):
    col = CU * (1 + var)
    band(img, x0, x1, y0, y1, col)
    G.line(img, (x0 + 3, y0 + .6), (x1 - 3, y0 + .6), tuple(int(min(255, c * 1.35)) for c in col), 1)
    G.line(img, (x0 + 3, y1 - .6), (x1 - 3, y1 - .6), tuple(int(c * .45) for c in col), 1)


@functools.lru_cache(2)
def note_top(w=180, h=70):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array((150, 172, 146), np.float32)
    g = .86 + .06 * np.sin(xx * .9 + np.sin(yy * .35) * 3) + .05 * np.sin(yy * 1.3 + np.sin(xx * .2) * 2)
    img = np.clip(base * g[..., None], 0, 255).astype(np.uint8)
    img = np.ascontiguousarray(img)
    G.rrect(img, (4, 4, w - 5, h - 5), 3, (96, 120, 100))
    G.rrect(img, (7, 7, w - 8, h - 8), 3, (170, 190, 160))
    cv2.ellipse(img, (w // 2, h // 2), (24, 20), 0, 0, 360, (118, 140, 116), -1, cv2.LINE_AA)
    cv2.ellipse(img, (w // 2, h // 2), (24, 20), 0, 0, 360, (210, 220, 196), 1, cv2.LINE_AA)
    Ty.put(img, "100", 26, 18, 14, 900, (70, 92, 74), "mm")
    Ty.put(img, "100", w - 26, h - 18, 14, 900, (70, 92, 74), "mm")
    return img


def bundle(img, x, y, w=180, d=44, h=40, mask=None):
    """one bundle in oblique view: top face (note), front face (bill edges), side, paper band"""
    if mask is not None:
        for poly in ([(x + d * .7, y - d * .55), (x + w + d * .7, y - d * .55), (x + w + d * .7, y - d * .55 + h), (x + w, y + h), (x, y + h), (x, y)],):
            cv2.fillPoly(mask, [np.round(np.array(poly) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    top = note_top(w, 70)
    q = np.float32([[x + d * .7, y - d * .55], [x + w + d * .7, y - d * .55], [x + w, y], [x, y]])
    M_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, 70], [0, 70]]), q)
    warped = cv2.warpPerspective(top, M_, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_TRANSPARENT, dst=img.copy())
    mask = np.zeros(img.shape[:2], np.uint8)
    cv2.fillConvexPoly(mask, np.round(q * 16).astype(np.int32), 255, cv2.LINE_AA, 4)
    m = mask[..., None].astype(np.float32) / 255
    img[:] = (warped * m + img * (1 - m)).astype(np.uint8)
    G.poly(img, [(x + w, y), (x + w + d * .7, y - d * .55), (x + w + d * .7, y - d * .55 + h), (x + w, y + h)], (120, 136, 116))
    G.rrect(img, (x, y, x + w, y + h), 0, (226, 230, 214))
    rng = np.random.default_rng(int(x * 7 + y))
    for k in range(1, int(h / 2.2)):                           # individual bill edges
        yy = y + k * 2.2
        c = int(196 + rng.integers(-18, 18))
        G.line(img, (x + rng.uniform(0, 2), yy), (x + w - rng.uniform(0, 2), yy), (c, c + 4, c - 8), 1)
    bx = x + w * .44
    G.rrect(img, (bx, y, bx + w * .14, y + h), 0, (214, 182, 112))
    G.poly(img, [(bx, y), (bx + d * .7, y - d * .55), (bx + w * .14 + d * .7, y - d * .55), (bx + w * .14, y)], (228, 198, 126))


@functools.lru_cache(1)
def cash_pile():
    """a lit pyramid of bundles (schematic: labelled by value, not by count)"""
    W, H = 720, 640
    rgb = np.zeros((H, W, 3), np.uint8)
    mask = np.zeros((H, W), np.uint8)
    rows = [(4, 3), (4, 2), (3, 2), (3, 1), (2, 1), (1, 1)]
    bw, bd, bh = 140, 40, 36
    for li, (n, deep) in enumerate(rows):
        off = (4 - n) * bw / 2
        for j in range(deep - 1, -1, -1):
            for i in range(n):
                x = 30 + off + i * bw + j * bd * .7
                y = 560 - li * bh - j * bd * .55
                bundle(rgb, x, y, bw - 6, bd, bh, mask=mask)
    # warm key light from the top left, soft falloff
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = np.clip(1.15 - .55 * ((xx / W) * .6 + (yy / H) * .8), .65, 1.15)
    rgb = np.clip(rgb * light[..., None], 0, 255).astype(np.uint8)
    return np.dstack([rgb, mask])
