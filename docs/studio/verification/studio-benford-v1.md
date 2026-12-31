# Verification: studio-benford-v1 (Keep doubling: how often does it start with a 1?)

Claims on screen and in the narration:
1. Doubling from 1 gives 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, ... (2^n, n = 0, 1, 2, ...). Their leading digits
   are 1, 2, 4, 8, 1, 3, 6, 1, 2, 5, 1, ...
2. Of the first thousand numbers (2^0 to 2^999), exactly 301 start with a 1 (30.1%), not 1 in 9 (11%). The tube counts
   are 301, 176, 125, 97, 79, 69, 56, 52, 45 for the digits 1 to 9 (total 1000).
3. Ticker examples: 2^999 has 301 digits; the long numbers are shown as their first 7 digits plus their length.
4. On a dial where the number x (1 <= x < 10) sits at log10(x) of a turn (1 to 10 is one turn, like a slide rule),
   multiplying by 2 turns the pointer log10 2 = 0.301 of a turn every time, and the pocket the pointer lands in
   (between the frets at log10 d and log10(d + 1)) is exactly the leading digit.
5. Pocket 1 (from 1 to 2) spans log10 2 = 0.30103 of the dial: 30.1%.
6. Tripling turns the pointer log10 3 = 0.477 of a turn; of 3^0 to 3^999 exactly 300 start with a 1 (30%).
7. The fair-share line shows n / 9 for the n numbers counted so far (111.1 at n = 1000).

Assumption stated in the caption: "the first thousand" means 2^0 = 1 up to 2^999 (likewise 3^0 to 3^999).

Model: build/studio/benford_model.py. Every bead, count, pointer angle and window label comes from it; the film's
per-frame checks (qc.json numeric_mismatches) compare beads per tube with landed numbers, the HUD counts with the
model, the beads in the dial with 1000, and the pointer's pocket with the leading digit of the number in the window.

## Computed checks

Method 1: exact integers (the first character of the decimal string of 2^n, and the inequality
d * 10^k <= 2^n < (d + 1) * 10^k). Method 2: the dial itself, with 60-digit decimal logarithms (fractional part of
n log10 2 against the frets log10 d), independent of the decimal strings.

```python
from decimal import Decimal, getcontext

N = 1000
getcontext().prec = 80


def lead_str(x):
    return int(str(x)[0])


def lead_ineq(x):
    k = len(str(x)) - 1
    for d in range(1, 10):
        if d * 10 ** k <= x < (d + 1) * 10 ** k:
            return d


L10 = Decimal(10).ln()


def lead_dial(n, b):
    u = (n * Decimal(b).ln() / L10) % 1               # pointer position in turns
    eps = Decimal(10) ** -60                          # exact powers (1, 2, 4, 8, 3, 9) sit on a fret
    return max(d for d in range(1, 10) if Decimal(d).ln() / L10 <= u + eps)


for b, expect in ((2, [301, 176, 125, 97, 79, 69, 56, 52, 45]), (3, [300, 177, 123, 98, 79, 66, 59, 52, 46])):
    c1, c2, c3 = [0] * 10, [0] * 10, [0] * 10
    for n in range(N):
        x = b ** n
        c1[lead_str(x)] += 1
        c2[lead_ineq(x)] += 1
        c3[lead_dial(n, b)] += 1
    assert c1 == c2 == c3, (b, c1, c3)
    assert c1[1:] == expect and sum(c1) == N, (b, c1)

# the first leading digits and numbers on the ticker
assert [2 ** n for n in range(11)] == [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]
assert [lead_str(2 ** n) for n in range(11)] == [1, 2, 4, 8, 1, 3, 6, 1, 2, 5, 1]
assert len(str(2 ** 999)) == 301 and len(str(3 ** 999)) == 477

# pocket sizes and steps
import math
assert round(math.log10(2), 3) == 0.301 and round(100 * math.log10(2), 1) == 30.1
assert round(math.log10(3), 3) == 0.477
assert round(100 * 301 / 1000, 1) == 30.1 and round(100 / 9) == 11 and round(1000 / 9, 1) == 111.1

# the film's model agrees
import importlib.util, pathlib
here = pathlib.Path.cwd()
for root in (here, *here.parents):
    p = root / "build" / "studio" / "benford_model.py"
    if p.exists():
        spec = importlib.util.spec_from_file_location("bm", p)
        bm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bm)
        assert bm.FINAL2[1:] == [301, 176, 125, 97, 79, 69, 56, 52, 45]
        assert bm.FINAL3[1:] == [300, 177, 123, 98, 79, 66, 59, 52, 46]
        break
print("benford checks OK")
```

Why it is exact, not a coincidence: 2^n starts with d iff frac(n log10 2) lies in [log10 d, log10(d + 1)). Because
log10 2 is irrational, the points frac(n log10 2) are equidistributed in [0, 1) (Weyl), so the share of 1s tends to
log10 2 = 0.30103...; for the first 1000 powers the exact count is 301. The same holds for 3 (log10 3 irrational).

## Sources
- OEIS A008952, "Leading digit of 2^n": https://oeis.org/A008952 (terms 1, 2, 4, 8, 1, 3, 6, 1, 2, 5, ...; notes
  that the sequence follows Benford's law, P(d) = log10(1 + 1/d), and in the first 1,000,000 terms 1 occurs 301,030
  times). Checked 31 Dec 2026.
- P. Diaconis, "The distribution of leading digits and uniform distribution mod 1", Annals of Probability 5(1),
  72-81 (1977): leading digits of sequences such as 2^n via uniform distribution mod 1. Reference page:
  https://benfordonline.net/fullreference/122. Checked 31 Dec 2026.
- F. Benford, "The Law of Anomalous Numbers", Proceedings of the American Philosophical Society 78(4), 551-572 (1938)
  (the law's name; not quoted on screen).
- All counts on screen were recomputed above with exact integer arithmetic; no statistic is taken from a source.
