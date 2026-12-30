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
                                   "-r", str(fps), "-i", "-",
                                   # sRGB frames -> BT.709 limited-range YUV, tagged, so players decode the colours we drew
                                   "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                                   "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                                   "-color_range", "tv", str(path)], stdin=subprocess.PIPE)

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
        if music:
            # The same film without our score bed (narration + effects). publish.py uses it when Instagram library music
            # is attached, so two tracks never compete. A failure here never costs the film itself.
            try:
                R.build_audio(out, parts, timeline, events, end_t, seed=seed, music_on=False)
                master(out, silent, out / f"{name}-clean.mp4")
            except Exception as error:
                (out / f"{name}-clean.mp4").unlink(missing_ok=True)
                print(f"no bed-free version ({error}); this film will keep its own score", file=sys.stderr)
        R.build_audio(out, parts, timeline, events, end_t, seed=seed, music_on=music)
    finally:
        R.score_mod.compose = orig
    mp4 = out / f"{name}.mp4"
    return mp4, master(out, silent, mp4)


def master(out, silent, mp4):
    """limit v3master.wav and mux it onto the finished picture (stream copy); returns the loudness report"""
    for limit_db in (-2.0, -3.0, -4.0, -5.5, -7.0):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "v3master.wav"), "-af",
                        "lowpass=f=16000:poles=2,lowpass=f=16000:poles=2,"
                        f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=disabled",
                        "-ar", "48000", str(out / "v3final.wav")], check=True)
        vdur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration",
                                     "-of", "csv=p=0", str(silent)], capture_output=True, text=True).stdout.strip())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(out / "v3final.wav"),
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-af", f"apad,atrim=0:{vdur:.4f}",              # audio exactly as long as the video
                        "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-ac", "2", "-t", f"{vdur:.4f}",
                        "-movflags", "+faststart", str(mp4)], check=True)
        rep = loudness(mp4)
        if rep["true_peak"] <= -1.2:
            break
    assert rep["true_peak"] <= -1.0, f"true peak {rep['true_peak']} dBTP above -1 after limiting"
    return rep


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


def colour_check(mp4_writer_path="/tmp/colourcheck.mp4"):
    """encode known patches through Encoder, decode with the tags, report the worst channel error per patch"""
    pats = [(244, 241, 230), (1, 57, 35), (2, 26, 17), (191, 251, 209), (1, 119, 77), (242, 193, 78), (229, 72, 77),
            (6, 20, 43), (128, 128, 128), (250, 248, 240)]
    f = np.zeros((H, W, 3), np.uint8)
    for i, c in enumerate(pats):
        f[i * H // len(pats):(i + 1) * H // len(pats)] = c
    e = Encoder(mp4_writer_path)
    for _ in range(3):
        e.write(f)
    e.close()
    g = grab(mp4_writer_path, 0.04)
    out = []
    for i, c in enumerate(pats):
        y = (i * H // len(pats) + (i + 1) * H // len(pats)) // 2
        got = g[y - 20:y + 20, 400:680].reshape(-1, 3).mean(0)
        out.append((c, tuple(int(round(v)) for v in got), int(np.abs(got - np.array(c)).max().round())))
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                            "stream=color_space,color_primaries,color_transfer,color_range", "-of", "csv=p=0", mp4_writer_path],
                           capture_output=True, text=True).stdout.strip()
    return probe, out


def audio_review(mp4, scripts, out_png):
    """what can be checked without ears: the final mix transcribed against the script, a spectrogram to look at,
    longest silence, clipping, and momentary loudness range"""
    import voice
    wav = str(out_png).replace(".png", ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-ac", "1", "-ar", "16000", wav], check=True)
    heard = voice.transcribe(wav)
    ref = " ".join(scripts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-lavfi",
                    "showspectrumpic=s=1600x500:legend=1:scale=log:fscale=log", str(out_png)], check=True)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true,astats=metadata=0", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lra = re.search(r"LRA:\s+([\d.]+)", e[e.rindex("Summary:"):])
    clipped = sum(int(x) for x in re.findall(r"Number of clipped samples:\s+(\d+)", e)) if "clipped" in e else 0
    return {"final_mix_wer": round(float(voice.wer(ref, heard)), 3), "heard": heard,
            "loudness_range_lu": float(lra.group(1)) if lra else None, "clipped_samples": clipped}


def test_render(frame, T, tl, end, windows, path):
    """motion test: render only the given (t0, t1) windows (opening, signature) to a silent mp4 for inspection"""
    from . import typo
    e = Encoder(path)
    for a, b in windows:
        for i in range(int(a * FPS), int(min(b, end) * FPS)):
            typo.REG.clear()
            e.write(frame(i / FPS, T, tl, end))
    e.close()


SAFE = (60, 220, 950, 1500)          # x0, y0, x1, y1: keep text and key graphics inside (Reels interface)


def ig_overlay(frame):
    """a generic mock of a vertical-video app interface (top bar, right action column, bottom caption block),
    drawn semi-transparent over a frame to check what the interface would cover; plus the safe-zone outline"""
    from .gfx import circle, rrect, line
    f = frame.copy()
    ui = f.copy()
    ui[:170] = (ui[:170] * .45).astype(np.uint8)
    rrect(ui, (40, 70, 230, 110), 12, (255, 255, 255))
    for i, y in enumerate((1130, 1270, 1410, 1550)):
        circle(ui, (1010, y), 34, (255, 255, 255), 6)
        rrect(ui, (985, y + 48, 1035, y + 62), 6, (255, 255, 255))
    rrect(ui, (980, 1690, 1040, 1750), 12, (255, 255, 255))
    ui[1620:] = (ui[1620:] * .55).astype(np.uint8)
    circle(ui, (80, 1690), 30, (255, 255, 255))
    rrect(ui, (130, 1672, 420, 1706), 10, (255, 255, 255))
    for y, w in ((1745, 760), (1790, 620)):
        rrect(ui, (50, y, 50 + w, y + 26), 8, (230, 230, 230))
    rrect(ui, (50, 1850, 480, 1876), 8, (230, 230, 230))
    f = cv2.addWeighted(f, .45, ui, .55, 0)
    x0, y0, x1, y1 = SAFE
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        line(f, a, b, (255, 80, 80), 3)
    return f


def ig_sheet(mp4, ts, path):
    sheet([ig_overlay(grab(mp4, t)) for t in ts], path, [f"{t:.2f} s" for t in ts], cols=len(ts), wd=300)
