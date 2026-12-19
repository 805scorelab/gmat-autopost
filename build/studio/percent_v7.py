"""Studio sample 07 A/B (V6.8): sample 06 refined; same mechanism, new finishing.

V6.8 corrections: complete CTA as one typographic block; shorter ending; simplified final frame (equation and net
change dominate, rulers leave); explicit $100 target; frosted-acrylic ruler with squash-and-stretch and a falling
"= $100" tag at the signature; dark-green signature room; automated visual-activity analysis.
Version A keeps sample 06 pacing (~16 s); version B is the compressed cut (13.5 to 14.5 s).

(Sample 06 notes follow.)

Editorial structure (replaces samples 02 to 05, nothing is reconstructed):
  0.0  $100 pile with its percent ruler (100% = $100); "-50% then +50%. Even?"
  0.4  ONE action, cause and effect together: the blade cuts pile AND ruler at 50%; the top half of the pile falls
       while the ruler does not lose its top: it COMPRESSES (spring) to the new pile. 100% = $50. (signature)
  ~3   +50% is half of the SMALL ruler: a copy of the pile's top half lifts on; the ruler shows the +50% segment;
       +$25 -> $75; the ruler re-bases to 100% = $75 (second, quicker rebase).
  ~6   the ruler splits in two: from $50, getting back is +100% (its own length again); from $75 it is +33 1/3%
       (a third of its length). Same $100 target, different bases.
  ~11  final composition: 100 x 0.5 x 1.5 = 75, Net change: -25%, the red -$25 gap, CTA, handle.
One data model (model()) drives chip counts, ruler lengths, tick spacing, labels and the equation; a per-frame check
compares every displayed number with the model.
Not queued (the publisher posts only v3 Reels).
Usage: source ~/voice-tools/env.sh && python3 studio/percent_v6.py [test|full]
"""
import json
import math
import pathlib
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import reel3 as R  # noqa: E402
import sfx3  # noqa: E402
import voice  # noqa: E402
import percent_v4 as P4  # noqa: E402
import percent_v5 as P5  # noqa: E402
from percent_sample import PRECISE, CONTROL, NATURAL, prog, lerp, F, ground, PAPER, FOREST, MINT, INK, DEEP, TRAP  # noqa
from percent_sample import Captions, W, H, FPS  # noqa: E402
from percent_v2 import LOG, meaning_phrases, wt  # noqa: E402
import percent_v2 as V2  # noqa: E402

# ----------------------------------------------------------------------------------------------- the mathematics
START, DOWN, UP = 100, Fraction(1, 2), Fraction(3, 2)
TROUGH = START * DOWN                     # 50
END = TROUGH * UP                         # 75
REC_TROUGH = Fraction(START - TROUGH, TROUGH)   # 1   -> +100%
REC_END = Fraction(START - END, END)            # 1/3 -> +33 1/3%
NET = Fraction(END - START, START)              # -1/4 -> -25%
assert (TROUGH, END, REC_TROUGH, REC_END, NET) == (50, 75, 1, Fraction(1, 3), Fraction(-1, 4))
assert START * 0.5 * 1.5 == 75
CHIP = 5
EQ = "100 \u00d7 0.5 \u00d7 1.5 = 75"
NET_TXT = "Net change: \u221225%"

VERSION = (sys.argv[2] if len(sys.argv) > 2 else "A").upper()
ID = f"studio-sample-07{VERSION}"
CX, BASE, TH, CW, CH = P4.CX, P4.BASE, P4.TH, P4.CW, P4.CH
RW = 92

