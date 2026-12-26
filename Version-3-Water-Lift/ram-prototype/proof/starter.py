"""The starter magnet: how hard its two sets push each other, and how hard they work against their own magnetization. Used by e5_module.py and e8_restart.py.   [CALC]
One set = ring 40/23 x 6 and inside it a disc 20 x 5 with its poles the other way round, N42. Every magnet = one charged disc on its face and the opposite one on its back; a ring = large disc minus small disc. No magnet library."""
import math
from functools import lru_cache
import numpy as np
from scipy.special import j0, j1
MU0, BR = 4e-7 * math.pi, 1.29                                                                  # T, remanence of N42
SETTING = {1.5: (5.7, 1), 2.: (4.5, 1), 2.5: (3.6, 1), 3.: (4.8, 2), 4.: (3.6, 2)}               # drop in m: air between the sets when valve 1 is shut in mm, layers of magnets
K = np.linspace(1e-3, 6000., 60001); J = lru_cache(None)(lambda a: j1(K * a))
def discs(a, b, z): return math.pi * a * b * BR ** 2 / MU0 * np.trapezoid(J(a) * J(b) * np.exp(-K * z) / K, K)      # N, two charged discs of radius a and b, z apart, all in m
def parts(layers, disc=-1): return [(20., 6. * layers, 1), (11.5, 6. * layers, -1), (10., 5. * layers, disc)]     # radius, thickness, sign. disc=+1: glued in the wrong way round
@lru_cache(None)
def push(gap, layers=1, disc=-1):
    """N between the two sets, gap in mm."""
    S = parts(layers, disc); return sum(s * v * p * q * discs(a / 1e3, b / 1e3, (gap + (t if p < 0 else 0) + (u if q < 0 else 0)) / 1e3) for a, t, s in S for b, u, v in S for p in (1, -1) for q in (1, -1))
def table(gap, layers=1):
    """For the ram model: opening of valve 1 in m, push in N. Negative opening = the rubber is squeezed."""
    X = np.r_[np.linspace(-min(gap - .3, 3.), 5, 30), np.linspace(5.5, 16, 12)]; return tuple(X / 1e3), tuple(float(push(gap + float(x), layers)) for x in X)
def water_holds(drop): return drop * 9810 * math.pi * .040 ** 2                                  # N on the shut disc of 80 mm. Nothing flows, so nothing is lost: the full drop counts
def demagnetizing(gap, layers=1):
    """Field in kA/m that works against the magnetization of ring and disc, highest value and mean over 20 points. N42 holds 955 kA/m or more at 20 C, about 0.6 % less for every degree [maker's data]."""
    k = np.linspace(1e-2, 8000., 80001); side = lambda a, r, z: math.copysign(1, z) * BR / 2 / MU0 * a * np.trapezoid(j1(k * a) * j0(k * r) * np.exp(-k * abs(z)), k)
    f = lambda r, z: sum(s * (side(a / 1e3, r / 1e3, z / 1e3) - side(a / 1e3, r / 1e3, (z + t) / 1e3) + side(a / 1e3, r / 1e3, (z - gap) / 1e3) - side(a / 1e3, r / 1e3, (z - gap - t) / 1e3)) for a, t, s in parts(layers))
    d = [f(r, z) for r in (0., 3., 6., 9., 9.7) for z in (-.2, -1., -2.5 * layers, -5 * layers + .2)]; g = [-f(r, z) for r in (11.8, 13., 16., 19., 19.7) for z in (-.2, -1., -3. * layers, -6 * layers + .2)]
    return dict(disc=[round(max(d) / 1e3), round(float(np.mean(d)) / 1e3)], ring=[round(max(g) / 1e3), round(float(np.mean(g)) / 1e3)])
