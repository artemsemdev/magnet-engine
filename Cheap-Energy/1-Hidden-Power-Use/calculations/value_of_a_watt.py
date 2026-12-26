"""What is it worth to take 10, 30 or 60 W away from the base load, day and night?

Hour by hour over 20 years at 14 weather stations, with the house model of versions 1 and 2.
A house with solar modules already covers a part of its base load itself, so a saved watt is worth a little less there.
Run from anywhere:  python value_of_a_watt.py   (needs numpy and numba, see requirements.txt in Magnetic-Generator)
"""
import json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../.."); sys.dont_write_bytecode = True
sys.path[:0] = [ROOT + "/Version-2-Wind/calculations", ROOT + "/Magnetic-Generator/05-Simulations"]
import wind_house as W

A = W.A; YEARS = A.N / 8766; PRICE = .33; HOUSE = 3500.
# kWp of modules, usable battery Wh, charge W, output W, own use W. "No battery" is a plain inverter.
SETS = {"no modules": None,
        "1 kWp, no battery": (1., 1., 1., 800., 3.),
        "2 kWp, no battery": (2., 1., 1., 800., 3.),
        "2 kWp and 2.7 kWh battery": (2., 2688., 1800., 800., 9.5),
        "4 kWp and 5 kWh battery": (4., 5024., 2500., 800., 16.)}


def bought(set_, less):
    """kWh a year from the grid when the base load is `less` watts lower"""
    base = np.maximum(W.BASE - less / HOUSE, 0.); need = base.sum() * HOUSE / YEARS / 1000
    if set_ is None: return need
    kwp, cap, pch, pac, idle = set_; out = []
    for s in A.S:
        pv = kwp * 1000 * A.pv(35., 0.)[:A.N, A.S.index(s)]
        m, own, _, _ = W.house(pv, np.zeros(A.N), base, W.MON, HOUSE, pac, cap, pch, idle, .1 * cap, A.A_INV, A.P_ON, A.ETA_B)
        out.append((m.sum() * A.PEAKS - own) / YEARS / 1000)
    return need - float(np.mean(out))


if __name__ == "__main__":
    R = {}
    print(f"House with {HOUSE:.0f} kWh a year, lowest hour {W.BASE.min() * HOUSE:.0f} W, {PRICE} EUR/kWh, {YEARS:.0f} years, {len(A.S)} stations")
    print(f"{'':28s}{'bought':>8s}" + "".join(f"{w:>10d} W less" for w in (10, 30, 60)))
    for name, set_ in SETS.items():
        b0 = bought(set_, 0); row = {w: b0 - bought(set_, w) for w in (10, 30, 60)}
        R[name] = dict(bought_kwh=round(b0), saved_kwh={w: round(v) for w, v in row.items()}, saved_eur={w: round(v * PRICE) for w, v in row.items()},
                       worth_compared_with_no_modules={w: round(v / (w * 8.766), 2) for w, v in row.items()})
        print(f"{name:28s}{b0:8.0f}" + "".join(f"{v:6.0f} kWh {v * PRICE:3.0f} EUR" for v in row.values()))
    json.dump(dict(evidence="[SIM] hour by hour, 20 years, 14 stations", house_kwh=HOUSE, price_eur_per_kwh=PRICE, results=R), open(HERE + "/value_of_a_watt.json", "w"), indent=1)
