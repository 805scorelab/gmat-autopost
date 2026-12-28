"""One authoritative model for studio-lockers-v1 (the 100 lockers puzzle).

100 lockers, numbered 1 to 100, all shut. Student k (k = 1..100) walks past and flips every k-th locker:
k, 2k, 3k, ... (opens a shut one, shuts an open one). Locker n is flipped once by every k that divides n, so it ends
open exactly when n has an odd number of divisors, i.e. when n is a perfect square: 1, 4, 9, ..., 100 (ten lockers).
Why: divisors pair up as a x b = n with a < b; only a square has the unpaired middle divisor a = b = sqrt(n).

The film's door state is computed only from toggle events (pass k, locker n, film time); every counter reads it.
"""
import math

N = 100
SQUARES = [k * k for k in range(1, 11)]


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def pairs(n):
    """divisor pairs (a, b), a <= b, a * b = n"""
    return [(a, n // a) for a in range(1, math.isqrt(n) + 1) if n % a == 0]


def open_after(k):
    """set of open lockers after students 1..k (direct simulation)"""
    s = [False] * (N + 1)
    for j in range(1, k + 1):
        for n in range(j, N + 1, j):
            s[n] = not s[n]
    return {n for n in range(1, N + 1) if s[n]}


def schedule(t0, durs, spread=.82):
    """toggle events [(time, pass k, locker n)] for passes run back to back starting at t0; durs[k-1] is pass k's
    length. Within a pass the flips ripple in locker order across the first `spread` of the pass."""
    ev = []
    s = t0
    for k in range(1, N + 1):
        d = durs[k - 1]
        ms = list(range(k, N + 1, k))
        for i, n in enumerate(ms):
            f = 0.0 if len(ms) == 1 else i / (len(ms) - 1)
            ev.append((s + d * spread * f, k, n))
        s += d
    return ev, s


class Doors:
    """door states from the event list"""

    def __init__(self, events):
        self.events = sorted(events)
        self.by = {n: [] for n in range(1, N + 1)}
        for t, k, n in self.events:
            self.by[n].append((t, k))
        self.pass_start = {}
        for t, k, n in self.events:
            self.pass_start[k] = min(self.pass_start.get(k, 1e9), t)

    def flips(self, n, t):
        return sum(1 for te, _ in self.by[n] if te <= t)

    def is_open(self, n, t):
        return self.flips(n, t) % 2 == 1

    def open_set(self, t):
        return {n for n in range(1, N + 1) if self.is_open(n, t)}

    def angle(self, n, t, swing=.2):
        """door opening 0 (shut) .. 1 (open), eased over `swing` s after its last flip"""
        last = [te for te, _ in self.by[n] if te <= t]
        st = len(last) % 2
        if not last:
            return 0.0
        u = min(1.0, (t - last[-1]) / swing)
        u = u * u * (3 - 2 * u)
        return u if st == 1 else 1 - u

    def student(self, t):
        """the student whose pass is running (0 before the first)"""
        cur = 0
        for k in range(1, N + 1):
            if self.pass_start.get(k, 1e9) <= t:
                cur = k
        return cur

    def last_touch(self, t, win=.22):
        """lockers flipped within the last `win` seconds (for the hand highlight)"""
        return [(n, t - te) for te, k, n in self.events if 0 <= t - te < win]


if __name__ == "__main__":
    assert open_after(N) == set(SQUARES)
    assert all((len(divisors(n)) % 2 == 1) == (n in SQUARES) for n in range(1, N + 1))
    print([len(open_after(k)) for k in (1, 2, 3, 4, 5, 10, 50, 99, 100)])
    print(pairs(12), pairs(16), divisors(12), divisors(16))
