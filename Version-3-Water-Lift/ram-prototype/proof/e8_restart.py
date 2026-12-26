"""Experiment 8: does the starter magnet restart the ram without electricity? A second, own check of studies/autopilot.py.   [CALC] and [SIM]
1. Force between the two magnet sets with charged discs and Bessel functions, no magnet library (starter.py). 2. Restart from standstill in the ram model of this project, all four valves shut, all unknown values at random. The full drop presses on the shut valves, because nothing flows and so nothing is lost at screen and inlet. 3. Three tests that must fail: no magnet, a magnet that is too far away, a disc that was glued in the wrong way round. 4. Can heat or the other set weaken the magnets for good?
The outlet is held at a steady pressure here. Filling an empty air vessel step by step is in studies/autopilot.py only. What the ram gives with the magnet: e5_module.py. Writes e8_restart.json, about 60 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_ + "/../studies", H_]
from e5_module import ram, valves, TABLE, DV, PIPE, SEAT, LIFT
from starter import SETTING, push, table, water_holds, demagnetizing
def one(a):
    H, up, layers, seed, level, h, heavy = a; U = np.random.default_rng(seed + 1).uniform; m, weight, mag = valves(7, layers)
    x = ram(PIPE[H], .0968, .0066, 3.2e9 * U(.8, 1.2), H * level, h, 4, .080, .063, .015 * U(.93, 1.07), m + heavy, weight=weight + 9.81 * heavy, magnet=4 * mag, k0=U(0., .5), f=U(.015, .02), k_in=U(.2, .5), n=60, seat=SEAT, low=-3., g0=U(.0035, .006), table=TABLE, dv=DV, spread=U(-.1, .1), T=16., start=0, starter=up); return x["beats_min"] > 5 and x["delivered_l_s"] > .02, x["beats_min"], x["peak_m"] * .0981
def case(ex, name, H, gap=None, layers=None, level=1., h=LIFT, heavy=0., disc=-1, magnet=True, n=20):
    g, l = SETTING[H]; gap = gap or g; layers = layers or l; X = table(gap, layers)[0]; up = (X, tuple(float(push(gap + 1e3 * x, layers, disc)) for x in X)) if magnet else None
    q = np.array(list(ex.map(one, [(H, up, layers, s, level, h, heavy) for s in range(n)], chunksize=3)), float); ok = q[:, 0] > 0; F = push(gap, layers, disc) if magnet else 0.; W = water_holds(H * level)
    r = dict(case=name, drop_m=H, gap_mm=gap if magnet else None, layers=layers if magnet else 0, push_on_the_shut_valve_n=round(F, 1), push_on_the_open_valve_n=round(push(gap + 15., layers, disc), 1) if magnet else 0., water_holds_it_with_n=round(W, 1), pushes_times_as_hard=round(F / W, 2), starts=f"{int(ok.sum())} of {n}", beats_min=round(float(np.median(q[ok, 1])), 1) if ok.any() else 0., highest_bar=round(float(np.percentile(q[ok, 2], 95)), 2) if ok.any() else 0.); print(r); return r
if __name__ == "__main__":
    S = json.load(open(H_ + "/../studies/autopilot.json"))["by_hand"]; F = {g: round(push(float(g)), 1) for g in ("2.0", "4.5", "6.0")}; print("push N, here", F, "study", {g: S["starter_n_by_gap_mm"][g] for g in F}); assert all(abs(F[g] / S["starter_n_by_gap_mm"][g] - 1) < .02 for g in F)
    with ProcessPoolExecutor(4) as ex:
        R = [case(ex, "no magnet, must fail", 2., magnet=False), case(ex, "magnet 2 mm too far away, must fail", 2., 6.5), case(ex, "both discs glued in the wrong way round, must fail", 2., disc=1)]
        R += [case(ex, "as built", h) for h in SETTING] + [case(ex, "pond 15 % lower", 2., level=.85), case(ex, "gap 0.5 mm smaller", 2., 4.), case(ex, "gap 0.5 mm larger", 2., 5.), case(ex, "gap 0.5 mm smaller", 4., 3.1), case(ex, "gap 0.5 mm larger", 4., 4.1), case(ex, "all four valves 60 g heavier", 2., heavy=.06), case(ex, "air vessel almost empty: 0.25 bar behind the ram", 2., h=2.5)]
    N = [dict(drop_m=h, gap_mm=g, layers=l, **{f"field_ka_m_highest_and_mean_{t}": demagnetizing(x, l) for t, x in (("valve_shut", g), ("rubber_squeezed_by_2_mm", g - 2.), ("valve_open", g + 15.))}) for h, (g, l) in SETTING.items()]; [print(n) for n in N]
    json.dump(dict(evidence="[CALC] and [SIM]", push_n=dict(here_with_charged_discs=F, studies_autopilot={g: S["starter_n_by_gap_mm"][g] for g in F}, disc_wrong_way_round_at_4_5_mm=round(push(4.5, 1, 1), 1)), restart_from_standstill=R, field_against_the_magnets=N, magnets_hold_ka_m=dict(N42_at_20_c=955, N42_at_60_c=round(955 * (1 - .006 * 40)), N42H_at_60_c=round(1353 * (1 - .006 * 40)), note="lowest values of the grades and usual loss of 0.6 % for every degree, from data sheets of makers; at the edges only, so a small part of the push would be lost, once")), open(H_ + "/e8_restart.json", "w"), indent=1)
