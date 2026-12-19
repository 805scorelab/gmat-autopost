"""Encode, mix, measure and inspect."""
import json
import re
import subprocess
import sys
import pathlib

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .gfx import W, H, FPS

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))


class Encoder:
    def __init__(self, path, fps=FPS):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                   "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    def write(self, frame):
        self.p.stdin.write(np.ascontiguousarray(frame).tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def finish(out, name, silent, parts, timeline, events, end_t, seed=7101, dips=(), music=True):
    """voice + score bed (with dips: [(t0, t1, gain)]) + effects -> -14 LUFS master -> mp4; returns loudness report"""
    import reel3 as R
    orig = R.score_mod.compose

    def compose(total, seed=1, bpm=None):
        mus, info = orig(total, seed=seed)
        x = np.arange(len(mus)) / R.MSR
        g = np.ones_like(x, dtype=np.float32)
        for a, b, k in dips:
            g[(x >= a) & (x < b)] = k
        n = int(.08 * R.MSR)
        g = np.convolve(g, np.ones(n) / n, "same").astype(np.float32)
        return mus * (g[:, None] if mus.ndim == 2 else g), info
    R.score_mod.compose = compose
    try:
        R.build_audio(out, parts, timeline, events, end_t, seed=seed, music_on=music)
    finally:
        R.score_mod.compose = orig
    mp4 = out / f"{name}.mp4"
    for limit_db in (-2.0, -3.0, -4.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = loudness(mp4)
        if rep["true_peak"] <= -1.2:
            break
    return mp4, rep


def loudness(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = e[e.rindex("Summary:"):]
    return {"lufs": float(re.search(r"I:\s+(-?[\d.]+)", tail).group(1)),
            "true_peak": float(re.search(r"Peak:\s+(-?[\d.]+)", tail).group(1))}


def onsets(path, events, window=(-0.06, 0.12)):
    """sync check: for each (name, t) the nearest sharp rise in high-band energy of the final mix"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-af", "highpass=f=900",
                          "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    hop = 80                                     # 5 ms
    env = np.sqrt(np.convolve(x * x, np.ones(hop) / hop, "same")[::hop] + 1e-12)
    flux = np.maximum(0, np.diff(np.log(env + 1e-4), prepend=0))
    out = []
    for name, t in events:
        i0, i1 = int((t + window[0]) * 200), int((t + window[1]) * 200)
        i0, i1 = max(0, i0), min(len(flux) - 1, i1)
        if i1 <= i0:
            continue
        j = i0 + int(np.argmax(flux[i0:i1]))
        out.append((name, round(t, 3), round(j / 200, 3), round((j / 200 - t) * 1000)))
    return out


def static_intervals(mp4, thr=0.25, min_len=1.0):
    """frames that barely change for >= min_len s (review prompts, not a score)"""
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


def grab(mp4, t):
    raw = b""
    for back in (0, .05, .1, .2):                # the last frame: step back until one decodes
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - back):.3f}", "-i", str(mp4), "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if raw:
            break
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def sheet(frames, path, labels=None, cols=6, wd=300):
    """contact sheet from a list of RGB frames"""
    hd = int(wd * H / W)
    rows = (len(frames) + cols - 1) // cols
    s = Image.new("RGB", (10 + cols * (wd + 10), 10 + rows * (hd + 30)), "white")
    d = ImageDraw.Draw(s)
    for j, f in enumerate(frames):
        x, y = 10 + (j % cols) * (wd + 10), 10 + (j // cols) * (hd + 30)
        s.paste(Image.fromarray(cv2.resize(f, (wd, hd), interpolation=cv2.INTER_AREA)), (x, y))
        if labels:
            d.text((x, y + hd + 7), labels[j], fill="black")
    s.save(path, quality=86)


def phone_sheet(mp4, ts, path, cols=5):
    """frames at 390 px wide, the logical width of a phone: viewed at 100 % this is how small the text really is"""
    sheet([grab(mp4, t) for t in ts], path, [f"{t:.2f} s" for t in ts], cols=cols, wd=390)
