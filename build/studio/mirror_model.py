"""One authoritative model for studio-mirror-v1 (The Laser in the Mirror Box).

A box a units wide and b units tall has mirror walls and open corners. A laser enters at the bottom-left corner (0, 0)
at 45 degrees. Unfolding the reflections, the beam is the straight line y = x in a plane tiled by mirrored copies of
the box; it first reaches a lattice corner of that tiling at n = lcm(a, b). It crosses n/a - 1 vertical walls and
n/b - 1 horizontal walls (each crossing is one bounce in the real box), and leaves through the corner
(a if n/a is odd else 0, b if n/b is odd else 0). Unit cells are crossed one per unit of x, folded back into the box.
Everything on screen (bounce points, bounce count, lit squares, unfolding order, rulers, exit corner) reads from here.
"""
from math import gcd


def lcm(a, b):
    return a * b // gcd(a, b)


def fold(v, L):
    """fold an unfolded coordinate back into [0, L] (mirror walls at 0 and L)"""
    m = v % (2 * L)
    return m if m <= L else 2 * L - m


def fold_cell(i, L):
    """unit cell index i (cell [i, i+1]) of the unfolded line, folded into 0..L-1"""
    m = i % (2 * L)
    return m if m < L else 2 * L - 1 - m


def walls(a, b):
    """wall crossings of the unfolded beam in order: (s, 'V' or 'H', line coordinate); s = x = y at the crossing"""
    n = lcm(a, b)
    ev = [(a * k, "V", a * k) for k in range(1, n // a)] + [(b * k, "H", b * k) for k in range(1, n // b)]
    ev.sort()
    assert len({s for s, _, _ in ev}) == len(ev)          # never two walls at once (that would be a corner)
    return ev


def rooms(a, b):
    """mirror copies visited by the beam in order: (col, row) in the unfolded tiling"""
    out = [(0, 0)]
    for s, kind, _ in walls(a, b):
        c, r = out[-1]
        out.append((c + 1, r) if kind == "V" else (c, r + 1))
    return out


def exit_corner(a, b):
    n = lcm(a, b)
    return (a if (n // a) % 2 else 0, b if (n // b) % 2 else 0)


def bounce_points(a, b):
    """where the beam touches the real box walls (folded crossing points)"""
    return [(fold(s, a), fold(s, b)) for s, _, _ in walls(a, b)]


def cells(a, b):
    """folded unit squares crossed in order (one per unit of travel along x)"""
    return [(fold_cell(i, a), fold_cell(i, b)) for i in range(lcm(a, b))]


def folded_point(s, a, b):
    return fold(s, a), fold(s, b)


A, B = 3, 5                     # the film's box: 3 wide, 5 tall
A2, B2 = 3, 4                   # the CTA's second box
N = lcm(A, B)
WALLS = walls(A, B)
ROOMS = rooms(A, B)
CORNERS = {"A": (0, B), "B": (A, B), "C": (A, 0)}

assert N == 15 and len(WALLS) == 6 and sum(k == "V" for _, k, _ in WALLS) == 4
assert exit_corner(A, B) == CORNERS["B"]
assert len(set(cells(A, B))) == 15
assert lcm(A2, B2) == 12 and exit_corner(A2, B2) == (0, B2) and len(walls(A2, B2)) == 5
