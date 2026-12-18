"""Studio sample (protocol v5.0 "Million-View Content Studio"): "Lose 50%, gain 50%".

A SAMPLE for the owner to judge, not a queued post (the publisher only posts v3 Reels, owner 13 to 14 Dec 2026).
Direction "paper ledger": one physical object (a value bar) that is cut, falls, grows and is copied; grounds change
paper -> forest -> mint -> paper; no chat mock-ups, no profile card, no blurred text, a 1.5 s brand ending.

Facts (verified in code below): 100 x 0.5 = 50; 50 x 1.5 = 75; 100 - 75 = 25; from 50 you need +100% to reach 100;
0.5 x 1.5 = 0.75.
Usage: source ~/voice-tools/env.sh && python3 studio/percent_sample.py
"""
import json
import math
import pathlib
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import reel3 as R  # noqa: E402
import sfx3  # noqa: E402

assert 100 * 0.5 == 50 and 50 * 1.5 == 75 and 100 - 75 == 25 and 50 * 2 == 100 and 0.5 * 1.5 == 0.75

ID = "studio-sample-percent"
OUT = HERE.parent / "out" / ID
W, H, FPS = 1080, 1920, 30
PAPER, FOREST, MINT = R.hex2rgb("#F6F8F4"), R.hex2rgb("#013923"), R.C("accent")
INK, DEEP, TRAP = R.hex2rgb("#06142B"), R.C("accent2"), R.hex2rgb("#E5484D")
BASE, UNIT, BAR_W = 1250, 7.6, 300          # bar baseline (px), px per dollar, bar width
CX = 500                                     # centre of the safe area (left 90, right 170)
CAP_Y = 1362                                 # caption centre (zone 1300 to 1440: above the bottom safe line)

beats = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="Are you back where you started?", show="Are you back where you *started?*"),
    R.Beat(say="No. You have seventy five dollars.", show="*No.* You have *$75.*"),
    R.Beat(say="The drop took half of one hundred. The climb only added half of fifty.",
           show="The drop took half of *100.* The climb only added half of *50.*"),
    R.Beat(say="So after losing half, you need to gain one hundred percent just to get back.",
           show="So after losing half, you need to gain *100%* just to get back."),
    R.Beat(say="That is the rule on the GMAT. Never add percent changes. Multiply them.",
           show="That is the rule on the GMAT. *Never add* percent changes. *Multiply* them."),
    R.Beat(say="Half, times one and a half, is three quarters.",
           show="Half, times one and a half, is *three quarters.*"),
]


# ----------------------------------------------------------------------------------------------- motion language
def bezier(p1x, p1y, p2x, p2y):
    """cubic-bezier easing like CSS; solved by bisection (enough for 30 fps)."""
    def f(k):
        k = min(1.0, max(0.0, k))
        lo, hi = 0.0, 1.0
        for _ in range(22):
            u = (lo + hi) / 2
            x = 3 * (1 - u) ** 2 * u * p1x + 3 * (1 - u) * u * u * p2x + u ** 3
            lo, hi = (u, hi) if x < k else (lo, u)
        u = (lo + hi) / 2
        return 3 * (1 - u) ** 2 * u * p1y + 3 * (1 - u) * u * u * p2y + u ** 3
    return f


PRECISE = bezier(0.16, 1, 0.3, 1)      # entrances
CONTROL = bezier(0.65, 0, 0.35, 1)     # transformations
NATURAL = bezier(0.4, 0, 0.2, 1)       # moves


def prog(t, t0, dur, ease=PRECISE):
    if t <= t0:
        return 0.0
    if dur <= 0 or t >= t0 + dur:
        return 1.0
    return ease((t - t0) / dur)


def lerp(a, b, k):
    return a + (b - a) * k


# ----------------------------------------------------------------------------------------------- drawing helpers
def F(kind, px):
    return R.font(kind, int(px))


def text(d, xy, s, kind, px, fill, anchor="mm", alpha=255):
    fill = tuple(fill[:3]) + (int(alpha),)
    d.text(xy, s, font=F(kind, px), fill=fill, anchor=anchor)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


GRAIN = None
_GROUNDS = {}


def ground(rgb):
    key = tuple(rgb)
    if key not in _GROUNDS:
        _GROUNDS[key] = _ground(rgb)
    return _GROUNDS[key].copy()


