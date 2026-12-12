"""How many integers from 1 to 100 contain the digit 7 at least once?
Units digit 7: 7, 17, ..., 97 = 10. Tens digit 7: 70 to 79 = 10. 77 is in both lists, so 10 + 10 - 1 = 19 (B).
Trap: C (20), counting 77 twice. A (10) counts one list only; D (21) and E (28) are slips."""
def _brute():
    return sum("7" in str(n) for n in range(1, 101))
ITEM = dict(kind="PS", choices={"A": 10, "B": 19, "C": 20, "D": 21, "E": 28}, answer="B", compute=_brute)
