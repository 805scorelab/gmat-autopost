"""Studio sample 02 (protocol V5.0 + V5.1 enforcement): "Lose 50%, gain 50%", physical chip stack.

Not queued (the publisher posts only v3 Reels, owner 13 to 14 Dec 2026). Two cuts are rendered for the V5.1
compression rule: A (full) and B (about 30% shorter). Every frame's text boxes are checked for collisions.

Facts (asserted): 20 chips x $5 = $100; half = 10 chips; +50% of 10 chips = 5 chips; 15 chips = $75;
from 10 chips you need +10 chips = +100% to get back to 20; 0.5 x 1.5 = 0.75.
Usage: source ~/voice-tools/env.sh && python3 studio/percent_v2.py [A|B]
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
sys.path.insert(0, str(HERE))
import reel3 as R  # noqa: E402
import sfx3  # noqa: E402
from percent_sample import (PRECISE, CONTROL, NATURAL, prog, lerp, F, ground, shadow, dashed_rect,  # noqa: E402
                            PAPER, FOREST, MINT, INK, DEEP, TRAP, Captions, camera, W, H, FPS)

CHIP, DOLLARS = 20, 5
assert CHIP * DOLLARS == 100 and CHIP // 2 == 10 and 10 * 0.5 == 5 and (10 + 5) * DOLLARS == 75
assert 10 * 2 == 20 and 0.5 * 1.5 == 0.75

CX = 500                       # centre of the safe area
BASE = 1215                    # centre of the bottom chip's top face
THICK = 33                     # px per chip in the stack
CW, CH = 300, 74               # chip face width and ellipse height

# ----------------------------------------------------------------------------------------------- scripts
LONG = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="You are not back to even. You have seventy five dollars.",
           show="You are *not* back to even. You have *$75.*"),
    R.Beat(say="The drop took half of one hundred. The climb only added half of fifty.",
           show="The drop took half of *100.* The climb only added half of *50.*"),
    R.Beat(say="So after losing half, you need to gain one hundred percent just to get back.",
           show="So after losing half, you need to gain *100%* just to get back."),
    R.Beat(say="On the GMAT, never add percent changes. Multiply them.",
           show="On the GMAT, *never add* percent changes. *Multiply* them."),
    R.Beat(say="Half, times one and a half, is three quarters.",
           show="Half, times one and a half, is *three quarters.*"),
]
SHORT = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="You have seventy five dollars. The climb was half of a smaller pile.",
           show="You have *$75.* The climb was half of a *smaller pile.*"),
    R.Beat(say="After losing half, you need to gain one hundred percent just to get back.",
           show="After losing half, you need to gain *100%* just to get back."),
    R.Beat(say="On the GMAT, never add percent changes. Multiply them.",
           show="On the GMAT, *never add* percent changes. *Multiply* them."),
]


# ----------------------------------------------------------------------------------------------- the chip (brand mark on every chip)
def make_chip(body, face, edge, ss=3):
    """A casino-style chip drawn at 3x and reduced (antialiased): side band, top face, edge inlays, '805' mark."""
    w, h, th = CW * ss, CH * ss, THICK * ss
    im = Image.new("RGBA", (w + 4 * ss, h + th + 4 * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(int(c * .72) for c in body)
    d.ellipse((0, th, w, h + th), fill=dark + (255,))                 # bottom rim
    d.rectangle((0, h / 2, w, h / 2 + th), fill=dark + (255,))        # side band
    for k in range(8):                                                # edge inlays on the side band
        x = w * (k + .5) / 8
        if abs(x - w / 2) < w * .46:
            d.rectangle((x - 9 * ss, h / 2 + 6 * ss, x + 9 * ss, h / 2 + th - 6 * ss), fill=tuple(edge) + (230,))
    d.ellipse((0, 0, w, h), fill=tuple(face) + (255,))               # top face
    d.ellipse((w * .16, h * .16, w * .84, h * .84), outline=tuple(edge) + (200,), width=3 * ss)
    f = F("emphasis", 30 * ss)
    d.text((w / 2, h / 2), "805", font=f, fill=tuple(edge) + (235,), anchor="mm")
    return im.resize((im.width // ss, im.height // ss), Image.LANCZOS)


GREEN_CHIP = make_chip(FOREST, (8, 84, 56), MINT)
MINT_CHIP = make_chip((126, 214, 165), MINT, FOREST)
PAPER_CHIP = make_chip((214, 220, 210), PAPER, FOREST)


def chip_at(img, chip, k, x0=None, dy=0.0, dx=0.0, rot=0.0, alpha=1.0):
    """chip number k in a stack (0 = bottom)"""
    x0 = CX - CW / 2 if x0 is None else x0
    c = chip
    if rot:
        c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        c = c.copy()
        c.putalpha(Image.fromarray((np.array(c.getchannel("A")) * alpha).astype(np.uint8)))
    y = BASE - k * THICK - CH / 2 + dy - (c.height - chip.height) / 2
    img.paste(c, (int(x0 + dx - (c.width - chip.width) / 2), int(y)), c)


def ghost_stack(d, n_from, n_to, color, x0=None, alpha=150):
    x0 = CX - CW / 2 if x0 is None else x0
    top = BASE - (n_to - 1) * THICK - CH / 2
    bot = BASE - n_from * THICK + CH / 2 - 4
    dashed_rect(d, (x0, top, x0 + CW, bot), color, alpha=alpha)


def stack_shadow(img, x0=None):
    x0 = CX - CW / 2 if x0 is None else x0
    shadow(img, (x0 + 10, BASE + THICK - 10, x0 + CW - 10, BASE + THICK + 26), strength=.35, off=0, blur=22)


# ----------------------------------------------------------------------------------------------- text with collision log
LOG = []


def text(d, xy, s, kind, px, fill, anchor="mm", alpha=255, tag="", maxw=800):
    while px > 30 and F(kind, px).getlength(s) > maxw:
        px -= 4
    f = F(kind, int(px))
    a = int(max(0, min(255, alpha)))
    if a <= 0:
        return
    d.text(xy, s, font=f, fill=tuple(fill[:3]) + (a,), anchor=anchor)
    if a > 20:
        LOG.append((tag or s, d.textbbox(xy, s, font=f, anchor=anchor)))


def headline(d, t, items, y=330, color=INK):
    for k, (t_in, s, px) in enumerate(items):
        if t < t_in:
            continue
        nxt = items[k + 1][0] if k + 1 < len(items) else 1e9
        a_in = 1.0 if t_in <= 0 else prog(t, t_in, 0.30)          # frame 0 starts complete
        a_out = prog(t, nxt - 0.20, 0.20, NATURAL)   # old leaves before new arrives
        if a_out >= 1:
            continue
        text(d, (CX, y + 36 * (1 - a_in) - 36 * a_out), s, "headline", px, color, alpha=255 * a_in * (1 - a_out),
             tag="headline")


class LoggedCaptions(Captions):
    def draw(self, img, t, ink, accent):
        n = len(self.boxes)
        super().draw(img, t, ink, accent)


def meaning_phrases(timeline):
    words = [(w, t) for b in timeline for w, t in b["words"]]
    sents, cur = [], []
    for w, t in words:
        cur.append((w, t))
        if w.replace("*", "").endswith((".", "?", "!")):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    out = []
    for snt in sents:
        if len(snt) <= 6:
            out.append(snt)
            continue
        comma = [i + 1 for i, (w, _) in enumerate(snt[:-1]) if w.replace("*", "").endswith(",") and 2 <= i + 1 <= len(snt) - 2]
        cut = min(comma, key=lambda c: abs(c - len(snt) / 2)) if comma else (len(snt) + 1) // 2
        out += [snt[:cut], snt[cut:]]
    return out


def caption_boxes(caps, t):
    """the caption block on screen at t, as one box (for collision checks)"""
    for k, ph in enumerate(caps.phrases):
        t0 = ph[0][1] - R.WORD_LEAD - 0.08
        t1 = caps.phrases[k + 1][0][1] - R.WORD_LEAD - 0.08 if k + 1 < len(caps.phrases) else caps.end_t
        if t0 <= t < t1:
            return [("caption", (90, 1290, 910, 1440))]
    return []


# ----------------------------------------------------------------------------------------------- the film
def wt(tl, i, word, nth=0):
    hits = [t for w, t in tl[i]["words"] if w.replace("*", "").lower().strip(".,?!").startswith(word)]
    return hits[nth]


def frame(t, tl, caps, end_t, cut):
    LOG.clear()
    long = cut == "A"
    t_fall, t_climb = wt(tl, 0, "falls") + 0.05, wt(tl, 0, "climbs") + 0.05
    t_75 = wt(tl, 1, "$75")
    t_why = wt(tl, 2, "drop") if long else wt(tl, 1, "climb", 0)
    i_sig = 3 if long else 2
    t_sig, t_need, t_100 = tl[i_sig]["start"], wt(tl, i_sig, "need"), wt(tl, i_sig, "100%")
    i_rule = i_sig + 1
    t_rule, t_never, t_mult = tl[i_rule]["start"], wt(tl, i_rule, "never"), wt(tl, i_rule, "multiply")
    t_follow = wt(tl, len(tl) - 1, "follow")
    sx = CX - CW / 2

    # ---------------------------------------------------------------- act 1: the question at frame 0, then the action
    if t < t_why - 0.05:
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        fall0 = t_fall
        n_green = CHIP
        if t >= fall0:
            n_green = 10
        stack_shadow(img)
        if t >= t_75 - 0.1:                                       # the answer: the gap where $25 used to be
            k = prog(t, t_75 - 0.1, 0.45, CONTROL)
            ghost_stack(d, 15, 20, TRAP, alpha=230 * k)
            text(d, (sx + CW + 40, BASE - 17.5 * THICK), "\u2212$25", "emphasis", 84, TRAP, "lm", alpha=255 * k, tag="lbl")
        for k in range(n_green):
            chip_at(img, GREEN_CHIP, k)
        # the top ten slide off to the right, one after another, and tumble out of frame
        for j in range(10):
            k = 10 + j
            st = fall0 + (9 - j) * 0.035
            if t < st:
                chip_at(img, GREEN_CHIP, k)
                continue
            u = t - st
            if u > 1.1:
                continue
            dx = -(260 * u + 900 * u * u)
            dy = 1500 * u * u - 120 * u
            chip_at(img, GREEN_CHIP, k, dx=dx, dy=dy, rot=40 * u * (1 + j * .05), alpha=1 - prog(u, .6, .45, NATURAL))
        # five mint chips drop in one by one
        for j in range(5):
            st = t_climb + j * 0.09
            if t < st:
                continue
            u = prog(t, st, 0.32, PRECISE)
            chip_at(img, MINT_CHIP, 10 + j, dy=-190 * (1 - u))
        # the value label
        if t < fall0:
            val, la = 100, 1.0
        elif t < t_climb:
            val, la = 50, prog(t, fall0 + .45, .25)
        else:
            val, la = 75, prog(t, t_climb + .45, .25)
        n_top = 20 if t < fall0 else (10 if t < t_climb + .45 else 15)
        if t < t_75 - 0.1 or True:
            lbl = f"${val}" if (t < t_climb or t >= t_75 - 0.1) else "$?"
            text(d, (sx + CW + 40, BASE - (n_top - 1) * THICK - 10 - 22 * (1 - la)), lbl, "emphasis", 104, INK, "lm",
                 alpha=255 * la, tag="lbl")
        # headline: the whole proposition at frame 0, then the answer
        headline(d, t, [(0.0, "\u221250%, then +50%.", 100), (t_75 - 0.1, "Not even.", 130)])
        text(d, (CX, 440), "Back to even?", "regular_bold", 58, DEEP, alpha=255 * (1 - prog(t, t_75 - 0.3, .2)), tag="sub")
        caps.draw(img, t, INK, DEEP)
        return img

    # ---------------------------------------------------------------- act 2: why (same 50%, smaller pile)
    if t < t_sig:
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        xa, xb = 150, 580
        # continuous move from act 1: the ten green chips slide left, the five mint chips slide right and settle
        k1 = prog(t, t_why - 0.05, 0.5, CONTROL)
        k2 = prog(t, t_why + 0.05, 0.55, CONTROL)
        t_lbl2 = (wt(tl, 2, "climb") if long else wt(tl, 1, "smaller")) - 0.1
        stack_shadow(img, lerp(sx, xa, k1))
        if k2 > .5:
            stack_shadow(img, xb)
        for k in range(10):
            chip_at(img, GREEN_CHIP, k, x0=lerp(sx, xa, k1))
        for j in range(5):
            lift = math.sin(math.pi * k2) * 60
            chip_at(img, MINT_CHIP, j, x0=lerp(sx, xb, k2), dy=-10 * THICK * (1 - k2) - lift)
        l1, l2 = prog(k1, .85, .15), prog(t, t_lbl2, .3)          # labels only once the chips have landed
        text(d, (xa + CW / 2, BASE - 10 * THICK - 120), "$50", "emphasis", 104, INK, alpha=255 * l1, tag="a")
        text(d, (xa + CW / 2, BASE - 10 * THICK - 45), "50% of $100", "regular_bold", 38, INK, alpha=220 * l1, tag="a2")
        text(d, (xb + CW / 2, BASE - 5 * THICK - 120), "$25", "emphasis", 104, INK, alpha=255 * l2, tag="b")
        text(d, (xb + CW / 2, BASE - 5 * THICK - 45), "50% of $50", "regular_bold", 38, INK, alpha=220 * l2, tag="b2")
        headline(d, t, [(t_why - 0.05, "Same 50%.", 110), (t_why + 1.4, "Smaller pile.", 110)])
        caps.draw(img, t, INK, DEEP)
        return img

    # ---------------------------------------------------------------- act 3: SIGNATURE (forest): the pile has to double
    if t < t_rule:
        img = ground(FOREST)
        d = ImageDraw.Draw(img, "RGBA")
        cam = 1 + 0.06 * prog(t, t_need, 1.6, NATURAL)
        ghost_stack(d, 10, 20, MINT, alpha=200)
        text(d, (sx - 30, BASE - 19 * THICK - 30), "$100", "regular_bold", 44, MINT, "rm", tag="g")
        stack_shadow(img)
        for k in range(10):
            chip_at(img, PAPER_CHIP, k)
        # the copy: ten chips rise one after another from the pile and stack up to the line (accelerating)
        for j in range(10):
            st = t_need + 0.12 + 0.62 * (1 - (1 - j / 10) ** 1.6)
            if t < st:
                continue
            u = prog(t, st, 0.26, PRECISE)
            chip_at(img, MINT_CHIP, 10 + j, dy=-210 * (1 - u), alpha=min(1, u * 2.0))
        filled = t >= t_need + 0.12 + 0.62 + 0.26
        if filled:                                                # the line locks: flash of the ghost outline
            fl = 1 - prog(t, t_need + 1.0, .5, NATURAL)
            ghost_stack(d, 10, 20, PAPER, alpha=255 * fl)
        text(d, (sx + CW + 40, BASE - 4.5 * THICK), "$50", "emphasis", 84, PAPER, "lm", tag="v50")
        if t >= t_need + 0.3:
            text(d, (sx + CW + 40, BASE - 14.5 * THICK), "+$50", "emphasis", 84, MINT, "lm",
                 alpha=255 * prog(t, t_need + .3, .4), tag="v50b")
        headline(d, t, [(t_sig, "Lost half?", 104), (t_100 - 0.05, "+100%", 250)], y=355, color=MINT)
        if cam > 1.0005:
            img = camera(img, cam, (CX, BASE - 10 * THICK))
        caps.draw(img, t, PAPER, MINT)
        return img

    # ---------------------------------------------------------------- act 4 (mint): the rule; brand stays on the chips
    img = ground(MINT)
    d = ImageDraw.Draw(img, "RGBA")
    k = prog(t, t_rule, .3)
    text(d, (CX, 520), "\u221250% + 50% = 0", "emphasis", 120, FOREST, alpha=255 * k * (1 - prog(t, t_mult - .1, .25)),
         tag="wrong")
    s = prog(t, t_never + .1, .3, NATURAL)
    if s > 0 and t < t_mult + .15:
        w = F("emphasis", 120).getlength("\u221250% + 50% = 0")
        d.line([(CX - w / 2 - 20, 528), (CX - w / 2 - 20 + (w + 40) * s, 528)], fill=tuple(TRAP) + (255,), width=13)
    m = prog(t, t_mult, .35)
    if m > 0:
        text(d, (CX, 520 + 30 * (1 - m)), "\u00d70.5 \u00d71.5", "emphasis", 130, FOREST, alpha=255 * m, tag="right")
        e = prog(t, t_mult + .55, .35)
        text(d, (CX, 680 + 30 * (1 - e)), "= \u00d70.75", "emphasis", 150, DEEP, alpha=255 * e, tag="right2")
    # two small stacks: where you started (x1) and where you are (x0.75). The chips carry the 805 mark,
    # so the brand lives inside the content; no outro screen.
    sm = prog(t, t_rule + .2, .45)
    if sm > 0:
        sc = .5
        small = GREEN_CHIP.resize((int(CW * sc), int(GREEN_CHIP.height * sc)), Image.LANCZOS)
        smint = MINT_CHIP.resize((int(CW * sc), int(MINT_CHIP.height * sc)), Image.LANCZOS)
        for cx, n, lab in ((CX - 190, 20, "$100"), (CX + 190, 15, "$75")):
            for kk in range(n):
                c = small if (kk < 10 or n == 20) else smint
                c2 = c.copy()
                c2.putalpha(Image.fromarray((np.array(c.getchannel("A")) * sm).astype(np.uint8)))
                img.paste(c2, (int(cx - CW * sc / 2), int(1190 - kk * THICK * sc - 40 * (1 - sm))), c2)
            text(d, (cx, 1190 - n * THICK * sc - 40), lab, "emphasis", 64, FOREST, alpha=255 * sm, tag="st" + lab)
        text(d, (CX, 1262), "@805scorelab", "regular_bold", 36, FOREST, alpha=255 * sm, tag="handle")
    headline(d, t, [(t_rule, "The GMAT rule", 100), (t_never, "Never add.", 120), (t_mult, "Multiply.", 120)],
             color=FOREST)
    caps.draw(img, t, INK, DEEP)
    return img


# ----------------------------------------------------------------------------------------------- sound
def chip_click(seed=0, pitch=1.0):
    sr = sfx3.SR
    n = int(0.07 * sr)
    tt = np.arange(n) / sr
    rng = np.random.default_rng(seed)
    x = (np.sin(2 * np.pi * 2300 * pitch * tt) * .5 + np.sin(2 * np.pi * 3900 * pitch * tt) * .3) * np.exp(-tt * 95)
    x += rng.normal(0, 1, n) * np.exp(-tt * 300) * .35
    return sfx3._norm(sfx3._band(x.astype(np.float32), 900, 9000), .55)


for i in range(6):
    sfx3.SOUNDS[f"chip{i}"] = (lambda i=i: chip_click(i, 0.9 + 0.05 * i))


def scatter():
    sr = sfx3.SR
    out = np.zeros(int(0.9 * sr), np.float32)
    rng = np.random.default_rng(11)
    for k in range(10):
        c = chip_click(20 + k, .85 + rng.random() * .3) * (0.9 - k * .06)
        i = int((k * .045 + rng.random() * .03) * sr)
        out[i:i + len(c)] += c[: len(out) - i]
    return sfx3._norm(out, .7)


sfx3.SOUNDS["scatter"] = scatter


def sound_events(tl, cut):
    long = cut == "A"
    i_sig = 3 if long else 2
    i_rule = i_sig + 1
    ev = [("scatter", wt(tl, 0, "falls") + 0.08), ("swell_down", wt(tl, 0, "falls") + 0.3)]
    ev += [(f"chip{j}", wt(tl, 0, "climbs") + 0.05 + j * 0.09 + 0.2) for j in range(5)]
    ev += [("pen", wt(tl, 1, "$75") - 0.1)]
    t_why = wt(tl, 2, "drop") if long else wt(tl, 1, "climb")
    ev += [("thock", t_why + 0.35)]
    t_need = wt(tl, i_sig, "need")
    ev += [(f"chip{j % 6}", t_need + 0.12 + 0.62 * (1 - (1 - j / 10) ** 1.6) + 0.2) for j in range(10)]
    ev += [("lock", t_need + 1.0), ("thock", wt(tl, i_sig, "100%") - 0.03), ("swell_up", t_need)]
    ev += [("pen", wt(tl, i_rule, "never") + 0.15), ("tap", wt(tl, i_rule, "multiply")),
           ("chime", wt(tl, i_rule, "multiply") + 0.55)]
    return ev


# ----------------------------------------------------------------------------------------------- render + checks
def main(cut):
    beats = LONG if cut == "A" else SHORT
    rid = f"studio-sample-02{cut}"
    out = HERE.parent / "out" / rid
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, out, lead_in=0.1)
    end_t = timeline[-1]["end"] + 0.45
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
        img = frame(t, timeline, caps, end_t, cut)
        boxes = LOG[:] + caption_boxes(caps, t)
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                (ta, (x0, y0, x1, y1)), (tb, (u0, v0, u1, v1)) = boxes[a], boxes[b]
                if ta != tb and x0 < u1 and u0 < x1 and y0 < v1 and v0 < y1:
                    collisions.append((round(t, 2), ta, tb))
        p.stdin.write(np.array(img.convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
    R.build_audio(out, parts, timeline, sound_events(timeline, cut), end_t, seed=4122)
    mp4 = out / f"{rid}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = R.qc(mp4, timeline, caps, R.write_srt(out / f"{rid}.srt", timeline, end_t), [], end_t, 4122, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(end_t, 2)
    rep["text_collisions"] = collisions[:40]
    rep["text_collision_frames"] = len({c[0] for c in collisions})
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "text_collisions"}, indent=1))
    print("collisions:", collisions[:12])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "B")
