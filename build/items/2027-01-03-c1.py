"""A 60 kg crate of fresh cucumbers is 98% water by weight. After a week of drying in the sun the cucumbers are 96%
water. Nothing else is lost. What do the cucumbers weigh now?
Hand solution: the dry part does not change. It is 2% of 60 kg = 1.2 kg. After drying it is 4% of the new weight W,
so 0.04 W = 1.2 and W = 30 kg (D). Water fell from 58.8 kg to 28.8 kg: losing half the weight took the water share
down only two points.
Check another way: the water-to-dry ratio goes from 98:2 = 49:1 to 96:4 = 24:1. The dry 1.2 kg now carries
24 x 1.2 = 28.8 kg of water, total 30 kg.
Trap B (58.8, taking 2% of the weight away). A 57.6 (taking 4% of 60 away), C 45 and E 20 match no correct step."""
from fractions import Fraction as F


def _brute():
    # search every weight in grams for the one whose water share is exactly 96% with 1,200 g dry matter kept
    dry = F(2, 100) * 60000
    hits = [w for w in range(1, 60001) if F(w - dry, w) == F(96, 100)]
    assert len(hits) == 1
    return F(hits[0], 1000)


W = F(12, 10) / F(4, 100)
assert W == 30 and F(60) * F(98, 100) == F(588, 10) and W - F(12, 10) == F(288, 10)
ITEM = dict(kind="PS", choices={"A": F(576, 10), "B": F(588, 10), "C": 45, "D": 30, "E": 20}, answer="D",
            compute=_brute)
