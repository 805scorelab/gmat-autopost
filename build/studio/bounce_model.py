"""One authoritative model for studio-bounce-v1 (the ball that bounces forever and stops at 3 seconds).

Ideal ball, no air drag, instantaneous impacts. Units: time in seconds of the first fall (T0 = 1 s: dropped from
4.9 m with g = 9.8 m/s^2), height in units of the drop height. Each bounce reaches 1/4 of the height before
(coefficient of restitution 1/2), so each flight lasts half as long as the one before.

  fall      0 <= t < 1          y = 1 - t^2
  bounce n  starts S(n) = 3 - 2^(2-n), lasts D(n) = 2^(1-n), peaks at 4^-n      (n = 1, 2, 3, ...)
  impacts   at t = 1, 2, 2.5, 2.75, ... -> 3; total time 1 + (1 + 1/2 + 1/4 + ...) = 3 exactly
The ball also moves sideways at a constant speed, so its horizontal position is proportional to time: the trace is a
time axis. Exact arithmetic in fractions where it matters.
"""
from fractions import Fraction as F
import math

G, H0 = 9.8, 4.9                      # m/s^2, drop height in m -> first fall exactly 1 s
T0 = math.sqrt(2 * H0 / G)            # 1.0
END = 3.0


def S(n):
    """start time of bounce n (n >= 1) = time of impact n"""
    return 3.0 - 2.0 ** (2 - n)


def D(n):
    return 2.0 ** (1 - n)


def PEAK(n):
    return 4.0 ** (-n)


def S_exact(n):
    return 3 - F(2) ** (2 - n)


def bounce_index(t):
    """0 during the fall, n during bounce n, None at or after t = 3"""
    if t < 1.0:
        return 0
    if t >= END:
        return None
    return int(math.floor(2 - math.log2(3.0 - t))) if 3.0 - t > 0 else None


def height(t):
    """height of the ball's bottom (in drop heights) at model time t"""
    if t < 0:
        return 1.0
    if t < 1.0:
        return 1.0 - t * t
    if t >= END:
        return 0.0
    n = bounce_index(t)
    while S(n + 1) <= t:               # guard against log rounding
        n += 1
    while S(n) > t:
        n -= 1
    f = (t - S(n)) / D(n)
    return PEAK(n) * 4 * f * (1 - f)


def impacts_before(t):
    """number of impacts at or before t (t < 3)"""
    if t < 1.0:
        return 0
    n = 1
    while n < 200 and S(n + 1) <= t:
        n += 1
    return n


def progress(t):
    """Z: 0..1 during the fall, n .. n+1 during bounce n (continuous, increasing; infinite at t = 3)"""
    if t < 1.0:
        return t
    n = impacts_before(t)
    return n + (t - S(n)) / D(n)


def time_of(Z):
    """inverse of progress"""
    if Z < 1.0:
        return Z
    n = int(math.floor(Z))
    return S(n) + (Z - n) * D(n)


def height_Z(Z):
    """height at bounce progress Z (precise for large Z, where t is too close to 3 for doubles)"""
    if Z < 1.0:
        return 1.0 - Z * Z
    n = int(math.floor(Z))
    f = Z - n
    return PEAK(n) * 4 * f * (1 - f)


def gap_to_3(Z):
    """3 - t at progress Z, computed without cancellation"""
    if Z < 1.0:
        return 3.0 - Z
    n = int(math.floor(Z))
    f = Z - n
    return 2.0 ** (2 - n) - f * 2.0 ** (1 - n)


def clock_label(Z):
    """the clock reading, truncated (never rounded up to 3 before the end)"""
    g = gap_to_3(Z)
    if g <= 0:
        return "3.000"
    if g >= 1e-3:
        v = math.floor((3.0 - g) * 1000) / 1000
        return f"{v:.3f}"
    from decimal import Decimal, ROUND_FLOOR
    digits = min(9, int(math.ceil(-math.log10(g))) + 1)
    v = Decimal(3) - Decimal(g)                 # exact: never rounds up to 3 before the end
    return str(v.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_FLOOR))


if __name__ == "__main__":
    total = 1 + sum(F(2) ** (1 - n) for n in range(1, 60))
    print("T0", T0, "total after 59 bounces", float(total), "S(1..6)", [S(n) for n in range(1, 7)])
    for Z in (0.5, 1.5, 2.5, 5.2, 9.9, 12.3):
        print(Z, round(time_of(Z), 6), clock_label(Z), round(height_Z(Z), 8))
