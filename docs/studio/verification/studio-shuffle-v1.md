# Verification record: studio-shuffle-v1 (Eight Perfect Shuffles)

Claims on screen and in the narration:
1. "What do eight perfect shuffles do to a deck?": a standard 52-card deck; a perfect shuffle here is a perfect
   out-shuffle (faro): cut exactly 26 / 26, interleave one card at a time, the top card stays on top (HUD:
   "cut exactly in half: 26 and 26", "zip together, top card stays on top").
2. HUD "cards in their starting place: n" after k shuffles shows 2, 4, 2, 4, 2, 4, 2 for k = 1..7.
3. "Shuffle eight: every card is back." / HUD "all 52 cards back in order": after 8 perfect out-shuffles the deck is
   in its original order, and not before.
4. "Every card doubles its seat on a loop of fifty-one." / HUD "card in seat p hops to seat 2p", "seat p -> 2p, minus
   51 if past 50": with positions counted from 0 at the top, one out-shuffle sends the card at position p (0..50) to
   2p mod 51; the bottom card (position 51) never moves (shown in the middle of the ring).
5. HUD path of the gold card: seat 1 -> 2 -> 4 -> 8 -> 16 -> 32 -> 13 -> 26 -> 1.
6. "Two to the eighth is five laps plus one. Home." / HUD "8 doublings multiply by 256", "256 = 5 x 51 + 1":
   2^8 = 256 = 5 x 51 + 1, so 2^8 p = p (mod 51) for every seat p: every card is home after 8 hops.
Caption extras: in-shuffles (top card goes second) need 52 shuffles; 52! (the number of possible orders) has 68
digits. Assumption stated: perfect cuts and perfect alternation, which real hands rarely achieve.

## Computed checks

Method 1: literal simulation, interleaving lists exactly as described. Method 2: the closed-form position map
p -> 2^k p mod 51 (card 51 fixed), plus the film's own model functions.

```python
import math
N = 52
def out_shuffle(d):
    return [c for pair in zip(d[:26], d[26:]) for c in pair]
def in_shuffle(d):
    return [c for pair in zip(d[26:], d[:26]) for c in pair]
d = list(range(N)); fixed = []; k = 0
while True:
    d = out_shuffle(d); k += 1
    fixed.append(sum(d[i] == i for i in range(N)))
    if d == list(range(N)):
        break
assert k == 8
assert fixed == [2, 4, 2, 4, 2, 4, 2, 52]
d = list(range(N)); k = 0
while True:
    d = in_shuffle(d); k += 1
    if d == list(range(N)):
        break
assert k == 52
assert len(str(math.factorial(52))) == 68
print("method 1 ok")
```

```python
import sys
N = 52
def pos(card, k):
    return card if card == 51 else (card * pow(2, k, 51)) % 51
# one shuffle: position p -> 2p mod 51, checked against the interleave definition
for p in range(52):
    q = 2 * p if p < 26 else 2 * (p - 26) + 1
    assert q == pos(p, 1)
# order of 2 mod 51 is 8
assert [pow(2, h, 51) for h in range(1, 9)].index(1) == 7
assert 2 ** 8 == 256 == 5 * 51 + 1
assert [pow(2, h, 51) for h in range(9)] == [1, 2, 4, 8, 16, 32, 13, 26, 1]
# fixed points after k shuffles: p (2^k - 1) = 0 mod 51, plus card 51
for k in range(1, 9):
    n = sum(1 for p in range(51) if (p * (pow(2, k) - 1)) % 51 == 0) + 1
    assert n == [2, 4, 2, 4, 2, 4, 2, 52][k - 1]
# the film's own model
sys.path.insert(0, "build/studio"); sys.path.insert(0, "build")
import shuffle_v1 as S
assert S.FIXED == [52, 2, 4, 2, 4, 2, 4, 2, 52]
assert all(S.deck_after(k) == S.deck_after(k % 8) for k in range(17))
assert S.deck_after(8) == list(range(52)) and all(S.deck_after(k) != list(range(52)) for k in range(1, 8))
assert all(S.seat_after(c, 8) == c for c in range(52))
print("method 2 ok")
```

## Sources
- Persi Diaconis, R. L. Graham and William M. Kantor, "The Mathematics of Perfect Shuffles", Advances in Applied
  Mathematics 4 (1983) 175-196: "A pack of 52 cards requires 8 out shuffles or 52 in shuffles to recycle"; the card
  labelled j is at position 2j (mod 2n - 1) after one out-shuffle. Copy read 24 Dec 2026:
  https://www.enseignement.polytechnique.fr/informatique/INF411/TD/TD1/Diaconis_Graham_Kantor_Perfect-Shuffles.pdf
- Harvey Mudd College Math Fun Facts, "Perfect Shuffles" (8 out-shuffles restore 52 cards; out vs in definition),
  checked 24 Dec 2026: https://math.hmc.edu/funfacts/?p=339
- All numbers on screen are recomputed above (exact integers, two methods).
