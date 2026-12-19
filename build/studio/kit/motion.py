"""Timing: cubic-bezier easings, clamped progress, damped springs, staggers, arcs."""
import math

PRECISE, CONTROL, NATURAL, OUT_BACK = (0.16, 1, 0.3, 1), (0.65, 0, 0.35, 1), (0.4, 0, 0.2, 1), (0.34, 1.56, 0.64, 1)
LINEAR = None


def bezier(c):
    if c is None:
        return lambda x: x
    p1x, p1y, p2x, p2y = c

    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(28):                     # solve x(u) = x by bisection, then return y(u)
            u = (lo + hi) / 2
            xu = 3 * (1 - u) ** 2 * u * p1x + 3 * (1 - u) * u * u * p2x + u ** 3
            lo, hi = (u, hi) if xu < x else (lo, u)
        u = (lo + hi) / 2
        return 3 * (1 - u) ** 2 * u * p1y + 3 * (1 - u) * u * u * p2y + u ** 3
    return f


_E = {}


def prog(t, t0, dur, ease=PRECISE):
    """eased progress of an action starting at t0 lasting dur, clamped to [0, 1]"""
    if dur <= 0:
        return 1.0 if t >= t0 else 0.0
    x = min(1.0, max(0.0, (t - t0) / dur))
    if x <= 0.0 or x >= 1.0:                    # exact ends (the bisection is never exactly 0 or 1)
        return x
    if ease not in _E:
        _E[ease] = bezier(ease)
    return _E[ease](x)


def lerp(a, b, k):
    if isinstance(a, (tuple, list)):
        return type(a)(lerp(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k


def spring(t, t0, a, b, freq=2.4, damp=5.0):
    """damped spring from a to b released at t0 (overshoots, settles)"""
    if t <= t0:
        return a
    x = t - t0
    return b + (a - b) * math.exp(-damp * x) * math.cos(2 * math.pi * freq * x)


def stagger(i, n, t0, span, each):
    """start time of item i of n spread over span seconds, each lasting `each`"""
    return t0 + (span - each) * (i / max(1, n - 1))


def accel_times(n, t0, dur, power=2.2):
    """n event times that accelerate (first slow, then a flood): used for counting builds"""
    return [t0 + dur * (1 - (1 - (i + 1) / n) ** (1 / power)) for i in range(n)]


def arc(p0, p1, k, lift=120):
    """point on a quadratic arc from p0 to p1 lifted by `lift` px at the middle"""
    x = p0[0] + (p1[0] - p0[0]) * k
    y = p0[1] + (p1[1] - p0[1]) * k - lift * 4 * k * (1 - k)
    return x, y


def pulse(t, t0, dur=0.35):
    """0 -> 1 -> 0 bump (highlights)"""
    if not (t0 <= t <= t0 + dur):
        return 0.0
    return math.sin(math.pi * (t - t0) / dur)
