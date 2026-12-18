"""Studio sample 04 (V5.6 graphics-only protocol): "Lose 50%, gain 50%".

New capabilities over sample 03 (V5.6 sections 3, 6, 9, 10, 11, 14, 15, 17, 19):
- lit_chip(): a procedurally SHADED matte-clay chip (cylindrical side lighting, specular streak, contact occlusion,
  beveled face rim, engraved groove and embossed 805 mark), computed per pixel once and reused;
- typography that acts: the "-50%" leaves the headline and its minus becomes the blade that cuts the pile; the "+50%"
  flies to the pile and becomes the bracket that copies half; at the climax "+$50" grows into "+100%"; at the end the
  x0.5 and x1.5 arrow labels rise and assemble the equation;
- participation without waiting: while "Are you back to even?" is spoken the $100 target outline traces itself
  around the empty space (no buttons, no pause), then the red gap pours in;
- masked text reveals instead of fades; a light sweep runs down the pile when it reaches $100;
- one pile for the whole film; the chip face opens into the climax; the climax pile shrinks into the final chain.
Not queued (the publisher posts only v3 Reels, owner 13 to 14 Dec 2026).

Facts (asserted): 20 x $5 = $100; 50% of 20 = 10; 50% of 10 = 5; 15 chips = $75; $100 - $75 = $25;
10 + 10 = 20 = +100%; 0.5 x 1.5 = 0.75.
Usage: source ~/voice-tools/env.sh && python3 studio/percent_v4.py
"""
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import reel3 as R  # noqa: E402
import sfx3  # noqa: E402
from percent_sample import (PRECISE, CONTROL, NATURAL, prog, lerp, F, ground, shadow, dashed_rect,  # noqa: E402
                            PAPER, FOREST, MINT, INK, DEEP, TRAP, Captions, camera, W, H, FPS)
import percent_v2 as V2  # noqa: E402  (chip click sounds, caption box)
from percent_v2 import LOG, meaning_phrases, wt  # noqa: E402

assert 20 * 5 == 100 and 20 * 0.5 == 10 and 10 * 0.5 == 5 and 15 * 5 == 75 and 100 - 75 == 25
assert 10 + 10 == 20 and 0.5 * 1.5 == 0.75

ID = "studio-sample-04"
CX = 500
CW, CH, TH = 380, 92, 36
BASE = 1195
X_ASYM = CX - CW / 2 - 70
X_MID = CX - CW / 2
OVERSHOOT = lambda k: 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2 if k < 1 else 1.0  # noqa: E731  (back-out)

beats = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="Are you back to even?", show="Are you back to *even?*"),
    R.Beat(say="No. The climb was half of a smaller pile, so you have seventy five dollars.",
           show="*No.* The climb was half of a *smaller pile,* so you have *$75.*"),
    R.Beat(say="After losing half, you need to gain one hundred percent just to get back.",
           show="After losing half, you need to gain *100%* just to get back."),
    R.Beat(say="Percent changes in a row multiply. They do not add.",
           show="Percent changes in a row *multiply.* They do not *add.*"),
]


