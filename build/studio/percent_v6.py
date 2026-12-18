"""Studio sample 06 (V6.2): the measuring base is the protagonist from frame 0.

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

ID = "studio-sample-06"
CX, BASE, TH, CW, CH = P4.CX, P4.BASE, P4.TH, P4.CW, P4.CH
RW = 92

beats = [
    R.Beat(say="Lose fifty percent, and the ruler shrinks with it.", show="Lose *50%,* and the *ruler shrinks* with it."),
    R.Beat(say="Gain fifty percent: only twenty five dollars.", show="Gain *50%:* only *$25.*"),
    R.Beat(say="From fifty, getting back takes one hundred percent. From seventy five, a third.",
           show="From 50, getting back takes *100%.* From 75, *a third.*"),
    R.Beat(say="Send this to someone who thinks plus fifty percent cancels minus fifty percent.",
           show="Send this to someone who thinks *+50% cancels \u221250%.*"),
]

# the narrator reads "+50%" as "plus fifty percent": teach the word check that (this script only)
_norm = voice.norm
voice.norm = lambda s: _norm(re.sub(r"\bper cent\b", "percent", re.sub(r"\+(?=\$?\d)", "plus ", s), flags=re.I))


# ----------------------------------------------------------------------------------------------- one data model
def times(tl):
    T = {"lose": wt(tl, 0, "lose"), "ruler_w": wt(tl, 0, "ruler"), "gain": wt(tl, 1, "gain"), "25": wt(tl, 1, "$25"),
         "b2": tl[2]["start"], "f50": wt(tl, 2, "from"), "100": wt(tl, 2, "100%"), "f75": wt(tl, 2, "from", 1),
         "third": wt(tl, 2, "third"), "cta": tl[3]["start"]}
    T["b3"] = T["cta"] - .15             # the final composition builds as the CTA begins (no extra narration)
    T["net"] = T["b3"] + .85
    T["cut"] = T["lose"] + .32
    T["squeeze"] = T["cut"] + .10
    T["copy"] = T["gain"] + .08
    T["land"] = T["copy"] + .5
    T["rebase75"] = max(T["25"] + .25, T["land"] + .15)
    return T


def model(t, T):
    """everything numeric on screen is derived from here"""
    m = {}
    m["S"] = lerp(1.0, .9, prog(t, T["b2"] - .1, .5, CONTROL))           # global scale (phase 2 makes room)
    m["px"] = lerp(CX - CW / 2 - 70, 96, prog(t, T["b2"] - .1, .5, CONTROL))  # pile x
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


def draw_ruler(img, d, x, S, base_d, tag_value, alpha=1.0, glow=0.0, label_side="right", width=RW, pct_labels=True):
    """percent ruler from $0 up to base_d dollars; ticks every 10% of ITS OWN length"""
    if alpha <= 0:
        return
    a = int(255 * alpha)
    y0, y1 = lvl(0, S), lvl(base_d, S)
    if glow > 0:
        for g in (18, 10):
            d.rounded_rectangle((x - g, y1 - g, x + width + g, y0 + g), radius=14 + g,
                                outline=tuple(MINT) + (int(90 * glow * alpha),), width=6)
    d.rounded_rectangle((x, y1, x + width, y0), radius=12, fill=tuple(MINT) + (int(185 * alpha),),
                        outline=tuple(FOREST) + (a,), width=6)
    for k in range(11):
        y = y0 - (y0 - y1) * k / 10
        major = k % 5 == 0
        d.line([(x, y), (x + (width if major else width * .5), y)], fill=tuple(FOREST) + (a,), width=5 if major else 3)
    if not pct_labels:
        return
    lx = x + width + 16 if label_side == "right" else x - 16
    an = "lm" if label_side == "right" else "rm"
    P4.ttext(d, (lx, y0), "0%", "regular_bold", 40, FOREST, an, alpha=a, tag=f"r0{x}")
    if (y0 - y1) > 230:
        P4.ttext(d, (lx, (y0 + y1) / 2), "50%", "regular_bold", 40, FOREST, an, alpha=a, tag=f"r50{x}")
    P4.ttext(d, (lx, y1 + 2), "100%", "emphasis", 58, FOREST, an, alpha=a, tag=f"r100{x}")
    if tag_value is not None:
        show_num(d, (lx, y1 + 54), f"= ${tag_value}", "emphasis", 44, DEEP, an, f"= ${tag_value}", f"rtag{x}", alpha=a)


def extension(img, d, x, S, from_d, to_d, k, label, color=DEEP, width=RW, label_y=None, own_base=None):
    """a segment stacked on a ruler from from_d to to_d dollars, drawn upward (k 0..1). With own_base, its ticks keep
    the spacing of the ruler underneath (10% of own_base), so +100% shows 10 ticks and +33 1/3% shows 3 and a third."""
    if k <= 0:
        return
    y0, yt = lvl(from_d, S), lvl(to_d, S)
    y1 = lerp(y0, yt, k)
    d.rounded_rectangle((x, y1, x + width, y0), radius=12, fill=tuple(color) + (190,), outline=tuple(FOREST) + (255,), width=5)
    if own_base:
        step = own_base / 10
        j = 1
        while from_d + j * step < to_d - .01:
            yk = lvl(from_d + j * step, S)
            if yk >= y1:
                major = j % 5 == 0
                d.line([(x, yk), (x + (width if major else width * .5), yk)], fill=tuple(PAPER) + (255,), width=5 if major else 3)
            j += 1
    if label and k > .6:
        P4.ttext(d, (x + width / 2, (label_y if label_y else yt - 40)), label, "emphasis", 50, color, alpha=255 * prog(k, .6, .4),
                 tag=f"ext{x}")


def frame(t, tl, caps, T):
    LOG.clear()
    DISPLAY.clear()
    m = model(t, T)
    S, px = m["S"], m["px"]
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    rx = px + CW * S + 34                                     # the ruler stands right beside the pile
    phase2 = t >= T["b2"] - .1

    # ---------------------------------------------------------------- the $100 target, once there is something to compare
    if t >= T["b2"] - .1:
        k = prog(t, T["b2"] - .1, .5)
        P4.trace_rect(d, (px - 4, lvl(START, S) - 2, px + CW * S + 4, lvl(END, S) + 2), k, INK, alpha=170)
    if t >= T["b3"]:                                          # the net loss as a red gap on the pile
        P4.pour(img, (px, lvl(START, S) + 2, px + CW * S, lvl(END, S)), prog(t, T["b3"], .35, NATURAL), TRAP)
        show_num(d, (px + CW * S / 2, (lvl(START, S) + lvl(END, S)) / 2), "\u2212$25", "emphasis", 64, TRAP, "mm",
                 f"\u2212${START - END}", "gap", alpha=255 * prog(t, T["b3"] + .2, .25))

    # ---------------------------------------------------------------- the pile
    P4.pile_shadow(img, px, S)
    for k in range(int(TROUGH / CHIP)):
        P4.put(img, P4.GREEN, k, px, s=S)
    for j in range(10):                                       # the top half falls off the blade
        k = 10 + j
        st = T["cut"] + (9 - j) * .028
        if t < st:
            P4.put(img, P4.GREEN, k, px, s=S, dx=-5 * math.sin(math.pi * prog(t, T["cut"] - .12, .12)))
            continue
        u = t - st
        if u < 1.1:
            P4.put(img, P4.GREEN, k, px, s=S, dx=-(230 * u + 800 * u * u), dy=1450 * u * u - 120 * u, rot=38 * u * (1 + j * .05),
                   alpha=1 - prog(u, .55, .45, NATURAL))
    for j in range(5):                                        # +50% of the CURRENT pile: its top half is copied on top
        st = T["copy"] + j * .06
        if t < st:
            continue
        u = prog(t, st, .42, CONTROL)
        arc = math.sin(math.pi * u) * 60
        settle = -5 * math.sin(math.pi * prog(t, st + .42, .16)) if t > st + .42 else 0
        P4.put(img, P4.MINTC, 5 + j, px, s=S, dy=(-5 * TH * u - arc + settle) * S, alpha=min(1, .5 + u))

    # ---------------------------------------------------------------- the ruler system (single ruler, then split in two)
    squeezing = T["squeeze"] - .05 <= t < T["squeeze"] + .9
    dim = .30 * prog(t, T["squeeze"] - .08, .12) * (1 - prog(t, T["squeeze"] + .75, .35))
    if dim > 0:                                               # signature: the room darkens, only the ruler stays lit
        shade = Image.new("RGBA", (W, H), (4, 18, 12, int(255 * dim)))
        img.paste(shade, (0, 0), shade)
        d = ImageDraw.Draw(img, "RGBA")
    split = prog(t, T["b2"] + .05, .5, CONTROL)
    tag = m["base_settled"]
    if not phase2:
        draw_ruler(img, d, rx, S, m["base_vis"], tag, glow=dim / .3 if squeezing else 0)
        # +50% measured on the small ruler: a segment half its length, landing with the chips
        seg = prog(t, T["copy"] + .05, .5, CONTROL) * (1 - prog(t, T["rebase75"] - .05, .15))
        if seg > 0:
            extension(img, d, rx, S, TROUGH, END, seg, None)
            show_num(d, (rx + RW + 16, lvl(END, S) + 22), "+50%", "emphasis", 56, DEEP, "lm", "+50%", "seg", alpha=255 * seg)
            show_num(d, (rx + RW + 16, lvl(END, S) + 74), f"= +${END - TROUGH}", "emphasis", 44, DEEP, "lm", "= +$25", "seg2",
                     alpha=255 * prog(t, T["25"] - .1, .2) * seg)
    else:
        # the ruler splits: the left copy re-bases to the $50 trough, the right copy stays at $75
        w2 = 96
        xa = lerp(rx, px + CW * S + 54, split)
        xb = lerp(rx, px + CW * S + 54 + 250, split)
        base_a = P5.spring(t, T["b2"] + .05, END, TROUGH, freq=2.6, damp=6.5)
        draw_ruler(img, d, xa, S, base_a, None, width=w2, pct_labels=False, alpha=min(1, .4 + split))
        draw_ruler(img, d, xb, S, END, None, width=w2, pct_labels=False)
        # each ruler's 100% tag, written under it
        P4.ttext(d, (xa + w2 / 2, lvl(0, S) + 34), "from $50", "emphasis", 40, FOREST, alpha=255 * prog(split, .9, .1), tag="fa")
        P4.ttext(d, (xb + w2 / 2, lvl(0, S) + 34), "from $75", "emphasis", 40, FOREST, alpha=255 * prog(split, .9, .1), tag="fb")
        ka = prog(t, T["100"] - .35, .55, CONTROL)            # +100%: its own length again
        kb = prog(t, T["third"] - .35, .45, CONTROL)          # +33 1/3%: a third of its length
        extension(img, d, xa, S, TROUGH, START, ka, "+100%", width=w2, label_y=lvl(START, S) - 40, own_base=TROUGH)
        extension(img, d, xb, S, END, START, kb, "+33\u2153%", width=w2, label_y=lvl(START, S) - 40, own_base=END)
        if ka > 0:
            DISPLAY.append(("rec_a", "+100%", f"+{int(REC_TROUGH * 100)}%"))
        if kb > 0:
            DISPLAY.append(("rec_b", "+33\u2153%", "+33\u2153%" if REC_END == Fraction(1, 3) else "?"))

    # ---------------------------------------------------------------- value label on the pile (model-driven)
    landing = T["copy"] - .05 <= t < T["land"] + .2
    falling = T["cut"] - .05 <= t < T["cut"] + .7
    if not landing and not falling and t < T["b3"]:
        v = m["pile_dollars"]
        show_num(d, (px + CW * S / 2, lvl(v, S) - CH * S / 2 - 46), f"${v}", "emphasis", 64, INK, "mm", f"${v}", "val",
                 alpha=255 if t < T["b2"] else 255 * (1 - prog(t, T["b3"] - .3, .25)))

    # ---------------------------------------------------------------- typography above (changes with the story)
    if t < T["b3"]:
        P4.headline(img, t, [(0.0, "\u221250% then +50%. Even?", 76), (T["land"] + .25, "Not even.", 96),
                             (T["b2"] - .1, "Same $100. Different base.", 74)], y=270)
    else:
        toks = ["100", "\u00d7 0.5", "\u00d7 1.5", "= 75"]
        ws = [F("emphasis", 78).getlength(s) for s in toks]
        gap = 22
        x = CX - (sum(ws) + gap * 3) / 2
        for i, (s, w_) in enumerate(zip(toks, ws)):
            k = prog(t, T["b3"] + i * .16, .3, PRECISE)
            P4.masked(img, (x + w_ / 2, 262), s, "emphasis", 78, INK if i < 3 else DEEP, k, tag=f"eq{i}")
            x += w_ + gap
        if prog(t, T["b3"] + .64, .3) > .3:
            DISPLAY.append(("eq", EQ, f"{START} \u00d7 0.5 \u00d7 1.5 = {END}"))
        kn = prog(t, T["net"] - .05, .3, PRECISE)
        P4.masked(img, (CX, 345), NET_TXT, "emphasis", 56, TRAP, kn, tag="net")
        if kn > .3:
            DISPLAY.append(("net", NET_TXT, f"Net change: \u2212{int(-NET * 100)}%"))
        P4.ttext(d, (CX, 398), "@805scorelab", "regular_bold", 28, FOREST, alpha=230 * prog(t, T["cta"], .3), tag="handle")
    caps.draw(img, t, INK, DEEP)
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


def main(mode):
    out = HERE.parent / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, out, lead_in=0.1, cta=None) if setattr(R, "BEAT_GAP", 0.2) is None else None
    T = times(timeline)
    sfx3.SOUNDS["trace_a"] = lambda: P4.trace_sound(.55)
    sfx3.SOUNDS["trace_b"] = lambda: P4.trace_sound(.45)
    end_t = timeline[-1]["end"] + 0.8
    caps = Captions(timeline, end_t)
    caps.phrases = meaning_phrases(timeline)
    (out / "timeline.json").write_text(json.dumps(timeline, indent=1, default=float))
    if mode == "test":
        tests = {"A_opening": [0, .2, .35, .45, .6, .8, 1.0, 1.3],
                 "B_mechanism": [T["copy"] + x for x in (-.1, .15, .3, .5, .7)] + [T["rebase75"] + x for x in (.1, .3, .6)],
                 "C_signature": [T["squeeze"] + x for x in (-.05, .05, .15, .25, .35, .5, .7, .9)],
                 "D_final": [T["b2"] + x for x in (.1, .4, .8)] + [T["100"] + .3, T["third"] + .3, T["b3"] + .5, T["net"] + .4,
                                                                   end_t - .1]}
        for k, ts in tests.items():
            render_frames(timeline, T, caps, ts, f"/home/claude/scratch/v6-{k}.jpg")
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
        boxes = LOG[:] + V2.caption_boxes(caps, t)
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
    R.build_audio(out, parts, timeline, sound_events(T), end_t, seed=4126)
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
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("text_collisions", "times")}, indent=1))
    print("collisions:", Counter((a, b) for _, a, b in collisions))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "full")
