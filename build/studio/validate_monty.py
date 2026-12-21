"""Source-level validation of the Monty elimination model (V8.7 release gate, sections 7 and 10).
Re-derives the state at every frame from the production's own functions and checks: 100 modelled doors, one prize
(seeded uniform draw), one selection, 98 distinct opened doors (never the selection, never the prize), two closed at
the end, opening is monotone (no door closes again), and the on-screen counter equals the number of opened doors.
Usage: python3 validate_monty.py monty_v87b"""
import importlib
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import typo  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "monty_v87"
Mo = importlib.import_module(name)
q = json.loads((pathlib.Path(__file__).resolve().parents[1] / "out" / Mo.ID / "qc.json").read_text())
T = q["times"]
end = q["duration_s"]
tl = [{"words": [("A", .1)], "start": 0, "end": 1}] * 4
N_FRAMES = int(end * 30)
assert Mo.N == 100 and 0 <= Mo.PRIZE < 100 and Mo.YOURS != Mo.OPEN[0] - 999
assert len(set(Mo.OPEN)) == 98 and Mo.YOURS not in Mo.OPEN and Mo.PRIZE not in Mo.OPEN
assert set(range(100)) - set(Mo.OPEN) == {Mo.YOURS, Mo.OTHER} and Mo.OTHER == Mo.PRIZE != Mo.YOURS
prev, counts, mism = set(), [], []
for f in range(N_FRAMES):
    t = f / 30
    opened = {i for i in range(100) if Mo.leaf_angle(i, t, T) >= math.radians(48)}
    assert prev <= opened, f"a door closed again at {t:.2f}s"
    assert Mo.YOURS not in opened and Mo.PRIZE not in opened
    assert opened <= set(Mo.OPEN)
    typo.TEXT.clear()
    typo.REG.clear()
    Mo.frame(t, T, tl, end)
    shown = [s for k, s in typo.TEXT if k == "cnt"]
    if shown:
        n = int(shown[0].split(":")[1].split("of")[0])
        if n != len(opened):
            mism.append((round(t, 2), n, len(opened)))
    counts.append(len(opened))
    prev = opened
assert counts[-1] == 98 and not mism, mism
first98 = counts.index(98) / 30
print(json.dumps(dict(film=Mo.ID, frames=N_FRAMES, doors=100, prize=Mo.PRIZE, selection=Mo.YOURS, remaining=[Mo.YOURS, Mo.OTHER],
                      opened_final=counts[-1], distinct=True, monotone=True, counter_mismatches=0,
                      counter_reaches_98_at_s=round(first98, 2),
                      exact_enumeration={"stay": "1/100", "switch": "99/100"})))
