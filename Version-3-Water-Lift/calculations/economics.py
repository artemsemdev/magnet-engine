"""What does each way cost, what does the house gain, when are the parts paid back? And how sure is the ranking?   [CALC], prices: sources in RESEARCH.md, everything marked E is an ESTIMATE
Writes economics.json, about 5 s."""
import json, math, os
import numpy as np
from house_gain import gain
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f"{H}/{n}.json")); PRICE = .33; USD, GBP = 1 / 1.0704, 1 / .83885      # EUR/kWh as in versions 1 and 2; European Central Bank, 2026-12-16
STAGE2, WATER_DRIVE, VALVES = 2003.54, 335.00, 139.40 + 14.00       # version 1: generator with box; its Pelton drive with pipe; its two motor valves
PIPE_SCREEN = 199.50 + 45.00                                       # of the water drive only needed at a stream with 11 m of drop
loop = {c["name"]: c for c in J("loop_sim")["cases"]}; low = J("low_drop"); heat = {s["name"]: s for s in J("heat_lift")["sources"]}
wheel = {(w["drop_m"], w["wheel_eff"]): w for w in low["wheels"]}; ram2 = {r["setting"]: r for r in low["rams"] if r["drop_m"] == 2.}
GEN = STAGE2 - PIPE_SCREEN                                         # generator of version 1 without the pipe along the stream
LOW_DROP_DRIVE = dict(inlet_box_and_screen=150, plastic_pipe_200mm_6m=110, printed_wheel_nozzle_housing_ASA_5kg=125, shaft_bearings_seals=90, toothed_belt_and_pulleys=80, flap_that_closes_without_power=90, bolts_paint_sealing=45)      # E
new_wheel = STAGE2 - WATER_DRIVE - VALVES + sum(LOW_DROP_DRIVE.values())
rams = math.ceil(ram2["strong"]["rams_4_inch"]); PIPE_M = 12; W = []      # drive pipe per ram in m, between the 17 m of the measured ram and the 7 m a maker recommends for small drops
UPKEEP = dict(modules=0, v1=25, bought=40, wheel=40, wind=31, ram_made=60, ram_bought=60, ram_big=60, loop=40, hole_100=40, hole_deep=40, hole_best=40, hole_co2_100=40)      # EUR a year for spare parts, E; v1 and wind as in their own reports
def add(key, name, eur, kwh, est, note):
    left = kwh * PRICE - UPKEEP[key]; W.append(dict(key=key, name=name, eur=round(eur), kwh_a=round(kwh, 1), eur_per_yearly_kwh=round(eur / kwh, 1), payback_y=round(eur / left) if left > 0 else None, mostly_estimate=est, note=note))
add("modules", "4 more solar modules, straight into the battery", 760, J("loop_sim")["four_more_modules_kwh"], False, "parts list of version 1")
add("v1", "Version 1: stream with 11 m of drop", STAGE2, gain(100), False, "for comparison")
add("bought", "Bought turbine for low drops, 2 m and 20 L/s (PowerSpout LH mini)", 2208 * USD * 1.22 + 250 + 260 + 700 + 300, gain(196 * .92), True, "maker's calculator: 196 W at 113 V, 227 V without load; the Anker takes 60 V, so a converter with overvoltage protection is needed: 300 and 8 % loss; 22 % tax and duty, 250 freight, 260 inlet, 700 box, all E")
add("wheel", f"Our generator, printed wheel and belt, 2 m and {wheel[(2., 'measured')]['water_l_s']:.0f} L/s or 3 m and {wheel[(3., 'measured')]['water_l_s']:.0f} L/s", new_wheel, gain(100), True, "100 W, generator unchanged")
add("wind", "Version 2: wind, 4 m/s", 4640, 369, True, "for comparison")
add("ram_made", f"{rams} home-made 4-inch rams and the generator of version 1, 2 m and {ram2['strong']['drive_l_s']:.0f} L/s", GEN + rams * 250 + rams * PIPE_M * 25 + 260, gain(100), True, "ram 250 each, 12 m of steel pipe each at 25 per m, inlet 260, all E")
add("ram_bought", f"The same with bought 4-inch rams", GEN + rams * 840 * USD * 1.22 + rams * PIPE_M * 25 + 260, gain(100), True, "840 USD each, seen in a search result only")
add("ram_big", "The same with one bought 8-inch ram", GEN + 48884 * GBP * 1.19 + 1500 + 260, gain(91), True, "48,884 GBP plus VAT at the maker Green & Carter; drive pipe 1,500 E")
add("loop", "Sun, pump and 1 m³ tank at 11 m", 760 + 330 + 200 + 3000 + GEN + 100, loop["tank 1 m3"]["gain_kwh"], True, "cheapest pump 359 USD, tank 200, tower 3,000 E, pipes 100 E")
add("hole_100", "Vapor pipe on a borehole of 100 m, best case CO2", 100 * 75 + 3000 + GEN, heat["Borehole 100 m, CO2, pipe 11 m"]["kwh_a"], True, "75 EUR per m, turbine and pressure vessel 3,000 E")
add("hole_best", "Vapor pipe on a borehole of 2,786 m, best fluid", 2786 * 2200 + 3000 + GEN, heat["Borehole 2,786 m, best fluid, pipe 11 m"]["kwh_a"], True, "")
add("hole_co2_100", "Borehole of 100 m, CO2, turbine at the bottom", 100 * 75 + 3000 + GEN, heat["Borehole 100 m, CO2, turbine at the bottom, 100 m"]["kwh_a"], True, "best borehole for the money")
add("hole_deep", "Vapor pipe on a borehole of 2,786 m, water", 2786 * 2200 + 3000 + GEN, heat["Borehole 2,786 m, water vapor, pipe 11 m"]["kwh_a"], True, "2,200 EUR per m from a trend line of 34 projects, 2012")

