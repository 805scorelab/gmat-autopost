"""Typography as a graphic material: variable-weight sprites, anchors on the cap height, kinetic counters,
per-glyph reveals with rise and weight animation, phrase captions, and a per-frame collision registry."""
import functools
import pathlib
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .gfx import over, transform

FONTS = pathlib.Path(__file__).resolve().parents[2] / "fonts"
FILES = {"mont": "Montserrat[wght].ttf", "inter": "Inter-Bold.otf", "inter_sb": "Inter-SemiBold.otf",
         "inter_m": "Inter-Medium.otf"}
REG = []          # (tag, (x0, y0, x1, y1)) of every text drawn this frame


@functools.lru_cache(512)
def font(px, weight=800, fam="mont"):
    f = ImageFont.truetype(str(FONTS / FILES[fam]), int(px))
    if fam == "mont":
        f.set_variation_by_axes([int(weight)])
    return f


@functools.lru_cache(4096)
def sprite(s, px, weight=800, col=(6, 20, 43), fam="mont"):
    """RGBA sprite of s; returns (array, baseline origin x, baseline origin y, advance, cap height)"""
    f = font(px, weight, fam)
    l, t, r, b = f.getbbox(s, anchor="ls")
    cap = -f.getbbox("H", anchor="ls")[1]
    pad = 4
    im = Image.new("RGBA", (max(1, r - l + 2 * pad), max(1, b - t + 2 * pad)), tuple(col) + (0,))
    ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=tuple(col) + (255,), anchor="ls")
    return np.asarray(im).copy(), pad - l, pad - t, f.getlength(s), cap


def measure(s, px, weight=800, fam="mont"):
    _, _, _, adv, cap = sprite(s, px, weight, (0, 0, 0), fam)
    return adv, cap


TEXT = []          # every string drawn this frame (key, text): read by the numerical-integrity audit


def put(img, s, x, y, px, weight=800, col=(6, 20, 43), anchor="mm", alpha=1.0, scale=1.0, fam="mont", tag=None):
    """draw s; anchor letters: l/m/r horizontally, t/m/s (cap top / cap middle / baseline) vertically.
    Returns the ink box and logs it for collision checks when tagged."""
    if not s or alpha <= 0.003:
        return None
    TEXT.append((tag or f"@{int(round(x / 20)) * 20},{int(round(y / 20)) * 20}", s))
    arr, ox, oy, adv, cap = sprite(s, px, weight, tuple(col), fam)
    bx = {"l": 0, "m": adv / 2, "r": adv}[anchor[0]]
    by = {"t": -cap, "m": -cap / 2, "s": 0}[anchor[1]]
    if scale != 1.0:
        arr = transform(arr, scale)
        ox, oy, bx, by = ox * scale, oy * scale, bx * scale, by * scale
    x0, y0 = x - bx - ox, y - by - oy
    over(img, arr, x0, y0, alpha)
    box = (x0, y0, x0 + arr.shape[1], y0 + arr.shape[0])
    if tag:
        REG.append((tag, box))
    return box


def count(t, t0, dur, a, b, ease=None):
    """numerical choreography: value moving from a to b (caller formats; integers stay integers)"""
    from .motion import prog
    k = prog(t, t0, dur, ease) if ease else min(1, max(0, (t - t0) / dur)) if dur > 0 else 1.0
    return a + (b - a) * k


def type_on(img, s, x, y, k, px, weight=800, col=(6, 20, 43), anchor="m", rise=26, spread=0.55, w_from=None,
            fam="mont", tag=None, alpha=1.0):
    """per-glyph reveal at progress k (0..1): each glyph rises into place and fades in, staggered; optional weight
    animation from w_from to weight. Baseline at y; anchor l/m/r horizontally."""
    if k <= 0:
        return None
    f = font(px, weight, fam)
    adv = f.getlength(s)
    x0 = x - {"l": 0, "m": adv / 2, "r": adv}[anchor]
    n = len(s)
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        ki = min(1, max(0, (k * (1 + spread) - spread * i / max(1, n - 1))))
        if ki <= 0:
            continue
        e = 1 - (1 - ki) ** 3
        wgt = weight if w_from is None else int(round((w_from + (weight - w_from) * e) / 50) * 50)
        gx = x0 + font(px, weight, fam).getlength(s[:i])
        put(img, ch, gx, y + rise * (1 - e), px, wgt, col, "ls", alpha * e, fam=fam)
    box = (x0, y - measure(s, px, weight, fam)[1], x0 + adv, y + px * .25)
    if tag:
        REG.append((tag, box))
    return box


