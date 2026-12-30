"""Make the bed-free version of a film that is already rendered: same picture, narration and effects, no score bed.

    python3 build/studio/bedless.py chess_v1 /path/to/sl-chess-v1.mp4 /path/to/sl-chess-v1-clean.mp4 [new-film.mp4]

With a fourth path it also writes the film WITH our score again, using today's mix levels (e.g. quieter effects).

New films get this file from kit/av.py finish(); this tool is for films queued before 30 Dec 2026. It re-voices the
script, rebuilds the ORIGINAL mix too and compares its timing with the film's own audio in half-second windows: if the
sound has moved by more than one frame anywhere it can be measured, it refuses, because it would not fit the picture. The picture is copied, never re-encoded.
"""
import json
import pathlib
import runpy
import subprocess
import sys

import numpy as np
from scipy.signal import correlate

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from kit import av, production  # noqa: E402

FRAME_MS = 1000 / 30
MIN_MEASURED = 0.6          # share of half-second windows that must be recognisable in both mixes


def samples(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def drift(old, new, win=8000, pad=1600):
    """(share of windows recognised, 95th percentile of |shift| in ms) of the new mix against the old one, 16 kHz"""
    lags, total = [], 0
    for i in range(0, len(old) - win, win):
        x, lo = old[i:i + win], max(0, i - pad)
        y = new[lo:i + win + pad]
        if len(y) <= win or np.std(x) < 1e-4:
            continue
        total += 1
        k = int(np.argmax(correlate(y, x, "valid")))
        if np.corrcoef(y[k:k + win], x)[0, 1] >= 0.75:
            lags.append(abs(lo + k - i) / 16)
    return len(lags) / max(total, 1), float(np.percentile(lags, 95)) if lags else 1e9


def picture_md5(path):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"],
                          capture_output=True, text=True, check=True).stdout.strip()


def main():
    script, film, dest = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve()
    done, paths = {}, sys.argv[1:]

    def audio_only(ID, beats, times, frame, events, dips=lambda T: (), lead=0.0, gap=0.25, tail=0.6, end_at=None,
                   seed=7101, **_):
        import reel3 as R
        out = production.BUILD / "out" / f"{ID}-bedless"
        out.mkdir(parents=True, exist_ok=True)
        R.BEAT_GAP = gap
        tl, parts = R.narrate(beats, out, lead_in=lead, cta=None)
        T = times(tl)
        end = T["end"] = end_at(T, tl) if end_at else tl[-1]["end"] + tail
        mp4, rep = av.finish(out, ID, film, parts, tl, events(T), end, seed=seed, dips=dips(T))
        old, new = samples(film), samples(mp4)
        n = min(len(old), len(new))
        measured, shift = drift(old[:n], new[:n])
        clean = out / f"{ID}-clean.mp4"
        done.update(windows_measured=round(measured, 2), shift_ms=round(shift, 1), length_gap_s=round(abs(len(old) - len(new)) / 16000, 3),
                    same_picture=clean.exists() and picture_md5(clean) == picture_md5(film),
                    clean=av.loudness(clean) if clean.exists() else None)
        if measured >= MIN_MEASURED and shift <= FRAME_MS and done["same_picture"]:
            dest.write_bytes(clean.read_bytes())
            done["written"] = str(dest)
            if len(paths) > 3 and picture_md5(mp4) == picture_md5(film):
                pathlib.Path(paths[3]).write_bytes(mp4.read_bytes())
                done["film"] = rep
        return mp4, rep, tl, T

    production.produce = audio_only
    sys.argv = [script]
    runpy.run_path(str(HERE / f"{script}.py"), run_name="__main__")
    print("BEDLESS", json.dumps(done))
    sys.exit(0 if done.get("written") else 1)


if __name__ == "__main__":
    main()
