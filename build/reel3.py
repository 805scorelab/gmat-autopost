"""Reel engine v3 ("the benchmark standard", owner 13 Dec 2026). OpenCV + Pillow frame compositor, frames streamed
to ffmpeg. Behaviour follows the standard section by section; colours, fonts and identity come only from
build/brand.json (roles, never hex in this file).

    from reel3 import Beat, render
    beats = [Beat(say="...", show="... *emphasis* ...", scene=("circles", {...})), ...]
    result = render("2026-12-15-r1", beats, series="GMAT Trick", episode=12)

Sections: 2 format/specs, 3 voice and word sync, 4 living background, 5 motion (captions, stage camera, tilt,
continuations, emphasis pop, easing), 6 scenes (chat, list, arrows, circles, countdown, equation, signature lock),
7 outro, 8 sound (score fallback + sidechain, procedural SFX), 9 cover + series header, 10 QC, 11 versioning.
"""
import json
import math
import os
import pathlib
import re
import subprocess
import zlib
from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import score as score_mod
import sfx3
import voice as voice_mod
from reel import digits_for_screen

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BRAND = json.loads((HERE / "brand.json").read_text())
RENDER_VERSION = BRAND["render_version"]
W, H, FPS = 1080, 1920, 30
SAFE = dict(top=220, bottom=480, left=90, right=170)
SAFE_BOX = (SAFE["left"], SAFE["top"], W - SAFE["right"], H - SAFE["bottom"])     # x0, y0, x1, y1
WORD_LEAD = 0.05
MAX_WORDS = 7
HOOK_SCALE = 1.3
STAGE = (90, 250, 910, 980)            # x0, y0, x1, y1: graphics stage inside the safe zone
CAPTION_CENTER_Y = 1215
CAPTION_ZONE = (STAGE[3] + 10, H - 480)    # captions live between the stage and the bottom safe line
BODY_PX = 84
LEAD_IN = 0.15
TAIL_HOLD = 1.0
OUTRO_LEN = 3.4
VSR = voice_mod.SR
MSR = 48000


# ------------------------------------------------------------------------------------------------- brand helpers
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def C(role):
    """Colour by role as an RGB tuple (brand.json); series colours via 'series:<name>'."""
    if role.startswith("series:"):
        return hex2rgb(BRAND["colors"]["series"].get(role[7:], BRAND["colors"]["accent"]))
    return hex2rgb(BRAND["colors"][role])


_fonts = {}


def font(kind, px):
    key = (kind, int(px))
    if key not in _fonts:
        spec = BRAND["fonts"][kind]
        f = ImageFont.truetype(str(HERE / spec["file"]), int(px))
        if "weight" in spec:
            try:
                f.set_variation_by_axes([spec["weight"]])
            except Exception:
                pass
        _fonts[key] = f
    return _fonts[key]


# ------------------------------------------------------------------------------------------------- easing (5.4)
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(k):
    k = clamp(k)
    return 1 - (1 - k) ** 3


def ease_in_out(k):
    k = clamp(k)
    return 4 * k ** 3 if k < .5 else 1 - (-2 * k + 2) ** 3 / 2


def back_out(k, s=1.2):
    k = clamp(k)
    c3 = s + 1
    return 1 + c3 * (k - 1) ** 3 + s * (k - 1) ** 2


def smoothstep(k):
    k = clamp(k)
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------------------------------------- compositing
def premul(rgba):
    """uint8 RGBA (Pillow) -> float32 premultiplied BGRA."""
    a = rgba[..., 3:4].astype(np.float32) / 255
    bgr = rgba[..., [2, 1, 0]].astype(np.float32)
    return np.concatenate([bgr * a, a * 255], axis=2)


def blur_pm(pm, px):
    if px <= 0:
        return pm
    k = int(px * 2) | 1
    return cv2.GaussianBlur(pm, (k, k), px / 2)


