"""New ideas that sound great: what do they give at 100 W?   [CALC] from published numbers, sources in README.md. Writes too_weak.json, below 1 s."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); G = 9.81; YEAR = 8760 * 3600
OURS = 100 / (18.9 * G * 2.); W = []                                       # reference machine: 100 W to the battery from 18.9 L/s and 2 m
def add(name, given, needed, limit, note): W.append(dict(idea=name, published=given, for_100_w=needed, best_case=limit, note=note)); print(f"{name}\n   published: {given}\n   for 100 W: {needed}\n   best case: {limit}\n   {note}")

# 1. Plug flow in thin tubes, 2025: 440 microwatt per tube of 32 cm at 80 mL a minute, measured
p, q, h = 440e-6, 80e-6 / 60, .32; eta = p / (1000 * q * G * h); assert abs(eta - .104) < .003                # the paper states 10.4 %
n = 100 / p; stages = 2. / h; q2 = 100 / (1000 * G * 2. * eta)
add("Water plugs falling in thin tubes", "440 microwatt per tube, 10.4 % of the fall energy, measured", f"{n:,.0f} tubes; with 2 m of drop used completely {q2 * 1000:.0f} L/s", f"{eta:.1%} against {OURS:.0%} of our machine",
    "even if every tube works as in the lab, it needs 2.6 times as much water, before the electronics that turn high voltage into battery current")

# 2. Electricity from rain drops: the motion energy of the rain is the limit, whatever the material
rain, v = 800., 9.; e = .5 * rain * v ** 2 / 3.6e6                         # kg per m2 and year, m/s of large drops
add("Films that make electricity from rain drops", "216 microwatt at most per device, measured, news release", f"{100 / 216e-6:,.0f} devices, only while it rains", f"{e * 1000:.0f} Wh per m2 and year if nothing is lost",
    f"a roof of 100 m2 gives at most {100 * e:.1f} kWh a year; one solar module of 2 m2 gives about 400")

# 3. Evaporation generators, control test with gold electrodes
pw = 25e-3 * 12e-9 / 4
add("Electricity from evaporating water", "about 25 mV and 12 nA with gold electrodes, measured", f"{100 / pw:.0e} devices", f"{pw * 1e9:.2f} nanowatt per device", "much of the power reported elsewhere comes from electrodes that corrode, as in a battery")

# 4. Venturi turbine: 80 % of the water sucks 20 % of it through a small turbine with three times the drop
target = .20 * 3; best = target * .77 * .85
add("Venturi that turns 2 m into 6 m", "60 % is the target of the developer, before the turbine, not measured", f"{100 / (1000 * G * 2. * best) * 1000:.0f} L/s with a very good small turbine of 77 %", f"{best:.0%} to the battery, wheel {OURS:.0%}", "it could beat our wheel on paper, but the test model was 8 m long and made for more than 10 kW")

# 5. Generator with a magnetic gear inside, in place of belt and generator
add("Magnetic gear in place of the belt", "62 % at best, measured", f"{100 / .62:.0f} W on the wheel shaft", f"62 % against {.95 * 100 / 117.4:.0%} for belt and generator", "saves the belt, loses a quarter of the power")

# 6. Vortex turbine
add("Vortex in a round basin", "9.8 to 25.4 %, thesis 2024, search result only; 69 % claimed in 2025", f"{100 / (1000 * G * 2. * .254 * .81) * 1000:.0f} L/s at 25.4 %", f"{.254 * .81:.0%} to the battery against {OURS:.0%}", "turns slowly and needs a concrete basin")
json.dump(dict(evidence="[CALC]", reference_water_to_battery=round(OURS, 3), ideas=W), open(H + "/too_weak.json", "w"), indent=1)
