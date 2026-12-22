# Verification record: studio-v104-penny (The Penny That Doubles V10.3, platform-safe layout)

Model: day n pays D(n) = 2^(n-1) cents and every payment is kept, so the balance after day n is C(n) = 2^n - 1 cents.
Exact integer arithmetic; the film draws every label, coin count, disc radius and threshold from this model
(build/studio/penny_v102.py, penny_v103.py), and its per-frame integrity checks were empty in qc.json.

## Computed checks
```python
from fractions import Fraction as F
import math
C = lambda n: 2 ** n - 1
D = lambda n: 2 ** (n - 1)
assert all(C(n) == sum(D(k) for k in range(1, n + 1)) for n in range(1, 31))       # two methods agree
cents = {1: 1, 2: 3, 3: 7, 4: 15, 5: 31, 6: 63, 10: 1023, 20: 1048575, 26: 67108863, 27: 134217727,
         28: 268435455, 29: 536870911, 30: 1073741823}
assert all(C(n) == v for n, v in cents.items())                                   # $0.01 ... $10,737,418.23
assert D(30) == 536870912                                                         # day 30 pays $5,368,709.12
assert C(26) < 100_000_000 < C(27)                                                # first passes $1M on day 27
assert round(C(30) / 100_000_000, 2) == 10.74                                     # 10.74 times the million
assert round(C(20) / 100_000_000 * 100, 2) == 1.05                                # day 20: 1.05% of the million
km = F(C(30)) * F(152, 100) / 1_000_000                                           # 1.52 mm per penny
assert round(float(km)) == 1632
assert F(100_000_000) * F(152, 100) / 1_000_000 == 152                            # $1M stack: 152 km
assert round(float(km) / 6371 * 100, 1) == 25.6                                   # about a quarter of Earth's radius
assert math.isclose(math.sqrt(C(30) / 100_000_000), 3.2768, rel_tol=1e-3)         # disc radius ratio (area = value)
print("all checks pass")
```

## Sources
- Penny thickness 1.52 mm: United States Mint, coin specifications, https://www.usmint.gov/learn/coin-specifications
- Earth's volumetric mean radius 6,371.000 km: NASA NSSDCA Earth Fact Sheet,
  https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html

## Stated limitations (on screen)
- "Theoretical stacks, 1.52 mm per penny. Heights to scale, widths exaggerated." Grouped coins labelled "about N
  pennies"; balances exact. The stack is a theoretical height, not a feasible structure.