def _ground(rgb):
    global GRAIN
    if GRAIN is None:   # static paper grain and a soft vignette, computed once at quarter size
        rng = np.random.default_rng(7)
        g = cv2.resize(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (W, H))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = 1 - 0.10 * (((xx - (W / 2)) / (W / 2)) ** 2 + ((yy - H * .45) / (H * .62)) ** 2)
        GRAIN = (g * 2.2, vig)
    g, vig = GRAIN
    base = np.empty((H, W, 3), np.float32)
    base[:] = rgb
    base = base * vig[..., None] + g[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def shadow(img, box, strength=0.22, off=18, blur=28):
    """soft contact shadow under a rectangle, blurred at quarter size"""
    x0, y0, x1, y1 = [int(v) for v in box]
    m = np.zeros((H // 4, W // 4), np.float32)
    cv2.rectangle(m, (x0 // 4, (y0 + off) // 4), (x1 // 4, (y1 + off) // 4), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), blur / 4)
    m = cv2.resize(m, (W, H))
    a = Image.fromarray((m * 255 * strength).astype(np.uint8))
    sh = Image.new("RGBA", (W, H), (0, 20, 10, 0))
    sh.putalpha(a)
    img.paste(sh, (0, 0), sh)


def dashed_rect(d, box, color, dash=22, gap=14, width=5, alpha=255):
    x0, y0, x1, y1 = box
    col = tuple(color[:3]) + (int(alpha),)
    for (ax, ay, bx, by) in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
        L = math.hypot(bx - ax, by - ay)
        n = int(L // (dash + gap)) + 1
        for k in range(n):
            s, e = k * (dash + gap) / L, min(1, (k * (dash + gap) + dash) / L)
            d.line([(ax + (bx - ax) * s, ay + (by - ay) * s), (ax + (bx - ax) * e, ay + (by - ay) * e)],
                   fill=col, width=width)


def hatch(img, box, color, alpha=110, step=22, width=6):
    x0, y0, x1, y1 = [int(v) for v in box]
    if y1 - y0 < 2:
        return
    tile = Image.new("RGBA", (x1 - x0, y1 - y0), tuple(color) + (int(alpha * .35),))
    d = ImageDraw.Draw(tile)
    for k in range(-(y1 - y0), x1 - x0, step):
        d.line([(k, y1 - y0), (k + (y1 - y0), 0)], fill=tuple(color) + (int(alpha),), width=width)
    img.paste(tile, (x0, y0), tile)


def bar(img, d, x0, value, color, top_value=None, label=None, label_color=INK, w=BAR_W):
    y1 = BASE
    y0 = BASE - value * UNIT
    shadow(img, (x0, y0, x0 + w, y1))
    d.rounded_rectangle((x0, y0, x0 + w, y1), radius=10, fill=tuple(color) + (255,))
    return y0


def headline(d, t, items, y=330, color=INK):
    """items: list of (t_in, string, px). The newest replaces the previous: old lifts 40 px and fades (220 ms),
    new rises 40 px with the precision curve (320 ms). No blur."""
    for k, (t_in, s, px) in enumerate(items):
        if t < t_in:
            continue
        nxt = items[k + 1][0] if k + 1 < len(items) else 1e9
        a_in = prog(t, t_in, 0.32)
        a_out = prog(t, nxt, 0.22, NATURAL)
        if a_out >= 1:
            continue
        dy = 40 * (1 - a_in) - 40 * a_out
        while px > 40 and F("headline", px).getlength(s) > 800:
            px -= 4
        text(d, (CX, y + dy), s, "headline", px, color, alpha=255 * a_in * (1 - a_out))


# ----------------------------------------------------------------------------------------------- captions
class Captions:
    """Phrase captions (at most 7 words), Inter 54 px, spoken words solid, the rest of the phrase at 38 %,
    *emphasis* words in the scene's accent. No bounce, no blur."""

    def __init__(self, timeline, end_t):
        words = [(w, t) for b in timeline for w, t in b["words"]]
        self.phrases = R.chunk_phrases(words)
        self.end_t = end_t
        self.boxes = []
        self._done = set()

    def draw(self, img, t, ink, accent):
        d = ImageDraw.Draw(img, "RGBA")
        for k, ph in enumerate(self.phrases):
            t0 = ph[0][1] - R.WORD_LEAD - 0.08
            t1 = self.phrases[k + 1][0][1] - R.WORD_LEAD - 0.08 if k + 1 < len(self.phrases) else self.end_t
            if not (t0 <= t < t1):
                continue
            f = F("regular_bold", 56)
            sp = f.getlength(" ")
            toks = [(w.replace("*", ""), w.startswith("*") or w.endswith("*"), wt) for w, wt in ph]
            lines, cur, cw = [], [], 0
            for tok in toks:                                   # wrap to the safe width (820 px)
                wl = f.getlength(tok[0])
                if cur and cw + sp + wl > 780:
                    lines.append(cur)
                    cur, cw = [], 0
                cur.append(tok)
                cw += (sp if cw else 0) + wl
            lines.append(cur)
            if len(lines) == 2:                                # balance two lines (no orphan word)
                flat = lines[0] + lines[1]
                def width(ws):
                    return sum(f.getlength(w) for w, _, _ in ws) + sp * (len(ws) - 1)
                cut = min(range(1, len(flat)), key=lambda c: max(width(flat[:c]), width(flat[c:])))
                if max(width(flat[:cut]), width(flat[cut:])) <= 780:
                    lines = [flat[:cut], flat[cut:]]
            lh = 70
            y = CAP_Y - lh * len(lines) / 2
            for ln in lines:
                total = sum(f.getlength(w) for w, _, _ in ln) + sp * (len(ln) - 1)
                x = CX - total / 2
                for w, emph, wt in ln:
                    spoken = t >= wt - R.WORD_LEAD
                    col = accent if emph else ink
                    d.text((x, y + 52), w, font=f, fill=tuple(col) + (255 if spoken else 97,), anchor="ls")
                    if k not in self._done:
                        self.boxes.append((x, y, x + f.getlength(w), y + lh))
                    x += f.getlength(w) + sp
                y += lh
            self._done.add(k)


# ----------------------------------------------------------------------------------------------- the film
def word_time(tl, i, word):
    for w, t in tl[i]["words"]:
        if w.replace("*", "").lower().strip(".,?!").startswith(word):
            return t
    raise KeyError((i, word))


def frame(t, tl, caps, end_t):
    b = [x["start"] for x in tl]
    t_fall, t_climb = word_time(tl, 0, "falls") + 0.05, word_time(tl, 0, "climbs") + 0.05
    t_ghost, t_no = b[1], word_time(tl, 2, "no")
    t_lost, t_gain = word_time(tl, 3, "drop"), word_time(tl, 3, "climb")
    t_sig, t_copy, t_100 = b[4], word_time(tl, 4, "gain") - 0.1, word_time(tl, 4, "100%")
    t_rule, t_never, t_mult = b[5], word_time(tl, 5, "never"), word_time(tl, 5, "multiply")
    t_eq = b[6]
    t_half, t_x, t_eq3 = word_time(tl, 6, "half"), word_time(tl, 6, "times"), word_time(tl, 6, "three")
    t_end = word_time(tl, 6, "follow") - 0.15

    # ---------------------------------------------------------------- act 1 (paper): the cut, the fall, the climb
    if t < t_lost - 0.05:
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        cam = 1 + 0.045 * prog(t, t_no, 1.6, NATURAL)            # slow push-in on "No."
        x0 = CX - BAR_W / 2 - 50          # leave room on the right for the value label
        cut = prog(t, t_fall, 0.22, NATURAL)                    # the cut line draws across (220 ms)
        fall = max(0.0, t - (t_fall + 0.24))                    # then the top half drops (gravity)
        grow = prog(t, t_climb, 0.55, CONTROL)
        value = 50 + 25 * grow if t >= t_fall + 0.24 else 100
        if t >= t_ghost:                                        # ghost of where you started
            dashed_rect(d, (x0, BASE - 100 * UNIT, x0 + BAR_W, BASE), INK, alpha=150 * prog(t, t_ghost, 0.4))
            text(d, (x0 - 34, BASE - 100 * UNIT), "$100", "regular_bold", 44, INK, "rm",
                 alpha=170 * prog(t, t_ghost, 0.4))
        if t >= t_no:                                           # the missing quarter, hatched in red
            k = prog(t, t_no, 0.45, CONTROL)
            hatch(img, (x0, BASE - 100 * UNIT, x0 + BAR_W, BASE - 100 * UNIT + 25 * UNIT * k), TRAP)
            text(d, (x0 + BAR_W + 40, BASE - 87.5 * UNIT), "\u2212$25", "emphasis", 76, TRAP, "lm", alpha=255 * k)
        top = bar(img, d, x0, value if t >= t_fall + 0.24 else 100, FOREST)
        if grow > 0:                                            # the climb, in mint, on top of the half
            d.rounded_rectangle((x0, BASE - value * UNIT, x0 + BAR_W, BASE - 50 * UNIT), radius=10,
                                fill=tuple(MINT) + (255,))
        if t_fall <= t < t_fall + 0.24 + 0.05:                  # dashed cut line
            yc = BASE - 50 * UNIT
            d.line([(x0 - 40, yc), (x0 - 40 + (BAR_W + 80) * cut, yc)], fill=tuple(TRAP) + (255,), width=6)
        if fall > 0 and fall < 1.2:                             # the cut half falls away and turns
            piece = Image.new("RGBA", (BAR_W, int(50 * UNIT)), tuple(FOREST) + (255,))
            ang = 14 * fall ** 1.5
            pr = piece.rotate(ang, resample=Image.BICUBIC, expand=True)
            py = BASE - 100 * UNIT + 1600 * fall ** 2
            px = x0 + 90 * fall - (pr.width - BAR_W) / 2
            fade = 1 - prog(fall, 0.55, 0.5, NATURAL)
            pr.putalpha(Image.fromarray((np.array(pr.getchannel("A")) * fade).astype(np.uint8)))
            img.paste(pr, (int(px), int(py)), pr)
        shown = 100 if t < t_fall + 0.24 else round(value)
        la = 1.0 if t < t_fall + 0.24 else prog(t, t_fall + 0.24, 0.25)     # new value label settles in
        text(d, (x0 + BAR_W + 40, top + 50 - 24 * (1 - la)), f"${shown}", "emphasis", 108, INK, "lm", alpha=255 * la)
        headline(d, t, [(0.0, "\u221250%, then +50% = ?", 104), (t_ghost, "Back to $100?", 112),
                        (t_no, "No.", 150)])
        if cam > 1.0005:
            img = camera(img, cam, (CX, BASE - 60 * UNIT))
        caps.draw(img, t, INK, DEEP)
        return img

    # ---------------------------------------------------------------- act 2 (paper): why, side by side
    if t < t_sig:
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        k1 = prog(t, t_lost - 0.05, 0.5, PRECISE)                 # the lost half drops back in from above
        k2 = prog(t, t_gain, 0.5, PRECISE)                        # the gained quarter rises from below
        xa, xb = 170, 610
        ya = lerp(-500, 0, k1)
        if k1 > 0:
            shadow(img, (xa, BASE - 50 * UNIT + ya, xa + BAR_W, BASE + ya))
            d.rounded_rectangle((xa, BASE - 50 * UNIT + ya, xa + BAR_W, BASE + ya), 10, fill=tuple(FOREST) + (255,))
            text(d, (xa + BAR_W / 2, BASE - 50 * UNIT + ya - 150), "\u2212$50", "emphasis", 120, INK, alpha=255 * k1)
            text(d, (xa + BAR_W / 2, BASE - 50 * UNIT + ya - 62), "half of $100", "regular", 42, INK, alpha=220 * k1)
        if k2 > 0:
            h2 = 25 * UNIT * k2
            shadow(img, (xb, BASE - h2, xb + BAR_W, BASE))
            d.rounded_rectangle((xb, BASE - h2, xb + BAR_W, BASE), 10, fill=tuple(MINT) + (255,))
            text(d, (xb + BAR_W / 2, BASE - 25 * UNIT - 150), "+$25", "emphasis", 120, INK, alpha=255 * k2)
            text(d, (xb + BAR_W / 2, BASE - 25 * UNIT - 62), "half of $50", "regular", 42, INK, alpha=220 * k2)
        headline(d, t, [(t_lost - 0.05, "Same 50%.", 112), (t_gain, "Smaller base.", 112)])
        caps.draw(img, t, INK, DEEP)
        return img

    # ---------------------------------------------------------------- act 3 (forest): the signature, +100%
    if t < t_rule:
        img = ground(FOREST)
        d = ImageDraw.Draw(img, "RGBA")
        x0 = CX - BAR_W / 2
        dashed_rect(d, (x0, BASE - 100 * UNIT, x0 + BAR_W, BASE), MINT, alpha=200)
        text(d, (x0 - 34, BASE - 100 * UNIT), "$100", "regular_bold", 44, MINT, "rm", alpha=220)
        bar(img, d, x0, 50, PAPER)
        text(d, (x0 + BAR_W / 2, BASE - 25 * UNIT), "$50", "emphasis", 96, FOREST)
        k = prog(t, t_copy, 0.62, CONTROL)                        # a copy of the half lifts off and lands on top
        if k > 0:
            arc = math.sin(math.pi * k) * 120
            cx = x0 + lerp(BAR_W + 60, 0, k) + arc * 0.4
            cy = lerp(BASE - 50 * UNIT, BASE - 100 * UNIT, k) - arc
            shadow(img, (cx, cy, cx + BAR_W, cy + 50 * UNIT), strength=0.35 * (1 - k) + 0.1)
            d.rounded_rectangle((cx, cy, cx + BAR_W, cy + 50 * UNIT), 10, fill=tuple(MINT) + (255,))
            text(d, (cx + BAR_W / 2, cy + 25 * UNIT), "+$50", "emphasis", 96, FOREST)
        headline(d, t, [(t_sig, "Lost half?", 112), (t_100, "+100%", 230)], y=350, color=MINT)
        caps.draw(img, t, PAPER, MINT)
        return img

    # ---------------------------------------------------------------- act 4 (mint): the rule, typography
    if t < t_end:
        img = ground(MINT)
        d = ImageDraw.Draw(img, "RGBA")
        if t < t_eq:
            k = prog(t, t_rule, 0.35)
            text(d, (CX, 760), "\u221250% + 50%", "emphasis", 150, FOREST, alpha=255 * k)
            s = prog(t, t_never, 0.3, NATURAL)                     # strike-through draws on "Never add"
            if s > 0:
                w = F("emphasis", 150).getlength("\u221250% + 50%")
                d.line([(CX - w / 2 - 20, 770), (CX - w / 2 - 20 + (w + 40) * s, 770)],
                       fill=tuple(TRAP) + (255,), width=14)
            m = prog(t, t_mult, 0.4)
            if m > 0:
                text(d, (CX, 1040 + 30 * (1 - m)), "\u00d7", "emphasis", 300, FOREST, alpha=255 * m)
            headline(d, t, [(t_rule, "The GMAT rule", 100), (t_never, "Never add.", 120), (t_mult, "Multiply.", 120)],
                     color=FOREST)
        else:
            rows = [(t_half, "0.5", FOREST), (t_x, "\u00d7 1.5", FOREST), (t_eq3, "= 0.75", DEEP)]
            for k, (ti, s, col) in enumerate(rows):
                a = prog(t, ti, 0.34)
                if a > 0:
                    text(d, (CX, 560 + k * 230 + 40 * (1 - a)), s, "emphasis", 200 if k < 2 else 230, col, alpha=255 * a)
            a = prog(t, t_eq3 + 0.25, 0.4)
            text(d, (CX, 1180), "of your money", "regular_bold", 52, FOREST, alpha=230 * a)
            headline(d, t, [(t_eq, "Multiply.", 120)], color=FOREST)
        caps.draw(img, t, INK, DEEP)
        return img

    # ---------------------------------------------------------------- ending (paper, 1.5 s): back to the bar
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    x0 = CX - BAR_W / 2 - 50          # leave room on the right for the value label
    k = prog(t, t_end, 0.35)
    dashed_rect(d, (x0, BASE - 100 * UNIT, x0 + BAR_W, BASE), INK, alpha=150)
    hatch(img, (x0, BASE - 100 * UNIT, x0 + BAR_W, BASE - 75 * UNIT), TRAP)
    bar(img, d, x0, 75, FOREST)
    d.rounded_rectangle((x0, BASE - 75 * UNIT, x0 + BAR_W, BASE - 50 * UNIT), 10, fill=tuple(MINT) + (255,))
    text(d, (CX, 330), "805 Score Lab", "headline", 96, INK, alpha=255 * k)
    text(d, (CX, 420), "@805scorelab", "regular_bold", 48, DEEP, alpha=255 * k)
    caps.draw(img, t, INK, DEEP)
    return img


def camera(img, s, center):
    a = np.array(img)
    M = np.float32([[s, 0, center[0] * (1 - s)], [0, s, center[1] * (1 - s)]])
    return Image.fromarray(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))


# ----------------------------------------------------------------------------------------------- sound
def snip():
    sr = sfx3.SR
    n = int(0.09 * sr)
    rng = np.random.default_rng(3)
    x = np.zeros(int(0.16 * sr), np.float32)
    for k, at in enumerate((0.0, 0.055)):                     # two blade clicks
        b = rng.normal(0, 1, n).astype(np.float32) * np.exp(-np.linspace(0, 9, n)).astype(np.float32)
        b = sfx3._band(b, 2500, 9000)
        i = int(at * sr)
        x[i:i + n] += b * (0.8 if k else 1.0)
    return sfx3._norm(x, 0.7)


def thock():
    sr = sfx3.SR
    tt = np.arange(int(0.22 * sr)) / sr
    body = np.sin(2 * np.pi * 150 * tt * (1 - 0.35 * tt)) * np.exp(-tt * 26)
    click = np.random.default_rng(5).normal(0, 1, len(tt)) * np.exp(-tt * 180) * 0.4
    return sfx3._norm((body + click).astype(np.float32), 0.75)


sfx3.SOUNDS.update(snip=snip, thock=thock)


def sound_events(tl):
    b = [x["start"] for x in tl]
    return [("snip", word_time(tl, 0, "falls") + 0.05), ("swell_down", word_time(tl, 0, "falls") + 0.3),
            ("swell_up", word_time(tl, 0, "climbs") + 0.05), ("pen", word_time(tl, 2, "no")),
            ("thock", word_time(tl, 3, "drop") + 0.35), ("swell_up", word_time(tl, 3, "climb")),
            ("thock", word_time(tl, 4, "gain") - 0.1 + 0.62), ("lock", word_time(tl, 4, "100%") + 0.02),
            ("pen", word_time(tl, 5, "never") + 0.15), ("tap", word_time(tl, 5, "multiply")),
            ("tap", word_time(tl, 6, "half")), ("tap", word_time(tl, 6, "times")), ("chime", word_time(tl, 6, "three")),
            ("soft", word_time(tl, 6, "follow") - 0.15)] if "soft" in sfx3.SOUNDS else \
        [("snip", word_time(tl, 0, "falls") + 0.05), ("swell_up", word_time(tl, 0, "climbs") + 0.05),
         ("pen", word_time(tl, 2, "no")), ("thock", word_time(tl, 3, "drop") + 0.35),
         ("swell_up", word_time(tl, 3, "climb")), ("thock", word_time(tl, 4, "gain") + 0.52),
         ("lock", word_time(tl, 4, "100%") + 0.02), ("pen", word_time(tl, 5, "never") + 0.15),
         ("tap", word_time(tl, 5, "multiply")), ("tap", word_time(tl, 6, "half")), ("tap", word_time(tl, 6, "times")),
         ("chime", word_time(tl, 6, "three"))]


# ----------------------------------------------------------------------------------------------- render
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, OUT, lead_in=0.12)
    end_t = timeline[-1]["end"] + 0.55
    total = end_t
    caps = Captions(timeline, end_t)
    (OUT / "timeline.json").write_text(json.dumps(timeline, indent=1, default=float))
    silent = OUT / "video.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    n = int(total * FPS)
    for i in range(n):
        p.stdin.write(np.array(frame(i / FPS, timeline, caps, end_t).convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    R.build_audio(OUT, parts, timeline, sound_events(timeline), total, seed=4121)
    mp4 = OUT / f"{ID}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(OUT / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(OUT / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = R.qc(mp4, timeline, caps, R.write_srt(OUT / f"{ID}.srt", timeline, end_t), [], end_t, 4121, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(total, 2)
    (OUT / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
