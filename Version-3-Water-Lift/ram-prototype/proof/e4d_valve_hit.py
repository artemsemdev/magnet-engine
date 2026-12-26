"""Experiment 4d: what does one hit do to the valve? A second, own calculation beside studies/long_life.py.   [CALC]
Three masses in a row, step by step in time: the disc with its water, the middle of the disc with the rod and what hangs on it, the knob with its magnet. Between them: rubber on the seat (stiffer the more it is squeezed), the bending disc, the rod.
The hit comes from the ram model: both assumptions about the closing disc, the hit that only 1 case in 20 exceeds. Valve 1 with the starter magnet shuts last and takes the hard hit; without the upper magnets, in the first tests, valves 2 to 4 take it. Masses from the CAD model. Checked with the exact solution of one mass on one spring.
Then: what the same hit does to the printed knob and cup and to the glue of the magnets, and if bar and posts can carry the push. Writes e4d_valve_hit.json, about 15 s."""
import json, math, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); PI = math.pi; sys.dont_write_bytecode = True; sys.path.insert(0, H)
from starter import SETTING, push
@njit(cache=False)
def hit(m, v, kr, t, cd, kd, ks, loss, soft):
    """m: 3 masses, kg. v: speed at the seat, m/s. kr: rubber, N/m, t: its thickness, m. kd: disc bending. ks: rod between disc and knob. loss: share of the energy that rubber eats. soft=0: rubber as a straight spring. Returns the highest force on rubber, below the disc and in the rod below the knob, and the deepest squeeze."""
    dt = 2e-8; x = np.zeros(3); u = np.full(3, v); F = np.zeros(3); deep = 0.
    for _ in range(int(4e-3 / dt)):
        s = max(x[0], 0.); f = kr * s / (1 - s / t) ** (.8 * soft) * (1. if u[0] > 0 else 1 - loss); g = kd * (x[1] - x[0]) + cd * (u[1] - u[0]); h = ks * (x[2] - x[1])
        u[0] += (g - f) / m[0] * dt; u[1] += (h - g) / m[1] * dt; u[2] -= h / m[2] * dt; x += u * dt; F = np.maximum(F, np.array([f, g, h])); deep = max(deep, s)
        if x[0] < 0: break
    return F[0], F[1], F[2], deep
def rubber(ri, ro, t, hard=1.5):
    """Ring of rubber, 65 Shore: E = 4.5 MPa (formula of Gent), stiffer because the ring cannot bulge, 1.5 times stiffer for fast hits (ESTIMATE). N/m"""
    s = (ro - ri) / (2 * t); return 4.5e6 * hard * (1 + 2 * s * s) * PI * (ro * ro - ri * ri) * 1e-6 / (t * 1e-3)
A8 = 36.6                                                                                     # mm2, stress area of M8
def valve(name, disc, t_rub, t_disc, tube, masses, energy, moving, long):
    """tube: mm2 of the tube that is clamped with the rod from end to end, 0 = the clamp holds rubber, so the thread carries everything. masses: rod with tubes and washers; knob with magnet. long: rod between disc and knob, mm."""
    v = math.sqrt(2 * energy / moving); m = np.array([moving - sum(masses), *masses]); kr = rubber(31.5, disc, t_rub); kd = 16 * PI * 3000e6 * (t_disc * 1e-3) ** 3 / (12 * (1 - .35 ** 2)) / .0345 ** 2 * 1.35 / 3.35; area = A8 + tube; ks = 193e9 * area * 1e-6 / (long * 1e-3)
    F, low, up, deep = hit(m, v, kr, t_rub * 1e-3, .1 * math.sqrt(kd * m[1]), kd, ks, .4, 1.)
    return dict(valve=name, energy_j=round(energy, 2), speed_m_s=round(v, 2), force_on_rubber_n=round(F), pressure_in_rubber_mpa=round(F / (PI * (disc ** 2 - 31.5 ** 2)), 2), squeeze_pct=round(100 * deep / t_rub / 1e-3), pull_below_the_disc_n=round(low), pull_on_what_sits_on_top_n=round(up), kg_on_top=round(masses[1], 3), rod_swing_mpa=round(low / area, 1))
