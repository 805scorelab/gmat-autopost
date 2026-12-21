"""Penny v92 environments (original artwork, drawn at true heights against the same ground line):
polished marble plaza (coin to city scale), a layered original skyline with lit windows (tallest tower 300 m),
layered mountain ranges with the tallest peak at Everest's 8,849 m, a cloud deck, atmospheric sky to space, and a
domain-warped procedural planet (original geography, not a map) with clouds, ocean glint and a layered atmosphere."""
import functools
import math

import cv2
import numpy as np

from kit import gfx as G

W, H = 1080, 1920


def _noise(h, w, seed, cells):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for cell, amp in cells:
        g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
        out += amp * cv2.resize(g, ((w // cell + 3) * cell, (h // cell + 3) * cell), interpolation=cv2.INTER_CUBIC)[:h, :w]
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def sky(img, Hm, t):
    """navy editorial sky that thins into space above ~30 km of view"""
    k = float(np.clip((math.log10(Hm) - 3.6) / 1.6, 0, 1))
    top = np.array([24 + (3 - 24) * k, 34 + (5 - 34) * k, 52 + (14 - 52) * k], np.float32)
    bot = np.array([46 + (10 - 46) * k, 66 + (22 - 66) * k, 80 + (48 - 80) * k], np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img[:] = (top * (1 - yy) + bot * yy).astype(np.uint8)
    pool = getattr(sky, "pool", None)
    if pool is None:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        sky.pool = pool = np.exp(-(((X - 540) / 460) ** 2 + ((Y - 980) / 560) ** 2))[..., None] * np.array((56, 42, 24), np.float32)
    img[:] = np.clip(img + pool * (1 - k), 0, 255).astype(np.uint8)
    if k > .15:
        st = getattr(sky, "stars", None)
        if st is None:
            rng = np.random.default_rng(11)
            sky.stars = st = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.5, 1.8), rng.uniform(.3, 1), rng.uniform(0, 6)) for _ in range(300)]
        for x, y, r, b, ph in st:
            tw = .85 + .15 * math.sin(t * 2 + ph)
            G.circle(img, (x, y), r, tuple(int(c * b * tw * (k - .15) / .85) for c in (232, 236, 248)))
    return k


@functools.lru_cache(1)
def _marble():
    n = _noise(512, 1024, 5, ((128, 1), (48, .5), (16, .25), (6, .1)))
    veins = np.abs(np.sin((n * 9 + np.linspace(0, 6, 1024)[None, :]) * math.pi))
    v = np.clip(1 - veins * 6, 0, 1) ** 2
    base = np.array((30, 36, 44), np.float32) * (.85 + .3 * n[..., None])
    return np.clip(base + v[..., None] * np.array((60, 58, 52), np.float32), 0, 255).astype(np.uint8)


def plaza(img, gy, ppm, fade):
    """polished marble ground (texture tiles at 0.8 m), with a soft horizon line"""
    if fade <= 0 or gy >= H:
        return
    y0 = int(gy)
    rows = H - y0
    tex = _marble()
    tile_px = max(2.0, .8 * ppm)
    yy = np.arange(rows, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :] - 540
    depth = 1 + yy / 60                                        # a gently receding floor
    u = ((xx / depth) / tile_px * 256) % 1024
    v = ((60 * 40 / (yy + 12)) / tile_px * 64) % 512
    g = cv2.remap(tex, np.broadcast_to(u, (rows, W)).astype(np.float32), np.broadcast_to(v, (rows, W)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    shade = (1 - .55 * np.clip(yy / 700, 0, 1))[..., None]
    g = (g * shade).astype(np.float32)
    img[y0:] = (img[y0:] * (1 - fade) + g * fade).astype(np.uint8)
    img[y0:y0 + 2] = (img[y0:y0 + 2] * .4 + np.array((120, 140, 140)) * .6).astype(np.uint8)


@functools.lru_cache(1)
def _skyline():
    """original skyline as (x_rel, width_m, height_m, kind, depth) in metres around the stacks"""
    rng = np.random.default_rng(42)
    out = []
    x = -900
    while x < 900:
        w = rng.uniform(28, 70)
        hgt = rng.uniform(40, 190)
        out.append((x, w, hgt, int(rng.integers(0, 3)), float(rng.uniform(.35, 1))))
        x += w + rng.uniform(4, 22)
    out.append((180, 60, 300.0, 3, 1.0))                     # the 300 m tower (reference)
    return sorted(out, key=lambda b: b[4])


def skyline(img, gy, ppm, fade):
    if fade <= 0:
        return None
    if fade < .999:
        lay = img.copy()
        r = skyline(lay, gy, ppm, 1.0)
        img[:] = (lay * fade + img * (1 - fade)).astype(np.uint8)
        return r
    ref = None
    for x, w, hgt, kind, depth in _skyline():
        sx = 540 + x * ppm * .55
        sw, sh = w * ppm * .55, hgt * ppm
        if sx + sw < -20 or sx > W + 20 or sh < 2:
            continue
        haze = .45 + .55 * depth
        body = tuple(int(c * haze * fade + (1 - fade) * 0) for c in (34, 44, 62))
        top = gy - sh
        G.rrect(img, (sx, top, sx + sw, gy), 0, body)
        if kind == 1:                                          # setback crown
            G.rrect(img, (sx + sw * .2, top - sh * .08, sx + sw * .8, top), 0, body)
        if kind == 3:                                          # spire tower
            G.poly(img, [(sx + sw * .35, top), (sx + sw * .5, top - sh * .12), (sx + sw * .65, top)], body)
            ref = (sx + sw / 2, top - sh * .12)
        if sh > 30 and sw > 6:                                 # window grid
            rows = int(sh / max(3.5, 3.4 * ppm))
            cols = max(2, int(sw / max(3, 3.2 * ppm * .55)))
            step_y = sh / max(rows, 1)
            if rows < 90 and cols < 40:
                lit = np.random.default_rng(int(x) + 1000).random((rows, cols)) < .38
                for r in range(rows):
                    for c in range(cols):
                        if lit[r, c]:
                            wx = sx + sw * (c + .3) / cols
                            wy = gy - (r + .6) * step_y
                            G.rrect(img, (wx, wy, wx + sw / cols * .4, wy + step_y * .35), 0,
                                    tuple(int(v * haze * fade) for v in (236, 196, 120)))
    return ref


@functools.lru_cache(1)
def _ranges():
    out = []
    for i, (hmax, seed, depth, xoff) in enumerate(((4200, 1, .35, -.2), (6100, 2, .55, .3), (8848.86, 3, 1.0, .18))):
        n = _noise(1, 2048, seed, ((256, 1), (96, .45), (32, .2), (8, .08)))[0]
        out.append((hmax, n, depth, xoff))
    return out


def mountains(img, gy, ppm, fade):
    if fade <= 0:
        return None
    if fade < .999:
        lay = img.copy()
        r = mountains(lay, gy, ppm, 1.0)
        img[:] = (lay * fade + img * (1 - fade)).astype(np.uint8)
        return r
    peak = None
    for hmax, n, depth, xoff in _ranges():
        span_m = 160_000.0
        xs = np.arange(0, W + 8, 8, dtype=np.float32)
        u = ((xs - 540) / ppm / span_m + .5 + xoff) * (len(n) - 1)
        prof = np.interp(u, np.arange(len(n)), n)
        if hmax > 8000:                                        # the tallest range peaks at Everest's height
            prof = prof / prof.max()
        hgt = hmax * prof ** 1.6
        ys = gy - hgt * ppm
        pts = [(0, gy)] + list(zip(xs, ys)) + [(W, gy)]
        haze = .35 + .65 * depth
        G.poly(img, pts, tuple(int(c * haze * fade) for c in (54, 66, 86)))
        snow = [(x, y) for x, y, hh in zip(xs, ys, hgt) if hh > hmax * .72]
        for x, y in snow:
            G.line(img, (x - 4, y + 2), (x + 4, y + 2), tuple(int(c * haze * fade) for c in (220, 228, 238)), 3)
        if hmax > 8000:
            i = int(np.argmax(hgt))
            peak = (float(xs[i]), float(ys[i]))
    return peak


@functools.lru_cache(1)
def _cloud_strip():
    """a soft cumulus row: 4096 x 256 RGBA, built from blurred ellipses (original)"""
    rng = np.random.default_rng(9)
    a = np.zeros((256, 4096), np.float32)
    for _ in range(420):
        x, y = rng.uniform(0, 4096), rng.uniform(120, 190)
        rx, ry = rng.uniform(30, 120), rng.uniform(18, 60)
        cv2.ellipse(a, (int(x), int(y)), (int(rx), int(ry)), 0, 0, 360, float(rng.uniform(.5, 1)), -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(np.clip(a, 0, 1), (0, 0), 6)
    shade = np.linspace(1.0, .72, 256, dtype=np.float32)[:, None]
    rgb = np.dstack([236 * shade, 240 * shade, 246 * shade])
    return rgb, a


def clouds(img, gy, ppm, fade, t):
    """a cumulus deck around 2-3 km; seen edge-on, it scales with the camera like everything else"""
    if fade <= 0:
        return
    rgb, a = _cloud_strip()
    h_px = max(4, int(1600 * ppm))                            # the deck is ~1.6 km thick
    if h_px > 900:
        return
    y_base = gy - 1500 * ppm
    w_px = int(np.clip(60000 * ppm, 400, 6000))
    off = int((t * 25) % 4096)
    src_a = np.roll(a, -off, 1)
    src_c = np.roll(rgb, -off, 1)
    sa = cv2.resize(src_a, (w_px, h_px), interpolation=cv2.INTER_AREA)
    sc = cv2.resize(src_c, (w_px, h_px), interpolation=cv2.INTER_AREA)
    x0 = 540 - w_px // 2
    y0 = int(y_base - h_px)
    X0, X1, Y0, Y1 = max(0, x0), min(W, x0 + w_px), max(0, y0), min(H, y0 + h_px)
    if X1 <= X0 or Y1 <= Y0:
        return
    aa = sa[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * fade * .9
    cc = sc[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    img[Y0:Y1, X0:X1] = (img[Y0:Y1, X0:X1] * (1 - aa) + cc * aa).astype(np.uint8)


def terrain(img, gy, ppm, fade):
    """the ground beyond the city: dark land under haze (replaces the marble once the view is kilometres wide)"""
    if fade <= 0 or gy >= H:
        return
    y0 = int(gy)
    yy = np.linspace(0, 1, H - y0, dtype=np.float32)[:, None, None]
    g = np.array((24, 40, 38), np.float32) * (1 - .5 * yy) + np.array((60, 80, 96), np.float32) * np.exp(-yy * 18) * .6
    img[y0:] = (img[y0:] * (1 - fade) + g * fade).astype(np.uint8)


@functools.lru_cache(1)
def _planet_tex():
    h, w = 1024, 2048
    rng = np.random.default_rng(805)
    n = _noise(h, w, 805, ((256, 1), (110, .5), (44, .25), (16, .12), (6, .06)))
    wx = _noise(h, w, 7, ((180, 1), (60, .4))) - .5
    wy = _noise(h, w, 8, ((180, 1), (60, .4))) - .5
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    n = cv2.remap(n, (X + wx * 160) % w, np.clip(Y + wy * 80, 0, h - 1), cv2.INTER_LINEAR)   # domain warp: natural coasts
    sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)
    landk = sm(.53, .56, n)[..., None]
    hi = sm(.62, .8, n)[..., None]
    ocean = np.array((16, 48, 92), np.float32) * (.75 + .5 * sm(.35, .55, n))[..., None]
    land = np.array((58, 96, 56), np.float32) * (1 - hi) + np.array((150, 128, 88), np.float32) * hi
    tex = ocean * (1 - landk) + land * landk
    c = _noise(h, w, 31, ((90, 1), (30, .5), (10, .2)))
    c = cv2.GaussianBlur(c, (0, 0), 4, sigmaY=1.5)
    ck = sm(.58, .8, c)[..., None] * .6
    return (tex * (1 - ck) + np.array((238, 242, 248), np.float32) * ck), landk[..., 0]


def planet(img, cx, cy, Rp, t, alpha=1.0):
    y0 = int(max(0, cy - Rp * 1.06))
    if y0 >= H or alpha <= 0:
        return
    ys = np.arange(y0, H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    dx, dy = (xs - cx) / Rp, (ys - cy) / Rp
    rr = dx * dx + dy * dy
    inside = rr < 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    lat = np.arcsin(np.clip(dx * .6, -1, 1))
    lon = np.arctan2(-dy, z) + t * .05
    tex, landk = _planet_tex()
    u = ((lon / (2 * math.pi)) + .5) % 1 * (tex.shape[1] - 1)
    v = (.5 - lat / math.pi) * (tex.shape[0] - 1)
    U = np.broadcast_to(u, rr.shape).astype(np.float32)
    V = np.broadcast_to(v, rr.shape).astype(np.float32)
    col = cv2.remap(tex.astype(np.float32), U, V, cv2.INTER_LINEAR)
    lk = cv2.remap(landk.astype(np.float32), U, V, cv2.INTER_LINEAR)
    L = np.array([-.5, .62, .6])
    L /= np.linalg.norm(L)
    nd = np.clip(dx * L[0] - dy * L[1] + z * L[2], 0, 1)
    shade = (.07 + .98 * nd)[..., None]
    # ocean glint
    Hv = L + np.array([0, 0, 1.0])
    Hv /= np.linalg.norm(Hv)
    spec = np.clip(dx * Hv[0] - dy * Hv[1] + z * Hv[2], 0, 1) ** 60 * (1 - lk) * 180
    rim = np.clip(1 - z, 0, 1) ** 3
    atm = np.array((80, 150, 236), np.float32)
    surf = col * shade * (1 - .4 * rim[..., None]) + atm * rim[..., None] * (.1 + .5 * nd[..., None]) + spec[..., None]
    out = img[y0:].astype(np.float32)
    rr_s = np.sqrt(rr)
    halo1 = np.clip(1 - (rr_s - 1) / .02, 0, 1) * (rr_s >= 1)
    halo2 = np.clip(1 - (rr_s - 1) / .07, 0, 1) * (rr_s >= 1)
    light = np.clip(dx * L[0] - dy * L[1] + .35, 0, 1)
    a = inside[..., None] * alpha
    out = out * (1 - a) + surf * a
    out += (atm * (halo1 * .9 + halo2 * .35)[..., None] * light[..., None]) * alpha
    img[y0:] = np.clip(out, 0, 255).astype(np.uint8)