# =============================================================================================== capability: lit chip
def lit_chip(body, face, edge, ss=3, w=CW, h=CH, th=TH):
    """Matte clay chip shaded per pixel (key light from upper left, front). Returns an RGBA sprite."""
    a, b, T = w * ss / 2, h * ss / 2, th * ss
    Wp, Hp = int(2 * a) + 2 * ss, int(2 * b + T) + 2 * ss
    y, x = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    nx = np.clip((x - a) / a, -1, 1)
    s = np.sqrt(np.maximum(0, 1 - nx * nx))
    face_m = ((x - a) / a) ** 2 + ((y - b) / b) ** 2 <= 1
    side_m = (np.abs((x - a) / a) <= 1) & (y > b) & (y <= b + T + b * s) & ~face_m
    rgb = np.zeros((Hp, Wp, 3), np.float32)
    # side band: cylindrical diffuse + a soft vertical specular streak + contact occlusion top and bottom
    L = np.array([-0.45, 0.82])
    lam = np.clip(nx * L[0] + s * L[1], 0, 1)
    spec = 0.28 * np.exp(-((nx + 0.38) / 0.11) ** 2)
    d = np.clip((y - (b + b * s)) / T, 0, 1)
    ao = (1 - 0.38 * np.exp(-d * 7)) * (1 - 0.22 * np.exp(-(1 - d) * 9))
    band = np.array(body, np.float32)[None, None] * (0.30 + 0.78 * lam)[..., None] * ao[..., None]
    # inlays: twelve clay inserts around the rim, foreshortened with the curve
    ins = np.zeros_like(x, bool)
    for k in range(8):
        th_k = k * 2 * math.pi / 8 + 0.2
        if math.cos(th_k) <= 0.08:
            continue
        xk = a + a * math.sin(th_k)
        hw = 9 * ss * math.cos(th_k)
        ins |= (np.abs(x - xk) < hw) & (d > 0.2) & (d < 0.8)
    inlay = (0.55 * np.array(edge, np.float32) + 0.45 * np.array(body, np.float32))[None, None] * \
        (0.40 + 0.70 * lam)[..., None] * ao[..., None]
    band = np.where(ins[..., None], inlay, band) + (spec * 255)[..., None]
    rgb = np.where(side_m[..., None], band, rgb)
    # face: flat top lit from upper left, bevel at the rim, an engraved groove ring
    u, v = (x - a) / a, (y - b) / b
    r = np.sqrt(u * u + v * v)
    shade = 0.93 + 0.10 * (-0.6 * u - 0.5 * v)
    bev = np.clip((r - 0.92) / 0.08, 0, 1)
    shade = shade + bev * 0.42 * (-(0.7 * u + 0.55 * v)) / np.maximum(r, 1e-3)
    groove = (np.abs(r - 0.66) < 0.022) * -0.16 + (np.abs(r - 0.70) < 0.016) * 0.07
    shade = shade + groove
    fc = np.array(face, np.float32)[None, None] * shade[..., None]
    rgb = np.where(face_m[..., None], fc, rgb)
    alpha = (face_m | side_m).astype(np.float32) * 255
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
    # embossed 805 mark: shadow, highlight, ink
    dr = ImageDraw.Draw(im)
    f = F("emphasis", 36 * ss)
    dr.text((a + 2 * ss, b + 2 * ss), "805", font=f, fill=(0, 0, 0, 70), anchor="mm")
    dr.text((a - 1.5 * ss, b - 1.5 * ss), "805", font=f, fill=(255, 255, 255, 60), anchor="mm")
    dr.text((a, b), "805", font=f, fill=tuple(edge) + (230,), anchor="mm")
    return im.resize((im.width // ss, im.height // ss), Image.LANCZOS)


GREEN = lit_chip((16, 92, 62), (14, 96, 66), MINT)
MINTC = lit_chip((112, 200, 152), (176, 238, 200), FOREST)
PAPERC = lit_chip((206, 212, 200), (236, 240, 232), FOREST)
_cache = {}


def scaled(chip, s):
    key = (id(chip), round(s, 3))
    if key not in _cache:
        _cache[key] = chip.resize((max(1, int(chip.width * s)), max(1, int(chip.height * s))), Image.LANCZOS)
    return _cache[key]


def put(img, chip, k, x0, dx=0.0, dy=0.0, rot=0.0, alpha=1.0, s=1.0, base=BASE):
    c0 = scaled(chip, s) if s != 1 else chip
    c = c0.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else c0
    if alpha < 1:
        c = c.copy()
        c.putalpha(Image.fromarray((np.array(c.getchannel("A")) * max(0.0, alpha)).astype(np.uint8)))
    y = base - k * TH * s - CH * s / 2 + dy
    img.paste(c, (int(x0 + dx - (c.width - c0.width) / 2), int(y - (c.height - c0.height) / 2)), c)


def pile_shadow(img, x0, s=1.0, base=BASE, strength=.36):
    shadow(img, (x0 + 10 * s, base + TH * s - 8, x0 + CW * s - 10 * s, base + TH * s + 34 * s), strength=strength, off=0,
           blur=26)


# =============================================================================================== capability: typography
def ttext(d, xy, s, kind, px, fill, anchor="mm", alpha=255, tag="", maxw=800):
    while px > 30 and F(kind, px).getlength(s) > maxw:
        px -= 4
    f = F(kind, int(px))
    a = int(max(0, min(255, alpha)))
    if a <= 0:
        return
    d.text(xy, s, font=f, fill=tuple(fill[:3]) + (a,), anchor=anchor)
    if a > 20:
        LOG.append((tag or s, d.textbbox(xy, s, font=f, anchor=anchor)))


def masked(img, xy, s, kind, px, fill, p_in, p_out=0.0, tag="", anchor="mm", maxw=800):
    """Masked reveal: the text rises out of an invisible slot (p_in 0->1) and leaves upward into it (p_out 0->1)."""
    if p_in <= 0 or p_out >= 1:
        return
    while px > 30 and F(kind, px).getlength(s) > maxw:
        px -= 4
    f = F(kind, int(px))
    l, t, r, b = [int(round(v)) for v in ImageDraw.Draw(img).textbbox(xy, s, font=f, anchor=anchor)]
    pad = 12
    lay = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0] - l + pad, xy[1] - t + pad), s, font=f, fill=tuple(fill[:3]) + (255,), anchor=anchor)
    hgt = lay.height
    off = int((1 - p_in) * hgt) - int(p_out * hgt)          # content offset inside the slot
    show = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    show.paste(lay, (0, off), lay)
    img.paste(show, (l - pad, t - pad), show)
    if p_in > .3 and p_out < .7:
        LOG.append((tag or s, (l, t, r, b)))