def over(canvas, pm, x, y, alpha=1.0):
    """Composite a premultiplied float BGRA sprite onto the uint8 BGR canvas at (x, y)."""
    if alpha <= 0.003:
        return
    h, w = pm.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(canvas.shape[1], x + w), min(canvas.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sp = pm[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sp[..., 3:4] * (alpha / 255)
    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    roi = roi * (1 - a) + sp[..., :3] * alpha
    canvas[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)


def scale_pm(pm, s):
    if abs(s - 1) < 1e-3:
        return pm
    h, w = pm.shape[:2]
    return cv2.resize(pm, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR)


def tilt_pm(pm, deg):
    """Perspective swing about the vertical axis (card turning toward the viewer)."""
    if abs(deg) < 0.2:
        return pm
    h, w = pm.shape[:2]
    th = math.radians(deg)
    f = 1600.0
    pts = []
    for x, y in ((0, 0), (w, 0), (w, h), (0, h)):
        X = (x - w / 2) * math.cos(th)
        Z = (x - w / 2) * math.sin(th)
        s = f / (f + Z)
        pts.append((w / 2 + X * s, h / 2 + (y - h / 2) * s))
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(pts))
    return cv2.warpPerspective(pm, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


# ------------------------------------------------------------------------------------------------- background (4)
class LivingBackground:
    def __init__(self, series_role):
        self.bg = np.array(C("background")[::-1], np.float32)
        self.fields = [(np.array(C("accent")[::-1], np.float32), .13, .45, .20, 0.0),
                       (np.array(C(series_role)[::-1], np.float32), .10, .40, .27, 2.1),
                       (np.array(C("accent2")[::-1], np.float32), .06, .52, .17, 4.2)]
        self.qw, self.qh = W // 4, H // 4
        yy, xx = np.mgrid[0:self.qh, 0:self.qw].astype(np.float32)
        self.xx, self.yy = xx / self.qw, yy / self.qh
        cx, cy = self.xx - .5, (self.yy - .5) * (H / W)
        r = np.sqrt(cx ** 2 + cy ** 2)
        dark = sum(self.bg) < 300
        vig = 1 - np.clip((r - .35) / .75, 0, 1) ** 1.6 * (0.43 if dark else 0.08)
        self.vig = cv2.resize(vig, (W, H))[..., None]
        rng = np.random.default_rng(805)
        self.grain = rng.normal(0, 3, (H, W, 1)).astype(np.float32)

    def frame(self, t):
        img = np.empty((self.qh, self.qw, 3), np.float32)
        img[:] = self.bg
        for i, (col, strength, rad, speed, ph) in enumerate(self.fields):
            cx = .5 + .10 * math.sin(speed * t + ph) + (i - 1) * .18
            cy = .45 + .07 * math.cos(speed * .8 * t + ph * 1.3) + (i - 1) * .12
            R = rad * (1 + .06 * math.sin(.5 * t + ph))
            d2 = ((self.xx - cx) ** 2 + ((self.yy - cy) * H / W) ** 2) / (R * R)
            m = np.exp(-d2 * 2.2)[..., None] * strength
            img = img * (1 - m) + col * m
        full = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
        full = full * self.vig + self.grain
        return np.clip(full, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------------- narration (3)
def asr_words(wav_path):
    w16 = wav_path + ".16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-ar", "16000", "-ac", "1", w16], check=True)
    r = subprocess.run([f"{voice_mod.SHERPA}/bin/sherpa-onnx-offline", f"--encoder={voice_mod.P}/encoder.int8.onnx",
                        f"--decoder={voice_mod.P}/decoder.int8.onnx", f"--joiner={voice_mod.P}/joiner.int8.onnx",
                        f"--tokens={voice_mod.P}/tokens.txt", "--model-type=nemo_transducer", w16],
                       capture_output=True, text=True, env=voice_mod.ENV)
    os.remove(w16)
    for line in (r.stdout + r.stderr).splitlines():
        if line.strip().startswith("{") and '"tokens"' in line:
            d = json.loads(line)
            words = []
            for tok, ts in zip(d["tokens"], d["timestamps"]):
                if tok.startswith(" ") or not words:
                    if tok.strip():
                        words.append([tok.strip(), ts])
                    elif tok.startswith(" "):
                        words.append(["", ts])
                else:
                    words[-1][0] += tok
            return d["text"], [(w, t) for w, t in words if w]
    return "", []


def align(show_words, asr):
    """Time of each displayed word = time of its first normalised token in the recognised speech."""
    times = []
    for w, t in asr:
        times += [t] * len(voice_mod.norm(w))
    out, k = [], 0
    for w in show_words:
        n = len(voice_mod.norm(w.replace("*", "")))
        out.append(times[min(k, len(times) - 1)] if times else 0.0)
        k += n
    return out, k == len(times)


@dataclass
class Beat:
    say: str
    scene: tuple = ("none", {})
    show: str = ""                      # same words as say, digits on screen, *stars* for emphasis words
    think: float = 0.0                  # silent solving time after the line (countdown scene)
    sfx: list = field(default_factory=list)


BEAT_GAP = 0.35                     # pause between narration lines (studio scripts may tighten it)


def narrate(beats, out, lead_in=LEAD_IN, cta="Follow for more."):
    """Synthesise and word-check every line, then time every displayed word. Returns the timeline."""
    parts, words, t = [], [], lead_in
    timeline = []
    for i, b in enumerate(beats):
        add = cta and i == len(beats) - 1 and cta.rstrip(".") not in b.say      # cta=None: the script ends itself
        say = b.say + (" " + cta if add else "")
        show = b.show or digits_for_screen(b.say)
        if add and cta.rstrip(".") not in show:
            show += " " + cta
        path = str(out / f"v3line{i:02d}.wav")
        x, take = voice_mod.say(say, path)
        voice_mod.write_wav(path, x) if hasattr(voice_mod, "write_wav") else _write_mono(path, x, VSR)
        heard, asr = asr_words(path)
        sw = show.split()
        rel, exact = align(sw, asr)
        dur = len(x) / VSR
        start = t
        timeline.append(dict(i=i, start=start, dur=dur, end=start + dur, think=b.think, words=[
            (w, start + r) for w, r in zip(sw, rel)], aligned=exact, heard=heard, say=say, show=show, take=take))
        parts.append((start, x))
        t = start + dur + b.think + (BEAT_GAP if i < len(beats) - 1 else 0)
    return timeline, parts


def _write_mono(path, x, sr):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------------------------------------- captions (3, 5.1)
class Sprite:
    def __init__(self, text, kind, px, rgb, italic=False):
        f = font(kind, px)
        l, t, r, b = f.getbbox(text)
        t = min(t, f.getbbox("H(")[1])   # shared top: words without ascenders (x, one, over) sat raised until 17 Dec
        pad = 34
        sh = 0.18
        base = pad + (b - t)                     # baseline row: the shear pivots here (18 Dec: it pivoted on the
        extra = int(sh * base) + 4 if italic else 0   # image centre and pushed emphasis words into the gap before them)
        img = Image.new("RGBA", (r - l + 2 * pad + extra, b - t + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((pad - l, pad - t), text, font=f, fill=rgb + (255,))
        arr = np.array(img)
        if italic:
            M = np.float32([[1, -sh, sh * base], [0, 1, 0]])
            arr = cv2.warpAffine(arr, M, (arr.shape[1], arr.shape[0]), flags=cv2.INTER_LINEAR)
        pm = premul(arr)
        self.levels = {0: pm, 7: blur_pm(pm, 7), 14: blur_pm(pm, 14)}
        self.w, self.h, self.pad = pm.shape[1], pm.shape[0], pad
        self.adv = r - l + (int(sh * (b - t)) if italic else 0)   # 19 Dec: an italic word leans right by about
        self.ink_h = b - t                                         # sh * ink height; reserve it so the next word keeps its gap


def chunk_phrases(words):
    """At most 7 words per phrase; break at punctuation first."""
    phrases, cur = [], []
    for k, (w, t) in enumerate(words):
        cur.append((w, t))
        end_punct = re.search(r"[.,?!:;]$", w.replace("*", ""))
        if len(cur) >= MAX_WORDS or (end_punct and len(cur) >= 2) or (end_punct and w.endswith((".", "?", "!"))):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    return phrases


class CaptionTrack:
    def __init__(self, timeline, outro_start):
        self.items = []          # per phrase: layout and timing
        self.boxes = []          # resting text boxes for the safe-zone QC
        self.outro_start = outro_start
        cache = {}
        for bi, beat in enumerate(timeline):
            phrases = chunk_phrases(beat["words"])
            for pi, ph in enumerate(phrases):
                hook = bi == 0
                scale = HOOK_SCALE if hook else 1.0
                lines = None
                while True:
                    px = int(BODY_PX * scale)
                    toks = []
                    for w, t in ph:
                        emph = w.startswith("*") or w.rstrip(".,?!:;").endswith("*")
                        clean = w.replace("*", "")
                        key = (clean, emph, px)
                        if key not in cache:
                            cache[key] = Sprite(clean, "emphasis" if emph else "headline", px,
                                                C("emphasis") if emph else C("text"), italic=emph)
                        toks.append((cache[key], t, emph))
                    lines = self._wrap(toks, px)
                    nl = self._nlines                 # rows of text (not words) in this layout
                    fits = nl * int(px * 1.18) <= CAPTION_ZONE[1] - CAPTION_ZONE[0]
                    if (nl <= 4 and fits) or scale <= 0.6:
                        break
                    scale *= 0.93
                self.boxes += self._try_boxes
                last_of_beat = pi == len(phrases) - 1
                nxt = None
                if not last_of_beat:
                    nxt = phrases[pi + 1][0][1] - WORD_LEAD
                elif bi + 1 < len(timeline) and timeline[bi + 1]["words"]:
                    nxt = timeline[bi + 1]["words"][0][1] - WORD_LEAD
                end = min(nxt if nxt else outro_start, outro_start)
                self.items.append(dict(lines=lines, start=ph[0][1] - WORD_LEAD, end=end, zoom=last_of_beat))

    def _wrap(self, toks, px):
        maxw = SAFE_BOX[2] - SAFE_BOX[0]
        space = int(px * .28)
        lines, cur, cw = [], [], 0
        for sp, t, emph in toks:
            need = sp.adv + (space if cur else 0)
            if cur and cw + need > maxw:
                lines.append(cur)
                cur, cw = [], 0
                need = sp.adv
            cur.append((sp, t, emph))
            cw += need
        if cur:
            lines.append(cur)
        lh = int(px * 1.18)
        total_h = lh * len(lines)
        self._try_boxes = []                      # only the layout finally used is recorded for QC
        self._nlines = len(lines)
        y = max(CAPTION_ZONE[0], min(CAPTION_CENTER_Y - total_h // 2, CAPTION_ZONE[1] - total_h))
        laid = []
        for ln in lines:
            width = sum(s.adv for s, _, _ in ln) + space * (len(ln) - 1)
            x = (W - SAFE["right"] + SAFE["left"]) // 2 - width // 2
            for sp, t, emph in ln:
                laid.append(dict(sp=sp, t=t, emph=emph, x=x, y=y))
                self._try_boxes.append((x, y, x + sp.adv, y + lh))
                x += sp.adv + space
            y += lh
        return laid

    def draw(self, canvas, t):
        if t >= self.outro_start:
            return
        for it in self.items:
            if t < it["start"] - 0.01 or t > it["end"] + 0.3:
                continue
            words = it["lines"]
            # exits
            exit_alpha, lift, blur_lvl, zscale = 1.0, 0.0, 0, 1.0
            if it["zoom"]:
                k = (t - (it["end"] - 0.16)) / 0.26
                if k > 0:
                    exit_alpha = 1 - ease_out(k)
                    zscale = 1 + 0.7 * ease_out(k)
                    blur_lvl = 7 if k < .5 else 14
            else:
                k = (t - (it["end"] - 0.16)) / 0.18
                if k > 0:
                    exit_alpha = 1 - ease_out(k)
                    lift = 34 * ease_out(k)
                    blur_lvl = 7 if k < .5 else 14
            if exit_alpha <= 0.01:
                continue
            cx = sum(wd["x"] + wd["sp"].adv / 2 for wd in words) / len(words)
            cy = sum(wd["y"] for wd in words) / len(words) + BODY_PX * .5
            for wd in words:
                k = (t - (wd["t"] - WORD_LEAD)) / 0.26
                if k <= 0:
                    continue
                sp = wd["sp"]
                a = ease_out(k) * exit_alpha
                dy = 46 * (1 - back_out(k, 1.2)) if k < 1 else 0
                lvl = 14 if k < .35 else (7 if k < .7 else 0)
                lvl = max(lvl, blur_lvl)
                s = zscale
                if wd["emph"]:
                    kk = (t - (wd["t"] - WORD_LEAD)) / 0.4
                    if 0 < kk < 1:
                        s *= 1 + 0.35 * math.sin(math.pi * kk) * (1 - kk)
                pm = sp.levels[lvl]
                x = wd["x"] - sp.pad
                y = wd["y"] - sp.pad + dy - lift
                if abs(s - 1) > 1e-3:
                    wx = wd["x"] + sp.adv / 2
                    wy = wd["y"] + sp.ink_h / 2
                    if zscale != 1:
                        wx = cx + (wx - cx) * zscale
                        wy = cy + (wy - cy) * zscale
                    pm = scale_pm(pm, s)
                    x = int(wx - pm.shape[1] / 2)
                    y = int(wy - pm.shape[0] / 2 + dy - lift)
                over(canvas, pm, int(x), int(y), a)


# ------------------------------------------------------------------------------------------------- scenes (6)
SS = 2       # supersample factor for vector drawing
SW, SH = (STAGE[2] - STAGE[0]), (STAGE[3] - STAGE[1])


def new_layer():
    return Image.new("RGBA", (SW * SS, SH * SS), (0, 0, 0, 0))


def finish_layer(img):
    arr = np.array(img.resize((SW, SH), Image.LANCZOS))
    return premul(arr)


def rr(d, box, r, fill=None, outline=None, width=0):
    d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=fill, outline=outline, width=width * SS)


def txt(d, xy, s, kind, px, rgb, anchor="la", alpha=255):
    d.text((xy[0] * SS, xy[1] * SS), s, font=font(kind, px * SS), fill=tuple(rgb) + (alpha,), anchor=anchor)


class Scene:
    kind = "none"
    tilt = False

    def __init__(self, data, start, dur, prev=None):
        self.d, self.start, self.dur = data, start, dur

    def events(self):
        return []

    def draw(self, tl):
        return None


class ChatScene(Scene):
    kind, tilt = "chat", True

    def __init__(self, data, start, dur, prev=None):
        super().__init__(data, start, dur)
        t, self.sched = float(data.get("t0", 0.35)), []    # optional "t0" (19 Dec): start of the first message;
        for who, text in data["messages"]:                  # negative puts a hook bubble on screen at frame 0
            if who == "them":
                self.sched.append((who, text, t, t + 0.5))      # typing dots from t, pop at t+0.5
                t += 0.5 + 1.05
            else:
                self.sched.append((who, text, t, t))
                t += 0.6

    def events(self):
        ev = []
        for who, text, t0, pop in self.sched:
            ev.append(("ding", self.start + pop) if who == "them" else ("sent", self.start + pop - 0.2))
        return ev

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        names = self.d.get("names", ("Study partner", "You"))
        txt(d, (SW / 2, 20), names[0], "regular", 36, C("secondary"), "ma")
        y = 90
        shown = []
        for who, text, t0, pop in self.sched:
            if tl < t0:
                break
            shown.append((who, text, t0, pop))
        heights = []
        f = font("regular", 50)
        for who, text, t0, pop in shown:
            lines = self._wrap(text, f, SW * .70)
            heights.append(len(lines) * 64 + 44)
        total = sum(h + 22 for h in heights)
        scroll = max(0, total - (SH - 120))
        y -= scroll
        for (who, text, t0, pop), h in zip(shown, heights):
            lines = self._wrap(text, f, SW * .70)
            bw = max(f.getlength(l) for l in lines) + 56
            left = who == "them"
            x0 = 40 if left else SW - 40 - bw
            if tl < pop:       # typing indicator
                dots_w = 150
                rr(d, (x0, y, x0 + dots_w, y + 76), 38, fill=tuple(C("secondary")) + (90,))
                for k in range(3):
                    ph = (tl - t0) * 2 * math.pi * 2.2 - k * .9
                    dy = -10 * max(0, math.sin(ph))
                    cxk = x0 + 40 + k * 35
                    d.ellipse([(cxk - 9) * SS, (y + 38 - 9 + dy) * SS, (cxk + 9) * SS, (y + 38 + 9 + dy) * SS],
                              fill=tuple(C("text")) + (230,))
                y += 76 + 22
                continue
            k = (tl - pop) / 0.32
            s = back_out(k, 1.6) if k < 1 else 1
            bub = Image.new("RGBA", (int(bw * SS), int(h * SS)), (0, 0, 0, 0))
            bd = ImageDraw.Draw(bub)
            fill = (tuple(C("secondary")) + (110,)) if left else (tuple(C("accent")) + (255,))
            ink = C("text") if left else C("accent_ink")
            bd.rounded_rectangle([0, 0, bw * SS - 1, h * SS - 1], radius=34 * SS, fill=fill)
            for li, l in enumerate(lines):
                bd.text((28 * SS, (20 + li * 64) * SS), l, font=font("regular", 50 * SS), fill=tuple(ink) + (255,))
            if s != 1:
                nw, nh = max(1, int(bub.width * s)), max(1, int(bub.height * s))
                bub = bub.resize((nw, nh), Image.BILINEAR)
            ox = int(x0 * SS + (bw * SS - bub.width) * (0 if left else 1))
            oy = int(y * SS + (h * SS - bub.height) / 2)
            img.alpha_composite(bub, (max(0, ox), max(0, oy)))
            y += h + 22
        return finish_layer(img)

    @staticmethod
    def _wrap(text, f, maxw):
        out, cur = [], ""
        for w in text.split():
            nxt = (cur + " " + w).strip()
            if f.getlength(nxt) > maxw and cur:
                out.append(cur)
                cur = w
            else:
                cur = nxt
        return out + ([cur] if cur else [])


class ListScene(Scene):
    kind, tilt = "list", True

    def events(self):
        return [("pen", self.start + 0.5 + k * 0.9 + 0.12) for k in range(len(self.d["items"]))]

    def draw(self, tl):
        items = self.d["items"]
        active = int(clamp((tl - 0.5) / 0.9, 0, len(items) - 1)) if tl >= 0.5 else -1
        prog = (tl - 0.5) / 0.9
        pos = clamp(prog, 0, len(items) - 1)
        row_h = 175
        base = Image.new("RGBA", (SW * SS, SH * SS), (0, 0, 0, 0))
        dim = Image.new("RGBA", (SW * SS, SH * SS), (0, 0, 0, 0))
        dd, db = ImageDraw.Draw(dim), ImageDraw.Draw(base)
        title = self.d.get("title")
        if title:
            txt(db, (SW / 2, 10), title, "headline", 58, C("accent"), "ma")
        for k, it in enumerate(items):
            y = SH / 2 + (k - ease_in_out(pos - math.floor(pos)) - math.floor(pos)) * row_h - row_h / 2 + 30
            if k == active:
                rr(db, (30, y, SW - 30, y + row_h - 18), 30, fill=tuple(C("card")) + (255,),
                   outline=tuple(C("accent")) + (255,), width=3)
                txt(db, (70, y + (row_h - 18) / 2), "\u2192", "headline", 56, C("accent"), "lm")
                apx = 54
                while apx > 34 and font("headline", apx).getlength(it) > SW - 140 - 130:   # keep clear of the check
                    apx -= 2
                txt(db, (140, y + (row_h - 18) / 2), it, "headline", apx, C("text"), "lm")
                kk = clamp((tl - (0.5 + k * 0.9) - 0.12) / 0.28)
                cx, cy = SW - 95, y + (row_h - 18) / 2
                pts = [(cx - 26, cy), (cx - 6, cy + 20), (cx + 28, cy - 22)]
                seg1 = clamp(kk / .4)
                seg2 = clamp((kk - .4) / .6)
                if seg1 > 0:
                    p = (pts[0][0] + (pts[1][0] - pts[0][0]) * seg1, pts[0][1] + (pts[1][1] - pts[0][1]) * seg1)
                    db.line([(pts[0][0] * SS, pts[0][1] * SS), (p[0] * SS, p[1] * SS)], fill=tuple(C("accent")) + (255,), width=9 * SS)
                if seg2 > 0:
                    p = (pts[1][0] + (pts[2][0] - pts[1][0]) * seg2, pts[1][1] + (pts[2][1] - pts[1][1]) * seg2)
                    db.line([(pts[1][0] * SS, pts[1][1] * SS), (p[0] * SS, p[1] * SS)], fill=tuple(C("accent")) + (255,), width=9 * SS)
            else:
                done = k < active
                fade = clamp((y - (90 if title else 0)) / 70)      # rows scrolling up fade out under the title
                if fade > 0:
                    lab = ("\u2713  " if done else "") + it
                    dpx = 46
                    while dpx > 30 and font("regular", dpx).getlength(lab) > SW - 180:
                        dpx -= 2
                    txt(dd, (140, y + (row_h - 18) / 2), lab, "regular", dpx, C("secondary"), "lm", alpha=int(255 * fade))
        dim_pm = blur_pm(finish_layer(dim), 2.5)
        out = finish_layer(base)
        a = out[..., 3:4] / 255
        return out + dim_pm * (1 - a)


class ArrowsScene(Scene):
    kind = "arrows"

    def __init__(self, data, start, dur, prev=None):
        super().__init__(data, start, dur)
        self.mode_changed = not (prev and prev.kind == "arrows" and prev.d.get("mode") == data.get("mode"))
        self.t_offset = (prev.t_offset + prev.dur) if (prev and prev.kind == "arrows") else 0.0

    def events(self):
        return [("zip", self.start + 0.05)] if self.mode_changed else []

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        lanes = self.d["lanes"]
        n = len(lanes)
        T = tl + self.t_offset
        for i, (left, right, direction) in enumerate(lanes):
            y = SH * (i + 1) / (n + 1)
            txt(d, (40, y - 50), left, "headline", 60, C("text"), "ls")
            txt(d, (SW - 40, y - 50), right, "headline", 60, C("accent"), "rs")
            d.line([(40 * SS, y * SS), ((SW - 40) * SS, y * SS)], fill=tuple(C("secondary")) + (110,), width=4 * SS)
            for j in range(4):
                ph = ((T * 0.45 + j / 4 + i * .13) % 1)
                ph = ease_in_out(ph) if direction != "both" else ph
                x = 60 + ph * (SW - 120) if direction != "left" else SW - 60 - ph * (SW - 120)
                sgn = 1 if direction != "left" else -1
                a = int(255 * math.sin(math.pi * ph))
                tri = [((x + 40 * sgn) * SS, y * SS), ((x - 24 * sgn) * SS, (y - 34) * SS), ((x - 24 * sgn) * SS, (y + 34) * SS)]
                d.polygon(tri, fill=tuple(C("accent")) + (a,))
        return finish_layer(img)


class CirclesScene(Scene):
    kind = "circles"

    def __init__(self, data, start, dur, prev=None):
        super().__init__(data, start, dur)
        self.gap0 = prev.d["gap"] if (prev and prev.kind == "circles") else data["gap"]
        self.continued = bool(prev and prev.kind == "circles")

    def events(self):
        if self.gap0 == self.d["gap"] and self.continued:
            return []
        return [("swell_up" if self.d["gap"] < self.gap0 else "swell_down", self.start)]

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        k = ease_in_out(tl / 0.9) if self.continued else 1
        gap = self.gap0 + (self.d["gap"] - self.gap0) * k
        (la, lv, lr), (ra, rv, rrad) = self.d["left"], self.d["right"]
        fit = min(1.0, (SW - 40) / max(1, 2 * lr + 2 * rrad + max(gap, 0)))   # never wider than the stage
        lr, rrad, gap = lr * fit, rrad * fit, gap * fit
        cy = SH * .55
        cxl = SW / 2 - gap / 2 - lr
        cxr = SW / 2 + gap / 2 + rrad
        off = SW / 2 - ((cxl - lr) + (cxr + rrad)) / 2        # centre the pair so neither circle is clipped
        cxl, cxr = cxl + off, cxr + off
        for cx, r, col, lab, val in ((cxl, lr, C("series:Grad School"), la, lv), (cxr, rrad, C("accent"), ra, rv)):
            d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=tuple(col) + (70,),
                      outline=tuple(col) + (255,), width=5 * SS)
            vpx = int(min(130, r * .75))
            while vpx > 30 and font("headline", vpx).getlength(str(val)) > 1.6 * r:
                vpx -= 4
            txt(d, (cx, cy - 6), str(val), "headline", vpx, C("text"), "mm")
            txt(d, (cx, cy - r - 34), lab, "regular_bold", 46, col, "ms")
        return finish_layer(img)


class CountdownScene(Scene):
    kind = "countdown"

    def events(self):
        n = int(self.d.get("seconds", 10))
        t0 = self.d.get("delay", 1.4)
        return [("tick", self.start + t0 + n - k) for k in range(5, 0, -1)]

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        n = int(self.d.get("seconds", 10))
        t0 = self.d.get("delay", 1.4)
        rem = clamp(1 - (tl - t0) / n)
        cx, cy, r = SW - 120, 110, 95
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], outline=tuple(C("secondary")) + (90,), width=14 * SS)
        if rem > 0:
            d.arc([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], -90, -90 + 360 * rem,
                  fill=tuple(C("accent")) + (255,), width=14 * SS)
        secs = max(0, math.ceil(n - (tl - t0))) if tl >= t0 else n
        txt(d, (cx, cy), str(min(n, secs)), "headline", 84, C("text"), "mm")
        txt(d, (40, 90), "Your turn", "headline", 68, C("accent"), "lm")
        cols = int(self.d.get("cols", 2))               # cols=1: one long choice per row (Verbal), same look
        row_h, tile_h = (100, 86) if cols == 2 else (76, 64)
        rows_c = (len(self.d["choices"]) + cols - 1) // cols
        for qpx in (46, 42, 38, 34):                    # shrink the question until question + choices fit the stage
            qf, lh = font("regular", qpx), int(qpx * 1.38)
            wrapped = []
            for para in self.d["question"]:
                cur = ""
                for w in para.split():                  # wrap to the stage width
                    nxt = (cur + " " + w).strip()
                    if qf.getlength(nxt) > SW - 80 and cur:
                        wrapped.append(cur)
                        cur = w
                    else:
                        cur = nxt
                wrapped.append(cur)
            if 200 + len(wrapped) * lh + 20 + rows_c * row_h <= SH - 10:
                break
        y = 200
        for ln in wrapped:
            txt(d, (40, y), ln, "regular", qpx, C("text"), "la")
            y += lh
        y += 20
        if cols == 1:
            cpx = 40
            while cpx > 28 and max(font("headline", cpx).getlength(f"{l}   {v}") for l, v in self.d["choices"]) > SW - 80 - 50:
                cpx -= 2
            for i, (l, v) in enumerate(self.d["choices"]):
                x0, y0 = 40, y + i * row_h
                rr(d, (x0, y0, SW - 40, y0 + tile_h), 20, fill=tuple(C("card")) + (255,))
                txt(d, (x0 + 25, y0 + tile_h / 2), f"{l}   {v}", "headline", cpx, C("text"), "lm")
            return finish_layer(img)
        for i, (l, v) in enumerate(self.d["choices"]):
            col, row = i % 2, i // 2
            x0, y0 = 40 + col * (SW - 80) / 2, y + row * 100
            rr(d, (x0, y0, x0 + (SW - 100) / 2, y0 + 86), 24, fill=tuple(C("card")) + (255,))
            txt(d, (x0 + 30, y0 + 43), f"{l}   {v}", "headline", 48, C("text"), "lm")
        return finish_layer(img)


class EquationScene(Scene):
    kind = "equation"

    def events(self):
        return [("tap", self.start + t) for t in self.d.get("at", [0.3 + i * 0.9 for i in range(len(self.d["lines"]))])]

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        lines = self.d["lines"]
        ats = self.d.get("at", [0.3 + i * 0.9 for i in range(len(lines))])
        y = 120
        for i, (line, at) in enumerate(zip(lines, ats)):
            k = (tl - at) / 0.35
            if k <= 0:
                break
            last = i == len(lines) - 1
            px = int(self.d.get("big", 118)) if last else 84    # optional "big": larger last line (default 118)
            while px > 40 and font("headline", px).getlength(line) > SW - 60:
                px -= 4
            col = C("accent") if last else C("text")
            a = int(255 * ease_out(k))
            dy = 30 * (1 - ease_out(k))
            txt(d, (SW / 2, y + dy), line, "headline", px, col, "ma", a)
            y += px + 50
        return finish_layer(img)


class LockScene(Scene):
    """Signature end scene for 805 Score Lab: the five answer bubbles slide together and the right one locks."""
    kind = "lock"

    def events(self):
        return [("lock", self.start + 0.8)]

    def draw(self, tl):
        img = new_layer()
        d = ImageDraw.Draw(img)
        letters = self.d.get("letters", "ABCDE")
        ans = self.d["answer"]
        mid = (len(letters) - 1) / 2
        cy = SH * .45
        k = ease_in_out(tl / 0.75)
        for i, l in enumerate(letters):
            spread = (i - mid) * 165
            x = SW / 2 + spread * (1 - k) + (0 if l == ans else spread * .2 * (1 - k))
            r = 70
            if l == ans:
                x = SW / 2 + spread * (1 - k)
                lockk = clamp((tl - 0.75) / 0.3)
                r = 70 + 60 * back_out(lockk, 1.7) if lockk > 0 else 70
                fill = tuple(C("accent")) + (255,) if lockk > 0 else None
                ink = C("accent_ink") if lockk > 0 else C("text")
                if lockk > 0:
                    rr_ = r + 26 * (1 - ease_out(lockk)) + 14
                    d.ellipse([(x - rr_) * SS, (cy - rr_) * SS, (x + rr_) * SS, (cy + rr_) * SS],
                              outline=tuple(C("accent")) + (int(255 * ease_out(lockk)),), width=6 * SS)
                d.ellipse([(x - r) * SS, (cy - r) * SS, (x + r) * SS, (cy + r) * SS], fill=fill,
                          outline=tuple(C("accent" if lockk > 0 else "text")) + (255,), width=6 * SS)
                txt(d, (x, cy), l, "headline", int(r * .95), ink, "mm")
            else:
                a = int(255 * (1 - k))
                if a > 4:
                    d.ellipse([(x - r) * SS, (cy - r) * SS, (x + r) * SS, (cy + r) * SS],
                              outline=tuple(C("text")) + (a,), width=6 * SS)
                    txt(d, (x, cy), l, "headline", 58, C("text"), "mm", a)
        if "label" in self.d:
            txt(d, (SW / 2, cy + 170), self.d["label"], "headline", 60, C("text"), "ma",
                int(255 * clamp((tl - 0.9) / 0.3)))
        return finish_layer(img)


SCENES = {c.kind: c for c in (ChatScene, ListScene, ArrowsScene, CirclesScene, CountdownScene, EquationScene, LockScene)}


class Stage:
    """Places each beat's scene on the stage with the camera: zoom-in entrance, push-in, fly-past exit, 3D tilt,
    and continuation (no exit/entrance) when consecutive beats share a scene type."""

    def __init__(self, beats, timeline, outro_start):
        self.scenes = []
        prev = None
        for b, tl in zip(beats, timeline):
            kind, data = b.scene
            start = 0.0 if tl["i"] == 0 else tl["start"] - 0.1    # the first scene is on screen from frame 0
            nxt_start = timeline[tl["i"] + 1]["start"] - 0.1 if tl["i"] + 1 < len(timeline) else outro_start + 0.4
            dur = nxt_start - start
            if kind == "none":
                prev = None
                continue
            sc = SCENES[kind](data, start, dur, prev)
            sc.cont_in = bool(prev and prev.kind == kind and abs(prev.start + prev.dur - start) < 0.05)
            if sc.cont_in:
                prev.cont_out = True
            sc.cont_out = False
            self.scenes.append(sc)
            prev = sc

    def events(self):
        ev = []
        for sc in self.scenes:
            ev += sc.events()
        return ev

    def draw(self, canvas, t):
        for sc in self.scenes:
            tl = t - sc.start
            ent, ex = 0.45, 0.45
            if tl < -0.01 or tl > sc.dur + ex:
                continue
            layer = sc.draw(min(tl, sc.dur + ex))
            if layer is None:
                continue
            s, blur, alpha, tilt = 1.0, 0, 1.0, 0.0
            first = sc is self.scenes[0] and sc.start <= 0.5   # frame 0 shows the hook at full strength (17 Dec)
            if not sc.cont_in and tl < ent and not first:
                k = ease_in_out(tl / ent)
                s, blur, alpha = 0.9 + 0.1 * k, 10 * (1 - k), k
                if sc.tilt:
                    tilt = 24 * (1 - k)
            if tl > sc.dur and not sc.cont_out:
                k = ease_in_out((tl - sc.dur) / ex)
                s, blur, alpha = 1 + 0.14 * k, 12 * k, 1 - k
            push = 1 + 0.045 * smoothstep(tl / max(sc.dur, .1))
            s *= push
            pm = layer
            if tilt:
                pm = tilt_pm(pm, tilt)
            if blur > 0.5:
                pm = blur_pm(pm, blur)
            pm = scale_pm(pm, s)
            cx, cy = (STAGE[0] + STAGE[2]) / 2, (STAGE[1] + STAGE[3]) / 2
            over(canvas, pm, int(cx - pm.shape[1] / 2), int(cy - pm.shape[0] / 2), alpha)


# ------------------------------------------------------------------------------------------------- outro (7)
class Outro:
    def __init__(self, start):
        self.start = start
        self.card_w, self.card_h = 860, 520
        self.cx, self.cy = (W - SAFE["right"] + SAFE["left"]) // 2, 900
        self.avatar = self._avatar(150)

    def events(self):
        s = self.start
        return [("outro_swell", s), ("tap", s + 1.0), ("followed", s + 1.12), ("jump", s + 1.95), ("fill", s + 2.30),
                ("chime", s + 2.80)]

    def _avatar(self, d):
        img = Image.new("RGBA", (d * SS, d * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        dr.ellipse([0, 0, d * SS - 1, d * SS - 1], fill=tuple(C("accent")) + (255,))
        dr.ellipse([8 * SS, 8 * SS, (d - 8) * SS, (d - 8) * SS], fill=hex2rgb("#013923") + (255,))
        dr.text((d * SS / 2, d * SS / 2), BRAND["channel"]["avatar_text"], font=font("headline", int(d * .36) * SS),
                fill=(255, 255, 255, 255), anchor="mm")
        return premul(np.array(img.resize((d, d), Image.LANCZOS)))

    def _card(self, u):
        cw, ch = self.card_w, self.card_h
        img = Image.new("RGBA", (cw * SS, ch * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, cw * SS - 1, ch * SS - 1], radius=44 * SS, fill=tuple(C("card")) + (255,),
                            outline=tuple(C("accent")) + (255,), width=3 * SS)
        ch_ = BRAND["channel"]
        d.text((230 * SS, 70 * SS), ch_["display_name"], font=font("headline", 50 * SS), fill=tuple(C("text")) + (255,))
        d.text((230 * SS, 140 * SS), ch_["handle"], font=font("regular", 36 * SS), fill=tuple(C("secondary")) + (255,))
        bf, words, lines, cur = font("regular", 30), ch_["bio"].split(), [], ""
        for w in words:                                 # wrap the bio inside the card
            nxt = (cur + " " + w).strip()
            if bf.getlength(nxt) > cw - 120 and cur:
                lines.append(cur)
                cur = w
            else:
                cur = nxt
        lines.append(cur)
        for li, ln in enumerate(lines[:2]):
            d.text((60 * SS, (232 + li * 42) * SS), ln, font=font("regular", 30 * SS), fill=tuple(C("text")) + (230,))
        fb = self.follow_box()
        followed = u >= 1.12
        glow = 0 if followed or u >= 1.0 else (0.5 + 0.5 * math.sin(u * 7))
        if glow:
            g = int(10 + 10 * glow)
            d.rounded_rectangle([(fb[0] - g) * SS, (fb[1] - g) * SS, (fb[2] + g) * SS, (fb[3] + g) * SS],
                                radius=(40 + g) * SS, fill=tuple(C("accent")) + (int(70 * glow),))
        d.rounded_rectangle([v * SS for v in fb], radius=40 * SS,
                            fill=(tuple(C("card")) + (255,)) if followed else (tuple(C("accent")) + (255,)),
                            outline=tuple(C("accent")) + (255,), width=3 * SS)
        cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
        ink = tuple(C("accent" if followed else "accent_ink")) + (255,)
        if followed:    # Montserrat has no check glyph (it drew a missing-glyph box until 17 Dec): draw the tick
            f = font("headline", 40 * SS)
            tw = d.textlength("Following", font=f) / SS
            x0 = cx - (tw + 46) / 2
            d.text((x0 * SS, cy * SS), "Following", font=f, fill=ink, anchor="lm")
            kx = x0 + tw + 16
            d.line([(kx * SS, (cy + 1) * SS), ((kx + 10) * SS, (cy + 11) * SS), ((kx + 30) * SS, (cy - 12) * SS)],
                   fill=ink, width=6 * SS, joint="curve")
        else:
            d.text((cx * SS, cy * SS), "Follow", font=font("headline", 40 * SS), fill=ink, anchor="mm")
        mb = (fb[2] + 30, fb[1], cw - 60, fb[3])
        d.rounded_rectangle([v * SS for v in mb], radius=40 * SS, outline=tuple(C("secondary")) + (255,), width=3 * SS)
        d.text(((mb[0] + mb[2]) / 2 * SS, (mb[1] + mb[3]) / 2 * SS), "Message", font=font("headline", 40 * SS),
               fill=tuple(C("text")) + (255,), anchor="mm")
        arr = premul(np.array(img.resize((cw, ch), Image.LANCZOS)))
        if u >= 1.75:                      # the avatar has jumped off the card onto the pill
            return arr
        over_a = self.avatar
        ax, ay = 50, 40
        sub = arr[ay:ay + over_a.shape[0], ax:ax + over_a.shape[1]]
        a = over_a[..., 3:4] / 255
        arr[ay:ay + over_a.shape[0], ax:ax + over_a.shape[1]] = sub * (1 - a) + over_a
        return arr

    def follow_box(self):
        return (60, 360, 470, 460)

    def draw(self, canvas, t):
        u = t - self.start
        if u < 0:
            return
        ov = clamp(u / 0.35) * 0.94
        bg = np.array(C("background")[::-1], np.float32)
        canvas[:] = np.clip(canvas.astype(np.float32) * (1 - ov) + bg * ov, 0, 255).astype(np.uint8)
        card_x0, card_y0 = self.cx - self.card_w // 2, self.cy - self.card_h // 2
        fb = self.follow_box()
        btn_cx, btn_cy = card_x0 + (fb[0] + fb[2]) / 2, card_y0 + (fb[1] + fb[3]) / 2
        if u < 2.0:
            card = self._card(u)
            s = 0.72 + 0.28 * back_out(u / 0.42, 1.4) if u < 0.42 else 1.0
            push = 1 + 0.9 * ease_in_out((u - 1.15) / 0.6)
            fade = 1 - clamp((u - 1.75) / 0.25)
            # card scaled about its centre (pop), then the camera push about the Follow button
            total = s * push
            pm = scale_pm(card, total)
            ox = btn_cx - (btn_cx - card_x0) * push - (self.card_w * (total - push)) / 2
            oy = btn_cy - (btn_cy - card_y0) * push - (self.card_h * (total - push)) / 2
            # keep the button centred on screen while pushing
            shift_x = (W / 2 - btn_cx) * ease_in_out((u - 1.15) / 0.6)
            shift_y = (H / 2 - 120 - btn_cy) * ease_in_out((u - 1.15) / 0.6)
            over(canvas, pm, int(ox + shift_x), int(oy + shift_y), fade)
            if 0.85 <= u < 1.6:                        # finger dot and ripple on the Follow button
                bx = btn_cx * push - (push - 1) * btn_cx + shift_x
                by = btn_cy + shift_y
                press = 1 - 0.25 * (math.sin(math.pi * clamp((u - 1.0) / 0.2)))
                self._ring(canvas, bx, by, 26 * press, C("text"), 1.0, fill=True)
                if u >= 1.0:
                    k = clamp((u - 1.0) / 0.5)
                    self._ring(canvas, bx, by, 34 + 160 * ease_out(k), C("accent"), 1 - k)
        if u >= 1.75:
            k = ease_out((u - 1.75) / 0.45)
            k2 = ease_in_out((u - 2.35) / 0.55)
            pw0, ph0 = 410 * 1.9, 100 * 1.9
            pw = pw0 + (760 - pw0) * k
            ph = ph0 + (150 - ph0) * k
            pw = pw + (W - pw) * k2
            ph = ph + (H - ph) * k2
            radius = (ph / 2) * (1 - k2)
            cy = (H / 2 - 120) * (1 - k2) + (H / 2) * k2
            box = (W / 2 - pw / 2, cy - ph / 2, W / 2 + pw / 2, cy + ph / 2)
            self._pill(canvas, box, radius, clamp((u - 1.75) / 0.15))
            hs = 40 + (86 - 40) * k2
            handle_x = W / 2 + 40 * (1 - k2)
            self._text(canvas, BRAND["channel"]["handle"], handle_x, cy, int(hs), C("accent_ink"), "headline",
                       clamp((u - 1.9) / 0.2))
            if u < 2.6:                                 # avatar arc onto the pill's left end
                ja = clamp((u - 1.75) / 0.45)
                sx, sy = W / 2 - 300, H / 2 - 420
                ex, ey = W / 2 - 380 + 85, cy
                x = sx + (ex - sx) * ja
                y = sy + (ey - sy) * ja - 260 * math.sin(math.pi * ja)
                av = scale_pm(self.avatar, 0.8 * (1 - k2 * .9))
                over(canvas, av, int(x - av.shape[1] / 2), int(y - av.shape[0] / 2), 1 - k2)
            if u >= 2.75 and k2 > 0.85:
                a = clamp((u - 2.75) / 0.4)
                self._text(canvas, "F O L L O W   F O R   M O R E", W / 2, H / 2 - 150, 54, C("accent_ink"), "headline", a)
                for dx in (-36, 36):
                    self._ring(canvas, W / 2 + dx, H / 2 + 140, 28, C("accent_ink"), a)

    def _pill(self, canvas, box, radius, alpha):
        x0, y0, x1, y1 = [int(v) for v in box]
        x0, y0, x1, y1 = max(-10, x0), max(-10, y0), min(W + 10, x1), min(H + 10, y1)
        w, h = max(2, x1 - x0), max(2, y1 - y0)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(img).rounded_rectangle([0, 0, w - 1, h - 1], radius=max(0, min(radius, h / 2)),
                                              fill=tuple(C("accent")) + (255,))
        over(canvas, premul(np.array(img)), x0, y0, alpha)

    def _text(self, canvas, s, cx, cy, px, rgb, kind, alpha):
        if alpha <= 0:
            return
        f = font(kind, px)
        l, t, r, b = f.getbbox(s)
        img = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((10 - l, 10 - t), s, font=f, fill=tuple(rgb) + (255,))
        pm = premul(np.array(img))
        over(canvas, pm, int(cx - pm.shape[1] / 2), int(cy - pm.shape[0] / 2), alpha)

    def _ring(self, canvas, cx, cy, r, rgb, alpha, fill=False):
        if alpha <= 0:
            return
        col = tuple(int(c) for c in rgb[::-1])
        layer = canvas.copy()
        if fill:
            cv2.circle(layer, (int(cx), int(cy)), int(r), col, -1, cv2.LINE_AA)
        else:
            cv2.circle(layer, (int(cx), int(cy)), int(r), col, 6, cv2.LINE_AA)
        cv2.addWeighted(layer, alpha, canvas, 1 - alpha, 0, dst=canvas)


# ------------------------------------------------------------------------------------------------- header (9)
def draw_header(canvas, t, series, episode):
    a = clamp(t / 0.6) * (1 - clamp((t - 4.0) / 0.6))
    if a <= 0:
        return
    s = f"{series.upper()}  \u00b7  No. {episode}"
    f = font("regular_bold", 32)
    l, tp, r, b = f.getbbox(s)
    img = Image.new("RGBA", (r - l + 40, b - tp + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((20 - l, 10 - tp), s, font=f, fill=tuple(C("series:" + series)) + (255,))
    over(canvas, premul(np.array(img)), SAFE["left"] - 20, SAFE["top"] - 30, a)


# ------------------------------------------------------------------------------------------------- audio (8)
def build_audio(out, parts, timeline, events, total, seed, music_on=True):
    n = int(total * MSR)
    voice = np.zeros(n, np.float32)
    for start, x in parts:
        y = np.interp(np.linspace(0, len(x) - 1, int(len(x) * MSR / VSR)), np.arange(len(x)), x).astype(np.float32)
        i = int(start * MSR)
        voice[i:i + len(y)] += y[: max(0, n - i)]
    _write_mono(str(out / "v3voice.wav"), voice, MSR)
    fx = sfx3.track(events, total)
    _write_mono(str(out / "v3sfx.wav"), fx[:n], MSR)
    music, info = score_mod.compose(total, seed=seed)
    if not music_on:                    # experiment variable: no music bed (narration and effects only)
        music = music * 0.0
        info = dict(info or {}, music="off (experiment)")
    import wave
    with wave.open(str(out / "v3music.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(MSR)
        w.writeframes((np.clip(music, -1, 1) * 32767).astype(np.int16).tobytes())
    # effects: -6 dB until 30 Dec 2026; the owner found them "annoying and too loud" and asked for half: 10 dB less
    fc = ("[1:a]volume=-12dB,aformat=channel_layouts=stereo[m];[0:a]aformat=channel_layouts=stereo,asplit=2[v1][v2];"
          "[m][v2]sidechaincompress=threshold=0.06:ratio=2.5:attack=30:release=400[md];"
          "[2:a]volume=-16dB,aformat=channel_layouts=stereo[s];[v1][md][s]amix=inputs=3:normalize=0[mix]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3voice.wav"), "-i", str(out / "v3music.wav"),
                    "-i", str(out / "v3sfx.wav"), "-filter_complex", fc, "-map", "[mix]", "-ar", "48000",
                    str(out / "v3mix.wav")], check=True)
    # two-pass loudnorm to -14 LUFS, TP -1, LRA 7
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out / "v3mix.wav"), "-af",
                         "loudnorm=I=-14:TP=-2.2:LRA=7:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-2.2:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3mix.wav"), "-af", af, "-ar", "48000",
                    str(out / "v3master.wav")], check=True)
    return info


# ------------------------------------------------------------------------------------------------- captions file
def write_srt(path, timeline, outro_start):
    words = [(w.replace("*", ""), t) for b in timeline for w, t in b["words"] if t < outro_start + 1.5]
    cues, i = [], 0
    while i < len(words):
        group = words[i:i + 6]
        cut = len(group)
        for j, (w, _) in enumerate(group):
            if re.search(r"[.?!]$", w):
                cut = j + 1
                break
        group = group[:cut]
        start = group[0][1] - WORD_LEAD
        end = words[i + cut][1] - WORD_LEAD if i + cut < len(words) else group[-1][1] + 0.8
        cues.append((start, end, " ".join(w for w, _ in group)))
        i += cut

    def ts(x):
        x = max(0, x)
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"
    path.write_text("".join(f"{k + 1}\n{ts(a)} --> {ts(b)}\n{s}\n\n" for k, (a, b, s) in enumerate(cues)))
    return cues


# ------------------------------------------------------------------------------------------------- cover (9)
def render_cover(path, hook, series, episode, ground_index, quiz="ABCDE", px=120):
    bg = hex2rgb(BRAND["grid_grounds"][ground_index % 3])
    ink = hex2rgb(BRAND["grid_inks"][ground_index % 3])
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # the 3:4 crop of a 9:16 cover is the centre 1080 x 1440 (y 240..1680); keep everything in y 380..1540
    d.rectangle([120, 420, W - 120, 426], fill=ink)
    d.text((120, 450), f"{series.upper()}  \u00b7  No. {episode}", font=font("regular_bold", 40), fill=ink)
    f = font("headline", px)                # px > 120 only for a big-number cover (experiment knob, 17 Dec)
    lines, cur = [], ""
    for w in hook.replace("*", "").split():
        nxt = (cur + " " + w).strip()
        if f.getlength(nxt) > W - 240 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    lines.append(cur)
    y = 600
    for ln in lines[:4]:
        d.text((120, y), ln, font=f, fill=ink)
        y += int(px * 1.125)
    acc = hex2rgb(BRAND["colors"]["accent2"] if ground_index % 3 else BRAND["colors"]["accent"])
    for i, l in enumerate(quiz or ""):
        cx = 180 + i * 150
        d.ellipse([cx - 55, 1360 - 55, cx + 55, 1360 + 55], outline=ink, width=8)
        d.text((cx, 1360), l, font=font("headline", 54), fill=ink, anchor="mm")
    d.text((120, 1490), BRAND["channel"]["handle"], font=font("headline", 44), fill=ink)
    img.save(path, "JPEG", quality=92)


# ------------------------------------------------------------------------------------------------- QC (10)
def qc(mp4, timeline, cap_track, srt_cues, quiet_windows, outro_start, music_seed, prev_seed):
    problems = []
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if not (-15 <= I <= -13):
        problems.append(f"loudness {I} LUFS (want -14 +-1)")
    if TP > -1.0:
        problems.append(f"true peak {TP} dBTP (want <= -1)")
    # silence in the narration (quiet windows = countdown solving time and the outro are exempt)
    import wave
    with wave.open(str(pathlib.Path(mp4).parent / "v3voice.wav")) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    win = int(0.05 * MSR)
    rms = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, "same"))[::win]
    quiet, longest, at = 0, 0, 0
    for k, val in enumerate(rms):
        tk = k * 0.05
        exempt = tk < timeline[0]["start"] or tk >= outro_start or any(a <= tk < b for a, b in quiet_windows)
        quiet = quiet + 1 if (val < 0.004 and not exempt) else 0
        if quiet > longest:
            longest, at = quiet, tk
    if longest * 0.05 > 1.2:
        problems.append(f"narration silence of {longest * 0.05:.2f} s near {at:.1f} s")
    # safe zone for caption text (outro exempt; stage box is inside the safe zone by construction)
    for x0, y0, x1, y1 in cap_track.boxes:
        if x0 < SAFE_BOX[0] - 2 or x1 > SAFE_BOX[2] + 2 or y0 < SAFE_BOX[1] or y1 > SAFE_BOX[3]:
            problems.append(f"caption outside safe zone: {(x0, y0, x1, y1)}")
            break
    # on-screen words = spoken words
    for b in timeline:
        if voice_mod.norm(b["show"].replace("*", "")) != voice_mod.norm(b["heard"]):
            problems.append(f"beat {b['i']}: on-screen words differ from the narration ({b['show']!r} vs {b['heard']!r})")
        if not b["aligned"]:
            problems.append(f"beat {b['i']}: word timing alignment incomplete")
    if not srt_cues or any(len(c[2].split()) > 6 for c in srt_cues):
        problems.append("captions file missing or a cue has more than 6 words")
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(mp4)],
                                   capture_output=True, text=True).stdout)
    vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    as_ = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
    if (vs["width"], vs["height"], vs["codec_name"], vs["r_frame_rate"]) != (1080, 1920, "h264", "30/1"):
        problems.append(f"video spec {vs['width']}x{vs['height']} {vs['codec_name']} {vs['r_frame_rate']}")
    if (as_["codec_name"], as_["sample_rate"], as_["channels"]) != ("aac", "48000", 2):
        problems.append(f"audio spec {as_['codec_name']} {as_['sample_rate']} {as_['channels']}")
    if voice_mod.VOICE_NAME != BRAND["narrator"]["voice"]:
        problems.append(f"narrator {voice_mod.VOICE_NAME} is not the locked {BRAND['narrator']['voice']}")
    if prev_seed is not None and music_seed == prev_seed:
        problems.append("music cue identical to the previous video's")
    size = os.path.getsize(mp4) / 1e6
    if not (1 < size < 95):
        problems.append(f"file size {size:.1f} MB")
    return dict(lufs=I, true_peak=TP, longest_silence_s=round(longest * 0.05, 2), size_mb=round(size, 2),
                problems=problems)


