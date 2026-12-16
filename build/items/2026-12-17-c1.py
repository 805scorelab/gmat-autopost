"""n is a two-digit positive integer. What is the value of n?
(1) The digits of n add up to 11: 29, 38, 47, 56, 65, 74, 83, 92. Not sufficient.
(2) The tens digit of n is 3 more than the units digit: 30, 41, 52, 63, 74, 85, 96. Not sufficient.
Together: only 74 is on both lists (t + u = 11 and t - u = 3 give t = 7, u = 4). Answer C.
Trap: E, seeing two lists of many numbers and stopping before checking the overlap."""
ITEM = dict(kind="DS", answer="C",
            worlds=lambda: iter(range(10, 100)),
            target=lambda n: n,
            s1=lambda n: n // 10 + n % 10 == 11,
            s2=lambda n: n // 10 == n % 10 + 3)
