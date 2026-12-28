# Verification: studio-lockers-v1 (100 Lockers)

Claims on screen and in the narration:
1. 100 lockers numbered 1 to 100 start shut. Kid k (k = 1..100) flips every k-th locker: k, 2k, 3k, ... (a flip opens a
   shut door and shuts an open one).
2. After all 100 kids exactly 10 lockers are open: 1, 4, 9, 16, 25, 36, 49, 64, 81, 100, the perfect squares up to 100.
3. Locker n is flipped once per divisor of n (kid k touches n exactly when k divides n).
4. Divisors pair up as a x b = n with a < b; a perfect square has one divisor with no partner (a = b = its square root),
   so it has an odd number of divisors and ends open; every other number has an even number and ends shut.
5. Locker 12: rectangles 1 x 12, 2 x 6, 3 x 4, divisors 1, 12, 2, 6, 3, 4: 6 flips, shut.
   Locker 16: rectangles 1 x 16, 2 x 8, 4 x 4, divisors 1, 16, 2, 8, 4: 5 flips, open.
6. Running counts shown on the HUD during the passes ("open lockers: m" after each kid) come from the same simulation:
   for example 100 open after kid 1, 50 after kid 2, 49 after kid 3, 9 after kid 99, 10 after kid 100.

Model: build/studio/lockers_model.py. The film's door states come only from the toggle events of
`lockers_model.schedule` (kid k's pass flips lockers k, 2k, ... in order; passes run back to back), read through
`Doors.is_open`; the HUD student and open counts are checked every frame against that model (qc.json display checks),
and the act 3 flip tallies are checked against the number of divisors.

## Computed checks

Method 1: direct simulation of the 100 passes with a boolean array.
Method 2: number theory, counting divisors (tau(n) odd iff n is a square), independently of any simulation; and a
third check that the event schedule used by the film reproduces the same final state at every pass boundary.

```python
import math

N = 100

# Method 1: simulate
state = [False] * (N + 1)
open_counts = []
for k in range(1, N + 1):
    for n in range(k, N + 1, k):
        state[n] = not state[n]
    open_counts.append(sum(state[1:]))
final_sim = [n for n in range(1, N + 1) if state[n]]

# Method 2: divisor counting (no simulation)
def tau(n):
    c = 0
    for a in range(1, math.isqrt(n) + 1):
        if n % a == 0:
            c += 1 if a * a == n else 2
    return c

final_tau = [n for n in range(1, N + 1) if tau(n) % 2 == 1]
squares = [k * k for k in range(1, 11)]
assert final_sim == final_tau == squares == [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
assert len(final_sim) == 10

# divisors are exactly the kids who touch a locker
for n in range(1, N + 1):
    touched = [k for k in range(1, N + 1) if n in range(k, N + 1, k)]
    assert touched == [d for d in range(1, n + 1) if n % d == 0]
    assert len(touched) == tau(n)

# lockers 12 and 16
pairs = lambda n: [(a, n // a) for a in range(1, math.isqrt(n) + 1) if n % a == 0]
assert pairs(12) == [(1, 12), (2, 6), (3, 4)] and tau(12) == 6 and tau(12) % 2 == 0
assert pairs(16) == [(1, 16), (2, 8), (4, 4)] and tau(16) == 5 and tau(16) % 2 == 1

# running counts quoted in the record
assert open_counts[0] == 100 and open_counts[1] == 50 and open_counts[2] == 49
assert open_counts[98] == 9 and open_counts[99] == 10

# the film's event schedule (passes back to back, ripple inside each pass) gives the same states
import sys, pathlib
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import lockers_model as L
durs = [1.7, 1.7, .6] + [.034] * 97
ev, end = L.schedule(2.8, durs)
d = L.Doors(ev)
s = 2.8
for k in range(1, N + 1):
    s += durs[k - 1]
    assert len(d.open_set(s - 1e-9)) == open_counts[k - 1], k
assert sorted(d.open_set(end + 1)) == squares
assert len(ev) == sum(N // k for k in range(1, N + 1)) == 482
print("lockers verified:", final_sim, "events", len(ev))
```

## Sources

- The locker puzzle and its answer (the lockers left open are the perfect squares, because only squares have an odd
  number of divisors) are standard elementary number theory; the classic statement and solution appear in many
  textbooks and competition collections. No external figure is quoted in the film: every number on screen is computed
  above.
- Divisor-count parity: a positive integer has an odd number of positive divisors if and only if it is a perfect square
  (divisors d and n/d pair up, coinciding only when d = sqrt(n)). Standard result, e.g. Hardy and Wright, An
  Introduction to the Theory of Numbers, chapter on arithmetical functions (tau(n)); proved in the code above by
  exhaustive check for n <= 100, which is all the film claims.