# ------------------------------------------------------------------------------------------------- render
STATE = ROOT / "docs" / "daily" / "music-state.json"


GROUNDS = {"forest": 0, "paper": 1, "mint": 2}
EPISODES = ROOT / "docs" / "daily" / "series-episodes.json"


def episode_for(reel_id, series):
    """Stable episode number per series: the first render of a Reel takes the next number, re-renders keep it."""
    # a missing file starts a new book; an unreadable one stops the render (17 Dec: two renders run at once read it
    # mid-write, fell back to {} and wiped every episode number)
    book = json.loads(EPISODES.read_text()) if EPISODES.exists() else {}
    ser = book.setdefault(series, {})
    if reel_id not in ser:
        ser[reel_id] = max(ser.values(), default=0) + 1
        EPISODES.parent.mkdir(parents=True, exist_ok=True)
        EPISODES.write_text(json.dumps(book, indent=1, sort_keys=True) + "\n")
    return ser[reel_id]


def main(reel_id, beats, **kw):
    """Entry point for build/posts/<id>.py: render, print the QC report, exit 1 if QC failed (never queue that)."""
    res = render(reel_id, beats, **kw)
    print(json.dumps(res["report"], indent=1, default=float))
    if res["report"]["problems"]:
        raise SystemExit(f"QC FAILED for {reel_id}: {res['report']['problems']}")
    return res


