# Verification: studio-chords-v1 (Which bead hits the ring first?)

Claims on screen and in the narration:
1. Nine straight wires run from the top point of a vertical ring (1 m across) to the ring, at 0, +-20, +-40, +-60 and
   +-80 degrees from the vertical. Beads released together at the top slide without friction.
2. All nine beads reach the ring at the same instant, t = sqrt(2D/g) = 0.45 s (D = 1 m, g = 9.81 m/s^2). The time
   has no angle in it.
3. "Steep wires are longer, shallow ones slower": a wire at angle a is D cos a long and the bead's acceleration along
   it is g cos a; both shrink by the same factor.
4. At every moment the beads sit on one circle hanging from the top point (diameter g t^2 / 2), which grows until it
   is the ring itself.
5. With wires in every direction (49 wires: the vertical and +-20..80 degrees in 6 planes), the beads sit on one
   growing sphere hanging from the top point and all land together on the sphere of diameter D.
6. Galileo proved the equal-time chords in Two New Sciences (1638), Third Day, Theorem VI, Proposition VI.
Assumptions stated on screen: no friction, ring 1 m across, g = 9.81 m/s^2, the film is in slow motion.

Model: build/studio/galileo_model.py. Every bead, circle, sphere, clock and label in the film comes from it; the HUD
clock and the bead count are checked every frame against the model (qc.json display checks).

## Computed checks

Method 1: closed form with the film's model (length D cos a, acceleration g cos a, t = sqrt(2L/a)), and the geometric
fact that every bead lies on the circle/sphere of diameter g t^2 / 2 hanging from P.
Method 2: an independent numerical simulation: each bead is integrated in 3-D under gravity with the wire's normal
force removed (velocity-Verlet on the projected acceleration, 1e-6 s steps), with no formula for the time; the landing
instant is found when the bead crosses the ring/sphere.

```python
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import galileo_model as Gm

D, g = 1.0, 9.81
tstar = math.sqrt(2 * D / g)
assert abs(tstar - 0.45152) < 1e-4 and abs(Gm.TSTAR - tstar) < 1e-12
assert f"{tstar:.2f}" == "0.45"

# Method 1: closed form, every wire of both sets
for a, ph in Gm.wires2d() + Gm.wires3d():
    L, acc = Gm.length(a), Gm.accel(a)
    assert abs(L - D * math.cos(math.radians(a))) < 1e-12
    assert abs(math.sqrt(2 * L / acc) - tstar) < 1e-12
    assert abs(Gm.arrival(a) - tstar) < 1e-12
    # the wire's end is on the ring / sphere of diameter D hanging from P (centre (0, 0, -D/2))
    e = Gm.end(a, ph)
    assert abs(math.dist(e, (0, 0, -D / 2)) - D / 2) < 1e-12
    # at every time the bead is on the circle / sphere of diameter g t^2 / 2 hanging from P
    for k in range(1, 41):
        tau = tstar * k / 40
        p = Gm.pos(a, ph, tau)
        r = Gm.circle_diam(tau) / 2
        assert abs(r - g * tau * tau / 4) < 1e-12
        assert abs(math.dist(p, (0, 0, -r)) - r) < 1e-12
assert len(Gm.wires2d()) == 9 and len(Gm.wires3d()) == 49
assert len(set(Gm.wires3d())) == 49
# the ring's 9 wires are the 3-D set's plane phi = 0
assert {w for w in Gm.wires3d() if w[1] == 0} == set(Gm.wires2d())
# steep vs shallow: the vertical wire is 5.76 x longer than the 80 degree wire, and its bead 5.76 x faster-accelerating
ratio_L = Gm.length(0) / Gm.length(80)
ratio_a = Gm.accel(0) / Gm.accel(80)
assert abs(ratio_L - ratio_a) < 1e-12 and abs(ratio_L - 5.7588) < 1e-3

# Method 2: numerical simulation in 3-D, no formula for the time
def simulate(a, ph, dt=1e-6):
    u = Gm.direction(a, ph)                      # unit vector along the wire
    gvec = (0.0, 0.0, -g)
    gpar = sum(gi * ui for gi, ui in zip(gvec, u))    # the wire removes the normal component
    x = [0.0, 0.0, 0.0]; v = [0.0, 0.0, 0.0]; t = 0.0
    c = (0.0, 0.0, -D / 2)
    while True:
        acc = [gpar * ui for ui in u]
        xn = [xi + vi * dt + .5 * ai * dt * dt for xi, vi, ai in zip(x, v, acc)]
        vn = [vi + ai * dt for vi, ai in zip(v, acc)]
        tn = t + dt
        if t > 1e-3 and math.dist(xn, c) >= D / 2:          # crossed the ring / sphere
            # linear interpolation of the crossing instant
            f0 = math.dist(x, c) - D / 2
            f1 = math.dist(xn, c) - D / 2
            return t + dt * (-f0) / (f1 - f0) if f1 != f0 else tn
        x, v, t = xn, vn, tn

for a, ph in [(0, 0), (20, 0), (-40, 0), (60, 0), (-80, 0), (40, 90), (-60, 150), (80, 30)]:
    ts = simulate(a, ph)
    assert abs(ts - tstar) < 2e-5, (a, ph, ts)
print("all checks pass")
```

Result: every wire lands at 0.4515 s by both methods; the bead positions match the circle/sphere of diameter
g t^2 / 2 to 1e-12 m at 40 instants per wire.

Robustness note (not claimed in the film): a ball that rolls without slipping has acceleration (5/7) g cos a; every
time scales by the same factor sqrt(7/5), so the arrivals would still be simultaneous. The film claims only the
frictionless sliding case.

## Sources
- Galileo Galilei, Dialogues Concerning Two New Sciences (1638), Third Day, Theorem VI, Proposition VI: "If from the
  highest or lowest point in a vertical circle there be drawn any inclined planes meeting the circumference, the times
  of descent along these chords are each equal to the other." Crew and de Salvio translation, hosted by the University
  of Virginia physics department: https://galileoandeinstein.phys.virginia.edu/tns_draft/tns_160to243.html (checked
  30 Dec 2026).
- Museo Galileo (Istituto e Museo di Storia della Scienza, Florence), Discorsi propositions, Theorem VI:
  https://www.imss.fi.it/ms72/DHTML/D206.HTM (checked 30 Dec 2026).
- Two New Sciences (publication year 1638, Leiden): https://en.wikipedia.org/wiki/Two_New_Sciences
