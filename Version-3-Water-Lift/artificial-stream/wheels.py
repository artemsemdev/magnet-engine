"""Wheels on the way down that drive pumps, so that the water comes back up. Six ways to build the circle, each with real, very good and perfect parts.   [CALC], nothing was built
Every joule and every liter is counted. Start: 100 L in the pond, 4 m above the rams. Asked: how many liters are in the pond again after one round, when ALL the energy goes into the pumps and nothing into the battery? More than 100 would be a machine that runs.   Writes wheels.json, about 1 s."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; os.chdir(H)
G, POND, TANK = 9.81, 4., 9.8; D = {d["drop_m"]: d for d in json.load(open(H + "/../ram-prototype/proof/e5_module.json"))["drops"]}[POND]
PARTS = {"real parts": dict(ram=D["delivers_l_s"][1] * TANK / D["stream_l_s"][1] / POND, wheel=.65, slow_wheel=.70, waste_wheel=.40, pump=.60, belt=.95, pipe=.95), "very good industrial parts": dict(ram=.80, wheel=.90, slow_wheel=.90, waste_wheel=.90, pump=.88, belt=.98, pipe=.99), "perfect, no losses at all": dict(ram=1., wheel=1., slow_wheel=1., waste_wheel=1., pump=1., belt=1., pipe=1.)}      # real: ram from e5, printed nozzle wheel 65 % and cross-flow wheel 40 % [MEASURED by others], wheel filled from above 70 %, small pump, belt and pipes ESTIMATE. Industrial: ESTIMATE
def one_round(p, ram=True, down="wheel to pump", waste=False, back=False, wheels=1):
    """Liters back in the pond from 100 L. down: what the lifted water drives. waste: a wheel under the waste valves, it gets the energy that the ram has not used. back: the lifted water turns the wheel only down to the pond and stays there. wheels: how many wheels share the height."""
    joule = 100 * G * POND; up = 100 * p["ram"] * POND / TANK if ram else 0.; out = 100 - up; low = out; home = 0.; work = 0.
    if ram:
        fall = TANK - POND if back else TANK
        for _ in range(wheels): work += up * G * fall / wheels * p["pipe"] * p["wheel"]          # each wheel gets its share of the height, the sum is the same
        if back: home = up
        else: low += up
        if waste: work += min(joule - up * G * TANK, joule * .06 if p["ram"] < 1 else 0.) * p["waste_wheel"]      # water leaves the valves with 6 % of the energy, as in ram_and_wheel.md for 2 m of drop
    else: work = joule * p["pipe"] * p["slow_wheel"]
    lifted = min(work * p["belt"] * p["pump"] * p["pipe"] / (G * POND), low + 1e-9); return round(home + lifted, 1)
WAYS = [("Rams only, lifted water runs back into the pond", None), ("No ram: wheel at 4 m drives a pump", dict(ram=False)), ("Rams, wheel at the bottom drives a pump", {}), ("Rams, wheel at the pond drives a pump", dict(back=True)), ("The same with 5 wheels one below the other", dict(back=True, wheels=5)), ("The same with a wheel under the waste valves", dict(back=True, wheels=5, waste=True))]
R = []
for name, kw in WAYS:
    row = dict(way=name)
    for k, p in PARTS.items(): row[k] = round(100 * p["ram"] * POND / TANK, 1) if kw is None else one_round(p, **kw)
    R.append(row); print(row)
top = max(r[k] for r in R for k in PARTS); print("most liters of 100 that ever come back:", top)
json.dump(dict(evidence="[CALC], nothing was built", start_l=100, parts=PARTS, liters_back_after_one_round=R, most=top, needed="more than 100, and that only to keep it running. The battery has got nothing yet"), open("wheels.json", "w"), indent=1)
