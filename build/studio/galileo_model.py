"""One authoritative model for studio-chords-v1: Galileo's equal-time chords (Two New Sciences, 1638, Theorem VI).

A vertical ring of diameter D. Straight frictionless wires run from its highest point P to the ring. A wire at angle
a from the vertical has length D cos(a) and a bead on it accelerates at g cos(a), so it reaches the ring after
    tau* = sqrt(2 L / (g cos a)) = sqrt(2 D / g)      (no angle left).
At time tau the bead is s = g cos(a) tau^2 / 2 from P along its wire: in polar form about P, r = (g tau^2 / 2) cos a,
which is a circle of diameter g tau^2 / 2 hanging from P. So the beads always sit on one growing circle (in 3-D, one
growing sphere) that becomes the ring itself at tau*.
World coordinates in metres: P at the origin, x right, y depth, z up.
"""
import math

D = 1.0                     # ring diameter, metres
G = 9.81                    # m/s^2
TSTAR = math.sqrt(2 * D / G)            # 0.4515 s
ANGLES = [0, -20, 20, -40, 40, -60, 60, -80, 80]          # the 9 wires of the ring, degrees from vertical
PLANES = [0, 30, 60, 90, 120, 150]                        # azimuths of the wire planes in 3-D (degrees)


def wires2d():
    """[(a_deg, phi_deg)] the ring's wires (all in the plane phi = 0)"""
    return [(a, 0) for a in ANGLES]


def wires3d():
    """49 wires: the vertical one and +-20..80 degrees in 6 planes (the plane phi = 0 holds the ring's 9)"""
    out = [(0, 0)]
    for ph in PLANES:
        for a in (-20, 20, -40, 40, -60, 60, -80, 80):
            out.append((a, ph))
    return out


def direction(a_deg, ph_deg):
    a, ph = math.radians(a_deg), math.radians(ph_deg)
    return (math.sin(a) * math.cos(ph), math.sin(a) * math.sin(ph), -math.cos(a))


def length(a_deg):
    return D * math.cos(math.radians(a_deg))


def accel(a_deg):
    return G * math.cos(math.radians(a_deg))


def s_at(a_deg, tau):
    """distance travelled from P along the wire at physical time tau (stops at the ring)"""
    tau = max(0.0, tau)
    return min(length(a_deg), 0.5 * accel(a_deg) * tau * tau)


def pos(a_deg, ph_deg, tau):
    s = s_at(a_deg, tau)
    d = direction(a_deg, ph_deg)
    return (s * d[0], s * d[1], s * d[2])


def end(a_deg, ph_deg):
    L = length(a_deg)
    d = direction(a_deg, ph_deg)
    return (L * d[0], L * d[1], L * d[2])


def arrival(a_deg):
    return math.sqrt(2 * length(a_deg) / accel(a_deg))


def circle_diam(tau):
    """diameter of the circle (sphere) of beads at time tau, hanging from P"""
    return 0.5 * G * min(tau, TSTAR) ** 2


def landed(a_deg, tau):
    return tau >= arrival(a_deg) - 1e-12