def dice(n=200000):
    """Rams or wheel at 2 m and 15 L/s? Every uncertain number is drawn at random from its range. Both end at the same generator, so both are cut at its 104 W."""
    r = np.random.default_rng(1); U = lambda a, b: r.uniform(a, b, n); q, h = 15., 2.; gen = U(.82, .87)
    watt_ram = np.minimum(9.81 * q * h * .94 * U(.49, .80) * U(.50, .75) * gen * .96, 104); watt_wheel = np.minimum(9.81 * q * U(1.60, 1.75) * U(.30, .55) * U(.92, .97) * gen, 104)      # ram: maker's table to 1941 test; nozzle wheel of version 1; cross-flow wheel: one good measurement, 0.40
    k = r.integers(4, 9, n); eur_ram = GEN * U(.9, 1.15) + k * U(150, 1000) + k * U(7, 17) * U(15, 35) + U(200, 400); eur_wheel = new_wheel * U(.85, 1.40)
    return dict(ram_gives_more_power_pct=round(100 * float(np.mean(watt_ram > watt_wheel))), ram_cheaper_per_watt_pct=round(100 * float(np.mean(eur_ram / watt_ram < eur_wheel / watt_wheel)), 1), median_w=[round(float(np.median(watt_ram))), round(float(np.median(watt_wheel)))], median_eur_per_w=[round(float(np.median(eur_ram / watt_ram)), 1), round(float(np.median(eur_wheel / watt_wheel)), 1)])

if __name__ == "__main__":
    W.sort(key=lambda w: w["eur_per_yearly_kwh"])
    for w in W: print(f"{w['name'][:86]:86s} {w['eur']:9,d} EUR {w['kwh_a']:7.1f} kWh/a {w['eur_per_yearly_kwh']:10,.1f} EUR per yearly kWh   pays back after {w['payback_y']} years")
    m = dice(); print("\nram against wheel at 2 m and 15 L/s, 200,000 random draws:", m)
    limit = J("loop_sim"); most = limit["modules_dc_kwh"] * limit["there_and_back"] * .92; print(f"most that can arrive through any tank with these machines: {most:.0f} kWh a year; free rams would still cost {GEN + rams * PIPE_M * 25 + 260:.0f} EUR against {new_wheel:.0f} for the wheel")
    wh = J("other_ways")["wh_per_m3"]; bat = 410.; print(f"a full tank of 1 m3 stores {wh} Wh. A house battery costs {bat:.0f} EUR per kWh, so the tank is worth {wh / 1000 * bat:.0f} EUR as a battery")
    json.dump(dict(price_eur_kwh=PRICE, ways=W, low_drop_drive_estimate=LOW_DROP_DRIVE, wheel_machine_eur=round(new_wheel), dice=m, tank_worth_eur_per_m3=round(wh / 1000 * bat), any_tank_at_most_kwh=round(most)), open(H + "/economics.json", "w"), indent=1)
