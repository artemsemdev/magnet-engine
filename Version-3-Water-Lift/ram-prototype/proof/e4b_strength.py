"""Experiment 4b: strength of the whole module with formulas and with the results of e4_lid.py and e4c_block.py.   [CALC]
Pressures from e5_module.json, always the worst of all drops and of both models of the closing disc: normal work, the first tests without the upper magnets with every setting of the knobs, the mistake of setting the magnets alike, and a shut outlet. The safety valve opens at 1.3 bar; 1.5 bar behind the ram are assumed when all the water goes through it. Writes e4b_strength.json."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); get = lambda p: json.load(open(os.path.join(H, p)))
D, V = get("e5_module.json"), get("../cad/verification.json"); L = {q["thickness_mm"]: q for q in get("e4_lid.json")["lids"]}[15.]; B = get("e4c_block.json")["shapes"][1]
bar = lambda m: m * .0981
top = lambda R, k=1: bar(max(q["peak_m"][k] for q in R)); work_ = D["drops"] + D["second_model_of_the_disc"]; usual, peak = top(work_, 0), top(work_); equal = top([*D["worst_case_magnets_alike"].values(), *D["second_model_worst_case"].values()]); test = top(D["tests_without_the_bar"] + D["drops_without_the_bar"]); blocked = top([q for q in D["outlet_shut"] + D["pressure"] if q["pressure_m"] == 15.]); old = top([q for q in D["outlet_shut"] if q["pressure_m"] == 25.5]); stall = top(D["outlet_shut"]); push = bar(9.8)
beats = max(q["beats_min"] for q in D["knob"] + D["drops"]) * 525600; work = D["knob"][-1]["beats_min"] * 525600; R = {}
def row(name, value, unit, limit, why):
    R[name] = dict(value=round(value, 2), unit=unit, limit=round(limit, 2), times_safe=round(limit / value, 1), where_the_limit_comes_from=why); print(f"{name:66s} {value:8.2f} {unit:4s} limit {limit:8.2f} {limit / value:6.1f} x")
print(f"usual peak {usual:.2f} bar, worst peak {peak:.2f} bar, first tests {test:.2f} bar, magnets alike {equal:.2f} bar, outlet shut with safety valve {blocked:.2f} bar, with one of 2.5 bar {old:.2f} bar, without it {stall:.2f} bar; {work / 1e6:.0f} million beats a year")
row("Lid 15 mm, every beat at its worst", L["stress_mpa_per_bar"] * peak, "MPa", 50., "Steel with cut edges, class 125, endless life at 50 MPa (Eurocode 3), which asks for 1.35 x or more. Only without rust: keep the paint whole")
row("Lid 15 mm, at the bolts", L["stress_at_bolts_mpa_per_bar"] * peak, "MPa", 100., "Pressed zone under the washers, ESTIMATE")
row("Lid 15 mm, outlet shut, safety valve stuck", L["stress_mpa_per_bar"] * stall, "MPa", 235., "Yield strength of S235")
row("Rod M16 of the lid, swing of every beat", L["bolt_n_per_bar"] * peak / 157., "MPa", 20.2, "Endless life of a bolt in tension (Eurocode 3, class 50), which asks for 1.35 x or more. The rubber under the lid is soft, so the rod feels the whole swing")
ring = lambda p, d, t: p * .1 * (d - t) / 2 / t
row("Drive pipe, swing from 3 m of suction to the worst peak", ring(peak + .3, 110, 6.6), "MPa", ring(16 * .38, 110, 6.6), "PIPA POP101: 0.38 x PN 16, published up to 10 million beats. Why it should hold for more: studies/long_life.md")
row("Drive pipe, outlet shut, safety valve stuck", ring(stall, 110, 6.6), "MPa", ring(16., 110, 6.6), "Nominal pressure 16 bar")
row("Air vessel, steel 193.7 x 6.3, safety valve stuck", ring(stall, 193.7, 6.3), "MPa", 235. / 1.5, "Yield strength of S235 / 1.5")
row("Rod M12 of the vessel, safety valve open", blocked * .1 * math.pi / 4 * 200 ** 2 / 4 / 84.3, "MPa", 210., "Yield strength of A2-70 is 450 MPa, 0.47 of it used")
row("Rod M12 of the vessel, swing if its nuts come loose", (peak - push) * .1 * math.pi / 4 * 190.2 ** 2 / 4 / 84.3, "MPa", 20.2, "Class 50 as for M16. The push from the riser lifts the delivery plate. With tight nuts the wide rubber below takes most of it")
disc = 3 * (3 + .35) * peak * .1 * 34.5 ** 2 / (8 * 12 ** 2)
row("Valve disc, POM 12 mm", disc, "MPa", 20., "Bending of POM without end, ESTIMATE. The hit itself: studies/long_life.md, 13 to 18 of 27 MPa")
row("Valve disc, printed in PETG", disc, "MPa", 6., "Printed PETG, ESTIMATE: only for the test")
row("Rubber on the edge of the hole", peak * .1 * 80 ** 2 / (80 ** 2 - 63 ** 2), "MPa", 2., "Usual limit for rubber seals, ESTIMATE")
s = B["highest_mpa_per_bar"]; why = "40 % of the tensile strength 3.2 MPa of C35/45, ESTIMATE: no test of concrete in tension has gone as far as our number of beats"
row("Concrete, highest tension, usual peak", s * usual, "MPa", 1.28, why)
row("Concrete, highest tension, worst peak", s * peak, "MPa", 1.28, why)
row("Concrete, first tests, worst setting of the knobs", s * test, "MPa", 1.28, why + ". Below 1 is allowed for hours, not for years")
row("Concrete, outlet shut, safety valve open", s * blocked, "MPa", 2.2, "Strength that 95 of 100 samples of C35/45 reach (Eurocode 2, 0.7 x 3.2 MPa): for a short time, not for years")
row("Concrete, outlet shut, safety valve stuck", s * stall, "MPa", 2.2, "As above. Below 1: it cracks, then the steel carries")
bars = 13 * math.pi / 4 * 8 ** 2; row("Reinforcing steel if the concrete is cracked right through", B["split_force_n_per_bar"] * peak / bars, "MPa", 72., "Steel B500, swing at 430 million beats: 162.5 MPa x (1 / 430)^(1/9) / 1.15 (Eurocode 2)")
force = peak * 1e5 * math.pi / 4 * .0968 ** 2; plates = 14.4 + 6 + 6 + 18; friction = .5 * (V["block, kg"] + plates) * 9.81
row("Reinforcing steel, concrete cracked, safety valve stuck", B["split_force_n_per_bar"] * stall / bars, "MPa", 435., "Yield strength of B500 / 1.15")
row("Push along the pipe against friction and stakes", force, "N", friction + 2500., "Friction 0.5 x weight, plus 2,500 N from stakes or firm soil, ESTIMATE")
hit = max(q["hit_j"] for q in D["knob"]); print(f"friction alone {friction:.0f} N, push {force:.0f} N; hit of one disc at most {hit} J")
json.dump(dict(evidence="[CALC]", usual_peak_bar=round(usual, 2), worst_peak_bar=round(peak, 2), first_tests_worst_peak_bar=round(test, 2), magnets_alike_bar=round(equal, 2), first_plan_four_equal_valves_bar=round(top(D["first_plan_four_equal_valves"]), 2), outlet_shut_with_safety_valve_bar=round(blocked, 2), outlet_shut_with_a_valve_of_2_5_bar_bar=round(old, 2), outlet_shut_without_safety_valve_bar=round(stall, 2), million_beats_a_year=round(work / 1e6), most_million_beats_a_year=round(beats / 1e6), hit_of_one_disc_j=hit, note_hit="About half of it is water. So the life of the rubber is unknown: test it", friction_alone_n=round(friction), checks=R), open(os.path.join(H, "e4b_strength.json"), "w"), indent=1)
