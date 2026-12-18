"""Studio sample 05 (V5.9 breakthrough): the percent RULER that shrinks with you.

Plateau diagnosis (V5.9 section 2): samples 02 to 04 improved the chips, but no graphic ever showed WHY +50% falls
short. The missing visual is the base: a percent is measured from where you are now. Breakthrough: an elastic
percent ruler attached to the pile. When the pile halves, the ruler compresses with it (spring deformation, ticks
re-spacing, the "100%" tag tracked by the camera), so "+50%" on the new ruler is visibly half the drop.
Kept from sample 04 (V5.9 section 3): the hook, the "-50%" blade, the copy-half mechanism, the self-drawing $100
outline, the lit chips, the brand colours. Ending: a subject-specific CTA instead of "Follow for more."
Final frame (conceptual loop): the same $50 distance, labelled -50% going down and +100% coming back.
Not queued (the publisher posts only v3 Reels, owner 13 to 14 Dec 2026).

Facts (asserted): 20 x $5 = $100; half = 10 chips = $50; 50% of $50 = $25 (5 chips); 15 chips = $75;
from $50, +100% = +$50 = 10 chips -> $100; a fall from $100 to $50 is -50%, a rise from $50 to $100 is +100%.
Usage: source ~/voice-tools/env.sh && python3 studio/percent_v5.py
"""
import json
import math
import pathlib
import subprocess
import sys
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import reel3 as R  # noqa: E402
import sfx3  # noqa: E402
import percent_v4 as P4  # noqa: E402
from percent_sample import PRECISE, CONTROL, NATURAL, prog, lerp, F, ground, PAPER, FOREST, MINT, INK, DEEP, TRAP  # noqa
from percent_sample import Captions, camera, W, H, FPS  # noqa: E402
from percent_v2 import LOG, meaning_phrases, wt  # noqa: E402
import percent_v2 as V2  # noqa: E402

assert 20 * 5 == 100 and 10 * 5 == 50 and 50 * 0.5 == 25 and 15 * 5 == 75
assert (100 - 50) / 100 == 0.5 and (100 - 50) / 50 == 1.0

ID = "studio-sample-05"
CX, BASE, TH, CW, CH = P4.CX, P4.BASE, P4.TH, P4.CW, P4.CH
XP = 150                                   # pile x in act 2 (ruler and its labels on the right)
XF = 296                                   # pile x in the final frame (arrows on both sides)
Y0 = BASE + TH                             # the ruler's 0% line (bottom of the pile)
XR = XP + CW + 40                          # ruler x
RW = 84                                    # ruler width: the signature object must read on a phone


def lvl(dollars):
    """screen y of a dollar level on the pile (one chip = $5)"""
    return Y0 - dollars / 5 * TH


beats = [
    R.Beat(say="Your stock falls fifty percent. Then it climbs fifty percent.",
           show="Your stock falls *50%.* Then it climbs *50%.*"),
    R.Beat(say="Are you back to even?", show="Are you back to *even?*"),
    R.Beat(say="No. You have seventy five dollars.", show="*No.* You have *$75.*"),
    R.Beat(say="A percent is measured from where you are now. When the pile shrank, the ruler shrank too.",
           show="A percent is measured from where you are *now.* When the pile shrank, the *ruler shrank too.*"),
    R.Beat(say="So the climb only added twenty five dollars, and getting back takes one hundred percent.",
           show="So the climb only added *$25,* and getting back takes *100%.*"),
    R.Beat(say="Send this to the friend who says it will bounce back.",
           show="Send this to the friend who says it will *bounce back.*"),
]


# =============================================================================================== capability: elastic ruler
def spring(t, t0, a, b, freq=2.6, damp=5.5):
    """damped spring from a to b starting at t0 (overshoots once, settles)"""
    if t <= t0:
        return a
    u = t - t0
    return b + (a - b) * math.exp(-damp * u) * math.cos(2 * math.pi * freq * u)


