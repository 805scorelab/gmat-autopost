"""Perspective space for graphics (V9.1 capability): a pinhole camera that moves through a scene, projection of
3D points, and textured quads (an RGBA sprite warped onto any projected rectangle)."""
import cv2
import numpy as np

from .gfx import poly


class Cam:
    def __init__(self, x=0.0, y=0.0, z=0.0, f=700.0, cx=540.0, cy=900.0, near=.25):
        self.x, self.y, self.z, self.f, self.cx, self.cy, self.near = x, y, z, f, cx, cy, near

    def p(self, X, Y, Z):
        dz = Z - self.z
        if dz < self.near:
            return None
        return (self.cx + self.f * (X - self.x) / dz, self.cy - self.f * (Y - self.y) / dz)

    def quad(self, pts3):
        out = [self.p(*q) for q in pts3]
        return None if any(o is None for o in out) else np.array(out, np.float32)


def fill(img, q, col):
    if q is not None:
        poly(img, q, col)


def textured(img, sprite, q, alpha=1.0):
    """warp an RGBA sprite onto quad q (tl, tr, br, bl) and composite"""
    if q is None:
        return
    x0, y0 = np.floor(q.min(0)).astype(int)
    x1, y1 = np.ceil(q.max(0)).astype(int) + 1
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(img.shape[1], x1), min(img.shape[0], y1)
    if X0 >= X1 or Y0 >= Y1 or (x1 - x0) * (y1 - y0) > 4e6:
        return
    h, w = sprite.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), (q - (X0, Y0)).astype(np.float32))
    warped = cv2.warpPerspective(sprite, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255 * alpha
    roi = img[Y0:Y1, X0:X1].astype(np.float32)
    img[Y0:Y1, X0:X1] = (warped[..., :3] * a + roi * (1 - a)).astype(np.uint8)
