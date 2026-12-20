"""Area-preserving polar deformation of a circular sector (V8.5 pizza correction, reusable).
A point at polar coordinates (r, phi) measured from a sector's apex and start edge maps to (s * r, phi / s^2).
The area element r dr dphi scales by s * s / s^2 = 1, so area is preserved exactly at every s. At s = 1.5 a
45-degree sector of radius 6 becomes a 20-degree sector of radius 9."""
import math

import cv2
import numpy as np


def sector_warp(dst, src, src_c, src_a0, span, r_src, s, apex, dst_a0, alpha=1.0):
    """draw the source sector (start angle src_a0, angular width span, radius r_src, centre src_c in src) onto dst
    with radial scale s and angular scale 1/s^2, apex at `apex`, start edge at dst_a0 (radians). src is RGBA."""
    R = r_src * s
    span_d = span / (s * s)
    angs = np.linspace(dst_a0, dst_a0 + span_d, 24)
    pts = np.vstack([[apex], np.stack([apex[0] + R * np.cos(angs), apex[1] + R * np.sin(angs)], 1)])
    x0, y0 = np.floor(pts.min(0)).astype(int) - 2
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 3
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(dst.shape[1], x1), min(dst.shape[0], y1)
    if x0 >= x1 or y0 >= y1:
        return None
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - apex[0], yy - apex[1]
    Rr = np.sqrt(dx * dx + dy * dy)
    Ph = (np.arctan2(dy, dx) - dst_a0) % (2 * math.pi)
    r0 = Rr / s
    ph0 = Ph * s * s
    inside = (ph0 >= 0) & (ph0 <= span) & (r0 <= r_src)
    mx = (src_c[0] + r0 * np.cos(src_a0 + ph0)).astype(np.float32)
    my = (src_c[1] + r0 * np.sin(src_a0 + ph0)).astype(np.float32)
    samp = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    # soft edges: distance to the sector's straight edges (px) and to the arc
    e1 = Rr * np.sin(np.clip(Ph, 0, math.pi / 2))
    e2 = Rr * np.sin(np.clip(span_d - Ph, 0, math.pi / 2))
    edge = np.clip(np.minimum(np.minimum(e1, e2) + .5, 1), 0, 1) * inside
    a = samp[..., 3].astype(np.float32) / 255 * edge * alpha
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (samp[..., :3] * a[..., None] + roi * (1 - a[..., None])).astype(np.uint8)
    return (x0, y0, x1, y1)


def warp_point(p_r, p_phi, s, apex, dst_a0):
    """where a source point (r, phi) lands after the warp at scale s (for drawing grids and labels)"""
    r, ph = p_r * s, p_phi / (s * s)
    return apex[0] + r * math.cos(dst_a0 + ph), apex[1] + r * math.sin(dst_a0 + ph)
