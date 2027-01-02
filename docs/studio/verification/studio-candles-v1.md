# Verification: studio-candles-v1 (the last candle: 41 candles, every second one goes out, 19 burns last)

Claims on screen and in the narration:
1. 41 candles in a ring, numbered 1 to 41. Going round and round, candle 1 stays, 2 goes out, 3 stays, 4 goes out, and
   so on, always skipping the next lit candle and putting out the one after it. The last candle burning is 19.
2. After nine candles have gone out (2, 4, ..., 18), 32 are lit and candle 19 is the next to be skipped.
3. From there each full lap puts out every second lit candle and comes back to 19: the lit count goes 32, 16, 8, 4, 2,
   1, and 19 is skipped at the start of every lap (never put out).
4. The HUD count of lit candles and the number of flames drawn equal the simulation at every frame (qc.json display
   checks).
5. Chart: for every ring size n = 1..64, the taper's height is the number of the last candle J(n). J(n) climbs by 2 from
   one ring size to the next and falls to 1 at every power of two (1, 2, 4, 8, 16, 32, 64). Ring of 32: candle 1 lasts.
6. 41 = 32 + 9, and J(41) = 2 x 9 + 1 = 19 ("two nines plus one"); the gold light climbs columns 32 to 41 in nine
   steps of +2: 1, 3, 5, ..., 19 (1 + 2 x k).
Assumptions stated on screen: the rule "candle 1 stays, 2 goes out, 3 stays, 4 goes out ..." (start at candle 1, skip
one, put out the next, continuing round the ring over the candles still lit).

Model: build/studio/candles_model.py. The film draws every flame, count and taper height from it.

## Computed checks

Method 1: literal simulation of the ring (a Python list, remove every second candle going round).
Method 2: the closed form J(2^m + r) = 2r + 1, and independently the recurrence J(1) = 1, J(2n) = 2J(n) - 1,
J(2n + 1) = 2J(n) + 1 (OEIS A006257), plus a third simulation with collections.deque rotation.

```python
import sys, pathlib
from collections import deque
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import candles_model as C

# Method 1: literal simulation (independent of the model code)
def sim(n):
    ring, out, i = list(range(1, n + 1)), [], 0
    while len(ring) > 1:
        j = (i + 1) % len(ring)
        out.append(ring.pop(j))
        i = j % len(ring)
    return out, ring[0]

order, last = sim(41)
assert last == 19 and C.SURVIVOR == 19 and order == C.ORDER
assert order[:9] == [2, 4, 6, 8, 10, 12, 14, 16, 18]
# at 32 lit, 19 is next to be skipped; after each lap (16, 8, 4, 2, 1 lit) the next to be skipped is 19 again
for k in (9, 25, 33, 37, 39):
    lit = [c for c in range(1, 42) if c not in order[:k]]
    nxt = [c for c in lit if c > order[k - 1]] or lit
    assert nxt[0] == 19, (k, nxt[0])
    assert len(lit) in (32, 16, 8, 4, 2)
assert [41 - k for k in C.STAGES] == [32, 16, 8, 4, 2, 1]
# each lap after 32 removes exactly half of the lit candles
for a, b in zip(C.STAGES, C.STAGES[1:]):
    assert b - a == (41 - a) // 2

# Method 2: deque rotation, closed form and recurrence
def dq(n):
    d = deque(range(1, n + 1))
    while len(d) > 1:
        d.rotate(-1)      # skip one
        d.popleft()       # put out the next
    return d[0]

def rec(n):
    if n == 1:
        return 1
    return 2 * rec(n // 2) - 1 if n % 2 == 0 else 2 * rec(n // 2) + 1

for n in range(1, 257):
    m = n.bit_length() - 1
    closed = 2 * (n - 2 ** m) + 1
    assert sim(n)[1] == dq(n) == rec(n) == closed == C.J(n), n
assert 41 == 32 + 9 and 2 * 9 + 1 == 19
# chart claims: +2 between consecutive sizes, 1 exactly at the powers of two (n <= 64)
for n in range(1, 64):
    if (n + 1) & n == 0:
        assert C.J(n + 1) == 1
    else:
        assert C.J(n + 1) == C.J(n) + 2
assert [n for n in range(1, 65) if C.J(n) == 1] == [1, 2, 4, 8, 16, 32, 64]
assert [1 + 2 * k for k in range(10)] == [C.J(32 + k) for k in range(10)]
print("ok")
```

## Sources

- The Josephus problem with every second person removed and its solution J(2^m + r) = 2r + 1: R. L. Graham,
  D. E. Knuth, O. Patashnik, Concrete Mathematics, 2nd ed., Addison-Wesley 1994, section 1.3 "The Josephus Problem"
  (the recurrence J(2n) = 2J(n) - 1, J(2n + 1) = 2J(n) + 1 and the closed form, including the binary "cyclic shift"
  description).
- OEIS A006257, "Josephus problem: a(2n) = 2a(n) - 1, a(2n+1) = 2a(n) + 1", https://oeis.org/A006257 (values 1, 1, 3,
  1, 3, 5, 7, 1, ...; a(41) = 19; page read 2 Jan 2027, offset 0).
- The film's candle story is an original staging; no outside figure is quoted. Every number on screen is computed
  above.
