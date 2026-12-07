"""A price rises from $40 to $50. What is the percent increase? Change 10 over the start 40 = 25% (C).
Trap: B (20%), dividing the change by the new price 50. A (10%) is the dollar change read as a percent; D (50%) and
E (125%) are 50/100 and 50/40 slips."""
from fractions import Fraction as F
def _brute():
    return (F(50) - 40) / 40 * 100
ITEM = dict(kind="PS", choices={"A": 10, "B": 20, "C": 25, "D": 50, "E": 125}, answer="C", compute=_brute)
