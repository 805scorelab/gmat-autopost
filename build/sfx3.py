"""Procedural sound effects for the Reel v3 engine (no samples, no licences needed). One distinct sound per event
(standard section 8.2): boom, message ding, sent swoop, pen tick, zip, swell up/down, lock click, outro swell, tap
click, followed ding, avatar swoop, screen whoosh, final chime. All mono float32 at 48 kHz, peak about 0.8."""
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
_rng = np.random.default_rng(805)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _env(n, a, r, curve=4.0):
    e = np.ones(n, np.float32)
    ai, ri = max(1, int(a * SR)), max(1, int(r * SR))
    e[:ai] = np.linspace(0, 1, ai)
    tail = np.exp(-np.linspace(0, curve, max(1, n - ai)))
    e[ai:] = tail[: n - ai]
    return e


def _band(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band")
    return lfilter(b, a, x).astype(np.float32)


def _norm(x, peak=0.8):
    return (x / (np.abs(x).max() + 1e-9) * peak).astype(np.float32)


def boom():
    t = _t(1.4)
    f = 55 * np.exp(-t * 1.6) + 32
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    noise = _band(_rng.standard_normal(len(t)), 40, 400) * np.exp(-t * 9) * 0.6
    return _norm(body + noise, 0.9)


def message_ding():
    t = _t(0.55)
    x = (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1975 * t)) * _env(len(t), 0.003, 0.5, 6)
    return _norm(x, 0.55)


def swoop(up=True, sec=0.32):
    t = _t(sec)
    lo, hi = (500, 3500) if up else (3500, 500)
    out = np.zeros(len(t), np.float32)
    seg = 8
    for i in range(seg):
        a, b = i * len(t) // seg, (i + 1) * len(t) // seg
        f = lo + (hi - lo) * (i + .5) / seg
        out[a:b] = _band(_rng.standard_normal(b - a), f * 0.7, f * 1.3)
    return _norm(out * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5, 0.5)


def pen_tick():
    t = _t(0.09)
    x = _band(_rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 70)
    x[: int(.004 * SR)] += np.sin(2 * np.pi * 3000 * t[: int(.004 * SR)])
    return _norm(x, 0.5)


def zip_():
    t = _t(0.28)
    f = 300 + 2500 * t / t[-1]
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + _band(_rng.standard_normal(len(t)), 1500, 6000)
    return _norm(x * np.sin(np.pi * np.linspace(0, 1, len(t))), 0.4)


def swell(up=True, sec=0.9):
    t = _t(sec)
    f0, f1 = (220, 330) if up else (330, 220)
    f = f0 + (f1 - f0) * t / t[-1]
    x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3))
    env = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 2
    return _norm(x * env, 0.45)


def lock_click():
    t = _t(0.25)
    x = _band(_rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 60)
    x += np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.8
    second = np.zeros_like(x)
    k = int(0.05 * SR)
    second[k:] = x[:-k] * 0.6
    return _norm(x + second, 0.7)


def tap_click():
    t = _t(0.08)
    return _norm(_band(_rng.standard_normal(len(t)), 1000, 5000) * np.exp(-t * 90) +
                 np.sin(2 * np.pi * 900 * t) * np.exp(-t * 80), 0.6)


def followed_ding():
    t = _t(0.8)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1046, 1), (1568, .45), (2093, .25))) * _env(len(t), .004, .7, 5)
    return _norm(x, 0.55)


def whoosh(sec=0.6):
    t = _t(sec)
    n = _rng.standard_normal(len(t))
    out = np.zeros(len(t), np.float32)
    seg = 10
    for i in range(seg):
        a, b = i * len(t) // seg, (i + 1) * len(t) // seg
        f = 300 + 3000 * np.sin(np.pi * (i + .5) / seg)
        out[a:b] = _band(n[a:b], f * .6, f * 1.4)
    return _norm(out * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 2, 0.55)


def chime():
    t = _t(1.6)
    x = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * d) for f, a, d in
            ((784, 1, 2.2), (1175, .6, 2.6), (1568, .4, 3.0), (2349, .2, 3.5)))
    return _norm(x * _env(len(t), .005, 1.5, 1), 0.55)


def soft_swell():
    return swell(True, 0.7) * 0.8


SOUNDS = {"boom": boom, "ding": message_ding, "sent": lambda: swoop(True, .3), "pen": pen_tick, "zip": zip_,
          "swell_up": lambda: swell(True), "swell_down": lambda: swell(False), "lock": lock_click,
          "outro_swell": soft_swell, "tap": tap_click, "followed": followed_ding,
          "jump": lambda: swoop(True, .35), "fill": whoosh, "chime": chime, "tick": pen_tick}
_cache = {}


def track(events, total):
    out = np.zeros(int(total * SR) + SR, np.float32)
    for name, at in events:
        if name not in _cache:
            _cache[name] = SOUNDS[name]()
        s = _cache[name]
        i = int(max(0, at) * SR)
        j = min(len(out), i + len(s))
        out[i:j] += s[: j - i]
    return out[: int(total * SR)]
