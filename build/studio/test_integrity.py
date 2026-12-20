"""Self-test of kit.integrity: it must catch the V8.5 averages overshoot and pass honest motion."""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import integrity  # noqa: E402

fps = 30
spring = [45, 45, 46, 48, 50, 52, 52, 51, 50, 49, 49, 50, 50]          # the V8.5 Class B label
f = integrity.audit([(i / fps, [("avB", f"B average {v}")]) for i, v in enumerate(spring)], fps)
assert any(x["kind"] == "reversal" for x in f), f
mono = [45, 46, 47, 48, 49, 50, 50, 50]
assert integrity.audit([(i / fps, [("avB", f"B average {v}")]) for i, v in enumerate(mono)], fps) == []
step = [45] * 10 + [50] * 10                                           # a discrete event
assert integrity.audit([(i / fps, [("avB", f"B average {v}")]) for i, v in enumerate(step)], fps) == []
assert integrity.audit([(0, [("p", "101% chance")])], fps)[0]["kind"] == "percent_range"
print("integrity self-test passed")
