# Verification record: studio-hotel-v1 (The Full Hotel, Hilbert's infinite hotel)

Claims on screen and in the narration:
1. "An infinite hotel. Every room is full.": a thought experiment: rooms 1, 2, 3, ... with no last room, one guest
   in each.
2. "Everyone moves up one room. Room one is free.": the guest in room n moves to room n + 1. No two guests ever share
   a room, every guest still has a room, and room 1 is the only room left empty, so the newcomer takes it.
3. "Everyone doubles their room number. Every odd room empties.": the guest in room n moves to room 2n. Everyone
   lands in an even room, no two share one, and every odd room 1, 3, 5, ... is empty.
4. "Infinitely many new guests, all checked in.": coach guest k takes room 2k - 1. The new guests fill exactly the
   odd rooms, one each; together with the earlier guests in the even rooms every room is full again and nobody is
   turned away. Final line on screen: room order 1, 2, 3, 4, ... alternates new (odd) and earlier (even) guests.
On screen the corridor shows odd rooms on the left wall and even rooms on the right; the film draws rooms 1 to 280
and lets the rest converge into the vanishing point (it never claims a last room). The HUD states the rules as
"guest in room n moves to n + 1", "guest in room n moves to 2n", "new guest k takes room 2k - 1".
Caveat stated in the caption: this is a thought experiment about infinite sets (it shows that a countably infinite
set can be put in one-to-one correspondence with a proper part of itself); no real hotel is meant.

## Computed checks

Method 1: build the maps on a large finite prefix of the rooms and check them as sets. Method 2: prove each map is a
bijection onto its stated image by giving the explicit inverse and checking it both ways on a different range and on
random large room numbers (exact integers), plus the film's own model functions.

```python
N = 200000
rooms = set(range(1, N + 1))
shifted = {n + 1 for n in rooms}
assert len(shifted) == N                                   # injective: no two guests share a room
assert shifted == set(range(2, N + 2)) and 1 not in shifted # room 1 is the only room freed
after = {1} | shifted                                      # newcomer in room 1: rooms 1..N+1 full
assert after == set(range(1, N + 2))
old = {2 * n for n in after}
assert len(old) == len(after) and all(m % 2 == 0 for m in old)
new = {2 * k - 1 for k in range(1, N + 2)}
assert len(new) == N + 1 and all(m % 2 == 1 for m in new)
assert old.isdisjoint(new) and old | new == set(range(1, 2 * N + 3))   # every room 1..2N+2 full, once
print("method 1 ok")
```

```python
import random
# explicit inverses: room m >= 2 after the shift holds the guest from m - 1; after doubling, an even room m holds
# the guest from m // 2 and an odd room m holds coach guest (m + 1) // 2
def occupant(m):
    return ("earlier", m // 2) if m % 2 == 0 else ("new", (m + 1) // 2)
for m in list(range(1, 50001)) + [random.randrange(1, 10 ** 30) for _ in range(20000)]:
    kind, g = occupant(m)
    assert (2 * g if kind == "earlier" else 2 * g - 1) == m          # the forward map sends that guest to m
    assert g >= 1
for n in range(1, 50001):
    assert occupant(2 * n) == ("earlier", n) and occupant(2 * n - 1) == ("new", n)
    assert (n + 1) - 1 == n                                           # shift inverse
# the film's own model
import sys, pathlib
sys.path.insert(0, "build/studio"); sys.path.insert(0, "build")
import hotel_v1 as Hm
assert [Hm.shift(n) for n in (1, 2, 3)] == [2, 3, 4]
assert [Hm.double(n) for n in (1, 2, 3)] == [2, 4, 6] and [Hm.coach(k) for k in (1, 2, 3)] == [1, 3, 5]
assert all(Hm.room_xyz(n)[0] < 0 for n in range(1, 281, 2)) and all(Hm.room_xyz(n)[0] > 0 for n in range(2, 281, 2))
print("method 2 ok")
```

Render-time checks (qc.json numeric_mismatches, from display() every frame): no two settled guests share a room;
after the doubling every odd room is empty; after check-in every drawn room 1..280 is occupied and every odd room
holds a coach guest. All 0 mismatches.

## Sources

- Helge Kragh, "The True (?) Story of Hilbert's Infinite Hotel", arXiv:1403.0059 (2014),
  https://arxiv.org/abs/1403.0059 : Hilbert introduced the infinite hotel in a lecture in January 1924 (unpublished
  at the time); George Gamow popularised it in 1947. Checked 24 Dec 2026.
- John D. Norton, HPS 0628 Paradox, chapter "Paradoxes of Infinity", University of Pittsburgh,
  https://sites.pitt.edu/~jdnorton/teaching/paradox/chapters/infinity_paradox/infinity_paradox.html : the guest in
  room n moves to n + 1 to free room 1; moving each guest from room n to 2n frees the infinitely many odd rooms for
  infinitely many new guests; quotes Hilbert's wording "ask the old guest who originally occupied room number n to
  move to room number 2n". Checked 24 Dec 2026.
- The film does not name Hilbert on screen; the caption does ("Hilbert's Hotel"), which the sources support.
