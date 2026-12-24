"""Demagnetization margin of the D25x7 N42 magnets.   [SIM] field, datasheet-class coercivity.
Inside a rigid magnet H = (B - Br)/mu0 along the magnetization axis. Irreversible loss starts when |H| nears Hci(T)."""
import os, sys, json, math
os.environ.setdefault("OMP_NUM_THREADS", "4")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../03-Engineering"), os.path.join(HERE, "../04-Calculations")]
import numpy as np
from make_params import geom
from afpm_core import b_field, build, MU0
from dataclasses import replace
g = geom(); m = build(g); EM = json.load(open(os.path.join(HERE, "em_sim.json")))
r = np.linspace(0, 12.2, 14); a = np.linspace(0, np.pi, 13); z = np.linspace(.2, 6.8, 9); R, A, Z = np.meshgrid(r, a, z, indexing="ij")
pts = np.c_[(78 + R * np.cos(A)).ravel(), (R * np.sin(A)).ravel(), Z.ravel()]
def Hmax(gg): B = b_field(gg, pts)[:, 2]; H = (gg.Br - B) / MU0; return H.max() / 1e3, np.percentile(H, 95) / 1e3, H.mean() / 1e3
full = Hmax(g); single = Hmax(replace(g, two_magnet_rotors=False, clear=60.))     # one rotor alone on the bench, no opposite rotor
# armature reaction: worst case all ampere-turns of a coil act across the gap plus magnets; phase short circuit at runaway
w = 1730 * math.pi / 30; Rb, L = m.R(60), EM["inductance"]["L_sync_phase_uH"] * 1e-6; Isc = m.ke_ph_pk * w / math.hypot(Rb, 8 * w * L)
Harm = Isc * m.coil["turns"] / ((g.gap_mm + 2 * g.mag_h) * 1e-3) / 1e3
HCI20, BETA = 955., -.0060                                                          # N42: Hci >= 955 kA/m (12 kOe) at 20 C; temperature coefficient about -0.6 %/K
out = dict(evidence="[SIM] field / class data for Hci", H_kA_m=dict(assembled_max=full[0], assembled_p95=full[1], assembled_mean=full[2], single_rotor_on_bench_max=single[0], single_rotor_mean=single[2]),
           short_circuit_peak_A_at_1730rpm=Isc, armature_H_upper_bound_kA_m=Harm, margin={})
for T in (20, 40, 60, 70, 80):
    hci = HCI20 * (1 + BETA * (T - 20)); out["margin"][f"{T}C"] = dict(Hci_min_kA_m=hci, ratio_assembled=hci / full[0], ratio_assembled_p95=hci / full[1], ratio_with_short_circuit=hci / (full[0] + Harm), ratio_single_rotor_bench=hci / single[0])
rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else (float(f"{o:.4g}") if isinstance(o, float) else o)
json.dump(rd(out), open(os.path.join(HERE, "demag_check.json"), "w"), indent=1); print(json.dumps(rd(out), indent=1))
