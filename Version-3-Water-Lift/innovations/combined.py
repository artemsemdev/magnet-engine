"""Puts the results of the single studies together: which wheel gives how much at the water a place has, with the better diodes in all of them.   [CALC]
Reads the json files of the studies, writes combined.json and combined.png, about 10 s. Gains are not added up: water -> shaft -> generator -> diodes is calculated for each machine."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../calculations"]
import numpy as np
from house_gain import gain
import charts as C
J = lambda n: json.load(open(f"{H}/{n}.json")); V1 = json.load(open(H + "/../../Magnetic-Generator/05-Simulations/stream_map.json"))["operating"]
SHAFT, DC = [0] + [p["shaft_w"] for p in V1], [0] + [p["dc_w"] for p in V1]; S100 = SHAFT[-1]; CAP = 104.      # generator of version 1: at 104 W the coils reach 65 C on a hot day
d = J("mosfet_rectifier"); more = {p["water_for_w"]: p["dc_w"] for p in d["same_water_same_speed"] if p["part"] == "cheap"}; base = {p["water_for_w"]: p["dc_w"] for p in d["same_water_same_speed"] if p["part"] == "model"}
DIODE = [0] + [more[w] - base[w] for w in (40, 70, 100)]                   # extra watts with six Schottky diodes at the same water
def watts(shaft, schottky=True):
    dc = float(np.interp(shaft, SHAFT, DC)) if shaft <= S100 else 100 + (shaft - S100) * (DC[-1] - DC[-2]) / (SHAFT[-1] - SHAFT[-2])
    return min(dc + (float(np.interp(shaft, SHAFT, DIODE)) if schottky else 0.), CAP)
M = {}                                                                     # (machine, case, drop): liters per second for 100 W with the old diodes, from the studies
for w in J("crossflow_nozzle")["our_machine"]: M[("now" if w["case"] == "measured" else "new nozzle", w["case"], w["drop_m"])] = w["water_l_s"]
for k, L in J("turgo")["with_belt"].items():
    for w in L: M[("Turgo", k, w["drop_m"])] = w["water_l_s"]
for w in J("propeller")["designs"]:
    if w.get("possible"): k = ("propeller", "cautious" if w["build_factor"] < 1 else "hopeful", w["drop_m"]); M[k] = min(M.get(k, 1e9), w["water_l_s"])
for w in J("propeller")["reference_at_low_drops"]: M.setdefault(("now", "measured", w["drop_m"]), w["water_l_s"])
EUR = {"now": 2205, "new nozzle": 2170, "Turgo": 2205, "propeller": 2370}; HOUSE = {}
def house(w): return HOUSE.setdefault(round(w), gain(round(w)))
def at(machine, case, drop, q, schottky=True):
    """The wheel is printed for the water of the place. Water beyond the need of 104 W runs past it."""
    w = watts(S100 * q / M[(machine, case, drop)], schottky); k = house(w); return dict(machine=machine, case=case, drop_m=drop, water_l_s=q, dc_w=round(w), kwh_a=round(k), eur_per_yearly_kwh=round(EUR[machine] / k, 1), payback_y=round(EUR[machine] / (k * .33 - 40)) if k * .33 > 40 else None)
def need(machine, case, drop):
    """Liters per second for 100 W with the better diodes."""
    lo, hi = 1., 80.
    while hi - lo > .01: m = (lo + hi) / 2; lo, hi = (lo, m) if watts(S100 * m / M[(machine, case, drop)]) >= 100 else (m, hi)
    return round(hi, 1)

if __name__ == "__main__":
    assert abs(at("now", "measured", 2., 18.9, False)["dc_w"] - 100) <= 1                                     # known case: the concept
    needs = {f"{m}, {c}, {h} m": need(m, c, h) for (m, c, h) in M}; print("liters per second for 100 W with Schottky diodes"); [print("  ", k, v) for k, v in needs.items()]
    T = [at(m, c, h, q) for h, Q in ((1., (15, 20, 27)), (1.5, (10, 15, 20)), (2., (6, 8, 10, 12, 15, 19)), (3., (5, 7, 10, 12))) for q in Q for (m, c, x) in M if x == h]
    print("2 m of drop: watts and EUR per yearly kWh")
    for q in (6, 8, 10, 12, 15, 19): print(f"   {q:2d} L/s  " + "   ".join(f"{t['machine']} {t['case'][:4]} {t['dc_w']} W {t['eur_per_yearly_kwh']}" for t in T if t["drop_m"] == 2. and t["water_l_s"] == q))
    json.dump(dict(evidence="[CALC] from the single studies", schottky_extra_w=[round(x, 2) for x in DIODE], water_for_100_w=needs, by_water=T), open(H + "/combined.json", "w"), indent=1)
    rows = [("2 m: machine of today", 2., "now"), ("2 m: new nozzle", 2., "new nozzle"), ("2 m: propeller", 2., "propeller"), ("2 m: Turgo wheel", 2., "Turgo"), ("1 m: machine of today", 1., "now"), ("1 m: propeller", 1., "propeller")]
    f, a = C.frame("Better wheels need less water for the same 100 W", "Liters per second, with the better diodes. Bar: from the hopeful to the cautious case. Calculated, nothing built", [.27, .12, .66, .72], (10, 5.6))
    for i, (t, h, m) in enumerate(rows):
        y = -i - (.5 if h == 1. else 0)
        if m == "now": v = need(m, "measured", h); a.scatter(v, y, s=130, color=C.GRAY, zorder=4); a.text(v + 1, y, f"{v:.0f} L/s" + (", wheel 0.8 m wide" if h == 1. else ""), va="center")
        else: lo, hi = need(m, "hopeful", h), need(m, "cautious", h); a.barh(y, hi - lo, .42, left=lo, color=C.BLUE); a.text(hi + 1, y, f"{lo:.0f} to {hi:.0f} L/s", va="center")
    a.set_yticks([-i - (.5 if r[1] == 1. else 0) for i, r in enumerate(rows)], [r[0] for r in rows], color=C.INK); a.set(xlim=(0, 58), xlabel="liters per second for 100 W"); f.savefig(H + "/combined.png")