BEATS_A = [
    R.Beat(say="Lose fifty percent, and the ruler shrinks with it.", show="Lose *50%,* and the *ruler shrinks* with it."),
    R.Beat(say="Gain fifty percent: only twenty five dollars.", show="Gain *50%:* only *$25.*"),
    R.Beat(say="From fifty, getting back takes one hundred percent. From seventy five, a third.",
           show="From 50, getting back takes *100%.* From 75, *a third.*"),
    R.Beat(say="Send this to someone who thinks plus fifty percent cancels minus fifty percent.",
           show="Send this to someone who thinks *+50% cancels \u221250%.*"),
]
BEATS_B = [
    R.Beat(say="Lose half, and the ruler shrinks with it.", show="Lose *half,* and the *ruler shrinks* with it."),
    R.Beat(say="Gain fifty percent: only twenty five dollars.", show="Gain *50%:* only *$25.*"),
    R.Beat(say="From fifty: one hundred percent. From seventy five: a third.",
           show="From 50: *100%.* From 75: *a third.*"),
    R.Beat(say="Send this to someone who thinks plus fifty percent cancels minus fifty percent.",
           show="Send this to someone who thinks *+50% cancels \u221250%.*"),
]
beats = BEATS_A if VERSION == "A" else BEATS_B
PACE = {"A": dict(gap=0.20, lead=0.10, tail=0.40), "B": dict(gap=0.10, lead=0.05, tail=0.35)}[VERSION]
CTA_LINES = ("Send this to someone who thinks", "+50% cancels \u221250%.")

# the narrator reads "+50%" as "plus fifty percent": teach the word check that (this script only)
_norm = voice.norm
def _studio_norm(s):
    """'+50%' is read 'plus fifty percent'; the recogniser sometimes writes 'percent' as 'per cent'
    (as one string, or as the two words 'per' and 'cent' passed one at a time by align())"""
    if re.fullmatch(r"\s*cent[.,:;!?]*\s*", s, flags=re.I):
        return []
    s = re.sub(r"\bper cent\b", "percent", re.sub(r"\+(?=\$?\d)", "plus ", s), flags=re.I)
    return _norm(s)


voice.norm = _studio_norm


# ----------------------------------------------------------------------------------------------- one data model
def times(tl):
    T = {"lose": wt(tl, 0, "lose"), "ruler_w": wt(tl, 0, "ruler"), "gain": wt(tl, 1, "gain"), "25": wt(tl, 1, "$25"),
         "b2": tl[2]["start"], "f50": wt(tl, 2, "from"), "100": wt(tl, 2, "100%"), "f75": wt(tl, 2, "from", 1),
         "third": wt(tl, 2, "third"), "cta": tl[3]["start"]}
    T["c_plus"], T["c_minus"], T["c_cancel"] = wt(tl, 3, "+50%"), wt(tl, 3, "\u221250%"), wt(tl, 3, "cancels")
    T["b3"] = max(T["cta"] - .35, T["third"] + 1.2)   # the two bases stay readable >= 1.2 s, then the final frame builds
    T["net"] = T["b3"] + .6
    T["cut"] = T["lose"] + .32
    T["squeeze"] = T["cut"] + .10
    T["copy"] = T["gain"] + .08
    T["land"] = T["copy"] + .5
    T["rebase75"] = max(T["25"] + .25, T["land"] + .15)
    return T


def model(t, T):
    """everything numeric on screen is derived from here"""
    m = {}
    k2, k3 = prog(t, T["b2"] - .1, .5, CONTROL), prog(t, T["b3"], .45, CONTROL)
    m["S"] = lerp(lerp(1.0, .9, k2), 1.0, k3)                              # comparison makes room; the final re-centres
    m["px"] = lerp(lerp(CX - CW / 2 - 70, 96, k2), CX - CW / 2, k3)
    m["pile_dollars"] = START if t < T["cut"] else (TROUGH if t < T["land"] else END)
    # ruler base in dollars: spring from 100 to 50 at the squeeze, then 50 -> 75 at the rebase
    if t < T["rebase75"]:
        b = P5.spring(t, T["squeeze"], START, TROUGH, freq=2.4, damp=5.0)
    else:
        b = P5.spring(t, T["rebase75"], TROUGH, END, freq=2.8, damp=7.0)
    m["base_vis"] = b
    m["base_settled"] = (TROUGH if T["squeeze"] + .75 < t < T["rebase75"] else
                         END if t > T["rebase75"] + .55 else START if t < T["squeeze"] else None)
    return m


def lvl(d, S):
    """screen y of a dollar level (one chip = $5), shared by chips and rulers"""
    return BASE + TH * S * .5 - d / CHIP * TH * S


# ----------------------------------------------------------------------------------------------- drawing
DISPLAY = []        # (what, shown, expected) per frame, for the numeric consistency check


