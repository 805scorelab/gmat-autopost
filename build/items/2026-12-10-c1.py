"""In a club, the ratio of runners to swimmers is 3 : 5. After 6 new runners join (no swimmers join or leave), the
ratio becomes 3 : 4. How many swimmers are in the club?
Hand: runners 3k, swimmers 5k. (3k + 6) / 5k = 3/4, so 12k + 24 = 15k, k = 8. Swimmers 40 (D). Check: 24 : 40 = 3 : 5,
30 : 40 = 3 : 4.
Trap: B (30), treating the 6 new runners as one ratio part (k = 6, swimmers 5 x 6). A (24) is the old runner count,
C (32) is 4 x 8 read off the new ratio, E (48) is 6 x 8."""
def _brute():
    sols = [s for s in range(1, 1001) for r in range(1, 1001) if 5 * r == 3 * s and 4 * (r + 6) == 3 * s]
    assert len(sols) == 1
    return sols[0]
ITEM = dict(kind="PS", choices={"A": 24, "B": 30, "C": 32, "D": 40, "E": 48}, answer="D", compute=_brute)
