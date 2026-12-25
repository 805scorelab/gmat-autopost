"""The average of 4 numbers is 15. A fifth number is added and the average becomes 17. What is the fifth number?
Sum before 4 x 15 = 60; sum after 5 x 17 = 85; fifth = 85 - 60 = 25 (D).
Trap: A (17), taking the new average as the new number. B 19 = 17 + 2 (adding the rise once); C 21; E 27."""
def _brute():
    return [x for x in range(0, 200) if (4 * 15 + x) == 5 * 17][0]
ITEM = dict(kind="PS", choices={"A": 17, "B": 19, "C": 21, "D": 25, "E": 27}, answer="D", compute=_brute)
