"""Procedural sound identity for the studio (no samples, no licences). Mono float32 at 48 kHz.
register() adds a sound to the v3 effects bus (sfx3.SOUNDS) so reel3.build_audio can mix it."""
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
_rng = np.random.default_rng(71)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _norm(x, peak=0.8):
    return (x / (np.abs(x).max() + 1e-9) * peak).astype(np.float32)


def _lp(x, f):
    b, a = butter(2, f / (SR / 2))
    return lfilter(b, a, x)


def _hp(x, f):
    b, a = butter(2, f / (SR / 2), "high")
    return lfilter(b, a, x)


def _bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return lfilter(b, a, x)


def pluck(freq=440.0, dur=0.9, bright=0.6, decay=0.996):
    """Karplus-Strong plucked string, computed a period at a time (vectorised)"""
    N = max(2, int(SR / freq))
    n = int(dur * SR)
    y = np.zeros(n + N + 1)
    burst = _rng.uniform(-1, 1, N)
    burst = bright * burst + (1 - bright) * _lp(burst, 2000)
    y[1:N + 1] = burst
    for k in range(N + 1, n + N + 1, N):
        e = min(k + N, n + N + 1)
        y[k:e] = decay * 0.5 * (y[k - N:e - N] + y[k - N - 1:e - N - 1])
    out = y[1:n + 1]
    out *= np.minimum(1, np.linspace(8, 0, n))          # gentle release at the end
    return _norm(_hp(out, 80), 0.7)


def wood(freq=380.0):
    """wooden knock: a damped tone plus a click"""
    t = _t(0.35)
    tone = np.sin(2 * np.pi * freq * t) * np.exp(-t * 32) + 0.5 * np.sin(2 * np.pi * freq * 2.7 * t) * np.exp(-t * 55)
    click = _bp(_rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 300) * 0.4
    return _norm(tone + click, 0.8)


def glass(freq=1760.0, dur=1.6):
    """glass ping: inharmonic partials with long decay"""
    t = _t(dur)
    x = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * d) for m, a, d in
            ((1, 1, 2.6), (2.32, .45, 3.8), (4.25, .25, 5.5), (6.63, .12, 8)))
    x *= np.minimum(1, t / .003)
    return _norm(x, 0.5)


def stretch(dur=0.8, f0=220, f1=520):
    """taut material stretching: resonant filtered noise with a gliding pitch and slight grain"""
    t = _t(dur)
    f = np.geomspace(f0, f1, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.5 + 0.25 * np.sin(2 * ph)
    grain = _bp(_rng.standard_normal(len(t)), 600, 3000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 37 * t) > .6))
    env = np.minimum(1, t / .08) * np.minimum(1, (dur - t) / .12)
    return _norm((tone * .6 + grain * .25) * env, 0.6)


def riser(dur=1.2):
    t = _t(dur)
    noise = _rng.standard_normal(len(t))
    out = np.zeros_like(t)
    seg = len(t) // 12
    for i in range(12):                          # stepped band-pass sweep upward
        lo = 300 * 1.25 ** i
        s = slice(i * seg, (i + 1) * seg if i < 11 else len(t))
        out[s] = _bp(noise[s], lo, min(lo * 2.2, 20000))
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 720, len(t))) / SR) * .3
    env = (t / dur) ** 2
    return _norm((out * .5 + tone) * env, 0.6)


def thud():
    t = _t(0.5)
    f = 90 * np.exp(-t * 6) + 40
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return _norm(x + _lp(_rng.standard_normal(len(t)), 300) * np.exp(-t * 40) * .3, 0.85)


def snap():
    t = _t(0.08)
    return _norm(_bp(_rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 90), 0.7)


def register(name, fn):
    import sfx3
    sfx3.SOUNDS[name] = fn
    sfx3._cache.pop(name, None)
