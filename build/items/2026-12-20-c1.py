"""a and b are positive integers. What is the value of a + b?
(1) ab = 12: pairs (1,12) (2,6) (3,4) and reversed give a + b = 13, 8 or 7. Not sufficient.
(2) a - b = 1: (2,1) (3,2) (4,3) ... give 3, 5, 7, ... Not sufficient.
Together: only a = 4, b = 3 has product 12 and difference 1, so a + b = 7. Answer C.
Trap: A, seeing 3 x 4 = 12 and forgetting 1 x 12 and 2 x 6."""
ITEM = dict(kind="DS", answer="C",
            worlds=lambda: ((a, b) for a in range(1, 60) for b in range(1, 60)),
            target=lambda w: w[0] + w[1],
            s1=lambda w: w[0] * w[1] == 12,
            s2=lambda w: w[0] - w[1] == 1)
