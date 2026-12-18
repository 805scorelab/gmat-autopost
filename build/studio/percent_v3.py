"""Studio sample 03 (protocol V5.0 + V5.1 + V5.3): "Lose 50%, gain 50%", one chip pile from start to finish.

V5.3 changes against sample 02:
- participation: "Back to even? Decide." with YES / NO answer bubbles and a 1.2 s near-silent commitment beat;
- cause and effect: +50% visibly COPIES half of the pile you have now (5 of 10 chips); +100% copies the whole pile;
- presence and rhythm: bigger chips, an asymmetric layout, a close-up that pulls back at the climax;
- transitions: the top chip's face opens into the climax scene; the climax pile shrinks into the final chain;
- accuracy: "Percent changes in a row multiply" (not the absolute "never add percent changes");
- final frame worth saving: $100 -> $50 -> $75 as three piles, x0.5 x1.5 = x0.75, the rule as the headline.
Not queued (the publisher posts only v3 Reels, owner 13 to 14 Dec 2026).

Facts (asserted below): 20 chips x $5 = $100; 50% of 20 = 10; 50% of 10 = 5; 10 + 5 = 15 chips = $75;
$100 - $75 = $25; 10 more chips on 10 = +100% = 20; 0.5 x 1.5 = 0.75.
Usage: source ~/voice-tools/env.sh && python3 studio/percent_v3.py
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
import percent_v2 as V2  # noqa: E402  (chip sounds, caption phrasing, text log)
from percent_v2 import text, LOG, meaning_phrases, wt  # noqa: E402

assert 20 * 5 == 100 and 20 * 0.5 == 10 and 10 * 0.5 == 5 and (10 + 5) * 5 == 75 and 100 - 75 == 25
assert 10 + 10 == 20 and 0.5 * 1.5 == 0.75

ID = "studio-sample-03"
CX = 500
CW, CH, TH = 380, 92, 36            # chip face width, face ellipse height, thickness per chip in a pile
BASE = 1195                         # centre of the bottom chip's face
X_ASYM = CX - CW / 2 - 70           # pile x in act 1 (label column on the right)
X_MID = CX - CW / 2

beats = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="Are you back to even? Decide.", show="Are you back to *even?* *Decide.*", think=1.2),
    R.Beat(say="No. The climb was half of a smaller pile, so you have seventy five dollars.",
           show="*No.* The climb was half of a *smaller pile,* so you have *$75.*"),
    R.Beat(say="After losing half, you need to gain one hundred percent just to get back.",
           show="After losing half, you need to gain *100%* just to get back."),
    R.Beat(say="Percent changes in a row multiply. They do not add.",
           show="Percent changes in a row *multiply.* They do not *add.*"),
]


# ----------------------------------------------------------------------------------------------- chips
def make_chip(body, face, edge, w=CW, h=CH, th=TH, ss=3):
    W_, H_, T_ = w * ss, h * ss, th * ss
    im = Image.new("RGBA", (W_ + 2 * ss, H_ + T_ + 2 * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(int(c * .70) for c in body)
    rim = tuple(int(c * .55) for c in body)
    d.ellipse((0, T_, W_, H_ + T_), fill=rim + (255,))
    d.rectangle((0, H_ / 2, W_, H_ / 2 + T_), fill=dark + (255,))
    for k in range(9):                                   # edge inlays, foreshortened toward the sides
        u = (k + .5) / 9 * 2 - 1
        if abs(u) > .92:
            continue
        x = W_ / 2 + u * W_ / 2
        half = 10 * ss * math.sqrt(1 - u * u)
        d.rectangle((x - half, H_ / 2 + 7 * ss, x + half, H_ / 2 + T_ - 7 * ss), fill=tuple(edge) + (220,))
    d.ellipse((0, 0, W_, H_), fill=tuple(face) + (255,))
    d.ellipse((W_ * .17, H_ * .17, W_ * .83, H_ * .83), outline=tuple(edge) + (190,), width=3 * ss)
    hi = Image.new("RGBA", im.size, (0, 0, 0, 0))        # a soft highlight across the face (top-left light)
    hd = ImageDraw.Draw(hi)
    hd.ellipse((W_ * .08, H_ * .06, W_ * .62, H_ * .48), fill=(255, 255, 255, 34))
    im.alpha_composite(hi)
    d = ImageDraw.Draw(im)
    d.text((W_ / 2, H_ / 2), "805", font=F("emphasis", 36 * ss), fill=tuple(edge) + (235,), anchor="mm")
    return im.resize((im.width // ss, im.height // ss), Image.LANCZOS)


GREEN = make_chip(FOREST, (10, 88, 60), MINT)
MINTC = make_chip((120, 208, 160), MINT, FOREST)
PAPERC = make_chip((206, 214, 202), PAPER, FOREST)
_small = {}


def small(chip, s):
    key = (id(chip), round(s, 3))
    if key not in _small:
        _small[key] = chip.resize((max(1, int(chip.width * s)), max(1, int(chip.height * s))), Image.LANCZOS)
    return _small[key]


def put(img, chip, k, x0, dx=0.0, dy=0.0, rot=0.0, alpha=1.0, s=1.0, base=BASE):
    c0 = small(chip, s) if s != 1 else chip
    c = c0.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else c0
    if alpha < 1:
        c = c.copy()
        c.putalpha(Image.fromarray((np.array(c.getchannel("A")) * max(0, alpha)).astype(np.uint8)))
    y = base - k * TH * s - CH * s / 2 + dy
    img.paste(c, (int(x0 + dx - (c.width - c0.width) / 2), int(y - (c.height - c0.height) / 2)), c)


def pile_shadow(img, x0, s=1.0, base=BASE):
    shadow(img, (x0 + 14 * s, base + TH * s - 6, x0 + CW * s - 14 * s, base + TH * s + 30 * s), strength=.33, off=0, blur=24)


def ghost(d, x0, k_from, k_to, color, alpha=170, s=1.0, base=BASE):
    top = base - (k_to - 1) * TH * s - CH * s / 2
    bot = base - k_from * TH * s + CH * s / 2 - 4
    dashed_rect(d, (x0, top, x0 + CW * s, bot), color, alpha=alpha)


def bracket(d, x, k0, k1, color, alpha, label, side="left"):
    """a bracket beside chips k0..k1 (inclusive) with a label"""
    if alpha <= 0:
        return
    y0 = BASE - k1 * TH - CH / 2 + 6
    y1 = BASE - k0 * TH + CH / 2 - 26
    col = tuple(color) + (int(alpha),)
    xx = x - 22 if side == "left" else x + 22
    d.line([(x, y0), (xx, y0), (xx, y1), (x, y1)], fill=col, width=6)
    lines = label.split("\n")
    for i, ln in enumerate(lines):
        yy = (y0 + y1) / 2 + (i - (len(lines) - 1) / 2) * 46
        text(d, (xx - 16 if side == "left" else xx + 16, yy), ln, "regular_bold", 40, color,
             "rm" if side == "left" else "lm", alpha=alpha, tag="bracket")


def pill(d, box, label, filled, alpha, tag):
    if alpha <= 0:
        return
    x0, y0, x1, y1 = box
    if filled > 0:
        d.rounded_rectangle(box, radius=(y1 - y0) / 2, fill=tuple(MINT) + (int(alpha * filled),))
    d.rounded_rectangle(box, radius=(y1 - y0) / 2, outline=tuple(FOREST) + (int(alpha),), width=6)
    text(d, ((x0 + x1) / 2, (y0 + y1) / 2 + 2), label, "headline", 52, FOREST, alpha=alpha, tag=tag)


def headline(d, t, items, y=285, color=INK):
    for k, (t_in, s, px) in enumerate(items):
        if t < t_in:
            continue
        nxt = items[k + 1][0] if k + 1 < len(items) else 1e9
        a_in = 1.0 if t_in <= 0 else prog(t, t_in, 0.30)
        a_out = prog(t, nxt - 0.20, 0.20, NATURAL)
        if a_out >= 1:
            continue
        text(d, (CX, y + 34 * (1 - a_in) - 34 * a_out), s, "headline", px, color, alpha=255 * a_in * (1 - a_out),
             tag="headline")


# ----------------------------------------------------------------------------------------------- the film
def times(tl):
    T = {}
    T["fall"] = wt(tl, 0, "falls") + 0.05
    T["climb"] = wt(tl, 0, "climbs") + 0.05
    T["ask"] = tl[1]["start"]
    T["decide"] = wt(tl, 1, "decide")
    T["think0"], T["think1"] = tl[1]["end"], tl[1]["end"] + tl[1]["think"]
    T["no"] = wt(tl, 2, "no")
    T["smaller"] = wt(tl, 2, "smaller")
    T["75"] = wt(tl, 2, "$75")
    T["sig"] = tl[3]["start"]
    T["need"] = wt(tl, 3, "need")
    T["gain"] = wt(tl, 3, "gain")
    T["100"] = wt(tl, 3, "100%")
    T["rule"] = tl[4]["start"]
    T["mult"] = wt(tl, 4, "multiply")
    T["add"] = wt(tl, 4, "add")
    T["follow"] = wt(tl, 4, "follow")
    T["lift"] = T["gain"] - 0.15            # the whole pile's copy starts to rise
    T["land"] = T["100"] - 0.02             # and lands exactly on "100%"
    return T


def frame(t, tl, caps, T):
    LOG.clear()

    # ============================================================ ACT 1 (paper): fall, copy half, decide, reveal
    if t < T["sig"] - .12:                                  # act 2 takes over as soon as the wipe has covered the frame
        img = ground(PAPER)
        d = ImageDraw.Draw(img, "RGBA")
        x0 = X_ASYM
        lab_x = x0 + CW + 34
        pile_shadow(img, x0)
        # reveal layer behind the pile: dashed $100 outline and the red missing quarter
        if t >= T["no"]:
            k = prog(t, T["no"], .45, CONTROL)
            ghost(d, x0, 15, 20, TRAP, alpha=235 * k)
            text(d, (lab_x, BASE - 17.5 * TH - 40), "\u2212$25", "emphasis", 80, TRAP, "lm", alpha=255 * k, tag="m25")
        # base: 10 green chips that never move
        for k in range(10):
            put(img, GREEN, k, x0)
        # the top 10 peel off to the left, staggered, and tumble out of frame
        for j in range(10):
            k = 10 + j
            st = T["fall"] + (9 - j) * .032
            if t < st:
                put(img, GREEN, k, x0)
                continue
            u = t - st
            if u < 1.1:
                put(img, GREEN, k, x0, dx=-(240 * u + 820 * u * u), dy=1450 * u * u - 130 * u, rot=38 * u * (1 + j * .05),
                    alpha=1 - prog(u, .55, .45, NATURAL))
        # +50%: the top half of what you have now (chips 5..9) is copied and lifted onto the pile
        cp0 = T["climb"] + 0.25
        brk = prog(t, T["climb"] - 0.05, .25) * (1 - prog(t, cp0 + 1.0, .3))
        bracket(d, x0, 5, 9, DEEP, 255 * brk, "50%")
        for j in range(5):
            st = cp0 + j * .07
            if t < st:
                continue
            u = prog(t, st, .42, CONTROL)
            arc = math.sin(math.pi * u) * 70
            put(img, MINTC, 5 + j, x0, dy=-5 * TH * u - arc, alpha=min(1, .55 + u))
        # the value label
        if t < T["fall"] + .4:
            lab, la = "$100", 1.0
        elif t < T["climb"] + .2:
            lab, la = "$50", prog(t, T["fall"] + .4, .25)
        elif t < T["75"] - .05:
            lab, la = "$?", prog(t, cp0 + .7, .25) * (1 - prog(t, T["ask"] - .1, .2))
        else:
            lab, la = "$75", prog(t, T["75"] - .05, .3)
        n_top = 20 if t < T["fall"] + .4 else (10 if t < cp0 + .6 else 15)
        text(d, (lab_x, BASE - (n_top - 1) * TH - 8 - 20 * (1 - la)), lab, "emphasis", 96, INK, "lm", alpha=255 * la,
             tag="value")
        # participation: YES / NO answer bubbles, a near-silent commitment beat, NO locks on the reveal
        if T["ask"] - .1 <= t < T["smaller"] + .2:
            a = prog(t, T["ask"] - .1, .3) * (1 - prog(t, T["smaller"] - .25, .2))
            fill_no = prog(t, T["no"], .25, PRECISE)
            yes_a = a * (1 - .75 * prog(t, T["no"], .3))
            pulse = 1 + .04 * math.sin(2 * math.pi * 1.6 * max(0, t - T["think0"])) * (T["think0"] <= t < T["no"])
            bx0, bw, bh = lab_x, 210 * pulse, 104 * pulse
            pill(d, (bx0, 700, bx0 + bw, 700 + bh), "YES", 0, 255 * yes_a, "yes")
            pill(d, (bx0, 840, bx0 + 210, 944), "NO", fill_no, 255 * a, "no")
        # the reason, shown on the pile itself: the copied 5 were half of 10, not half of 20
        why = prog(t, T["smaller"] - .05, .3) * (1 - prog(t, T["sig"] - .55, .25))
        bracket(d, x0, 10, 14, DEEP, 255 * why, "50%\nof 10")
        headline(d, t, [(0.0, "\u221250%, then +50%.", 92), (T["ask"] - .1, "Back to even?", 104), (T["no"], "Not even.", 120)],
                 y=262)
        text(d, (CX, 345), "Back to even?", "regular_bold", 52, DEEP, alpha=255 * (1 - prog(t, T["fall"] - .1, .2)),
             tag="sub")
        # transition: the top chip's face opens into the climax scene (forest)
        wiping = t >= T["sig"] - .47
        if wiping:
            k = prog(t, T["sig"] - .47, .35, CONTROL)
            cx, cy = x0 + CW / 2, BASE - 14 * TH
            r = lerp(CW / 2, 1900, k)
            ry = r * lerp(CH / CW, 1.0, k)
            d.ellipse((cx - r, cy - ry, cx + r, cy + ry), fill=tuple(FOREST) + (255,))
        caps.draw(img, t, *((PAPER, MINT) if wiping and k > .4 else (INK, DEEP)))
        return img

    # ============================================================ ACT 2 (forest): THE CLIMAX, +100%
    if t < T["rule"]:
        img = ground(FOREST)
        d = ImageDraw.Draw(img, "RGBA")
        x0 = X_MID
        pile_shadow(img, x0)
        g = prog(t, max(T["need"] - .15, T["sig"] + 1.15), .4)     # the target line appears once the shot is wide
        ghost(d, x0, 10, 20, MINT, alpha=210 * g)
        text(d, (x0 - 26, BASE - 19 * TH), "$100", "regular_bold", 44, MINT, "rm", alpha=255 * g, tag="g100")
        for k in range(10):
            put(img, PAPERC, k, x0)
        text(d, (x0 + CW + 34, BASE - 4.5 * TH), "$50", "emphasis", 84, PAPER, "lm", tag="v50")
        # +100% = copy the WHOLE pile: a mint copy of all 10 chips rises out of it and lands on top
        if t >= T["lift"]:
            u = prog(t, T["lift"], T["land"] - T["lift"], CONTROL)
            for k in range(10):
                put(img, MINTC, k, x0, dy=-10 * TH * u, alpha=min(1, .35 + 1.3 * u))
            if u >= 1:                                            # the line locks: a flash on the outline
                fl = 1 - prog(t, T["land"] + .05, .5, NATURAL)
                ghost(d, x0, 10, 20, PAPER, alpha=255 * fl)
            text(d, (x0 + CW + 34, BASE - 14.5 * TH), "+$50", "emphasis", 84, MINT, "lm", alpha=255 * prog(t, T["land"], .3),
                 tag="v50b")
        # camera: start close on the pile, pull back when "need" is said, settle wide for the landing
        s = lerp(1.42, 1.0, prog(t, T["sig"] + .3, .85, CONTROL))   # close-up, then wide before the target appears
        if s > 1.001:
            img = camera(img, s, (CX, BASE))
        d = ImageDraw.Draw(img, "RGBA")
        headline(d, t, [(T["sig"], "Lost half?", 104), (T["land"] - .04, "+100%", 200)], y=292, color=MINT)
        caps.draw(img, t, PAPER, MINT)
        return img

    # ============================================================ ACT 3 (paper): the rule as a chain of piles
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    sc = .56
    xs = [CX - 300 - CW * sc / 2, CX - CW * sc / 2, CX + 300 - CW * sc / 2]
    b2 = 1170
    m = prog(t, T["rule"], .55, CONTROL)                         # the climax pile shrinks into the first slot
    s0 = lerp(1.0, sc, m)
    x_first = lerp(X_MID, xs[0], m)
    base_first = lerp(BASE, b2, m)
    pile_shadow(img, x_first, s0, base_first)
    for k in range(20):
        put(img, GREEN, k, x_first, s=s0, base=base_first)
        if k >= 10 and m < 1:                                   # the mint copy fades back into plain $100
            put(img, MINTC, k, x_first, s=s0, base=base_first, alpha=1 - m)
    t2, t3 = T["rule"] + .75, T["mult"] - .05                   # x0.5 then x1.5, one after the other
    for i, (tt, n, mint_from) in enumerate(((t2, 10, 99), (t3, 15, 10))):
        a = prog(t, tt, .45, PRECISE)
        if a <= 0:
            continue
        xi = xs[i + 1]
        pile_shadow(img, xi, sc, b2)
        for k in range(n):
            put(img, MINTC if k >= mint_from else GREEN, k, xi, s=sc, base=b2, dy=-60 * (1 - a), alpha=a)
        # arrow and factor between piles
        ax0, ax1 = xs[i] + CW * sc + 14, xi - 14
        ay = b2 - 3 * TH * sc
        d.line([(ax0, ay), (ax0 + (ax1 - ax0) * a, ay)], fill=tuple(DEEP) + (int(255 * a),), width=6)
        d.polygon([(ax1, ay), (ax1 - 16, ay - 11), (ax1 - 16, ay + 11)], fill=tuple(DEEP) + (int(255 * a),))
        text(d, ((ax0 + ax1) / 2, ay - 40), ("\u00d70.5", "\u00d71.5")[i], "emphasis", 40, DEEP, alpha=255 * a,
             tag=f"f{i}", maxw=80)
    for i, (lab, n) in enumerate((("$100", 20), ("$50", 10), ("$75", 15))):
        a = 1.0 if i == 0 else prog(t, (t2, t3)[i - 1] + .2, .3)
        a *= prog(t, T["rule"] + .4, .3) if i == 0 else 1
        text(d, (xs[i] + CW * sc / 2, b2 - (n - 1) * TH * sc - CH * sc / 2 - 40), lab, "emphasis", 64, INK, alpha=255 * a,
             tag=f"l{i}")
    e = prog(t, T["mult"] + .45, .35)
    text(d, (CX, 500), "\u00d70.5 \u00d7 1.5 = \u00d70.75", "emphasis", 92, DEEP, alpha=255 * e, tag="eq")
    text(d, (CX, 1262), "@805scorelab", "regular_bold", 34, FOREST, alpha=230 * prog(t, T["rule"] + .5, .4), tag="handle")
    headline(d, t, [(T["rule"], "In a row?", 110), (T["mult"], "They multiply.", 110)])
    caps.draw(img, t, INK, DEEP)
    return img


# ----------------------------------------------------------------------------------------------- sound
def sound_events(T):
    ev = [("scatter", T["fall"] + .04), ("swell_down", T["fall"] + .3)]
    cp0 = T["climb"] + .25
    ev += [(f"chip{j}", cp0 + j * .07 + .42) for j in range(5)]
    ev += [("pen", T["think0"] + .1), ("pen", T["think0"] + .7)]       # two soft ticks in the silence
    ev += [("lock", T["no"] + .02), ("tap", T["smaller"])]
    ev += [("swell_up", T["sig"] - .45)]                                # the chip face opens
    ev += [("swell_up", T["lift"]), ("thock", T["land"]), ("chime", T["land"] + .03)]
    ev += [("tap", T["rule"] + .75), ("tap", T["mult"] - .05), ("chime", T["mult"] + .45)]
    return ev


def music_envelope(T, total):
    """music gain over time: near silence for the commitment beat and just before the landing"""
    def env(x):
        g = np.ones_like(x)
        a, b = T["think0"] - .15, T["no"] - .05
        g = np.where((x > a) & (x < b), .06, g)
        a2, b2 = T["land"] - .35, T["land"]
        g = np.where((x > a2) & (x < b2), .2, g)
        return g
    return env


# ----------------------------------------------------------------------------------------------- render, checks
def main():
    out = HERE.parent / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, out, lead_in=0.1)
    T = times(timeline)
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
    # music with a silence envelope (score v1 bed), then the standard mix and two-pass loudness
    env = music_envelope(T, end_t)
    orig = R.score_mod.compose

    def compose(total, seed=1, bpm=None):
        mus, info = orig(total, seed=seed)
        x = np.arange(len(mus)) / R.MSR
        g = env(x).astype(np.float32)
        g = np.convolve(g, np.ones(int(.08 * R.MSR)) / int(.08 * R.MSR), "same").astype(np.float32)  # 80 ms ramps
        return (mus * (g[:, None] if mus.ndim == 2 else g)), info
    R.score_mod.compose = compose
    R.build_audio(out, parts, timeline, sound_events(T), end_t, seed=4123)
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
        quiet = [(T["think0"], T["think1"])]
        rep = R.qc(mp4, timeline, caps, R.write_srt(out / f"{ID}.srt", timeline, end_t), quiet, end_t, 4123, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(end_t, 2)
    rep["text_collision_frames"] = len({c[0] for c in collisions})
    rep["text_collisions"] = collisions[:30]
    rep["times"] = {k: round(v, 2) for k, v in T.items()}
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "text_collisions"}, indent=1))
    print("collisions:", collisions[:10])


if __name__ == "__main__":
    main()
