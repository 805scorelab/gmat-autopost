"""n is a positive integer. Divided by 5, n leaves remainder 3; divided by 4, it leaves remainder 2.
What is the smallest possible n?
Hand solution: remainder 3 by 5 gives 3, 8, 13, 18, 23, ... Of these, remainder 2 by 4: 3 (3), 8 (0), 13 (1),
18 (2). So 18 (C).
Check another way: n = 5a + 3 = 4b + 2. Mod 4, 5a + 3 = a + 3 must be 2, so a = 3 (mod 4): smallest a = 3, n = 18.
The solutions repeat every lcm(4, 5) = 20: 18, 38, 58.
Trap E (38, a solution but not the smallest). A 8 (only the first remainder), B 13 and D 23 fail the second."""


def _brute():
    return min(n for n in range(1, 1000) if n % 5 == 3 and n % 4 == 2)


assert [n for n in range(1, 60) if n % 5 == 3 and n % 4 == 2] == [18, 38, 58]
ITEM = dict(kind="PS", choices={"A": 8, "B": 13, "C": 18, "D": 23, "E": 38}, answer="C", compute=_brute)
