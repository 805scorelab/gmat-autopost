"""Frames are RGB uint8 numpy arrays (H, W, 3). Geometry is OpenCV anti-aliased with 4-bit sub-pixel precision;
materials are lit once and cached as RGBA sprites; glows are blurred at quarter size."""
import functools
import math

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
SH = 4
SC = 1 << SH


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


IVORY, PAPER, FOREST, NIGHT, MINT, DEEP = rgb("F4F1E6"), rgb("F6F8F4"), rgb("013923"), rgb("021A11"), rgb("BFFBD1"), rgb("01774D")
INK, TRAP, AMBER = rgb("06142B"), rgb("E5484D"), rgb("F2C14E")


def _p(x, y):
    return int(round(x * SC)), int(round(y * SC))


def _pts(pts):
    return [np.round(np.asarray(pts, np.float64) * SC).astype(np.int32)]


def line(img, p0, p1, col, w=2.0):
    cv2.line(img, _p(*p0), _p(*p1), col, max(1, int(round(w))), cv2.LINE_AA, SH)


def polyline(img, pts, col, w=2.0, closed=False):
    if len(pts) > 1:
        cv2.polylines(img, _pts(pts), closed, col, max(1, int(round(w))), cv2.LINE_AA, SH)


def poly(img, pts, col):
    cv2.fillPoly(img, _pts(pts), col, cv2.LINE_AA, SH)


def circle(img, c, r, col, w=-1):
    cv2.circle(img, _p(*c), max(1, int(round(r * SC))), col, -1 if w < 0 else max(1, int(round(w))), cv2.LINE_AA, SH)


def ellipse_arc(img, c, axes, ang, a0, a1, col, w=2.0):
    """arc of an ellipse (degrees), anti-aliased polyline"""
    ts = np.radians(np.linspace(a0, a1, max(8, int(abs(a1 - a0)))))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    x = axes[0] * np.cos(ts)
    y = axes[1] * np.sin(ts)
    polyline(img, np.stack([c[0] + x * ca - y * sa, c[1] + x * sa + y * ca], 1), col, w)


def dashed(img, p0, p1, col, w=3, dash=18, gap=12, k=1.0):
    """dashed segment drawn up to fraction k (a tracing pen)"""
    L = math.dist(p0, p1)
    if L < 1:
        return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s, end = 0.0, L * k
    while s < end:
        e = min(s + dash, end)
        line(img, (p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e), col, w)
        s += dash + gap


