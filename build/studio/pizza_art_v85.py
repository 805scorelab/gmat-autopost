"""Pizza illustration assets for v85: three art directions of one design system.
A Neapolitan: puffed leopard-spotted cornicione, sauce lakes, torn mozzarella pools, large veined basil.
B Pepperoni: golden puffed rim, a continuous melted layer with browned blisters, cupped pepperoni with rendered fat.
C Garden: mushrooms, olives, basil on a lighter cheese layer.
Every pizza is built from shaped layers: crust contour, sauce, cheese, toppings, each with its own shading."""
import functools
import math

import cv2
import numpy as np

from kit import gfx as G


def _angnoise(ang, seed, ks=range(4, 13), amp=1.0):
    rng = np.random.default_rng(seed)
    out = np.zeros_like(ang)
    for k in ks:
        out += np.sin(k * ang + rng.uniform(0, 6.28)) / k
    return out * amp


@functools.lru_cache(8)
def pizza(R, style="B", seed=1):
    R = int(R)
    pad = int(R * .14)
    n = 2 * R + 2 * pad
    c = n / 2
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = xx - c, yy - c
    d = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    r_out = R * (1 + .02 * _angnoise(ang, seed))
    r_in = R * .82 * (1 + .03 * _angnoise(ang, seed + 1, range(3, 9)))
    low = cv2.resize(rng.random((16, 16)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    mid = cv2.resize(rng.random((48, 48)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    fine = cv2.resize(rng.random((140, 140)).astype(np.float32), (n, n), interpolation=cv2.INTER_LINEAR)
    col = np.zeros((n, n, 3), np.float32)
    # crust: a puffed rim lit from the upper left
    t = np.clip((d - r_in) / np.maximum(r_out - r_in, 1), 0, 1)
    puff = np.clip(np.sin(np.pi * t), 0, 1) ** .6
    light = np.cos(ang - math.radians(-130))
    slope = -np.cos(np.pi * t)
    shade = .78 + .3 * puff + .18 * slope * light
    top_c = np.array({"A": (240, 196, 122), "B": (236, 180, 100), "C": (242, 204, 140)}[style], np.float32)
    edge_c = np.array((178, 110, 52), np.float32)
    crust = top_c * puff[..., None] + edge_c * (1 - puff[..., None])
    crust *= (shade * (0.92 + .12 * mid))[..., None]
    if style == "A":                                         # leopard spots on the cornicione
        spots = (fine > .86) & (t > .25) & (t < .9)
        crust[spots] = crust[spots] * .38
        big = (cv2.GaussianBlur(fine, (0, 0), 2) > .66) & (t > .3)
        crust[big] = crust[big] * .62
    flour = (fine > .93) & (t > .5)
    crust[flour] = crust[flour] * .7 + 255 * .3
    col[:] = crust
    # under-rim shadow onto the sauce
    inner = d < r_in
    rim_sh = np.clip(1 - (r_in - d) / (R * .05), 0, 1) * inner
    # sauce
    sauce = np.array((184, 44, 26), np.float32) * (.82 + .28 * low[..., None]) + np.array((26, 4, 0), np.float32) * mid[..., None]
    col[inner] = sauce[inner]
    # cheese
    if style == "A":
        pools = cv2.GaussianBlur(mid * .7 + low * .3, (0, 0), 5)
        cm = np.clip((pools - .46) * 16, 0, 1) * (d < r_in * .95)
    elif style == "B":
        edge = r_in * (.9 + .05 * _angnoise(ang, seed + 7, range(6, 16)))
        cm = np.clip((edge - d) / 3, 0, 1)
    else:
        pools = cv2.GaussianBlur(mid * .6 + low * .4, (0, 0), 4)
        cm = np.clip((pools - .36) * 12, 0, 1) * (d < r_in * .94)
    dist = cv2.distanceTransform((cm > .5).astype(np.uint8), cv2.DIST_L2, 5)
    dome = np.clip(dist / (R * .06), 0, 1)
    cheese_c = np.array({"A": (250, 236, 196), "B": (248, 212, 118), "C": (250, 226, 160)}[style], np.float32)
    cheese = cheese_c * (.9 + .1 * dome[..., None]) * (.96 + .06 * fine[..., None])
    if style == "B":
        blist = cv2.GaussianBlur(fine, (0, 0), 1.6)
        b = np.clip((blist - .62) * 8, 0, 1)[..., None]
        cheese = cheese * (1 - .45 * b) + np.array((196, 120, 50), np.float32) * .45 * b
    col = col * (1 - cm[..., None]) + cheese * cm[..., None]
    col *= (1 - .45 * rim_sh)[..., None]
    img = np.clip(col, 0, 255).astype(np.uint8)

    def place(k, rmin, rmax, min_d):
        pts = []
        for _ in range(4000):
            a, r = rng.uniform(0, 6.28), math.sqrt(rng.uniform(rmin ** 2, rmax ** 2))
            p = (c + r * math.cos(a), c + r * math.sin(a))
            if all(math.dist(p, q) > min_d for q in pts):
                pts.append(p)
            if len(pts) >= k:
                break
        return pts
    sh = np.zeros((n, n), np.uint8)
    if style == "B":                                         # cupped pepperoni with rendered fat
        pr = R * .115
        cups = place(15, 0, R * .66, pr * 2.05)
        for (x, y) in cups:
            cv2.circle(sh, (int(x + pr * .18), int(y + pr * .22)), int(pr * 1.02), 255, -1, cv2.LINE_AA)
        shf = cv2.GaussianBlur(sh, (0, 0), pr * .12).astype(np.float32)[..., None] / 255
        img = (img * (1 - .35 * shf)).astype(np.uint8)
        for (x, y) in cups:
            G.circle(img, (x, y), pr, (150, 34, 26))
            G.circle(img, (x, y), pr * .86, (186, 52, 36))
            G.circle(img, (x - pr * .12, y - pr * .12), pr * .62, (200, 66, 44))
            G.circle(img, (x + pr * .15, y + pr * .15), pr * .55, (164, 40, 30))
            G.ellipse_arc(img, (x, y), (pr * .7, pr * .7), 0, 200, 260, (250, 190, 150), 3)
            for _ in range(6):
                a, rr = rng.uniform(0, 6.28), rng.uniform(0, pr * .7)
                G.circle(img, (x + rr * math.cos(a), y + rr * math.sin(a)), rng.uniform(1.2, 2.6), (236, 150, 120))
        for _ in range(int(R * .5)):                         # oregano flecks
            a, rr = rng.uniform(0, 6.28), rng.uniform(0, R * .78)
            G.circle(img, (c + rr * math.cos(a), c + rr * math.sin(a)), 1.4, (70, 96, 40))
    if style in ("A", "C"):                                  # basil with veins and gloss
        for (x, y) in place(6 if style == "A" else 4, R * .1, R * .62, R * .3):
            ang_ = rng.uniform(0, 180)
            a, b = int(R * .15), int(R * .075)
            cv2.ellipse(img, (int(x + 4), int(y + 5)), (a, b), ang_, 0, 360, (90, 40, 20), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(x), int(y)), (a, b), ang_, 0, 360, (28, 112, 56), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(x - 2), int(y - 2)), (int(a * .8), int(b * .55)), ang_, 180, 360, (60, 150, 80), -1, cv2.LINE_AA)
            ca, sa = math.cos(math.radians(ang_)), math.sin(math.radians(ang_))
            G.line(img, (x - ca * a * .9, y - sa * a * .9), (x + ca * a * .9, y + sa * a * .9), (140, 200, 140), 2)
            for k in (-.5, 0, .5):
                px, py = x + ca * a * k, y + sa * a * k
                G.line(img, (px, py), (px + (ca * .3 - sa * .6) * b * 1.2, py + (sa * .3 + ca * .6) * b * 1.2), (110, 176, 110), 1)
    if style == "C":                                         # mushrooms and olives
        for (x, y) in place(8, R * .1, R * .66, R * .2):
            a_ = rng.uniform(0, 180)
            cv2.ellipse(img, (int(x), int(y)), (int(R * .1), int(R * .07)), a_, 180, 360, (214, 196, 160), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(x), int(y)), (int(R * .1), int(R * .07)), a_, 180, 360, (130, 96, 60), 3, cv2.LINE_AA)
        for (x, y) in place(10, R * .1, R * .7, R * .16):
            G.circle(img, (x, y), R * .045, (30, 26, 28))
            G.circle(img, (x, y), R * .018, (180, 40, 30))
    # oil sheen
    sheen = np.zeros_like(img)
    for _ in range(int(R * .12)):
        a, rr = rng.uniform(0, 6.28), rng.uniform(0, R * .74)
        x, y = c + rr * math.cos(a), c + rr * math.sin(a)
        cv2.ellipse(sheen, (int(x), int(y)), (int(rng.uniform(3, 7)), 2), float(rng.uniform(0, 180)), 0, 360, (90, 80, 60), -1, cv2.LINE_AA)
    img = cv2.add(img, cv2.GaussianBlur(sheen, (0, 0), 1.2))
    alpha = np.clip(r_out - d + .5, 0, 1) * 255
    return np.dstack([img, alpha]).astype(np.uint8)


@functools.lru_cache(2)
def board(RB):
    """a round walnut board with a bevelled edge and 18 engraved slice guides (RGBA)"""
    RB = int(RB)
    n = 2 * RB + 80
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    warp = cv2.resize(rng.random((6, 6)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    grain = np.sin((xx * .8 + warp * 140) / 6.5) * .5 + np.sin((xx * .3 + warp * 60) / 21) * .5
    d = np.hypot(xx - n / 2, yy - n / 2)
    top = d < RB + 18
    col = np.array((132, 88, 52), np.float32) * (0.86 + 0.1 * grain[..., None])
    col *= (1.1 - .22 * (d / (RB + 20)) ** 2)[..., None]
    bevel = np.clip((d - RB - 10) / 8, 0, 1)
    col *= (1 - .3 * bevel[..., None])
    side = (np.hypot(xx - n / 2, yy - n / 2 - 14) < RB + 18) & ~top
    img = np.zeros((n, n, 4), np.uint8)
    img[..., :3] = np.clip(col, 0, 255)
    img[side, :3] = (70, 44, 24)
    a = np.clip(RB + 18 - d + .5, 0, 1)
    a2 = np.clip(RB + 18 - np.hypot(xx - n / 2, yy - n / 2 - 14) + .5, 0, 1)
    img[..., 3] = (np.maximum(a, a2) * 255).astype(np.uint8)
    rgb = np.ascontiguousarray(img[..., :3])
    for i in range(18):
        an = math.radians(-90 + 20 * i)
        p1 = (n / 2 + RB * math.cos(an), n / 2 + RB * math.sin(an))
        G.line(rgb, (n / 2 + 1, n / 2 + 1), (p1[0] + 1, p1[1] + 1), (170, 124, 82), 2)
        G.line(rgb, (n / 2, n / 2), p1, (78, 50, 28), 2)
    G.circle(rgb, (n / 2, n / 2), RB, (78, 50, 28), 2)
    img[..., :3] = rgb
    return img


def cutter(img, x, y, rot_deg, r=44):
    """a pizza wheel: bevelled steel disc with four vents that turn as it rolls, rivet hub, guard, ivory handle"""
    a = math.radians(-35)
    hx, hy = x + 150 * math.cos(a), y + 150 * math.sin(a)
    G.line(img, (x + 6, y + 10), (hx + 6, hy + 10), (6, 18, 14), 30)
    G.line(img, (x, y), (x + 60 * math.cos(a), y + 60 * math.sin(a)), (150, 156, 158), 14)
    G.line(img, (x + 55 * math.cos(a), y + 55 * math.sin(a)), (hx, hy), (238, 232, 214), 26)
    G.line(img, (x + 55 * math.cos(a), y + 55 * math.sin(a)), (x + 72 * math.cos(a), y + 72 * math.sin(a)), (1, 119, 77), 28)
    G.circle(img, (x + 6, y + 8), r, (6, 18, 14))
    G.circle(img, (x, y), r, (150, 158, 162))
    G.circle(img, (x, y), r - 4, (214, 220, 224))
    G.circle(img, (x - 4, y - 4), r * .7, (232, 238, 240))
    for k in range(4):
        an = math.radians(rot_deg + 90 * k)
        G.circle(img, (x + r * .5 * math.cos(an), y + r * .5 * math.sin(an)), r * .12, (120, 128, 132))
    G.circle(img, (x, y), r * .22, (110, 118, 122))
    G.circle(img, (x - 2, y - 2), r * .09, (240, 244, 246))
