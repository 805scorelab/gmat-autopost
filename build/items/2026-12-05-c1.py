"""2 coffees and 3 muffins cost $16. 3 coffees and 2 muffins cost $14. What do 1 coffee and 1 muffin cost together?
Hand solution: add the two orders: 5 coffees + 5 muffins = $30, so 1 coffee + 1 muffin = 30 / 5 = $6 (B).
(Check: coffee $2, muffin $4: 4 + 12 = 16 and 6 + 8 = 14.)
Trap: E ($30), adding the orders and forgetting to divide by 5. D ($15) divides by 2 (the number of orders);
A ($5) and C ($7) do not fit both orders."""
def _brute():
    # search prices in cents; return c + m in dollars for the unique solution
    sols = [(c, m) for c in range(1, 1601) for m in range(1, 1601)
            if 2 * c + 3 * m == 1600 and 3 * c + 2 * m == 1400]
    assert len(sols) == 1
    c, m = sols[0]
    return (c + m) // 100
ITEM = dict(kind="PS", choices={"A": 5, "B": 6, "C": 7, "D": 15, "E": 30}, answer="B", compute=_brute)
