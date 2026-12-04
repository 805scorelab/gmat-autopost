"""n is a positive integer. What is the remainder when n is divided by 6?
(1) When n is divided by 3, the remainder is 2. (2) n is even.
(1) n = 2, 5, 8, 11 ...: remainders by 6 are 2, 5, 2, 5. Not sufficient.
(2) n = 2, 4, 6: remainders 2, 4, 0. Not sufficient.
Together: n is even and 2 more than a multiple of 3: 2, 8, 14, 20 ... always 2 more than a multiple of 6. Remainder 2.
Answer C. Trap: E (thinking two partial clues can't pin down a remainder by 6); A (testing only n = 2, 8)."""
ITEM = dict(kind="DS", answer="C",
            worlds=lambda: (n for n in range(1, 721)),
            target=lambda n: n % 6,
            s1=lambda n: n % 3 == 2,
            s2=lambda n: n % 2 == 0)