def render(reel_id, beats, series="GMAT Trick", episode=None, ground_index=0, out_root=None, stills=(),
           cover_title=None, ground=None, music=True, lead_in=LEAD_IN, cover_px=120, caption_px=None,
           caption_words=None):
    # optional caption style (19 Dec, opt-in; defaults leave every script unchanged): caption_px = body caption size
    # (default BODY_PX 84), caption_words = most words per caption phrase (default MAX_WORDS 7)
    global BODY_PX, MAX_WORDS
    BODY_PX = int(caption_px or 84)
    MAX_WORDS = int(caption_words or 7)
    if ground is not None:
        ground_index = GROUNDS[ground]
    if episode is None:
        episode = episode_for(reel_id, series)
    out = pathlib.Path(out_root or HERE / "out" / reel_id)
    out.mkdir(parents=True, exist_ok=True)
    timeline, parts = narrate(beats, out, lead_in)
    last = timeline[-1]
    follow_t = next((t for w, t in last["words"] if w.lower().startswith("follow")), last["end"] - 0.8)
    outro_start = max(last["start"] + 0.6, follow_t - 1.0)
    total = max(last["end"] + TAIL_HOLD, outro_start + OUTRO_LEN + 0.4)
    quiet = [(b["end"], b["end"] + b["think"]) for b in timeline if b["think"]]
    caps = CaptionTrack(timeline, outro_start)
    stage = Stage(beats, timeline, outro_start)
    outro = Outro(outro_start)
    bgr = LivingBackground("series:" + series)
    events = [("boom", timeline[0]["words"][0][1] - 0.1)] + stage.events() + outro.events()
    for b, tl in zip(beats, timeline):
        events += [(n, tl["start"] + a) for n, a in b.sfx]
    try:
        prev_seed = json.loads(STATE.read_text()).get("last_seed")
    except Exception:
        prev_seed = None
    seed = (zlib.crc32(reel_id.encode()) % 9973) or 1
    if seed == prev_seed:
        seed += 1
    music_info = build_audio(out, parts, timeline, events, total, seed, music)

    silent = out / f"{reel_id}.video.mp4"
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    nframes = int(round(total * FPS))
    still_frames = {int(round(s * FPS)): name for name, s in stills}
    for fi in range(nframes):
        t = fi / FPS
        frame = bgr.frame(t)
        stage.draw(frame, t)
        caps.draw(frame, t)
        draw_header(frame, t, series, episode)
        outro.draw(frame, t)
        if fi in still_frames:
            cv2.imwrite(str(out / f"still-{still_frames[fi]}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    mp4 = out / f"{reel_id}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):     # AAC can push peaks up: limit, encode, measure, tighten if needed
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        # sharp clicks above 16 kHz make AAC overshoot by several dB: roll them off first
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        tp = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)[-1].replace("-inf", "-99"))
        if tp <= -1.2:
            break
    os.remove(silent)
    cues = write_srt(out / f"{reel_id}.srt", timeline, outro_start)
    hook = cover_title or beats[0].show or digits_for_screen(beats[0].say)
    render_cover(out / f"{reel_id}-cover.jpg", hook, series, episode, ground_index,
                 quiz=next((b.scene[1].get("letters", "ABCDE") for b in beats if b.scene[0] == "lock"),
                           "ABCDE" if any(b.scene[0] == "countdown" for b in beats) else ""), px=cover_px)
    report = qc(mp4, timeline, caps, cues, quiet, outro_start, seed, prev_seed)
    report.update(series=series, episode=episode, render_version=RENDER_VERSION, duration_s=round(total, 2), outro_start=round(outro_start, 2),
                  music=music_info, music_seed=seed, voice=voice_mod.VOICE_NAME)
    (out / "qc.json").write_text(json.dumps(report, indent=1, default=float))
    (out / "timeline.json").write_text(json.dumps(dict(outro_start=outro_start, beats=[
        dict(i=b["i"], start=b["start"], end=b["end"], think=b["think"], kind=bb.scene[0],
             words=b["words"]) for b, bb in zip(timeline, beats)]), indent=1, default=float))
    if not report["problems"]:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(dict(last_seed=seed, last_reel=reel_id)))
    return dict(mp4=str(mp4), cover=str(out / f"{reel_id}-cover.jpg"), srt=str(out / f"{reel_id}.srt"),
                timeline=timeline, outro_start=outro_start, report=report)
