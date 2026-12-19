"""Ten V7.1 concepts: every number that appears in a concept is computed and asserted here (CLAUDE.md: every
Quant answer verified in code). Run: python3 studio/concepts_v71.py"""
import itertools
import math
from fractions import Fraction as Fr

R = {}

# 1 probability: 23 people, 365 equally likely birthdays (leap day ignored)
def p_shared(n):
    q = Fr(1)
    for k in range(n):
        q *= Fr(365 - k, 365)
    return 1 - q
R["birthday"] = (float(p_shared(23)), float(1 - p_shared(23)), math.comb(23, 2), float(p_shared(22)))
assert round(R["birthday"][0], 3) == 0.507 and round(R["birthday"][1], 3) == 0.493 and R["birthday"][2] == 253
assert p_shared(22) < Fr(1, 2) < p_shared(23)          # 23 is the smallest group above one half
assert math.ceil(365 / 2) == 183                       # the trap answer people give

# 2 combinatorics: 8 people around a round table (rotations identical)
people = range(8)
seen = set()
for p in itertools.permutations(people):
    i = p.index(0)
    seen.add(p[i:] + p[:i])                             # canonical rotation
assert len(seen) == math.factorial(7) == 5040 and math.factorial(8) == 40320 and 40320 // 8 == 5040

# 3 number properties: 1 + 3 + ... + 99 = 50^2
assert sum(range(1, 100, 2)) == 2500 == 50 ** 2 and len(range(1, 100, 2)) == 50

# 4 algebra: (3 + 4)^2 vs 3^2 + 4^2; the missing 2ab
assert (3 + 4) ** 2 == 49 and 3 ** 2 + 4 ** 2 == 25 and 49 - 25 == 2 * 3 * 4 == 24

# 5 ratios: A:B = 3:4, B:C = 2:5 -> A:B:C = 3:4:10 -> A:C = 3:10 (trap 3:5)
A, B = Fr(3), Fr(4)
C = B * Fr(5, 2)
assert (A, B, C) == (3, 4, 10) and A / C == Fr(3, 10) != Fr(3, 5)

# 6 work rate: pipes fill a tank in 3 h and 6 h; together 2 h (traps 4.5 h, 9 h)
together = 1 / (Fr(1, 3) + Fr(1, 6))
assert together == 2 and Fr(3 + 6, 2) == Fr(9, 2)

# 7 averages (Will Rogers): A = 60 70 80, B = 40 50; move 60 from A to B; both averages rise
mean = lambda xs: Fr(sum(xs), len(xs))
a0, b0 = [60, 70, 80], [40, 50]
a1, b1 = [70, 80], [40, 50, 60]
assert (mean(a0), mean(b0), mean(a1), mean(b1)) == (70, 45, 75, 50)
assert mean(a1) > mean(a0) and mean(b1) > mean(b0) and mean(a0 + b0) == mean(a1 + b1) == 60

# 8 speed: 60 km/h out, 40 km/h back over the same distance -> 48 km/h (trap 50)
d = Fr(120)
avg = 2 * d / (d / 60 + d / 40)
assert avg == 48 and d / 60 == 2 and d / 40 == 3

# 9 divisibility by 3: 372 -> 3 + 7 + 2 = 12; 100 = 99 + 1, 10 = 9 + 1; rule holds for every 1..99999
assert 372 % 3 == 0 and 372 // 3 == 124 and 3 + 7 + 2 == 12 and 3 * 99 + 7 * 9 == 360 and 360 + 12 == 372
assert all((n % 3 == 0) == (sum(map(int, str(n))) % 3 == 0) for n in range(1, 100000))

# 10 rope around a sphere: add 1 m to the circumference -> gap = 1 / (2 pi) m whatever the radius
for r in (6371000.0, 1.0, 0.1):                       # Earth's mean radius 6,371 km (IUGG), a 1 m ball, a 10 cm ball
    h = (2 * math.pi * r + 1) / (2 * math.pi) - r
    assert abs(h - 1 / (2 * math.pi)) < 1e-6, h
R["rope_cm"] = 100 / (2 * math.pi)
assert round(R["rope_cm"], 1) == 15.9

if __name__ == "__main__":
    print("PASS", {k: v for k, v in R.items()})
