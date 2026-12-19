"""Creative distance check (V7.1 section 5): compare a production with the five before it in
docs/studio/productions.json and list every attribute it repeats.  Usage: python3 build/studio/kit/distance.py <id>"""
import json
import pathlib
import sys

REG = pathlib.Path(__file__).resolve().parents[3] / "docs" / "studio" / "productions.json"
FIELDS = ["subject", "metaphor", "opening", "camera", "materials", "techniques", "structure", "signature", "ending", "world"]


def check(pid):
    reg = json.loads(REG.read_text())
    i = [p["id"] for p in reg].index(pid)
    new, prev = reg[i], reg[max(0, i - 5):i]
    rep = []
    for f in FIELDS:
        for p in prev:
            a, b = new.get(f), p.get(f)
            same = bool(set(a) & set(b)) if isinstance(a, list) and isinstance(b, list) else a == b
            if same:
                rep.append((f, p["id"], a if not isinstance(a, list) else sorted(set(a) & set(b))))
    return rep


if __name__ == "__main__":
    r = check(sys.argv[1])
    print("\n".join(f"REPEATS {f} of {p}: {v}" for f, p, v in r) or "no repeated attributes in the last five")
