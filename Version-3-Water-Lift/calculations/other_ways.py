"""All other ways to bring water up, each with one line of physics. What would it give at the generator of version 1, and how large would it have to be for 100 W?   [CALC]
Inputs marked ESTIMATE are generous on purpose: if a way fails even with them, it fails. Writes other_ways.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); G, DROP, WIRE, YEAR = 9.81, 11., 100 / (2.2 * 9.81 * 11.), 8766.
WH_M3 = G * DROP * 1000 / 3600                       # energy of one cubic meter at 11 m, Wh
R = []
def add(key, name, watt_hydro, unit, per_100w, why): R.append(dict(key=key, name=name, electric_w=watt_hydro * WIRE, kwh_a=watt_hydro * WIRE * YEAR / 1000, unit=unit, for_100_w=per_100w, why=why))
def per_year(kwh): return kwh * 1000 / YEAR          # kWh a year -> W

# rain: Germany about 790 mm a year, 90 % of it caught
v = 100 * .79 * .9; w = per_year(v * G * 6 / 3600); add("rain", "Rain from a roof of 100 m2, gutter 6 m high", w, "roof", f"{100 / (w * WIRE):,.0f} roofs", f"{v:.0f} m3 a year")
# water pipe: 4 people, 125 L a day, 4 bar all used
v = 4 * .125 * 365.25; w = per_year(v * G * 40 / 3600); add("tap", "Pressure of the drinking water pipe, 4 people", w, "house", f"{100 / (w * WIRE):,.0f} houses", f"{v:.0f} m3 a year at 4 bar; the city's pumps pay for it")
# waste water from the upper floor
w = per_year(4 * .12 * 365.25 * G * 5 / 3600); add("waste", "Waste water of 4 people falling 5 m", w, "house", f"{100 / (w * WIRE):,.0f} houses", "the city's pumps lifted it")
# people: 75 kg, climbs 11 m, steps on a lift
w = 75 * G * DROP * 20 / 86400; add("people", "A person of 75 kg climbs 11 m twenty times a day and rides down", w, "person", f"{100 / (w * WIRE):,.0f} people", "20 climbs a day")
# day and night: 1 m3 of water warms and cools by 8 K; Carnot between half of the swing
q = 1000 * 4186 * 8.; w = q * (4 / 288.) / 86400 * .1; add("day_night", "Engine between day and night, 1 m3 of water as heat store, 8 K swing", w, "m3", f"{100 / (w * WIRE):,.0f} m3", "10 % of the Carnot limit, ESTIMATE")
# air pressure: 1 m2 piston 10 m stroke volume, changes 10 hPa in 2 days
w = 10. * 1000 * .5 * .01 / (2 * 86400.); add("barometer", "Changes of the air pressure, 10 m3 bellows, 10 hPa in 2 days", w, "bellows", f"{100 / (w * WIRE):,.0f} bellows", "half of pressure change x volume change")
# warm moist air rises in a chimney of 12 m: share g h / (cp T)
w = 100 * 1100 / YEAR * 1000 * .5 * G * 12 / (1005 * 293.); add("chimney", "Solar chimney 12 m high, 100 m2 of glass", w, "chimney", f"{100 * 100 / (w * WIRE):,.0f} m2 of glass", "a chimney turns only g x height / (heat capacity x temperature) = 0.04 % into motion")
# natural circulation of warm water in a closed ring: head = height x expansion x temperature difference
share = G * DROP * .0004 / 4186; w = 10 * 1100 / YEAR * 1000 * .5 * share; add("convection", "Warm water rises, cold water sinks, 10 m2 of solar collector", w, "collector", f"{100 * 10 / (w * WIRE):,.0f} m2", f"only {share * 1e6:.0f} millionths of the heat become motion")
# split water at the bottom, gases rise, fuel cell at the top
el = 50e3 * 3.6 * 1000 / 9.; back = .55 * .65; add("hydrogen", "Split water below, let the gas rise, burn it to water in a fuel cell at 11 m", 0., "-", "never", f"needs {el / 1e6:.0f} MJ per kg of water, the fall gives {G * DROP:.0f} J; the detour loses about 65 % of the electricity")
# water vapor from the air, caught at the top: fog, dew, moisture-absorbing gel
w = 100 * 3. * G * DROP / 86400; add("air_water", "Water caught from the air at 11 m, 100 m2 of nets or absorbing gel", w, "100 m2", f"{100 * 100 / (w * WIRE):,.0f} m2", "3 L per m2 and day, good value, ESTIMATE")
# capillary, wick, tree
heat = 2.46e6; w = 100 * 100 * G * DROP / heat; add("tree", "Wicks or an artificial tree, 100 m2, water evaporates at the top", w, "100 m2", f"{100 * 100 / (w * WIRE):,.0f} m2", "100 W/m2 of heat for evaporation, ESTIMATE; the water leaves as vapor and has to be caught again")
for k, n, why in (("own", "The generator drives its own pump", "each round gives back 20 % of the energy, see loop_sim.py"), ("capillary_loop", "Wick or thin tubes lift the water, it drips from the top", "the force that lifts the water also holds it at the top; no drop falls"), ("siphon", "Siphon, heron's fountain, float wheel, gravity wheel, magnets", "a closed path in a gravity or magnet field gives zero in every full round")):
    R.append(dict(key=k, name=n, electric_w=0., kwh_a=0., unit="-", for_100_w="never", why=why))
if __name__ == "__main__":
    print(f"one m3 at 11 m: {WH_M3:.1f} Wh, after the generator {WH_M3 * WIRE:.1f} Wh; for 100 W: {2.2 * 3.6 * 24:.0f} m3 a day")
    for r in R: print(f"{r['name'][:78]:78s} {r['electric_w']:9.4f} W {r['kwh_a']:8.3f} kWh/a   100 W needs {r['for_100_w']:>16s}   {r['why']}")
    json.dump(dict(wh_per_m3=round(WH_M3, 1), ways=R), open(H + "/other_ways.json", "w"), indent=1)
