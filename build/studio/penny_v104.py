"""805 Score Lab: The Penny That Doubles v104, the platform-safe release of V10.3 (owner, 22 Dec 2026: "make sure the
reel is the right size and the writing in it as well").

Identical to v103 except where the text sits. Instagram draws its own interface over a Reel: the top bar over roughly
the first 250 px and the caption, audio line and buttons over roughly the last 340 px, with the action rail along the
right edge. v103 put the hook, the day counter and the final total at y 196-334, under the top bar. v104 keeps every
essential line inside y 250-1580 and x 65-960:
- opening: "$1 million now." 280, the question 370 / 430;
- HUD: day 280, running total 336-380, payment line 418-428, "THE PENNY WINS." 436; the grouped-coin legend moves
  under the disc (1400) so it no longer touches the waiting ring;
- finale: "after 30 days" 276, total 354, the qualifier column 462-602, the planet slightly smaller (radius 380, top
  650, bottom still 1410) so the result column beside the stack clears the total; CTA 1450-1512, caption line 1462.
"""
import math
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import penny_v103 as V3  # noqa: E402
from kit import gfx as G, typo as Ty, motion as M  # noqa: E402
from kit.production import produce  # noqa: E402

P = V3.P
ID = "studio-v104-penny"
SAFE_TOP, SAFE_BOTTOM, SAFE_RIGHT = 250, 1580, 960

_put = Ty.put
FIXED = {"o1": 280, "o2": 370, "o3": 430, "day": 280, "aft": 276, "run": 328, "win": 436, "ratio": 424,
         "ratio2": 424, "same": 424, "leg": 1400}


def put(img, s, x, y, *a, **k):
    tag = k.get("tag")
    if tag in FIXED:
        y = FIXED[tag]
    elif tag == "tot":
        y = 386 if abs(y - 334) < .01 else 352 + 2 * (316 - y) / 42   # running total / big total (316 -> 274 old)
    elif tag == "today":
        y = 436 if abs(y - 392) < .01 else 418
    return _put(img, s, x, y, *a, **k)


Ty.put = put
_halo = P.soft_halo


def soft_halo(img, x, y, *a, **k):
    if (x, y) == (540, 432):                                     # the legend's halo follows the legend
        y = 1400
    return _halo(img, x, y, *a, **k)


P.soft_halo = soft_halo
yy_ = np.arange(G.H, dtype=np.float32)
V3._hud_base.band = ((np.clip(1 - np.abs(yy_ - 360) / 250, 0, 1) ** .6 * .8)[:, None, None],
                     (np.clip(1 - np.abs(yy_ - 1490) / 170, 0, 1) ** .8 * .55)[:, None, None])


def earth_view(t, T):
    e = M.prog(t, T["M0"] + .4, 1.3, M.CONTROL)
    k = M.prog(t, T["P0"], .95, M.CONTROL)
    Rp = math.exp(M.lerp(math.log(2900), math.log(380), k))
    top = M.lerp(1260, 650, k) + (1 - e) * 760
    li = tuple(np.array(M.lerp(np.array((-.75, -.35, .45)), np.array((-.35, -.55, .76)), k)))
    return 540.0, top + Rp, Rp, Rp / P.EARTH_KM, li, e, k


P.earth_view = earth_view


def qualifiers(img, a):
    if a <= 0:
        return
    x = 64
    V3.put(img, "Theoretical stacks,", x, 462, 36, 900, P.IVORY, "lm", a, tag="fq1")
    V3.put(img, "1.52 mm per penny.", x, 508, 34, 800, V3.QCOL, "lm", a, tag="fq2")
    V3.put(img, "Heights to scale,", x, 556, 34, 800, V3.QCOL, "lm", a, tag="fq3")
    V3.put(img, "widths exaggerated.", x, 602, 34, 800, V3.QCOL, "lm", a, tag="fq4")


V3.qualifiers = qualifiers

if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, P.beats, P.times, P.frame, V3.events,
                              dips=lambda T: [(T["C0"] - .05, T["X"] + 1.6, .3), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.03, tail=.3, display=V3.display,
                              tests=lambda T: [(0, 2)], tests_only=test,
                              stills=lambda T, e: [0, .5, 1.5, T["L"][4] - .15, T["L"][9], T["L"][16], T["L"][20] + .3,
                                                   T["C0"] + .55, T["X"] + .2, T["L"][29], T["L"][30] + .3,
                                                   T["M0"] + .5, T["M0"] + 1.1, T["M0"] + 1.45, T["P0"] + .5, e - .05])
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