def rrect(img, box, r, col):
    x0, y0, x1, y1 = box
    r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    n = 8
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for j in range(n + 1):
            a = math.radians(a0 + 90 * j / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(img, pts, col)


# ----------------------------------------------------------------------------------------------- compositing
def over(img, sprite, x, y, alpha=1.0):
    """alpha-composite an RGBA sprite with its top-left at (x, y); clipped to the frame"""
    if alpha <= 0.003:
        return
    h, w = sprite.shape[:2]
    x, y = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if X0 >= X1 or Y0 >= Y1:
        return
    s = sprite[Y0 - y:Y1 - y, X0 - x:X1 - x]
    a = s[..., 3:4].astype(np.uint16)
    if alpha < 1:
        a = (a * int(alpha * 256)) >> 8
    roi = img[Y0:Y1, X0:X1].astype(np.uint16)
    img[Y0:Y1, X0:X1] = ((s[..., :3].astype(np.uint16) * a + roi * (255 - a)) // 255).astype(np.uint8)


def over_center(img, sprite, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if scale != 1.0 or rot:
        sprite = transform(sprite, scale, rot)
    h, w = sprite.shape[:2]
    over(img, sprite, cx - w / 2, cy - h / 2, alpha)


def transform(sprite, scale=1.0, rot=0.0):
    h, w = sprite.shape[:2]
    if rot:
        d = int(math.ceil(math.hypot(w, h) * scale)) + 2
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        M[0, 2] += d / 2 - w / 2
        M[1, 2] += d / 2 - h / 2
        return cv2.warpAffine(sprite, M, (d, d), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    return cv2.resize(sprite, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)


def mix(img, other, k):
    """crossfade toward another frame"""
    if k <= 0:
        return img
    if k >= 1:
        return other.copy()
    return cv2.addWeighted(img, 1 - k, other, k, 0)


def glow(img, light, sigma=18, gain=1.0):
    """add a bloom of `light` (RGB on black) onto img; blur at quarter size"""
    small = cv2.resize(light, (light.shape[1] // 4, light.shape[0] // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(1, sigma / 4))
    big = cv2.resize(small, (light.shape[1], light.shape[0]), interpolation=cv2.INTER_LINEAR)
    if gain != 1.0:
        big = cv2.convertScaleAbs(big, alpha=gain)
    cv2.add(img, big, dst=img)
    cv2.add(img, light, dst=img)


def shadow(img, cx, cy, rx, ry, strength=0.35, blur=0.5):
    """soft contact shadow (darkens; cached by size)"""
    s = _shadow(int(rx), int(ry), round(blur, 2))
    h, w = s.shape
    x, y = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if X0 >= X1 or Y0 >= Y1:
        return
    m = (s[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32) * (strength / 255.0))[..., None]
    img[Y0:Y1, X0:X1] = (img[Y0:Y1, X0:X1] * (1 - m)).astype(np.uint8)


@functools.lru_cache(64)
def _shadow(rx, ry, blur):
    pad = int(max(rx, ry) * blur) + 4
    m = np.zeros((2 * (ry + pad), 2 * (rx + pad)), np.uint8)
    cv2.ellipse(m, (rx + pad, ry + pad), (rx, ry), 0, 0, 360, 255, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), max(1, pad / 2.5))


# ----------------------------------------------------------------------------------------------- grounds
@functools.lru_cache(16)
def ground(kind, c0, c1, cx=0.5, cy=0.38, grain=5, vignette=0.28, seed=805):
    """cached background: 'radial' (c0 centre -> c1 edge) or 'linear' (c0 top -> c1 bottom), with film grain
    and vignette, computed at quarter size then upscaled (grain added at full size)"""
    w, h = W // 4, H // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if kind == "radial":
        d = np.sqrt(((xx / w - cx) * (w / h)) ** 2 + (yy / h - cy) ** 2) / 0.75
    else:
        d = yy / h
    d = np.clip(d, 0, 1)[..., None]
    g = np.array(c0, np.float32) * (1 - d) + np.array(c1, np.float32) * d
    v = np.sqrt(((xx / w - .5) * 1.1) ** 2 + (yy / h - .5) ** 2)[..., None]
    g *= 1 - vignette * np.clip(v - .25, 0, 1) ** 1.5 * 2
    g = cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    if grain:
        n = np.random.default_rng(seed).normal(0, grain, (H, W, 1)).astype(np.int16)
        g = np.clip(g.astype(np.int16) + n, 0, 255).astype(np.uint8)
    return g


def frame_from(kind, c0, c1, **kw):
    return ground(kind, tuple(c0), tuple(c1), **kw).copy()


# ----------------------------------------------------------------------------------------------- materials
@functools.lru_cache(32)
def sphere(r, base, light=(-0.45, -0.6, 0.66), spec=0.45, shine=28, rim=0.25, rim_col=(191, 251, 209), ambient=0.22):
    """lit sphere sprite (Lambert + Blinn specular + coloured rim), anti-aliased edge; RGBA"""
    pad = 2
    n = 2 * r + 2 * pad
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - n / 2 + .5) / r, (yy - n / 2 + .5) / r
    rr = x * x + y * y
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    L = np.array(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
    Hv = L + np.array([0, 0, 1], np.float32)
    Hv /= np.linalg.norm(Hv)
    sp = np.clip(x * Hv[0] + y * Hv[1] + z * Hv[2], 0, 1) ** shine * spec
    rimv = (1 - z) ** 3 * rim
    b = np.array(base, np.float32)
    col = b * (ambient + (1 - ambient) * lam[..., None]) + 255 * sp[..., None] + np.array(rim_col, np.float32) * rimv[..., None]
    a = np.clip((1 - np.sqrt(rr)) * r + .5, 0, 1)
    out = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
    return out


@functools.lru_cache(64)
def block(w, h, base, bevel=7, radius=10, top_light=0.18, edge_dark=0.35):
    """bevelled rounded block lit from the upper left; RGBA sprite"""
    ss = 3
    m = np.zeros((h * ss, w * ss), np.uint8)
    rrect(m, (0, 0, w * ss - 1, h * ss - 1), radius * ss, 255)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    dist = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    shade = 1 + top_light * (1 - yy / h) - 0.08 * (xx / w)
    bev = np.clip(dist / bevel, 0, 1)
    gx = cv2.Sobel(dist, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(dist, cv2.CV_32F, 0, 1, ksize=3)
    lit = np.clip(-(gx * -0.6 + gy * -0.8) * 0.25, -1, 1) * (1 - bev)     # bevel faces toward / away from light
    shade = shade + lit * 0.45 - edge_dark * (1 - bev) * 0.3
    col = np.array(base, np.float32) * shade[..., None]
    return np.dstack([np.clip(col, 0, 255), m]).astype(np.uint8)


# ----------------------------------------------------------------------------------------------- camera
def camera(img, zoom=1.0, cx=W / 2, cy=H / 2, rot=0.0, fill=(0, 0, 0)):
    """zoom/rotate the finished frame about (cx, cy), keeping that point at the frame centre"""
    if zoom == 1.0 and not rot and cx == W / 2 and cy == H / 2:
        return img
    M = cv2.getRotationMatrix2D((cx, cy), rot, zoom)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def motion_blur(render, t, shutter=0.5 / FPS, n=3):
    """average n sub-frames across the shutter (use only on fast moments: it costs n renders)"""
    acc = None
    for i in range(n):
        f = render(t - shutter / 2 + shutter * i / max(1, n - 1)).astype(np.uint16)
        acc = f if acc is None else acc + f
    return (acc // n).astype(np.uint8)


def sphere_view(img, cx, cy, r, base, light=(-0.45, -0.6, 0.66), spec=0.35, shine=24, rim=0.3,
                rim_col=(191, 251, 209), ambient=0.2, alpha=1.0, lines=0.0, line_col=(191, 251, 209)):
    """a lit sphere of any size drawn in screen space (only the visible part is shaded, at quarter size);
    `lines` > 0 adds a faint latitude graticule (a planet reading) of that strength"""
    x0, y0 = max(0, int(cx - r - 2)), max(0, int(cy - r - 2))
    x1, y1 = min(img.shape[1], int(cx + r + 3)), min(img.shape[0], int(cy + r + 3))
    if x0 >= x1 or y0 >= y1:
        return
    q = 4 if r > 200 else 1
    w, h = max(1, (x1 - x0) // q), max(1, (y1 - y0) // q)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (x0 + (xx + .5) * (x1 - x0) / w - cx) / r
    Y = (y0 + (yy + .5) * (y1 - y0) / h - cy) / r
    z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1))
    L = np.array(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(X * L[0] + Y * L[1] + z * L[2], 0, 1)
    Hv = L + np.array([0, 0, 1], np.float32)
    Hv /= np.linalg.norm(Hv)
    sp = np.clip(X * Hv[0] + Y * Hv[1] + z * Hv[2], 0, 1) ** shine * spec
    col = np.array(base, np.float32) * (ambient + (1 - ambient) * lam[..., None]) + 255 * sp[..., None]
    col += np.array(rim_col, np.float32) * ((1 - z) ** 3 * rim)[..., None]
    if lines > 0:
        lat = np.degrees(np.arcsin(np.clip(-Y, -1, 1)))
        g = np.abs(((lat + 7.5) % 15) - 7.5)
        ln = np.clip(1 - g / 0.6, 0, 1) * lines * z
        col = col * (1 - ln[..., None]) + np.array(line_col, np.float32) * ln[..., None] * 0.6 + col * ln[..., None] * 0.4
    col = cv2.resize(np.clip(col, 0, 255).astype(np.uint8), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    m = disc_mask((y1 - y0, x1 - x0), (cx, cy), r, x0, y0) if r > 120 else None
    if m is None:
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.circle(m, (int(round((cx - x0) * SC)), int(round((cy - y0) * SC))), int(round(r * SC)), 255, -1, cv2.LINE_AA, SH)
    a = (m.astype(np.uint16) * int(alpha * 256) >> 8)[..., None]
    roi = img[y0:y1, x0:x1].astype(np.uint16)
    img[y0:y1, x0:x1] = ((col.astype(np.uint16) * a + roi * (255 - a)) // 255).astype(np.uint8)


def stars(n=140, seed=3):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.6, 2.2), rng.uniform(0, 6.28), rng.uniform(.5, 1.6)) for _ in range(n)]


def draw_stars(img, st, t, col=(244, 241, 230), dim=1.0):
    for x, y, s, ph, sp in st:
        k = (0.55 + 0.45 * math.sin(t * sp * 2 + ph)) * dim
        circle(img, (x, y), s, tuple(int(c * k) for c in col))


def circle_pts(c, r, step=3.0, view=(0, 0, W, H), margin=40):
    """points of a circle of any radius, sampled every `step` px and kept only near the view (OpenCV draws big
    circles as coarse polygons; this does not)"""
    n = max(64, int(2 * math.pi * r / step))
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x, y = c[0] + r * np.cos(a), c[1] + r * np.sin(a)
    x0, y0, x1, y1 = view
    keep = (x > x0 - margin) & (x < x1 + margin) & (y > y0 - margin) & (y < y1 + margin)
    if keep.all():
        return [np.stack([x, y], 1)], True
    if not keep.any():
        return [], False
    idx = np.where(keep)[0]                        # split into contiguous runs (wrap-around aware)
    runs, start = [], idx[0]
    for i, j in zip(idx[:-1], idx[1:]):
        if j != i + 1:
            runs.append((start, i))
            start = j
    runs.append((start, idx[-1]))
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == n - 1:
        runs = [(runs[-1][0], runs[0][1] + n)] + runs[1:-1]
    segs = [np.stack([x[np.arange(s, e + 1) % n], y[np.arange(s, e + 1) % n]], 1) for s, e in runs]
    return segs, False


def ring(img, c, r, col, w=2.0):
    segs, closed = circle_pts(c, r)
    for s in segs:
        polyline(img, s, col, w, closed)


def disc_mask(shape, c, r, ox=0, oy=0):
    """anti-aliased filled circle of any radius as a uint8 mask (region offset ox, oy)"""
    m = np.zeros(shape, np.uint8)
    segs, closed = circle_pts(c, r, view=(ox, oy, ox + shape[1], oy + shape[0]), margin=4 * max(shape))
    if closed:
        poly(m, segs[0] - (ox, oy), 255)
    else:                                            # the arc spans the view: close it far outside the region
        for s in segs:
            poly(m, np.vstack([s, [(c[0], c[1])]]) - (ox, oy), 255)
    return m