def ruler(img, d, top_y, alpha=1.0, ticks_y=None, label_top=None, label_mid=None, x=XR, color=FOREST, fill=MINT):
    """a frosted-acrylic percent ruler from Y0 up to top_y; ticks every 10% (or given), labels at 0/50/100%"""
    if alpha <= 0:
        return
    a = int(255 * alpha)
    d.rounded_rectangle((x, top_y, x + RW, Y0), radius=10, fill=tuple(fill) + (int(110 * alpha),),
                        outline=tuple(color) + (a,), width=4)
    ys = ticks_y if ticks_y is not None else [Y0 - (Y0 - top_y) * k / 10 for k in range(11)]
    for k, y in enumerate(ys):
        major = k % 5 == 0
        d.line([(x, y), (x + (RW if major else RW * .5), y)], fill=tuple(color) + (a,), width=5 if major else 3)
    span = ys[0] - ys[10]
    for k, lab in ((0, "0%"), (5, "50%")):
        if k == 0 or ys[10] + 58 + 30 < ys[k] - 26:               # the 50% label waits until the tag has passed
            P4.ttext(d, (x + RW + 16, ys[k]), lab, "regular_bold", 44, color, "lm", alpha=a, tag=f"r{lab}")
    if label_top and span > 120:
        P4.ttext(d, (x + RW + 16, ys[10] + 4), "100%", "emphasis", 60, color, "lm", alpha=a, tag="r100")
        P4.ttext(d, (x + RW + 16, ys[10] + 58), label_top, "emphasis", 46, DEEP, "lm", alpha=a, tag="rtag")


def arrow(d, x, y_from, y_to, color, k, width=14):
    """a vertical arrow drawn from y_from toward y_to (k = drawn fraction)"""
    if k <= 0:
        return
    y = lerp(y_from, y_to, k)
    d.line([(x, y_from), (x, y)], fill=tuple(color) + (255,), width=width)
    sgn = 1 if y_to > y_from else -1
    d.polygon([(x, y + sgn * 4), (x - 20, y - sgn * 26), (x + 20, y - sgn * 26)], fill=tuple(color) + (255,))


# =============================================================================================== the film
def times(tl):
    T = {"fall": wt(tl, 0, "falls") + 0.18, "climb": wt(tl, 0, "climbs") + 0.05, "ask": tl[1]["start"],
         "no": wt(tl, 2, "no"), "75": wt(tl, 2, "$75"), "why": tl[3]["start"], "measured": wt(tl, 3, "measured"),
         "pile": wt(tl, 3, "pile"), "ruler": wt(tl, 3, "ruler"), "climb2": wt(tl, 4, "climb"), "25": wt(tl, 4, "$25"),
         "getting": wt(tl, 4, "getting"), "100": wt(tl, 4, "100%"), "cta": tl[5]["start"]}
    T["fly1"], T["fly2"], T["copy"] = T["fall"] - .42, T["climb"] - .30, T["climb"] + .22
    T["smaller"] = 1e9                    # sample 04's "50% of $50" bracket is replaced by the ruler
    T["sig"] = 1e9                        # sample 04's chip-face wipe is not used
    T["squeeze"] = T["ruler"] + .05       # the ruler compresses
    return T


def act1(t, tl, caps, T):
    return P4.frame(t, tl, caps, T)


