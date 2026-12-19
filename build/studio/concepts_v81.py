"""Ten V8.1 concepts: every number asserted. Run: python3 studio/concepts_v81.py"""
import itertools
import math
from fractions import Fraction as Fr

# 1 pizza: one 18-inch vs two 12-inch; difference = exactly two slices of a 12-inch pizza cut in 8
A18, A12 = math.pi * 9 ** 2, math.pi * 6 ** 2
assert round(A18, 1) == 254.5 and round(2 * A12, 1) == 226.2 and Fr(81, 72) == Fr(9, 8)
assert abs((A18 - 2 * A12) - 2 * (A12 / 8)) < 1e-9                 # 9 pi = 2 x (36 pi / 8)
# 2 Monty Hall: host knows, always opens empty doors, always offers the switch
def monty(n):
    win_switch = Fr(0)
    for prize in range(n):                                       # you pick door 0; prize uniform
        win_switch += Fr(1, n) * (1 if prize != 0 else 0)
    return win_switch
assert monty(3) == Fr(2, 3) and monty(100) == Fr(99, 100)
# 3 potato paradox: 100 kg at 99 % water dried to 98 % water -> 50 kg (dry matter stays 1 kg)
dry = 100 * Fr(1, 100)
assert dry / (1 - Fr(98, 100)) == 50
# 4 paper folding: 0.1 mm doubled 42 times > average Earth-Moon distance (about 384,400 km)
assert 0.1e-3 * 2 ** 42 / 1000 > 384_400 and round(0.1e-3 * 2 ** 42 / 1000) == 439_805
# 5 lily pads doubling daily cover the pond on day 30: half covered on day 29
assert Fr(1, 2 ** (30 - 29)) == Fr(1, 2)
# 6 streaks: in 100 fair flips, P(a run of 6 or more identical results) about 0.81
def p_run(n, k):
    # dp over current run length (of the latest result), counting sequences with no run >= k
    dp = [0] * (k + 1)
    dp[1] = 2
    for _ in range(n - 1):
        new = [0] * (k + 1)
        for r in range(1, k):
            new[1] += dp[r]
            if r + 1 < k:
                new[r + 1] += dp[r]
        dp = new
    return 1 - Fr(sum(dp[1:k]), 2 ** n)
P6 = p_run(100, 6)
assert 0.80 < float(P6) < 0.82
# 7 block stacking: n blocks reach an overhang of H_n / 2 lengths; 4 blocks overhang more than one full block
H = lambda n: sum(Fr(1, i) for i in range(1, n + 1))
assert H(4) / 2 == Fr(25, 24) > 1
# 8 friendship paradox on a small star-like network: friends have more friends on average
edges = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2)]
deg = {v: sum(v in e for e in edges) for v in range(5)}
avg_deg = Fr(sum(deg.values()), 5)
avg_friend_deg = Fr(sum(deg[u] + deg[v] for u, v in edges), 2 * len(edges))   # average over friend slots
assert avg_friend_deg > avg_deg
# 9 coat check: nobody gets their own coat; tends to 1/e = 36.8 % for any sizeable group
def derange(n):
    return sum((-1) ** k * Fr(1, math.factorial(k)) for k in range(n + 1))
assert round(float(derange(10)), 4) == 0.3679 and abs(float(derange(10)) - 1 / math.e) < 1e-6
# 10 0.999... = 1: 1/3 = 0.333..., times 3
assert Fr(1, 3) * 3 == 1
print("PASS", {"pizza_ratio": 81 / 72, "streak6_in_100": round(float(P6), 3), "derange10": round(float(derange(10)), 4)})