def beats(s): return 2e6 * (50 / s) ** 3 if s > 36.8 else 5e6 * (36.8 / s) ** 5 if s > 20.2 else math.inf      # Eurocode 3, class 50: rod in tension, mean curve minus 2 standard deviations
if __name__ == "__main__":
    a = hit(np.array([.39, 1e-9, 1e-9]), 3., 4e6, .005, 0., 0., 0., 0., 0.); exact = 3. * math.sqrt(4e6 * .39); print("one mass, one spring:", round(a[0]), "N, exact", round(exact), "N"); assert abs(a[0] / exact - 1) < .01
    W = json.load(open(H + "/../cad/verification.json"))["of it, g"]; D = json.load(open(H + "/e5_module.json")); mid, knob, soft = W["rod_tubes_washers_nuts"] / 1e3, W["knob_with_magnet_and_nuts"] / 1e3, W["disc_and_rubber"] / 1e3; moving = mid + knob + soft + 8 / 3 * 1000 * .040 ** 3; R = []
    for e, w in ((3.77, "discs only sweep"), (2.72, "discs also push water")): R.append(dict(assumption=w, drop_m=2., **valve("first design: M8 alone, disc 75 x 10, 5 mm of rubber", 37.5, 5., 10., 0., (.105, .060), e, .393, 110.)))
    built = lambda name, on_top, energy: valve(name, 40., 10., 12., PI * (49 - 25), (mid, on_top), energy, moving + on_top - knob, 160.)
    for w, k in (("discs only sweep", "drops"), ("discs also push water", "second_model_of_the_disc")):
        for q in D[k]: cup = W["valve_1_cup_with_magnets" if SETTING[q["drop_m"]][1] == 1 else "valve_1_cup_with_two_layers"] / 1e3; R += [dict(assumption=w, drop_m=q["drop_m"], **built("valve 1 with the starter magnet", cup, q["hit_valve_1_j"])), dict(assumption=w, drop_m=q["drop_m"], **built("valves 2 to 4", knob, q["hit_valves_2_to_4_j"]))]
    for q in D["drops_without_the_bar"]: R.append(dict(assumption="discs only sweep, test without the upper magnets", drop_m=q["drop_m"], **built("valves 2 to 4", knob, q["hit_valves_2_to_4_j"])))
    for r in R: b = beats(r["rod_swing_mpa"]); r["million_beats_by_the_design_curve"] = "endless" if b == math.inf else round(b / 1e6, 2); r["million_beats_with_the_usual_factor_1_35"] = "endless" if beats(1.35 * r["rod_swing_mpa"]) == math.inf else round(beats(1.35 * r["rod_swing_mpa"]) / 1e6, 1); print(r)
    need = 1.35 * max(r["pull_below_the_disc_n"] for r in R[2:])
    T = []; row = lambda what, value, unit, limit, why: (T.append(dict(what=what, value=round(value, 2), unit=unit, limit=limit, times_safe=round(limit / value, 1), where_the_limit_comes_from=why)), print(T[-1]))[0]; wide = lambda a, b: PI / 4 * (a * a - b * b); ASA = "printed ASA, 100 % infill, ESTIMATE"; EPOXY = "epoxy on roughened ASA and nickel, ESTIMATE"; ROD = "Eurocode 3, class 50, endless"
    k = max((r for r in R if r["valve"] == "valves 2 to 4"), key=lambda r: r["pull_on_what_sits_on_top_n"]); row("knob against the washer 24 x 2 below its lock nut, pressure", k["pull_on_what_sits_on_top_n"] * (W["printed_knob"] + W["one_knob_magnet"]) / W["knob_with_magnet_and_nuts"] / wide(24, 8.6), "MPa", 8., ASA)
    for n in (1, 2):
        c = max((r for r in R if "starter" in r["valve"] and SETTING[r["drop_m"]][1] == n), key=lambda r: r["pull_on_what_sits_on_top_n"]); g = c["pull_on_what_sits_on_top_n"] / c["kg_on_top"] / 1e3; mag = n * (W["one_starter_ring"] + W["one_starter_disc"]); body = W["printed_cup" if n == 1 else "printed_cup_two_layers"]; name = "one layer" if n == 1 else "two layers"      # N for every gram on top
        row(f"cup, {name}: its floor against the flange nut, pressure, the push of the magnets not counted", g * (mag + body) / wide(17.8, 8.6), "MPa", 8., ASA); row(f"cup, {name}: plastic beside the slot, pull between the printed layers", g * (mag + body) / (PI * 23 ** 2 - 18.4 * 23 - PI / 2 * 9.2 ** 2), "MPa", 3., ASA + ", across the layers"); row(f"cup, {name}: glue of the ring, if nothing else holds it", g * n * W["one_starter_ring"] / (wide(40, 23) + PI * 63 * 6 * n), "MPa", 1.5, EPOXY)
    for h, (gap, n) in SETTING.items():
        F = push(gap - 2., n); row(f"posts M16, {h:g} m of drop: bending, because the bar stands 15 mm beside valve 1, highest push {F:.0f} N", F / 2 * 15.02 / (PI * 13.55 ** 3 / 32) + F / 2 / 157, "MPa", 20.2, ROD); row(f"bar 80 x 12 at the hole, {h:g} m of drop", 2 * F * 313.8 / 4 / ((80 - 9) * 144 / 6), "MPa", 55., "aluminum 6060, class 90 of Eurocode 9 brought to 100 million beats; edge of the hole counted twice"); row(f"rod M8 of the upper cup, {h:g} m of drop", F / A8, "MPa", 20.2, ROD)
    json.dump(dict(evidence="[CALC]", check_one_mass_n=dict(calculated=round(a[0]), exact=round(exact)), moving_mass_with_water_kg=round(moving, 3), rod_must_be_tightened_to_at_least_n=round(need), torque_that_gives_it_nm=round(need * .2 * .008, 1), pull_of_8_nm_n=5000, hits=R, printed_parts_glue_and_frame=T), open(H + "/e4d_valve_hit.json", "w"), indent=1); print("moving with water", round(moving, 3), "kg, preload needed", round(need), "N =", round(need * .2 * .008, 1), "Nm")
