"""One authoritative model for studio-odds-v1 (the chocolate box: the odd numbers build squares).

Cells of an n x n box are (i, j), 0 <= i, j < n (i = column from the left, j = row from the top).
L number k (k = 1..n) is the set of cells with max(i, j) = k - 1: it holds 2k - 1 cells, the k-th odd number, and wraps
the (k-1) x (k-1) square into a k x k square. Running total after k L's: 1 + 3 + ... + (2k - 1) = k^2.

Second representation: turn the box 45 degrees (corner (0, 0) on top). Its horizontal rows are the anti-diagonals
d = i + j, d = 0..2n-2, holding min(d, 2n-2-d) + 1 cells: 1, 2, ..., n, ..., 2, 1. Their sum is again n^2.

Every count on screen (cells per L, running totals, side length, row lengths, row running totals, 100, 10,000) is read
from here. Verified in docs/studio/verification/studio-odds-v1.md.
"""
N = 10
BIG = 100


def l_cells(k, n=N):
    """cells of L number k (1-based), ordered from the bottom-left end, through the corner, to the top-right end"""
    m = k - 1
    left = [(m, j) for j in range(m, -1, -1)]          # the new column, bottom to top (column m, rows m..0)
    top = [(i, m) for i in range(m - 1, -1, -1)]       # the new row, right to left (row m, columns m-1..0)
    # reorder: bottom-left end of the new row ... corner ... top end of the new column
    row = [(i, m) for i in range(0, m)]                # row m from column 0 to m-1
    col = [(m, j) for j in range(m, -1, -1)]           # corner (m, m) then up the column to (m, 0)
    cells = row + col
    assert len(cells) == 2 * k - 1 and set(cells) == set(left) | set(top)
    return cells


def odd(k):
    return 2 * k - 1


def total(k):
    """running total after k L's, by adding the odd numbers one by one (not by the formula)"""
    return sum(odd(j) for j in range(1, k + 1))


def rows(n=N):
    """row lengths of the box turned 45 degrees (anti-diagonals), top to bottom"""
    return [sum(1 for i in range(n) for j in range(n) if i + j == d) for d in range(2 * n - 1)]


def row_cells(d, n=N):
    """cells of anti-diagonal d, left to right when corner (0, 0) is on top (i - j increasing... left = larger j)"""
    return sorted([(i, d - i) for i in range(n) if 0 <= d - i < n], key=lambda c: c[0] - c[1])


def row_totals(n=N):
    out, s = [], 0
    for r in rows(n):
        s += r
        out.append(s)
    return out


def which_l(cell):
    return max(cell) + 1


def fmt(v):
    return f"{v:,}"


assert [len(l_cells(k)) for k in range(1, N + 1)] == [odd(k) for k in range(1, N + 1)]
assert all(total(k) == k * k for k in range(1, BIG + 1))
assert rows() == list(range(1, N + 1)) + list(range(N - 1, 0, -1)) and sum(rows()) == N * N
assert row_totals()[-1] == 100 and total(BIG) == 10000
