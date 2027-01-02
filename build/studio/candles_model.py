"""One authoritative model for studio-candles-v1 (the last candle: the Josephus problem with step 2).

41 candles stand in a ring, numbered 1 to 41 clockwise. Going round and round, candle 1 is skipped (stays lit),
candle 2 goes out, candle 3 is skipped, candle 4 goes out, and so on, always skipping the next lit candle and putting
out the one after it. The last candle still burning is J(41) = 19.

Why: after the 9th candle goes out (candles 2, 4, ..., 18), 32 = 2^5 candles are left and the next to act is 19, the
one that is skipped. In a ring of 2^k candles where you are skipped first, each full lap puts out exactly every second
candle and comes back to you, so the count halves (32, 16, 8, 4, 2, 1) and you are never put out. In general, for
n = 2^m + r with 0 <= r < 2^m: J(n) = 2r + 1. 41 = 32 + 9, so J(41) = 2 x 9 + 1 = 19.
"""
N = 41


def elimination_order(n=N):
    """direct simulation: [candles put out in order], survivor"""
    ring = list(range(1, n + 1))
    out = []
    i = 0                        # index of the candle that is skipped next
    while len(ring) > 1:
        j = (i + 1) % len(ring)  # the one after it goes out
        out.append(ring.pop(j))
        i = j % len(ring)        # the candle after the removed one is skipped next
    return out, ring[0]


def J(n):
    """closed form: n = 2^m + r -> 2r + 1"""
    m = n.bit_length() - 1
    return 2 * (n - (1 << m)) + 1


def lit_after(k, n=N):
    """set of lit candles after the first k have gone out"""
    order, _ = elimination_order(n)
    return set(range(1, n + 1)) - set(order[:k])


ORDER, SURVIVOR = elimination_order()
# stage boundaries: number put out when the lit count reaches 32, 16, 8, 4, 2, 1
STAGES = [N - m for m in (32, 16, 8, 4, 2, 1)]          # [9, 25, 33, 37, 39, 40]


def next_to_skip(k, n=N):
    """the lit candle that is skipped next after k candles have gone out"""
    order, _ = elimination_order(n)
    if k == 0:
        return 1
    ring = [c for c in range(1, n + 1) if c not in set(order[:k])]
    last = order[k - 1]
    nxt = [c for c in ring if c > last]
    return nxt[0] if nxt else ring[0]


if __name__ == "__main__":
    print(ORDER, SURVIVOR, STAGES, [next_to_skip(k) for k in STAGES])
