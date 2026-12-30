"""One authoritative model for studio-band-v1: the ant on a stretching rubber band (discrete form).

A rubber band starts 3 cm long. Every second the ant first walks 1 cm along the band, then the band stretches by
3 cm, evenly along its whole length, so the ant (and everything painted on the band) keeps its fraction of the way.
During second k the band is L_k = 3k cm long, so that second's 1 cm is 1/(3k) of the band, and that share never
changes afterwards. After n full seconds the ant has covered H_n / 3 of the band (H_n = 1 + 1/2 + ... + 1/n).
H_10 = 2.929 < 3 <= H_11 = 3.020, so the ant reaches the end during second 11, when the band is 33 cm long, after
walking 33 (1 - H_10 / 3) = 0.781 cm of that second.
Oresme's grouping: shares of steps 2^j + 1 .. 2^(j+1) add to at least 2^j / (3 * 2^(j+1)) = 1/6, so the groups never
run out and the shares pass any length: 1/3 + 4 x 1/6 = 1 guarantees arrival by step 16.
"""
from fractions import Fraction as F

L0 = 3                      # cm, starting length
V = 3                       # cm added per second (stretch)
U = 1                       # cm walked per second
ARRIVE_K = 11


def length(k):
    """band length (cm) while the ant walks in second k (k = 1, 2, ...)"""
    return L0 + V * (k - 1)


def share(k):
    """fraction of the band the ant gains in second k (exact)"""
    return F(U, length(k))


def covered(n):
    """fraction covered after n full seconds (exact)"""
    return sum((share(k) for k in range(1, n + 1)), F(0))


def last_walk_cm():
    """cm walked in the arrival second before reaching the end"""
    return (1 - covered(ARRIVE_K - 1)) * length(ARRIVE_K)


def frac(k, u):
    """fraction of the way after (k - 1) full seconds plus a fraction u (0..1) of second k's walk, capped at 1"""
    f = covered(k - 1) + share(k) * F(u).limit_denominator(10 ** 6)
    return min(F(1), f)


def frac_f(k, u):
    return float(min(1.0, float(covered(k - 1)) + float(share(k)) * u))


def walk_u_arrive():
    """fraction of second 11's walk (1 cm) used before the ant reaches the end"""
    return float(last_walk_cm()) / U


GROUPS = [[1], [2], [3, 4], [5, 6, 7, 8], [9, 10, 11, 12, 13, 14, 15, 16]]


def group_sum(g):
    return sum((share(k) for k in g), F(0))


def pct_floor(f):
    """percent of the way with one decimal, never rounded up"""
    return f"{int(float(f) * 1000 + 1e-9) / 10:.1f}%"


assert covered(10) < 1 <= covered(11)
assert length(ARRIVE_K) == 33
assert all(group_sum(g) >= F(1, 6) for g in GROUPS[1:]) and group_sum(GROUPS[0]) == F(1, 3)
assert F(1, 3) + 4 * F(1, 6) == 1