def collisions(reg=None):
    reg = REG if reg is None else reg
    out = []
    for i in range(len(reg)):
        for j in range(i + 1, len(reg)):
            (ta, (a0, b0, a1, b1)), (tb, (c0, d0, c1, d1)) = reg[i], reg[j]
            if ta != tb and a0 < c1 and c0 < a1 and b0 < d1 and d0 < b1:
                out.append((ta, tb))
    return out


class Caption:
    """phrase captions: one sentence or half-sentence at a time, spoken words solid, the rest dimmed,
    *emphasis* words in the accent. Position and colours belong to each visual world."""

    def __init__(self, timeline, end_t, y=1560, ink=(6, 20, 43), accent=(1, 119, 77), dim=0.38, px=54, maxw=820,
                 lead=0.1, cx=540):
        self.y, self.ink, self.accent, self.dim, self.px, self.maxw, self.lead, self.cx = y, ink, accent, dim, px, maxw, lead, cx
        self.end_t = end_t
        words = [(w, t) for b in timeline for w, t in b["words"]]
        sents, cur = [], []
        for w, t in words:
            cur.append((w, t))
            if re.search(r"[.?!]\*?$", w):
                sents.append(cur)
                cur = []
        if cur:
            sents.append(cur)
        self.phrases = []
        for s in sents:
            if len(s) <= 7:
                self.phrases.append(s)
                continue
            cm = [i + 1 for i, (w, _) in enumerate(s[:-1]) if re.search(r"[,:]\*?$", w) and 2 <= i + 1 <= len(s) - 2]
            c = min(cm, key=lambda c: abs(c - len(s) / 2)) if cm else (len(s) + 1) // 2
            self.phrases += [s[:c], s[c:]]
        self.hide = []        # (t0, t1) windows with no caption (e.g. a typographic CTA replaces it)

    def draw(self, img, t, tag="caption"):
        if any(a <= t < b for a, b in self.hide):
            return None
        for k, ph in enumerate(self.phrases):
            t0 = ph[0][1] - self.lead - .08
            t1 = self.phrases[k + 1][0][1] - self.lead - .08 if k + 1 < len(self.phrases) else self.end_t
            if not (t0 <= t < t1):
                continue
            toks = [(w.replace("*", ""), "*" in w, wt) for w, wt in ph]
            sp = measure(" ", self.px, 0, "inter")[0]
            mw = lambda w, e: measure(w, self.px * (1.04 if e else 1), 850 if e else 0, "mont" if e else "inter")[0]
            lines, cur, cw = [], [], 0
            for tok in toks:
                wl = mw(tok[0], tok[1])
                if cur and cw + sp + wl > self.maxw:
                    lines.append(cur)
                    cur, cw = [], 0
                cur.append(tok)
                cw += (sp if cw else 0) + wl
            lines.append(cur)
            if len(lines) == 2:                     # balance two lines: never a one-word orphan
                flat = lines[0] + lines[1]
                wd = lambda ws: sum(mw(w, e) for w, e, _ in ws) + sp * (len(ws) - 1)
                c = min(range(1, len(flat)), key=lambda c: max(wd(flat[:c]), wd(flat[c:])))
                if max(wd(flat[:c]), wd(flat[c:])) <= self.maxw:
                    lines = [flat[:c], flat[c:]]
            lh = self.px * 1.3
            y = self.y - lh * (len(lines) - 1) / 2
            box = [1e9, 1e9, -1e9, -1e9]
            for ln in lines:
                total = sum(mw(w, e) for w, e, _ in ln) + sp * (len(ln) - 1)
                x = self.cx - total / 2
                for w, emph, wt in ln:
                    spoken = t >= wt - self.lead
                    if emph:
                        b = put(img, w, x, y, self.px * 1.04, 850, self.accent, "lm", 1.0 if spoken else self.dim, fam="mont")
                    else:
                        b = put(img, w, x, y, self.px, 0, self.ink, "lm", 1.0 if spoken else self.dim, fam="inter")
                    box = [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
                    x += mw(w, emph) + sp
                y += lh
            REG.append((tag, tuple(box)))
            return tuple(box)
        return None


def cta_block(img, lines, y, t, t0, ink=(6, 20, 43), accent=(1, 119, 77), px1=50, px2=62, gap=78, tag="cta"):
    """the complete sharing invitation, every word on screen at once from t0 (a short rise), never split across time.
    lines = (lead-in line, key line); returns the box"""
    from .motion import prog
    k = prog(t, t0, .35)
    if k <= 0:
        return None
    dy = 24 * (1 - k)
    b1 = put(img, lines[0], 540, y + dy, px1, 0, ink, "mm", k, fam="inter_sb")
    b2 = put(img, lines[1], 540, y + gap + dy, px2, 850, accent, "mm", k)
    box = (min(b1[0], b2[0]), b1[1], max(b1[2], b2[2]), b2[3])
    REG.append((tag, box))
    return box
