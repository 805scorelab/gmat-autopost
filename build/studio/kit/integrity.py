"""Numerical integrity (Master Prompt V9.5, sections 2 to 5): displayed numbers come from the authoritative model and
never inherit decorative motion. Two layers:

1. Spec checks a production declares (display(t, T) -> [(what, shown, expected)], already in production.produce).
2. A generic audit of every string actually drawn (typo.TEXT), frame by frame:
   - reversal: a displayed number that moves one way and then back within `window` seconds (the signature of a
     spring, elastic or overshooting ease applied to a value; e.g. 45 -> 48 -> 52 -> 49 -> 50);
   - percent outside 0..100;
   - jitter: a value that changes and returns to the same value within two frames.
A legitimate reversal (two different quantities sharing one label, a value that really goes up then down) has to be
allow-listed by the production with a reason."""
import re

NUM = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)(\s*%)?")


def numbers(s):
    return [(float(m.group(1)), bool(m.group(2))) for m in NUM.finditer(s.replace(",", ""))]


def skeleton(s):
    return NUM.sub("#", s)


def audit(frames, fps=30, window=1.5, allow=()):
    """frames: list of (t, [(key, text), ...]). Returns a list of findings (dicts)."""
    series = {}
    out = []
    for t, items in frames:
        seen = {}
        for key, text in items:
            if key in seen:
                continue
            seen[key] = text
            for v, pct in numbers(text):
                if pct and not (0 <= v <= 100):
                    out.append(dict(kind="percent_range", key=key, t=round(t, 3), text=text))
            series.setdefault(key, []).append((t, text))
    for key, seq in series.items():
        if any(a in key for a in allow):
            continue
        runs, cur = [], []
        for t, text in seq:                       # split into runs that share one text skeleton
            if cur and (skeleton(text) != skeleton(cur[-1][1]) or t - cur[-1][0] > 2.5 / fps):
                runs.append(cur)
                cur = []
            cur.append((t, text))
        runs.append(cur)
        for run in runs:
            if len(run) < 3:
                continue
            n = len(numbers(run[0][1]))
            for j in range(n):
                vals = [(t, numbers(x)[j][0]) for t, x in run]
                moves = [(vals[i][0], vals[i][1] - vals[i - 1][1]) for i in range(1, len(vals)) if vals[i][1] != vals[i - 1][1]]
                for (t1, d1), (t2, d2) in zip(moves, moves[1:]):
                    if d1 * d2 < 0 and t2 - t1 <= window:
                        lo = [v for t, v in vals if t1 - .4 <= t <= t2 + .4]
                        out.append(dict(kind="reversal", key=key, t=round(t1, 3), t_back=round(t2, 3),
                                        values=sorted(set(lo), key=lo.index)[:12], text=run[0][1]))
                        break
    return out


def summary(findings):
    return [f"{f['kind']} {f['key']} at {f['t']} s: {f.get('values', f.get('text'))}" for f in findings]
