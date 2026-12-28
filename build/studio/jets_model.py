"""One authoritative model for studio-jets-v1 (which hole in a water tank shoots farthest).

World units: the water surface is at height 1 above the floor (the water depth), the tank stands on the floor and its
holes are in the right wall at x = 0. Ideal jets (Torricelli): a hole at height y leaves horizontally with speed
v = sqrt(2 g (1 - y)), falls for t = sqrt(2 y / g) and lands at reach
    x(y) = v t = 2 sqrt(y (1 - y)),
independent of g. Holes at y and 1 - y land on the same spot; the reach is largest at y = 1/2, where it equals 1, the
water depth. Half the reach, laid horizontally at the hole's height, ends on the semicircle with the water column as
diameter: (x/2)^2 + (y - 1/2)^2 = 1/4 (geometric mean theorem).
Assumptions: small holes, the level held steady, no air drag, jets land on the floor the tank stands on.
"""
import math

HOLES = [i / 6 for i in range(1, 6)]          # five holes, bottom (1) to top (5)


def reach(y):
    return 2.0 * math.sqrt(max(0.0, y * (1.0 - y)))


def speed(y, g=1.0):
    return math.sqrt(2 * g * max(0.0, 1.0 - y))


def fall_time(y, g=1.0):
    return math.sqrt(2 * max(0.0, y) / g)


def point(y, u):
    """the jet from height y after a fraction u of its flight: x grows linearly in time, y falls with u^2"""
    return reach(y) * u, y * (1.0 - u * u)


def label(v):
    """two-decimal reach as shown on screen"""
    return f"{v:.2f}"


if __name__ == "__main__":
    for i, y in enumerate(HOLES):
        print(i + 1, round(y, 4), round(reach(y), 4), round(speed(y), 3), round(fall_time(y), 3))