def frame(t, tl, caps, T):
    if t < T["why"]:
        return act1(t, tl, caps, T)
    LOG.clear()
    img = ground(PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---------------------------------------------------------------- transition out of act 1 (pile slides, gap leaves)
    k_in = prog(t, T["why"], .55, CONTROL)
    xp = lerp(P4.X_ASYM, XP, k_in)
    if t >= T["cta"] - .1:
        xp = lerp(XP, XF, prog(t, T["cta"] - .1, .5, CONTROL))
    if k_in < 1:                                                   # act 1 leftovers leave in place
        P4.pour(img, (P4.X_ASYM, P4.BASE - 19 * TH - CH / 2 + 4, P4.X_ASYM + CW, P4.BASE - 14 * TH - CH / 2 + 2), 1 - k_in, TRAP)
        P4.masked(img, (CX, P4.HEAD_Y), "Not even.", "headline", 120, INK, 1.0, k_in, tag="h0")

    in_cta = t >= T["cta"] - .1
    kc = prog(t, T["cta"] - .1, .6, CONTROL)

    # ---------------------------------------------------------------- the pile (10 green + mint chips by stage)
    P4.pile_shadow(img, xp)
    for k in range(10):
        P4.put(img, P4.GREEN, k, xp)
    # the five copied chips: on the pile, lifted aside while the ruler is explained, then back down
    lift_up = prog(t, T["pile"] - .15, .45, CONTROL)
    back = prog(t, T["climb2"] - .05, .4, PRECISE)
    hover = 190 * lift_up * (1 - back)
    for j in range(5):
        a = 1 - .6 * lift_up * (1 - back)
        settle = -5 * math.sin(math.pi * prog(t, T["climb2"] + .35 + j * .02, .16)) if back >= 1 else 0
        P4.put(img, P4.MINTC, 10 + j, xp, dy=-hover + settle, alpha=a)
    # +100%: five more chips complete the climb to $100
    for j in range(5):
        st = T["100"] - .55 + j * .06
        if t < st:
            continue
        u = prog(t, st, .34, PRECISE)
        P4.put(img, P4.MINTC, 15 + j, xp, dy=-170 * (1 - u), alpha=min(1, .4 + u))

    # ---------------------------------------------------------------- THE SIGNATURE: the elastic percent ruler
    draw_on = prog(t, T["measured"] - .25, .55, CONTROL)
    full_top = lvl(100)
    half_top = lvl(50)
    sq0 = T["squeeze"]
    ticks = []
    for k in range(11):                                            # each tick follows the spring a little later
        frac = k / 10
        top = spring(t, sq0 + frac * .10, full_top, half_top)
        ticks.append(Y0 - (Y0 - top) * frac)
    top_now = ticks[10]
    tag = "= $100" if t < sq0 + .25 else "= $50"
    if not in_cta:
        dim = .28 * prog(t, sq0 - .3, .3) * (1 - prog(t, sq0 + 1.0, .5))   # the room darkens while it squeezes
        if dim > 0:
            shade = Image.new("RGBA", (W, H), (6, 20, 14, int(255 * dim)))
            img.paste(shade, (0, 0), shade)
            for k in range(10):
                P4.put(img, P4.GREEN, k, xp, alpha=1.0)
        if draw_on > 0:
            y_top = lerp(Y0, top_now, draw_on)
            lab_a = 1 - prog(t, T["25"] - .55, .2)
            ticks_d = [min(Y0, Y0 - (Y0 - ty) * draw_on) for ty in ticks]
            ruler(img, d, y_top, alpha=min(1, draw_on * 1.5), ticks_y=ticks_d, label_top=tag if lab_a > 0 else None)
        # the climb measured on the new ruler: +50% = $25 (stacked segment), then +100% = $50
        seg50 = prog(t, T["25"] - .3, .4, PRECISE)
        seg100 = prog(t, T["100"] - .55, .6, CONTROL)
        if seg50 > 0:
            y1 = lerp(half_top, lvl(75), seg50)
            y2 = lerp(y1, lvl(100), seg100)
            d.rounded_rectangle((XR, y2, XR + RW, half_top), radius=10, fill=tuple(MINT) + (200,), outline=tuple(DEEP) + (255,),
                                width=4)
            for k in range(1, 11):
                yk = half_top - (half_top - lvl(100)) * k / 10
                if yk >= y2 - 1:
                    d.line([(XR, yk), (XR + (RW if k % 5 == 0 else RW * .5), yk)], fill=tuple(DEEP) + (255,), width=3)
            l1, l2 = ("+50%", "= +$25") if seg100 <= 0 else ("+100%", "= +$50")
            P4.ttext(d, (XR + RW + 16, y2 + 4), l1, "emphasis", 60, DEEP, "lm", tag="seg1")
            P4.ttext(d, (XR + RW + 16, y2 + 58), l2, "emphasis", 46, DEEP, "lm", tag="seg2")
        # value label at the pile top, tracked
        val = 50 if t < T["climb2"] + .3 else (75 if t < T["100"] - .1 else 100)
        moving = (T["climb2"] - .15 <= t < T["climb2"] + .5) or (T["100"] - .65 <= t < T["100"] + .05)
        if t >= T["pile"] and not moving:                         # never drawn over chips that are still landing
            P4.ttext(d, (xp + CW / 2, lvl(val) - CH / 2 - 52), f"${val}", "emphasis", 64, INK,
                     alpha=255 * prog(t, T["pile"], .3), tag="val")       # sits on top of the pile

    # ---------------------------------------------------------------- tracking camera on the "100%" tag while it drops

    # ---------------------------------------------------------------- headlines placed by the subject, not fixed
    if not in_cta:
        P4.headline(img, t, [(T["why"] + .3, "Measured from now.", 92), (T["climb2"] - .2, "50% of $50 = $25", 92),
                             (T["getting"] - .1, "$50 more = +100%", 92)], y=330)

    # ---------------------------------------------------------------- ACT 3: the saveable final frame (loop to the opening)
    if in_cta:
        # the ruler becomes the +100% arrow; its old full length returns as the -50% arrow on the other side
        xl, xr = xp - 28, xp + CW + 28
        arrow(d, xl, lvl(100) + 6, lvl(50) - 6, TRAP, prog(t, T["cta"], .5, CONTROL))
        arrow(d, xr, lvl(50) - 6, lvl(100) + 6, DEEP, prog(t, T["cta"] + .25, .5, CONTROL))
        a1, a2 = prog(t, T["cta"] + .35, .3), prog(t, T["cta"] + .6, .3)
        P4.ttext(d, (xl - 20, lvl(75)), "\u221250%", "emphasis", 56, TRAP, "rm", alpha=255 * a1, tag="aL")
        P4.ttext(d, (xr + 20, lvl(75)), "+100%", "emphasis", 56, DEEP, "lm", alpha=255 * a2, tag="aR")
        rule_y0, rule_y1 = lvl(50), lvl(50)
        d.line([(xl - 10, rule_y0), (xr + 10, rule_y1)], fill=tuple(INK) + (int(120 * kc),), width=3)
        P4.ttext(d, (xr + 20, lvl(50) + 34), "$50", "regular_bold", 38, INK, "lm", alpha=220 * kc, tag="l50")
        P4.ttext(d, (xr + 20, lvl(100) + 4), "$100", "regular_bold", 38, INK, "lm", alpha=220 * kc, tag="l100")
        P4.masked(img, (CX, 285), "Same $50.", "headline", 120, INK, prog(t, T["cta"] + .1, .35), tag="fh1")
        P4.masked(img, (CX, 372), "Down \u221250%. Back up +100%.", "regular_bold", 48, DEEP, prog(t, T["cta"] + .45, .35),
                  tag="fh2")
        P4.ttext(d, (CX, 424), "@805scorelab", "regular_bold", 30, FOREST, alpha=230 * prog(t, T["cta"] + .7, .3), tag="handle")
    caps.draw(img, t, INK, DEEP)
    return img


# =============================================================================================== sound
def ratchet(n=10, dur=.42):
    sr = sfx3.SR
    out = np.zeros(int((dur + .15) * sr), np.float32)
    for k in range(n):
        at = dur * (k / n) ** .8
        c = V2.chip_click(40 + k, 1.25 - k * .03) * (.55 + .04 * k)
        i = int(at * sr)
        out[i:i + len(c)] += c[:len(out) - i]
    return sfx3._norm(out, .6)


sfx3.SOUNDS.update(ratchet=ratchet)


def sound_events(T):
    ev = [("blade", T["fall"] - .05), ("scatter", T["fall"] + .03), ("swell_down", T["fall"] + .3)]
    ev += [(f"chip{j}", T["copy"] + j * .07 + .42) for j in range(5)]
    ev += [("trace", T["ask"] - .1), ("lock", T["no"] + .02)]
    ev += [("trace2", T["measured"] - .25)]                                   # the ruler draws itself
    ev += [("swell_up", T["pile"] - .15), ("ratchet", T["squeeze"]), ("thock", T["squeeze"] + .42)]
    ev += [(f"chip{j}", T["climb2"] + .3 + j * .02) for j in range(0, 5, 2)]
    ev += [(f"chip{j % 6}", T["100"] - .55 + j * .06 + .3) for j in range(5)]
    ev += [("lock", T["100"] + .05), ("chime", T["100"] + .08), ("tap", T["cta"]), ("tap", T["cta"] + .25)]
    return ev


# =============================================================================================== render, checks
def main():
    out = HERE.parent / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = R.narrate(beats, out, lead_in=0.1, cta=None)
    T = times(timeline)
    sfx3.SOUNDS["trace"] = lambda: P4.trace_sound(max(.6, T["no"] - T["ask"]))
    sfx3.SOUNDS["trace2"] = lambda: P4.trace_sound(.55)
    end_t = timeline[-1]["end"] + 0.9                               # reading time for the final frame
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
    R.build_audio(out, parts, timeline, sound_events(T), end_t, seed=4125)
    mp4 = out / f"{ID}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = R.qc(mp4, timeline, caps, R.write_srt(out / f"{ID}.srt", timeline, end_t), [], end_t, 4125, None)
        if rep["true_peak"] <= -1.2:
            break
    rep["duration_s"] = round(end_t, 2)
    rep["text_collision_frames"] = len({c[0] for c in collisions})
    rep["text_collisions"] = collisions[:30]
    rep["times"] = {k: round(v, 2) for k, v in T.items() if v < 1e8}
    (out / "qc.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("text_collisions", "times")}, indent=1))
    print("times:", rep["times"])
    print("collisions:", Counter((a, b) for _, a, b in collisions))


if __name__ == "__main__":
    main()
