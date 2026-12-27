"""Tap A fills a tank in 3 hours; tap B fills the same tank in 6 hours. Both taps run together: how many hours?
Rates: A fills 1/3 of the tank per hour, B 1/6; together 1/3 + 1/6 = 1/2 per hour, so 2 hours (B).
Trap: D (4.5 h), averaging the two times. A 1.5 h halves the faster time; C 3 h the faster tap alone; E 9 h adds."""
from fractions import Fraction as F
def _brute():
    # simulate in 1/60-hour steps with exact fractions until the tank is full
    level, t, step = F(0), F(0), F(1, 60)
    while level < 1:
        level += step * (F(1, 3) + F(1, 6))
        t += step
    return t
ITEM = dict(kind="PS", choices={"A": F(3, 2), "B": 2, "C": 3, "D": F(9, 2), "E": 9}, answer="B", compute=_brute)
