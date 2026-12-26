"""Experiment 3: how hard does one small magnet hold the steel washer on the rod, and how fast does the force fade when the disc moves?   [SIM]
The steel is replaced by the mirror image of the magnet (exact for a thick, wide plate). A washer of 24 x 2 mm is smaller: the share it catches is estimated from the field that goes through its area. Writes e3_magnet.json, about 5 s."""
import json, math, os
import numpy as np, magpylib as mp
H = os.path.dirname(os.path.abspath(__file__)); MU0 = 4e-7 * math.pi
def pull(D, T, Br, gap, washer=24.):
    """Force in N on a steel plate `gap` mm in front of a magnet D x T: pressure B²/2mu0 on the plate, the plate doubles the normal field and kills the field along its surface."""
    m = mp.magnet.Cylinder(polarization=(0, 0, Br), dimension=(D / 1e3, T / 1e3)); r = np.linspace(0, .08, 800); p = np.c_[r, 0 * r, 0 * r + (T / 2 + gap) / 1e3]; bz = 2 * m.getB(p)[:, 2]; f = bz ** 2 / (2 * MU0) * 2 * math.pi * r
    return float(np.trapezoid(f, r)), float(np.trapezoid(np.where(r <= washer / 2e3, f, 0), r))
gaps = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40]; out = {}
print("gap mm      ", *(f"{g:6d}" for g in gaps))
for name, D, T, Br in (("15 x 5 N42", 15, 5, 1.29), ("20 x 5 N42", 20, 5, 1.29), ("25 x 7 N42", 25, 7, 1.29)):
    F = [pull(D, T, Br, g) for g in gaps]; out[name] = dict(gap_mm=gaps, wide_plate_n=[round(a, 2) for a, _ in F], washer_24_n=[round(b, 2) for _, b in F]); print(f"{name:12s}", *(f"{b:6.2f}" for _, b in F), " washer 24 mm"); print(" " * 12, *(f"{a:6.2f}" for a, _ in F), " wide plate")
# shape used by the ram model: F0 / (1 + s / g0)^2, s = way of the disc
from scipy.optimize import curve_fit
fit = {}
for name, D, T in (("20 x 5 N42", 20, 5), ("25 x 7 N42", 25, 7)):
    for g in (4., 6., 8., 10., 12.):
        s = np.linspace(0, 25, 26); F = np.array([pull(D, T, 1.29, g + x)[1] for x in s]); g0 = curve_fit(lambda x, a: F[0] / (1 + x / a) ** 2, s, F, p0=[8.])[0][0]; fit[f"{name}, gap {g:.0f} mm"] = dict(hold_n=round(float(F[0]), 2), g0_mm=round(float(g0), 1), left_after_25_mm_pct=round(100 * float(F[-1] / F[0]), 1)); print(name, g, fit[f"{name}, gap {g:.0f} mm"])
# check against data sheets: a 20 x 5 N42 magnet on thick steel holds about 6.4 kg = 63 N (typical shop value)
print("20 x 5 on steel, gap 0.1 mm:", round(pull(20, 5, 1.29, .1)[0], 1), "N"); 
# the magnet of the prototype: a ring 27 / 16 x 5 N42 around the rod, pulling on a washer M14, 28 / 15
def ring_pull(gap, Do=27., Di=16., T=5., Br=1.29, ro=14., ri=7.5):
    m = mp.magnet.CylinderSegment(polarization=(0, 0, Br), dimension=(Di / 2e3, Do / 2e3, T / 1e3, 0, 360)); r = np.linspace(1e-5, .06, 900); b = 2 * m.getB(np.c_[r, 0 * r, 0 * r + (T / 2 + gap) / 1e3])[:, 2]
    return float(np.trapezoid(np.where((r <= ro / 1e3) & (r >= ri / 1e3), b ** 2 / (2 * MU0) * 2 * math.pi * r, 0), r))
RG = [5, 6, 7, 8, 9, 10, 12, 15, 20]; ring = dict(magnet="ring NdFeB 27 / 16 x 5 mm, N42", washer="M14, 28 / 15 mm", gap_mm=RG, pull_n=[round(ring_pull(g), 2) for g in RG]); print("ring of the prototype", ring)
json.dump(dict(evidence="[SIM]", force=out, for_the_ram_model=fit, prototype=ring), open(H + "/e3_magnet.json", "w"), indent=1)
