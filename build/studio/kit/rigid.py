"""Rigid-object transfers (805 Score Lab benchmark, penny v103).

When many rigid things (coins, tiles, blocks) reorganise into a new structure, never morph them into a flexible tube.
Move them in hierarchical groups: neighbouring objects gather into a small rigid unit (a roll of coins), the unit
travels on a curved path while it rotates into alignment, and docks exactly where its share of the new structure
begins. The new structure grows only by docked units, so the represented quantity is conserved frame by frame.

group_by_band(): partition objects leaving outer-first into bands (by radius) and then angular sectors, so each group
is a compact patch of neighbours and the remaining shape stays whole (it shrinks from its rim, no holes).
"""
import math

import cv2
import numpy as np


def group_by_band(x, y, cx, cy, size, band_groups):
    """indices of objects grouped into compact patches; groups ordered outer band first, clockwise from `start`"""
    r = np.hypot(x - cx, y - cy)
    order = np.argsort(-r, kind="stable")
    per_band = size * band_groups
    groups = []
    for b0 in range(0, len(order), per_band):
        band = order[b0:b0 + per_band]
        ang = np.arctan2(-(y[band] - cy), x[band] - cx)
        band = band[np.argsort(-((ang + math.pi * .5) % (2 * math.pi)), kind="stable")]   # sweep from 12 o'clock
        for g0 in range(0, len(band), size):
            groups.append(band[g0:g0 + size])
    return groups


def bezier2(p0, p1, p2, q):
    a, b, c = (1 - q) ** 2, 2 * (1 - q) * q, q * q
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


def rotated(rgb, alpha, deg):
    """rigid rotation of an RGB float sprite + alpha (H, W, 1) about its centre, canvas expanded"""
    h, w = alpha.shape[:2]
    c, s_ = abs(math.cos(math.radians(deg))), abs(math.sin(math.radians(deg)))
    W2, H2 = int(math.ceil(w * c + h * s_)) + 2, int(math.ceil(w * s_ + h * c)) + 2
    Mx = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    Mx[0, 2] += (W2 - w) / 2
    Mx[1, 2] += (H2 - h) / 2
    r2 = cv2.warpAffine(rgb.astype(np.float32), Mx, (W2, H2), flags=cv2.INTER_LINEAR)
    a2 = cv2.warpAffine(alpha[..., 0].astype(np.float32), Mx, (W2, H2), flags=cv2.INTER_LINEAR)
    return r2, a2[..., None]


def blit(img, rgb, alpha, x, y, a=1.0):
    """composite a float RGB sprite centred at (x, y)"""
    H, W = img.shape[:2]
    h, w = alpha.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    aa = alpha[ya - y0:yb - y0, xa - x0:xb - x0] * a
    roi = img[ya:yb, xa:xb].astype(np.float32)
    img[ya:yb, xa:xb] = (roi + (rgb[ya - y0:yb - y0, xa - x0:xb - x0] - roi) * aa).astype(np.uint8)
