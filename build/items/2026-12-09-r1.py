"""What is 97 x 97? Trick for squaring a number just below 100: 97 is 3 below 100. Take 3 off 97 again: 94 (first two
digits). Square the gap: 3^2 = 9, written as 09 (last two digits). So 9,409 (B).
Check: (100 - 3)^2 = 10,000 - 600 + 9 = 9,409.
Trap: E (9,991), 10,000 - 9, squaring only the gap. A (9,091), C (9,419), D (9,709) are near misses."""
def _brute():
    return sum(97 for _ in range(97))
ITEM = dict(kind="PS", choices={"A": 9091, "B": 9409, "C": 9419, "D": 9709, "E": 9991}, answer="B", compute=_brute)
