"""A team of 12 analysts averages 6 hours of overtime a week. 8 new hires join and average 1 hour a week.
What is the average weekly overtime of all 20 people?
Totals: 12 x 6 = 72, 8 x 1 = 8, sum 80 over 20 people = 4 hours (C). Balance view: 6 and 1 are 5 apart; the
weights are 12 : 8 = 3 : 2, so the average sits 2/5 of the way from 6 to 1: 6 - 2 = 4.
Trap: B (3.5), the simple average of 6 and 1 that ignores group sizes. A 3; D 4.5; E 5."""
from fractions import Fraction as F
def _brute():
    people = [6] * 12 + [1] * 8
    return F(sum(people), len(people))
ITEM = dict(kind="PS", choices={"A": 3, "B": F(7, 2), "C": 4, "D": F(9, 2), "E": 5}, answer="C", compute=_brute)