def headline(img, t, items, y=262, color=INK):
    """sequence of masked headlines; each leaves upward just before the next rises."""
    for k, (t_in, s, px) in enumerate(items):
        if t < t_in:
            continue
        nxt = items[k + 1][0] if k + 1 < len(items) else 1e9
        p_in = 1.0 if t_in <= 0 else prog(t, t_in, .34, PRECISE)
        p_out = prog(t, nxt - .22, .22, NATURAL)
        if s:
            masked(img, (CX, y), s, "headline", px, color, p_in, p_out, tag="headline")


def fly(p0, p1, k, lift=120):
    """a point on a curved flight from p0 to p1 (quadratic bezier lifted above the straight line)"""
    mx, my = (p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - lift
    x = (1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * mx + k * k * p1[0]
    y = (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * my + k * k * p1[1]
    return x, y


# =============================================================================================== capability: paths
def trace_rect(d, box, k, color, width=5, dash=22, gap=14, alpha=255):
    """draw a dashed rectangle progressively along its perimeter (k 0->1), starting at the top-left corner"""
    x0, y0, x1, y1 = box
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
    per = 2 * ((x1 - x0) + (y1 - y0))
    left = per * k
    col = tuple(color[:3]) + (int(alpha),)
    for ax, ay, bx, by in edges:
        L = math.hypot(bx - ax, by - ay)
        use = min(L, left)
        left -= use
        n = int(use // (dash + gap)) + 1
        for j in range(n):
            s0 = j * (dash + gap)
            s1 = min(use, s0 + dash)
            if s1 <= s0:
                continue
            d.line([(ax + (bx - ax) * s0 / L, ay + (by - ay) * s0 / L), (ax + (bx - ax) * s1 / L, ay + (by - ay) * s1 / L)],
                   fill=col, width=width)
        if left <= 0:
            break


def pour(img, box, k, color):
    """the missing quarter pours in from the top: hatched red that fills downward"""
    x0, y0, x1, y1 = [int(v) for v in box]
    hh = int((y1 - y0) * k)
    if hh < 2:
        return
    tile = Image.new("RGBA", (x1 - x0, hh), tuple(color) + (52,))
    td = ImageDraw.Draw(tile)
    for j in range(-hh, x1 - x0, 22):
        td.line([(j, hh), (j + hh, 0)], fill=tuple(color) + (150,), width=6)
    img.paste(tile, (x0, y0), tile)


def sweep(img, pile_layer, k):
    """a soft light band travels down the pile (masked by the pile's own alpha)"""
    if not 0 < k < 1:
        return
    a = np.array(pile_layer.getchannel("A"), np.float32) / 255
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    centre = lerp(300, 1300, k) + (xx - CX) * 0.35
    band = np.exp(-((yy - centre) / 55) ** 2) * 0.42 * math.sin(math.pi * k)
    m = (a * band * 255).astype(np.uint8)
    light = Image.new("RGBA", (W, H), (255, 255, 240, 0))
    light.putalpha(Image.fromarray(m))
    img.paste(light, (0, 0), light)


_SPOT = {}


def spotlight(glow):
    """a soft key light behind the pile, blurred at quarter size and cached"""
    if glow not in _SPOT:
        import cv2
        q = np.zeros((H // 4, W // 4, 4), np.uint8)
        cv2.ellipse(q, (CX // 4, 260 // 1), (150, 130), 0, 0, 360, (40, 120, 85, int(120 * glow)), -1)
        q = cv2.GaussianBlur(q, (0, 0), 22)
        im = Image.fromarray(cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR), "RGBA")
        _SPOT[glow] = (im, (0, 0), im)
    return _SPOT[glow]


# =============================================================================================== the film
def times(tl):
    T = {"fall": wt(tl, 0, "falls") + 0.18, "climb": wt(tl, 0, "climbs") + 0.05, "ask": tl[1]["start"],
         "no": wt(tl, 2, "no"), "smaller": wt(tl, 2, "smaller"), "75": wt(tl, 2, "$75"), "sig": tl[3]["start"],
         "need": wt(tl, 3, "need"), "gain": wt(tl, 3, "gain"), "100": wt(tl, 3, "100%"), "rule": tl[4]["start"],
         "mult": wt(tl, 4, "multiply"), "add": wt(tl, 4, "add"), "follow": wt(tl, 4, "follow")}
    T["fly1"] = T["fall"] - 0.42          # "-50%" leaves the headline
    T["fly2"] = T["climb"] - 0.30         # "+50%" leaves the headline
    T["copy"] = T["climb"] + 0.22
    T["lift"], T["land"] = T["gain"] - 0.15, T["100"] - 0.02
    return T


HEAD_Y = 262
TOKENS = [("\u221250%", "headline", 104), ("then", "regular_bold", 52), ("+50%", "headline", 104)]


def token_xs():
    gap = 26
    ws = [F(k, p).getlength(s) for s, k, p in TOKENS]
    x = CX - (sum(ws) + gap * 2) / 2
    out = []
    for w_ in ws:
        out.append(x + w_ / 2)
        x += w_ + gap
    return out


TX = token_xs()


def eq_xs(gap=34):
    ws = [F("emphasis", 88).getlength(s) for s in ("\u00d70.5", "\u00d71.5", "= \u00d70.75")]
    x = CX - (sum(ws) + 2 * gap) / 2
    out = []
    for w_ in ws:
        out.append(x + w_ / 2)
        x += w_ + gap
    return out


EQX = eq_xs()


def frame(t, tl, caps, T):
    LOG.clear()

    # ==================================================================== ACT 1 (paper): cut, copy half, the question
    if t < T["sig"] - .12:
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        x0 = X_ASYM
        lab_x = x0 + CW + 34
        mid_y = BASE - 9.5 * TH - CH / 2 + 8                     # the seam between chip 9 and chip 10
        pile_shadow(img, x0)
        target = (x0 - 4, BASE - 19 * TH - CH / 2, x0 + CW + 4, BASE - 14 * TH - CH / 2 + 2)
        # participation: the $100 outline traces itself around the empty space while the question is asked
        if t >= T["ask"] - .1:
            k = prog(t, T["ask"] - .1, max(.6, T["no"] - T["ask"] - .1), CONTROL)
            trace_rect(d, target, k, INK, alpha=200)
            ttext(d, (x0 - 26, target[1] + 20), "$100", "regular_bold", 42, INK, "rm", alpha=230 * k, tag="t100")
        if t >= T["no"]:                                          # the answer pours into the gap
            pour(img, (target[0] + 4, target[1] + 4, target[2] - 4, target[3]), prog(t, T["no"], .35, NATURAL), TRAP)
            ttext(d, (lab_x, target[1] + 28), "\u2212$25", "emphasis", 80, TRAP, "lm",
                  alpha=255 * prog(t, T["no"] + .15, .25), tag="m25")
        for k in range(10):
            put(img, GREEN, k, x0)
        # the cut: the top ten tip off the blade and tumble away to the left, staggered
        for j in range(10):
            k = 10 + j
            st = T["fall"] + (9 - j) * .03
            if t < st:
                put(img, GREEN, k, x0, dx=-6 * math.sin(math.pi * prog(t, T["fall"] - .12, .12)))   # anticipation
                continue
            u = t - st
            if u < 1.1:
                put(img, GREEN, k, x0, dx=-(240 * u + 820 * u * u), dy=1450 * u * u - 130 * u, rot=38 * u * (1 + j * .05),
                    alpha=1 - prog(u, .55, .45, NATURAL))
        # +50%: half of what you have NOW (chips 5..9) is copied and lifted on top, landing with a small settle
        for j in range(5):
            st = T["copy"] + j * .07
            if t < st:
                continue
            u = prog(t, st, .42, CONTROL)
            arc = math.sin(math.pi * u) * 70
            settle = -6 * math.sin(math.pi * prog(t, st + .42, .16)) if t > st + .42 else 0
            put(img, MINTC, 5 + j, x0, dy=-5 * TH * u - arc + settle, alpha=min(1, .5 + u))
        # the bracket that the "+50%" token becomes
        br = prog(t, T["fly2"] + .42, .2) * (1 - prog(t, T["copy"] + 1.0, .3))
        if br > 0:
            yb0, yb1 = BASE - 9 * TH - CH / 2 + 6, BASE - 5 * TH + CH / 2 - 24
            col = tuple(DEEP) + (int(255 * br),)
            d.line([(x0 - 6, yb0), (x0 - 26, yb0), (x0 - 26, yb1), (x0 - 6, yb1)], fill=col, width=6)
        why = prog(t, T["smaller"] - .05, .3) * (1 - prog(t, T["sig"] - .6, .25))
        if why > 0:
            yb0, yb1 = BASE - 14 * TH - CH / 2 + 6, BASE - 10 * TH + CH / 2 - 24
            col = tuple(DEEP) + (int(255 * why),)
            d.line([(x0 - 6, yb0), (x0 - 26, yb0), (x0 - 26, yb1), (x0 - 6, yb1)], fill=col, width=6)
            ttext(d, (x0 - 40, (yb0 + yb1) / 2 - 23), "50%", "regular_bold", 40, DEEP, "rm", alpha=255 * why, tag="w1")
            ttext(d, (x0 - 40, (yb0 + yb1) / 2 + 23), "of $50", "regular_bold", 40, DEEP, "rm", alpha=255 * why, tag="w2")
        # value label, tracked to the top of the pile
        if t < T["fall"] + .4:
            lab, la = "$100", 1.0
        elif t < T["copy"] + .55:
            lab, la = "$50", prog(t, T["fall"] + .4, .25)
        elif t < T["75"] - .05:
            lab, la = "$?", prog(t, T["copy"] + .55, .25)
        else:
            lab, la = "$75", prog(t, T["75"] - .05, .3)
        n_top = 20 if t < T["fall"] + .4 else (10 if t < T["copy"] + .55 else 15)
        if not (lab == "$?" and t >= T["no"] - .05):
            ttext(d, (lab_x, BASE - (n_top - 1) * TH - 8 - 20 * (1 - la)), lab, "emphasis", 96, INK, "lm", alpha=255 * la,
                  tag="value")
        # typography that acts: tokens of the opening headline
        for i, (s, kind, px) in enumerate(TOKENS):
            home = (TX[i], HEAD_Y)
            if i == 1:                                            # "then" simply leaves with the rest
                masked(img, home, s, kind, px, DEEP, 1.0, prog(t, T["fly2"] + .05, .22), tag="tok1")
                continue
            t_go = T["fly1"] if i == 0 else T["fly2"]
            if t < t_go:
                masked(img, home, s, kind, px, INK, 1.0, 0.0, tag=f"tok{i}")
                continue
            k = prog(t, t_go, .42, CONTROL)
            if i == 0:                                            # "-50%" flies to the seam and becomes the blade
                dest = (x0 + CW / 2, mid_y)
                if k < 1:
                    x, y = fly(home, dest, k, lift=-90)
                    ttext(d, (x, y), s, kind, lerp(px, 70, k), TRAP if k > .5 else INK, alpha=255, tag="fly0")
                blade = prog(t, T["fall"] - .06, .12, NATURAL) * (1 - prog(t, T["fall"] + .35, .25))
                if blade > 0:
                    d.line([(x0 - 30, mid_y), (x0 - 30 + (CW + 60) * min(1, blade * 1.6), mid_y)],
                           fill=tuple(TRAP) + (int(255 * blade),), width=7)
            else:                                                 # "+50%" flies to the bracket and becomes its label
                dest = (x0 - 44, BASE - 7 * TH - CH / 2 + 14)
                x, y = fly(home, dest, k, lift=-60)
                fade = 1 - prog(t, T["copy"] + 1.0, .3)
                ttext(d, (x, y), s, kind, lerp(px, 44, k), DEEP if k > .5 else INK, "rm" if k > .9 else "mm",
                      alpha=255 * fade, tag="fly2")
        headline(img, t, [(T["ask"] - .1, "Back to even?", 104), (T["no"], "Not even.", 120)], y=HEAD_Y)
        # the top chip's face opens into the climax (forest)
        wiping = t >= T["sig"] - .47
        if wiping:
            k = prog(t, T["sig"] - .47, .35, CONTROL)
            cx, cy = x0 + CW / 2, BASE - 14 * TH
            r = lerp(CW / 2, 1900, k)
            d.ellipse((cx - r, cy - r * lerp(CH / CW, 1, k), cx + r, cy + r * lerp(CH / CW, 1, k)), fill=tuple(FOREST) + (255,))
        caps.draw(img, t, *((PAPER, MINT) if wiping and prog(t, T["sig"] - .47, .35) > .4 else (INK, DEEP)))
        return img

    # ==================================================================== ACT 2 (forest): THE CLIMAX
    if t < T["rule"]:
        img = ground(FOREST)
        # a key light behind the pile (lighting shift for the climax), brightening as the copy lands
        glow = .55 + .45 * prog(t, T["land"], .4)
        img.paste(*spotlight(round(glow, 2)))
        d = ImageDraw.Draw(img, "RGBA")
        x0 = X_MID
        pile_shadow(img, x0, strength=.5)
        g = prog(t, max(T["need"] - .15, T["sig"] + 1.15), .45, CONTROL)
        box = (x0 - 4, BASE - 19 * TH - CH / 2, x0 + CW + 4, BASE - 9 * TH - CH / 2 + 2)
        trace_rect(d, box, g, MINT, alpha=210)
        ttext(d, (x0 - 26, BASE - 19 * TH), "$100", "regular_bold", 44, MINT, "rm", alpha=255 * g, tag="g100")
        pile = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in range(10):
            put(pile, PAPERC, k, x0)
        if t >= T["lift"]:                                        # +100%: the whole pile is copied and rises onto itself
            u = prog(t, T["lift"], T["land"] - T["lift"], CONTROL)
            for k in range(10):
                lag = prog(u, k * .03, 1 - k * .03)              # lower chips lead, upper chips follow (overlap)
                put(pile, MINTC, k, x0, dy=-10 * TH * lag + (8 * math.sin(math.pi * prog(t, T["land"], .18)) if u >= 1 else 0),
                    alpha=min(1, .35 + 1.3 * u))
        img.paste(pile, (0, 0), pile)
        sweep(img, pile, prog(t, T["land"] + .02, .5, NATURAL))
        d = ImageDraw.Draw(img, "RGBA")
        ttext(d, (x0 + CW + 34, BASE - 4.5 * TH), "$50", "emphasis", 84, PAPER, "lm", tag="v50")
        # "+$50" appears beside the copy, then grows into "+100%" at the top: +$50 on $50 is +100%
        if t >= T["lift"] + .15:
            p0 = (x0 + CW + 34 + 90, BASE - 14.5 * TH)
            m = prog(t, T["land"] - .02, .38, CONTROL)
            if m < 1:
                x, y = fly(p0, (CX, 292), m, lift=30)
                ttext(d, (x, y), "+$50" if m < .5 else "+100%", "emphasis", lerp(84, 200, m), MINT,
                      alpha=255 * prog(t, T["lift"] + .15, .2), tag="grow")
        if t >= T["land"] + .36:
            ttext(d, (CX, 292), "+100%", "emphasis", 200, MINT, tag="p100")
            ttext(d, (x0 + CW + 34, BASE - 14.5 * TH), "+$50", "emphasis", 84, MINT, "lm",
                  alpha=255 * prog(t, T["land"] + .36, .3), tag="v50b")
        s = lerp(1.42, 1.0, prog(t, T["sig"] + .3, .85, CONTROL))
        if s > 1.001:
            img = camera(img, s, (CX, BASE))
        if t < T["land"] - .1:
            headline(img, t, [(T["sig"], "Lost half?", 104)], y=292, color=MINT)
        caps.draw(img, t, PAPER, MINT)
        return img

    # ==================================================================== ACT 3 (paper): the chain, the equation assembles
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    sc = .56
    xs = [CX - 300 - CW * sc / 2, CX - CW * sc / 2, CX + 300 - CW * sc / 2]
    b2 = 1170
    m = prog(t, T["rule"], .55, CONTROL)
    s0 = lerp(1.0, sc, m)
    xf, bf = lerp(X_MID, xs[0], m), lerp(BASE, b2, m)
    pile_shadow(img, xf, s0, bf)
    for k in range(20):
        put(img, GREEN, k, xf, s=s0, base=bf)
        if k >= 10 and m < 1:
            put(img, MINTC, k, xf, s=s0, base=bf, alpha=1 - m)
    t2, t3 = T["rule"] + .75, T["mult"] - .05
    eq_t = T["mult"] + .45
    for i, (tt, n, mint_from) in enumerate(((t2, 10, 99), (t3, 15, 10))):
        a = prog(t, tt, .45, PRECISE)
        if a <= 0:
            continue
        xi = xs[i + 1]
        pile_shadow(img, xi, sc, b2)
        for k in range(n):
            st = tt + k * .025
            ak = OVERSHOOT(prog(t, st, .32, NATURAL)) if t > st else 0
            put(img, MINTC if k >= mint_from else GREEN, k, xi, s=sc, base=b2, dy=-80 * (1 - ak), alpha=min(1, ak * 1.4))
        ax0, ax1 = xs[i] + CW * sc + 14, xi - 14
        ay = b2 - 3 * TH * sc
        d.line([(ax0, ay), (ax0 + (ax1 - ax0) * a, ay)], fill=tuple(DEEP) + (int(255 * a),), width=6)
        d.polygon([(ax1, ay), (ax1 - 16, ay - 11), (ax1 - 16, ay + 11)], fill=tuple(DEEP) + (int(255 * a),))
        # the factor label sits on its arrow, then rises to build the equation
        lab = ("\u00d70.5", "\u00d71.5")[i]
        home = ((ax0 + ax1) / 2, ay - 40)
        dest = (EQX[i], 500)
        k = prog(t, eq_t + i * .08, .45, CONTROL)
        if k < 1:                                            # rise straight up first, then slide across: clears the labels
            x = (1 - k) ** 2 * home[0] + 2 * (1 - k) * k * home[0] + k * k * dest[0]
            y = (1 - k) ** 2 * home[1] + 2 * (1 - k) * k * dest[1] + k * k * dest[1]
            grow = prog(-y, -690, 160, NATURAL)                  # stays small until it has cleared the pile labels
            ttext(d, (x, y), lab, "emphasis", lerp(40, 88, grow), DEEP, alpha=255 * a, tag=f"f{i}", maxw=800)
        else:
            ttext(d, dest, lab, "emphasis", 88, DEEP, tag=f"f{i}")
    e = prog(t, eq_t + .5, .3, PRECISE)
    if e > 0:
        masked(img, (EQX[2], 500), "= \u00d70.75", "emphasis", 88, FOREST, e, tag="eq3")
    for i, (lab, n) in enumerate((("$100", 20), ("$50", 10), ("$75", 15))):
        a = prog(t, T["rule"] + .4, .3) if i == 0 else prog(t, (t2, t3)[i - 1] + .25, .3)
        ttext(d, (xs[i] + CW * sc / 2, b2 - (n - 1) * TH * sc - CH * sc / 2 - 40), lab, "emphasis", 64, INK, alpha=255 * a,
              tag=f"l{i}")
    ttext(d, (CX, 1262), "@805scorelab", "regular_bold", 34, FOREST, alpha=230 * prog(t, T["rule"] + .5, .4), tag="handle")
    headline(img, t, [(T["rule"], "In a row?", 110), (T["mult"], "They multiply.", 110)])
    caps.draw(img, t, INK, DEEP)
    return img


# =============================================================================================== sound
def blade():
    sr = sfx3.SR
    tt = np.arange(int(.18 * sr)) / sr
    x = (np.sin(2 * np.pi * 3150 * tt) * .5 + np.sin(2 * np.pi * 4700 * tt) * .25) * np.exp(-tt * 38)
    x += np.random.default_rng(9).normal(0, 1, len(tt)) * np.exp(-tt * 120) * .25
    return sfx3._norm(x.astype(np.float32), .5)


def trace_sound(dur=1.0):
    """a pencil drawing the dashed outline: filtered noise gated in dashes"""
    sr = sfx3.SR
    n = int(dur * sr)
    tt = np.arange(n) / sr
    x = np.random.default_rng(13).normal(0, 1, n).astype(np.float32)
    x = sfx3._band(x, 1800, 7000)
    gate = (np.sin(2 * np.pi * 7.5 * tt) > -.2).astype(np.float32)
    env = np.minimum(1, tt / .05) * np.minimum(1, (dur - tt) / .1)
    return sfx3._norm(x * gate * env * (0.6 + 0.4 * tt / dur), .32)


sfx3.SOUNDS.update(blade=blade)


def sound_events(T):
    ev = [("blade", T["fall"] - .05), ("scatter", T["fall"] + .03), ("swell_down", T["fall"] + .3)]
    ev += [(f"chip{j}", T["copy"] + j * .07 + .42) for j in range(5)]
    ev += [("trace", T["ask"] - .1), ("lock", T["no"] + .02), ("tap", T["smaller"])]
    ev += [("swell_up", T["sig"] - .47), ("swell_up", T["lift"]), ("thock", T["land"]), ("chime", T["land"] + .03)]
    ev += [(f"chip{j % 6}", T["rule"] + .75 + j * .025 + .3) for j in range(0, 10, 3)]
    ev += [(f"chip{j % 6}", T["mult"] - .05 + j * .025 + .3) for j in range(0, 15, 3)]
    ev += [("tap", T["mult"] + .45), ("tap", T["mult"] + .53), ("chime", T["mult"] + .95)]
    return ev


def music_envelope(T):
    def env(x):
        g = np.ones_like(x)
        g = np.where((x > T["ask"] - .1) & (x < T["no"] - .05), .35, g)        # quieter while the outline is drawn
        g = np.where((x > T["land"] - .35) & (x < T["land"]), .2, g)           # a breath before the landing
        return g
    return env


# =============================================================================================== render, checks
def main():
    out = HERE.parent / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, out, lead_in=0.1)
    T = times(timeline)
    sfx3.SOUNDS["trace"] = lambda: trace_sound(max(.6, T["no"] - T["ask"]))
    end_t = timeline[-1]["end"] + 0.5
    caps = Captions(timeline, end_t)
    caps.phrases = meaning_phrases(timeline)
    (out / "timeline.json").write_text(json.dumps(timeline, indent=1, default=float))
    silent = out / "video.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    collisions = []
    for i in range(int(end_t * FPS)):
        t = i / FPS
        img = frame(t, timeline, caps, T)
        boxes = LOG[:] + V2.caption_boxes(caps, t)
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                (ta, (x0, y0, x1, y1)), (tb, (u0, v0, u1, v1)) = boxes[a], boxes[b]
                if ta != tb and x0 < u1 and u0 < x1 and y0 < v1 and v0 < y1:
                    collisions.append((round(t, 2), ta, tb))
        p.stdin.write(np.array(img.convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    env = music_envelope(T)
    orig = R.score_mod.compose

    def compose(total, seed=1, bpm=None):
        mus, info = orig(total, seed=seed)
        x = np.arange(len(mus)) / R.MSR
        g = env(x).astype(np.float32)
        g = np.convolve(g, np.ones(int(.08 * R.MSR)) / int(.08 * R.MSR), "same").astype(np.float32)
        return mus * (g[:, None] if mus.ndim == 2 else g), info
    R.score_mod.compose = compose
    R.build_audio(out, parts, timeline, sound_events(T), end_t, seed=4124)
    R.score_mod.compose = orig
    mp4 = out / f"{ID}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = R.qc(mp4, timeline, caps, R.write_srt(out / f"{ID}.srt", timeline, end_t), [], end_t, 4124, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(end_t, 2)
    rep["text_collision_frames"] = len({c[0] for c in collisions})
    rep["text_collisions"] = collisions[:30]
    rep["times"] = {k: round(v, 2) for k, v in T.items()}
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("text_collisions", "times")}, indent=1))
    print("times:", rep["times"])
    from collections import Counter
    print("collisions:", Counter((a, b) for _, a, b in collisions))


if __name__ == "__main__":
    main()
