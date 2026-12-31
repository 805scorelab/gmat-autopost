"""One authoritative model for studio-ladder-v1 (the sliding ladder and the Tusi couple).

World metres, the wall-floor corner O at the origin, y up. A ladder of length L leans at angle theta (degrees, measured
from the floor): top A = (0, L sin theta) on the wall, foot B = (L cos theta, 0) on the floor, middle M = (A + B) / 2.
|OM| = L / 2 for every theta (the middle of the hypotenuse is equidistant from the three corners of the right triangle;
equivalently the mirror ladder O -> C = (L cos theta, L sin theta) is the other diagonal of the rectangle O A C B).
Letting theta run through all angles, the ladder is the diameter of a wheel of radius r = L / 2 centred at M rolling
inside a ring of radius L centred at O (Tusi couple). A point fixed on the wheel's rim at wheel angle alpha sits at
    P(alpha, theta) = M + r (cos(alpha - theta), sin(alpha - theta)) = L cos(theta - alpha / 2) (cos(alpha / 2), sin(alpha / 2)),
a point on the straight line through O with direction alpha / 2. A is alpha = 180 (vertical line), B is alpha = 0
(horizontal line). Eight rim points 45 degrees apart ride eight straight lines 22.5 degrees apart."""
import math

L = 4.0
R_WHEEL = L / 2
R_RING = L
ALPHAS = [0, 45, 90, 135, 180, 225, 270, 315]


def ends(theta):
    a = math.radians(theta)
    A = (0.0, L * math.sin(a))
    B = (L * math.cos(a), 0.0)
    return A, B, ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)


def mirror_top(theta):
    a = math.radians(theta)
    return (L * math.cos(a), L * math.sin(a))


def rim(alpha, theta):
    """wheel point at rim angle alpha (degrees) when the ladder angle is theta"""
    _, _, M = ends(theta)
    a = math.radians(alpha - theta)
    return (M[0] + R_WHEEL * math.cos(a), M[1] + R_WHEEL * math.sin(a))


def line_dir(alpha):
    return (alpha / 2.0) % 180.0


def mid_dist(theta):
    _, _, M = ends(theta)
    return math.hypot(*M)