def show_num(d, xy, text, kind, px, color, anchor, expected, tag, alpha=255):
    P4.ttext(d, xy, text, kind, px, color, anchor, alpha=alpha, tag=tag)
    if alpha > 20:
        DISPLAY.append((tag, text, expected))



# ----------------------------------------------------------------------------------------------- capability: acrylic ruler
_RS = {}


def ruler_sprite(w, h):
    """frosted acrylic: light from the left, a soft highlight strip, darker far edge, a lit top bevel, rounded body"""
    key = (int(w), int(h))
    if key in _RS:
        return _RS[key]
    w, h = key
    u = (np.arange(w, dtype=np.float32) + .5) / w
    prof = 0.80 + 0.22 * np.sin(np.pi * u) - 0.10 * u + 0.20 * np.exp(-((u - .2) / .06) ** 2) - 0.18 * np.clip((u - .88) / .12, 0, 1)
    v = np.arange(h, dtype=np.float32)
    bevel = 1 + 0.16 * np.exp(-v / 7.0)
    shade = prof[None, :] * bevel[:, None]
    rgb = np.clip(np.array(MINT, np.float32)[None, None] * shade[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=min(14, w // 4), fill=232)
    im.putalpha(mask)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=min(14, w // 4), outline=tuple(FOREST) + (255,), width=5)
    if len(_RS) > 400:
        _RS.clear()
    _RS[key] = im
    return im


def draw_ruler(img, d, xc, S, base_d, tag_value, alpha=1.0, glow=0.0, width=RW, pct_labels=True, label_x=None):
    """percent ruler centred at xc from $0 up to base_d; ticks every 10% of ITS OWN length (engraved)"""
    if alpha <= 0:
        return
    y0, y1 = lvl(0, S), lvl(base_d, S)
    x = xc - width / 2
    if glow > 0:
        for g in (22, 12):
            d.rounded_rectangle((x - g, y1 - g, x + width + g, y0 + g), radius=16 + g, outline=tuple(MINT) + (int(110 * glow),), width=7)
    spr = ruler_sprite(width, max(8, y0 - y1))
    if alpha < 1:
        spr = spr.copy()
        spr.putalpha(Image.fromarray((np.array(spr.getchannel("A")) * alpha).astype(np.uint8)))
    img.paste(spr, (int(x), int(y1)), spr)
    a = int(255 * alpha)
    for k in range(11):
        y = y0 - (y0 - y1) * k / 10
        major = k % 5 == 0
        ln = width if major else width * .5
        d.line([(x + 4, y), (x + ln - 2, y)], fill=tuple(FOREST) + (a,), width=5 if major else 3)
        d.line([(x + 4, y + 3), (x + ln - 2, y + 3)], fill=(255, 255, 255, int(a * .45)), width=1)
    if not pct_labels:
        return
    lx = label_x if label_x is not None else x + width + 18
    P4.ttext(d, (lx, y0), "0%", "regular_bold", 42, FOREST, "lm", alpha=a, tag="r0")
    if (y0 - y1) > 230:
        P4.ttext(d, (lx, (y0 + y1) / 2), "50%", "regular_bold", 42, FOREST, "lm", alpha=a, tag="r50")
    P4.ttext(d, (lx, y1 + 2), "100%", "emphasis", 62, FOREST, "lm", alpha=a, tag="r100")
    if tag_value is not None:
        show_num(d, (lx, y1 + 58), f"= ${tag_value}", "emphasis", 48, DEEP, "lm", f"= ${tag_value}", "rtag", alpha=a)


def extension(img, d, xc, S, from_d, to_d, k, label, color=DEEP, width=RW, label_y=None, own_base=None):
    """a segment stacked on a ruler; its ticks keep the spacing of the ruler underneath (10% of own_base)"""
    if k <= 0:
        return
    x = xc - width / 2
    y0, yt = lvl(from_d, S), lvl(to_d, S)
    y1 = lerp(y0, yt, k)
    d.rounded_rectangle((x, y1, x + width, y0), radius=12, fill=tuple(color) + (215,), outline=tuple(FOREST) + (255,), width=5)
    if y0 - y1 > 14:
        d.rectangle((x + 8, y1 + 6, x + 16, y0 - 6), fill=(255, 255, 255, 40))      # a highlight on the segment
    if own_base:
        step, j = own_base / 10, 1
        while from_d + j * step < to_d - .01:
            yk = lvl(from_d + j * step, S)
            if yk >= y1:
                d.line([(x + 4, yk), (x + (width if j % 5 == 0 else width * .5) - 2, yk)], fill=tuple(PAPER) + (255,),
                       width=5 if j % 5 == 0 else 3)
            j += 1
    if label and k > .6:
        P4.ttext(d, (xc, label_y if label_y else yt - 40), label, "emphasis", 58, color, alpha=255 * prog(k, .6, .4),
                 tag=f"ext{int(xc)}")


def falling_text(img, s, xy, u, px=48, color=DEEP):
    """a label that breaks off and falls with gravity, turning and fading (u = seconds since release)"""
    if u <= 0 or u > 1.0:
        return
    f = F("emphasis", px)
    w_ = int(f.getlength(s)) + 20
    lay = Image.new("RGBA", (w_, px + 30), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((10, 10), s, font=f, fill=tuple(color) + (255,))
    lay = lay.rotate(-35 * u, resample=Image.BICUBIC, expand=True)
    fade = 1 - prog(u, .2, .35, NATURAL)
    lay.putalpha(Image.fromarray((np.array(lay.getchannel("A")) * fade).astype(np.uint8)))
    img.paste(lay, (int(xy[0] + 160 * u), int(xy[1] + 900 * u * u - 140 * u)), lay)   # tips off to the right


def cta_block(img, d, t, T):
    """the complete invitation, all words on screen together, in the caption zone"""
    a = prog(t, T["cta"] - .05, .3, PRECISE)
    if a <= 0:
        return
    f2 = F("emphasis", 56)
    l2 = CTA_LINES[1]
    x2 = CX - f2.getlength(l2) / 2
    marks = [(T["c_plus"], "+50%", DEEP), (T["c_minus"], "\u221250%", TRAP)]
    for th, word, col in marks:
        h = prog(t, th - .05, .18) * (1 - prog(t, th + .75, .3))
        if h > 0:
            i0 = l2.index(word)
            xa = x2 + f2.getlength(l2[:i0])
            xb = xa + f2.getlength(word)
            d.rounded_rectangle((xa - 10, 1410 - 34, xb + 10, 1410 + 32), radius=16,
                                fill=tuple(MINT if col == DEEP else (255, 214, 214)) + (int(230 * h),))
    for i, (ln, col) in enumerate(zip(CTA_LINES, (INK, DEEP))):
        y = 1338 + i * 72 + 20 * (1 - a)
        P4.ttext(d, (CX, y), ln, "emphasis" if i else "regular_bold", 56 if i else 50, col, alpha=255 * a, tag=f"cta{i}", maxw=790)
    if a > .5:
        DISPLAY.append(("cta", " ".join(CTA_LINES), "Send this to someone who thinks +50% cancels \u221250%."))


# ----------------------------------------------------------------------------------------------- the film
def frame(t, tl, caps, T):
    LOG.clear()
    DISPLAY.clear()
    m = model(t, T)
    S, px = m["S"], m["px"]
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    rx_c = px + CW * S + 34 + RW / 2                       # ruler centre, right beside the pile
    phase2, final = t >= T["b2"] - .1, t >= T["b3"]

    # ---------------------------------------------------------------- the explicit $100 target (comparison and final)
    if phase2:
        k = prog(t, T["b2"] - .1, .5)
        P4.trace_rect(d, (px - 4, lvl(START, S) - 2, px + CW * S + 4, lvl(END, S) + 2), k, INK, alpha=190)
        if not final:
            P4.ttext(d, (px + CW * S / 2, lvl(START, S) - 32), "$100 target", "emphasis", 40, INK,
                     alpha=255 * prog(t, T["b2"] + .2, .3) * (1 - prog(t, T["b3"] - .2, .2)), tag="target")
        else:                                              # numbers sit on their levels: target, result
            fk = prog(t, T["b3"] + .2, .3)
            show_num(d, (px - 16, lvl(START, S)), f"${START}", "emphasis", 48, INK, "rm", f"${START}", "lv100", alpha=255 * fk)
            show_num(d, (px - 16, lvl(END, S)), f"${END}", "emphasis", 48, DEEP, "rm", f"${END}", "lv75", alpha=255 * fk)
            P4.ttext(d, (px + CW * S + 16, lvl(START, S)), "target", "regular_bold", 36, INK, "lm", alpha=230 * fk, tag="lvt")
        if not final:                                     # the target line runs across both rulers
            xe = px + CW * S + 54 + 270 + 104
            P4.dashed_rect(d, (px + CW * S + 8, lvl(START, S) - 1, xe, lvl(START, S) + 1), INK, alpha=150 * k, width=3)
    if final:
        P4.pour(img, (px, lvl(START, S) + 2, px + CW * S, lvl(END, S)), prog(t, T["b3"] + .1, .35, NATURAL), TRAP)
        show_num(d, (px + CW * S / 2, (lvl(START, S) + lvl(END, S)) / 2), "\u2212$25", "emphasis", 70, TRAP, "mm",
                 f"\u2212${START - END}", "gap", alpha=255 * prog(t, T["b3"] + .3, .25))

    # ---------------------------------------------------------------- the pile
    P4.pile_shadow(img, px, S)
    for k in range(int(TROUGH / CHIP)):
        P4.put(img, P4.GREEN, k, px, s=S)
    for j in range(10):
        k = 10 + j
        st = T["cut"] + (9 - j) * .028
        if t < st:
            P4.put(img, P4.GREEN, k, px, s=S, dx=-5 * math.sin(math.pi * prog(t, T["cut"] - .12, .12)))
            continue
        u = t - st
        if u < 1.1:
            P4.put(img, P4.GREEN, k, px, s=S, dx=-(230 * u + 800 * u * u), dy=1450 * u * u - 120 * u, rot=38 * u * (1 + j * .05),
                   alpha=1 - prog(u, .55, .45, NATURAL))
    for j in range(5):
        st = T["copy"] + j * .06
        if t < st:
            continue
        u = prog(t, st, .42, CONTROL)
        arc = math.sin(math.pi * u) * 60
        settle = -5 * math.sin(math.pi * prog(t, st + .42, .16)) if t > st + .42 else 0
        P4.put(img, P4.MINTC, 5 + j, px, s=S, dy=(-5 * TH * u - arc + settle) * S, alpha=min(1, .5 + u))

    # ---------------------------------------------------------------- signature room: dark green, the ruler lit
    dim = .55 * prog(t, T["squeeze"] - .1, .14) * (1 - prog(t, T["squeeze"] + .8, .35))
    if dim > 0:
        shade = Image.new("RGBA", (W, H), (1, 40, 26, int(255 * dim)))
        img.paste(shade, (0, 0), shade)
        d = ImageDraw.Draw(img, "RGBA")
    split = prog(t, T["b2"] + .05, .5, CONTROL)
    if not phase2:
        pulse = math.sin(math.pi * prog(t, T["squeeze"], .55)) * math.exp(-2.0 * max(0.0, t - T["squeeze"]))
        wid = RW * (1 + .34 * pulse)                       # squash and stretch: it widens as it compresses
        draw_ruler(img, d, rx_c, S, m["base_vis"], m["base_settled"], glow=dim / .55, width=wid,
                   label_x=px + CW * S + 34 + RW + 18 + .17 * RW * pulse)
        falling_text(img, "= $100", (px + CW * S + 34 + RW + 18, lvl(START, S) + 34), t - (T["squeeze"] + .05))
        cn = prog(t, T["squeeze"] + .9, .4, CONTROL) * (1 - prog(t, T["copy"] - .2, .2))
        if cn > 0:                                         # the base IS the pile: link the two "$50"s
            ax, ay = px + CW * S / 2 + 62, lvl(TROUGH, S) - CH * S / 2 - 46
            bx, by = px + CW * S + 34 + RW + 10, lvl(TROUGH, S) + 58
            ex, ey = lerp(ax, bx, cn), lerp(ay, by, cn)
            n = 9
            for i in range(n):
                s0, s1 = i / n, (i + .55) / n
                if s0 > cn:
                    break
                d.line([(lerp(ax, bx, s0), lerp(ay, by, s0)), (lerp(ax, bx, min(s1, cn)), lerp(ay, by, min(s1, cn)))],
                       fill=tuple(DEEP) + (220,), width=4)
            d.ellipse((ex - 6, ey - 6, ex + 6, ey + 6), fill=tuple(DEEP) + (255,))
        seg = prog(t, T["copy"] + .05, .5, CONTROL) * (1 - prog(t, T["rebase75"] - .05, .15))
        if seg > 0:
            extension(img, d, rx_c, S, TROUGH, END, seg, None)
            lx = px + CW * S + 34 + RW + 18
            show_num(d, (lx, lvl(END, S) + 24), "+50%", "emphasis", 60, DEEP, "lm", "+50%", "seg", alpha=255 * seg)
            show_num(d, (lx, lvl(END, S) + 80), f"= +${END - TROUGH}", "emphasis", 48, DEEP, "lm", "= +$25", "seg2",
                     alpha=255 * prog(t, T["25"] - .1, .2) * seg)
    elif not final or prog(t, T["b3"], .35) < 1:
        out_k = prog(t, T["b3"], .35, NATURAL)            # in the final, the rulers sink away: the equation takes over
        w2 = 104
        xa = lerp(rx_c, px + CW * S + 54 + w2 / 2, split)
        xb = lerp(rx_c, px + CW * S + 54 + 270 + w2 / 2, split)
        base_a = P5.spring(t, T["b2"] + .05, END, TROUGH, freq=2.6, damp=6.5)
        al = (1 - out_k)
        draw_ruler(img, d, xa, S, base_a, None, width=w2, pct_labels=False, alpha=min(1, .4 + split) * al)
        draw_ruler(img, d, xb, S, END, None, width=w2, pct_labels=False, alpha=al)
        P4.ttext(d, (xa, lvl(0, S) + 34), "from $50", "emphasis", 42, FOREST, alpha=255 * prog(split, .9, .1) * al, tag="fa")
        P4.ttext(d, (xb, lvl(0, S) + 34), "from $75", "emphasis", 42, FOREST, alpha=255 * prog(split, .9, .1) * al, tag="fb")
        ka = prog(t, T["100"] - .35, .55, CONTROL) * al
        kb = prog(t, T["third"] - .35, .45, CONTROL) * al
        extension(img, d, xa, S, TROUGH, START, ka, "+100%", width=w2, label_y=lvl(START, S) - 42, own_base=TROUGH)
        extension(img, d, xb, S, END, START, kb, "+33\u2153%", width=w2, label_y=lvl(START, S) - 42, own_base=END)
        if ka > .6:
            DISPLAY.append(("rec_a", "+100%", f"+{int(REC_TROUGH * 100)}%"))
        if kb > .6:
            DISPLAY.append(("rec_b", "+33\u2153%", "+33\u2153%" if REC_END == Fraction(1, 3) else "?"))

    # ---------------------------------------------------------------- value label on the pile
    landing = T["copy"] - .05 <= t < T["land"] + .2
    falling = T["cut"] - .05 <= t < T["cut"] + .7
    if not landing and not falling and t < T["b2"] - .1:
        v = m["pile_dollars"]
        show_num(d, (px + CW * S / 2, lvl(v, S) - CH * S / 2 - 46), f"${v}", "emphasis", 66, PAPER if dim > .25 else INK, "mm",
                 f"${v}", "val")

    # ---------------------------------------------------------------- typography above
    if not final:
        P4.headline(img, t, [(0.0, "\u221250% then +50%. Even?", 78), (T["land"] + .25, "Not even.", 100),
                             (T["b2"] - .1, "Same target. Different base.", 74)], y=270)
    else:
        toks = ["100", "\u00d7 0.5", "\u00d7 1.5", "= 75"]
        px_eq = 92
        while sum(F("emphasis", px_eq).getlength(s) for s in toks) + 24 * 3 > 800:
            px_eq -= 2
        ws = [F("emphasis", px_eq).getlength(s) for s in toks]
        x = CX - (sum(ws) + 24 * 3) / 2
        spans = []
        for i, (s, w_) in enumerate(zip(toks, ws)):
            spans.append((x, x + w_))
            x += w_ + 24
        # the CTA's words light their factors: "+50%" -> x 1.5, "-50%" -> x 0.5, "cancels" -> = 75 and the net change
        hl = [(T["c_plus"], 2, DEEP), (T["c_minus"], 1, TRAP), (T["c_cancel"], 3, DEEP)]
        for th, i, col in hl:
            h = prog(t, th - .05, .18) * (1 - prog(t, th + .75, .3))
            if h > 0:
                x0, x1 = spans[i]
                d.rounded_rectangle((x0 - 12, 258 - px_eq * .62, x1 + 12, 258 + px_eq * .5), radius=18,
                                    fill=tuple(MINT if col == DEEP else (255, 214, 214)) + (int(230 * h),))
        for i, (s, w_) in enumerate(zip(toks, ws)):
            k = prog(t, T["b3"] + .05 + i * .13, .28, PRECISE)
            P4.masked(img, ((spans[i][0] + spans[i][1]) / 2, 258), s, "emphasis", px_eq, INK if i < 3 else DEEP, k, tag=f"eq{i}")
        if prog(t, T["b3"] + .45, .28) > .3:
            DISPLAY.append(("eq", EQ, f"{START} \u00d7 0.5 \u00d7 1.5 = {END}"))
        kn = prog(t, T["net"] - .05, .3, PRECISE)
        P4.masked(img, (CX, 352), NET_TXT, "emphasis", 66, TRAP, kn, tag="net")
        if kn > .3:
            DISPLAY.append(("net", NET_TXT, f"Net change: \u2212{int(-NET * 100)}%"))
        P4.ttext(d, (CX, 418), "@805scorelab", "regular_bold", 30, FOREST, alpha=220 * prog(t, T["net"] + .2, .3), tag="handle")
    if t < T["cta"] - .08:
        caps.draw(img, t, *((PAPER, MINT) if dim > .25 else (INK, DEEP)))
    cta_block(img, d, t, T)
    return img


# ----------------------------------------------------------------------------------------------- sound
def sound_events(T):
    ev = [("blade", T["cut"] - .04), ("scatter", T["cut"] + .03), ("ratchet", T["squeeze"]), ("thock", T["squeeze"] + .5)]
    ev += [(f"chip{j}", T["copy"] + j * .06 + .42) for j in range(5)]
    ev += [("ratchet_s", T["rebase75"]), ("tap", T["b2"] + .05), ("trace_a", T["100"] - .35), ("lock", T["100"] + .2)]
    ev += [("trace_b", T["third"] - .35), ("pen", T["third"] + .1)]
    ev += [("tap", T["b3"] + i * .16) for i in range(4)]
    ev += [("chime", T["net"]), ("tap", T["cta"])]
    return ev


sfx3.SOUNDS["ratchet_s"] = lambda: P5.ratchet(5, .25)


def music_dip(T):
    def env(x):
        g = np.ones_like(x)
        g = np.where((x > T["squeeze"] - .1) & (x < T["squeeze"] + .8), .25, g)   # the signature gets the room
        return g
    return env


# ----------------------------------------------------------------------------------------------- render
def render_frames(tl, T, caps, ts, path):
    """motion-test stills (gate before the full render)"""
    Wd, Hd = 270, 480
    cols = 8
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new("RGB", (10 + cols * (Wd + 10), 10 + rows * (Hd + 30)), "white")
    dd = ImageDraw.Draw(sheet)
    for j, t in enumerate(ts):
        im = frame(t, tl, caps, T).convert("RGB").resize((Wd, Hd), Image.LANCZOS)
        x, y = 10 + (j % cols) * (Wd + 10), 10 + (j // cols) * (Hd + 30)
        sheet.paste(im, (x, y))
        dd.text((x, y + Hd + 6), f"{t:.2f}s", fill="black")
    sheet.save(path, quality=82)


def static_intervals(mp4, thr=0.25, min_len=1.0):
    """visual-activity analysis: mean absolute difference between consecutive frames (grey, 135x240);
    returns intervals longer than min_len seconds where almost nothing changes (for review, not a quality score)"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "scale=135:240,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 240, 135).astype(np.float32)
    mad = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    out, start = [], None
    for i, v in enumerate(mad):
        if v < thr and start is None:
            start = i
        if (v >= thr or i == len(mad) - 1) and start is not None:
            if (i - start) / FPS >= min_len:
                out.append((round(start / FPS, 2), round(i / FPS, 2)))
            start = None
    return out


def main(mode):
    out = HERE.parent / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    R.BEAT_GAP = PACE["gap"]
    timeline, parts = R.narrate(beats, out, lead_in=PACE["lead"], cta=None)
    T = times(timeline)
    sfx3.SOUNDS["trace_a"] = lambda: P4.trace_sound(.55)
    sfx3.SOUNDS["trace_b"] = lambda: P4.trace_sound(.45)
    end_t = timeline[-1]["end"] + PACE["tail"]
    caps = Captions(timeline, end_t)
    caps.phrases = meaning_phrases(timeline)
    (out / "timeline.json").write_text(json.dumps(timeline, indent=1, default=float))
    if mode == "test":
        tests = {"A_opening": [0, .2, .35, .45, .6, .8, 1.0, 1.3],
                 "B_mechanism": [T["copy"] + x for x in (-.1, .15, .3, .5, .7)] + [T["rebase75"] + x for x in (.1, .3, .6)],
                 "C_signature": [T["squeeze"] + x for x in (-.05, .05, .15, .25, .35, .5, .7, .9)],
                 "D_final": [T["b2"] + x for x in (.1, .4, .8)] + [T["100"] + .3, T["third"] + .3, T["b3"] + .2, T["b3"] + .45, T["net"] + .4],
                 "E_cta": [T["cta"] + x for x in (-.05, .1, .3, .8)] + [end_t - 1.0, end_t - .5, end_t - .1, end_t - .03]}
        for k, ts in tests.items():
            render_frames(timeline, T, caps, ts, f"/home/claude/scratch/v7{VERSION}-{k}.jpg")
        print("times", {k: round(v, 2) for k, v in T.items()}, "end", round(end_t, 2))
        return
    silent = out / "video.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    collisions, mismatches = [], []
    for i in range(int(end_t * FPS)):
        t = i / FPS
        img = frame(t, timeline, caps, T)
        boxes = LOG[:] + (V2.caption_boxes(caps, t) if t < T["cta"] - .08 else [])   # the CTA block replaces the caption
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                (ta, (x0, y0, x1, y1)), (tb, (u0, v0, u1, v1)) = boxes[a], boxes[b]
                if ta != tb and x0 < u1 and u0 < x1 and y0 < v1 and v0 < y1:
                    collisions.append((round(t, 2), ta, tb))
        mismatches += [(round(t, 2), w, s, e) for w, s, e in DISPLAY if s != e]
        p.stdin.write(np.array(img.convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    env = music_dip(T)
    orig = R.score_mod.compose

    def compose(total, seed=1, bpm=None):
        mus, info = orig(total, seed=seed)
        x = np.arange(len(mus)) / R.MSR
        g = np.convolve(env(x).astype(np.float32), np.ones(int(.08 * R.MSR)) / int(.08 * R.MSR), "same").astype(np.float32)
        return mus * (g[:, None] if mus.ndim == 2 else g), info
    R.score_mod.compose = compose
    R.build_audio(out, parts, timeline, sound_events(T), end_t, seed=4127)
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
        rep = R.qc(mp4, timeline, caps, R.write_srt(out / f"{ID}.srt", timeline, end_t), [], end_t, 4126, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(end_t, 2)
    rep["text_collision_frames"] = len({c[0] for c in collisions})
    rep["text_collisions"] = collisions[:30]
    rep["numeric_mismatches"] = mismatches[:30]
    rep["times"] = {k: round(v, 2) for k, v in T.items()}
    rep["static_intervals"] = static_intervals(mp4)
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("text_collisions", "times")}, indent=1))
    print("collisions:", Counter((a, b) for _, a, b in collisions))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "full")
