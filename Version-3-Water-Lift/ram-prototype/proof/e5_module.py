"""Experiment 5: the finished module on the computer. How is it tuned, what does it give at other drops, and what happens when something breaks?   [SIM]
Masses and strokes from the CAD model, valve curves from experiment 2, magnet from experiment 3. All unknown values are drawn at random; the last factor (0.88 to 1.04) is the gap between this model and two measured rams (experiment 2b).
Calculated as it is built: valve 1 carries the starter magnet, so it is heavier and has no holding magnet. Valves 2 to 4 are set to 9, 8 and 7 mm on purpose: then the discs do not shut at the same instant. Never below 7 mm: closer means harder hits (studies/long_life.md). The first tests are done without the upper magnets; they are calculated as well. Writes e5_module.json and e5_module.png, about 2 minutes."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_ + "/../studies", H_ + "/../../calculations"]
from ram_model import ram, moving, G
from starter import SETTING, table
V = json.load(open(H_ + "/../cad/verification.json")); E2 = {r["name"]: r for r in json.load(open(H_ + "/e2_valve.json"))["results"]}
KEY = [f"N80_x{k}" for k in (2, 4, 6, 8, 11, 15, 20)]; TABLE = ([E2[k]["opening_mm"] / 1e3 for k in KEY], [E2[k]["loss_simulated"] for k in KEY], [E2[k]["force_share"] for k in KEY])
OWN, WEIGHT = V["one waste valve, moving parts, g"] / 1e3, V["its weight in water, N"]; FIRST = {1: V["valve 1 with the starter magnet, moving parts, g"] / 1e3, 2: V["the same with two layers of magnets, g"] / 1e3}      # kg, N
DV = (3, .063, .075, .010, moving(.075, V["one delivery valve, moving parts, g"] / 1e3), 3., 200.)
E3 = json.load(open(H_ + "/e3_magnet.json"))["prototype"]; GAPS, PULL = E3["gap_mm"], E3["pull_n"]      # mm between ring magnet 27/16 x 5 N42 and steel washer 28 / 15; N, from experiment 3
SUP, LIFT = 1.88, 9.8
SEAT = 1.75e6                                                                                  # N/m, two layers of 5 mm of rubber under one disc (e4d_valve_hit.py)
PIPE = {1.5: 3.7, 2.: 5., 2.5: 6.4, 3.: 7.7, 4.: 10.4}                                           # drop: length of the drive pipe, both in m. The slope of 22 degrees is cast in, so a higher drop needs a longer pipe
def valves(gap, layers, equal=False):
    """Masses in kg, weights and magnets in N of valves 1 to 4. Gaps of valves 2, 3, 4: 2 and 1 mm more than the smallest one, and the smallest. equal: the mistake of setting them alike; 'all four': four equal valves without a starter magnet, as we had planned first."""
    own = np.array([OWN if equal == "all four" else FIRST[layers], OWN, OWN, OWN]); return moving(.080, own), WEIGHT + 9.81 * (own - OWN), np.r_[np.interp(gap, GAPS, PULL) if equal == "all four" else 0., np.interp(gap + np.array([2, 1, 0]) * (not equal), GAPS, PULL, right=0.)]
def one(a):
    gap, L, H, h, seed, layers, up, kw = a; r = np.random.default_rng(seed + 1); U = r.uniform; k = dict(leak=0., stuck=0, start=None, T=16., spread=U(-.1, .1), equal=False); k.update(kw); m, weight, mag = valves(gap, layers, k.pop("equal"))
    x = ram(L, .0968, .0066, 3.2e9 * U(.8, 1.2), H, h, 4, .080, .063, .015 * U(.93, 1.07), m, weight=weight, magnet=4 * mag, k0=U(0., .5), f=U(.015, .02), k_in=U(.2, .5), n=60, seat=SEAT, low=-3., g0=U(.0035, .006), table=TABLE, dv=DV, starter=up, **k); real = U(.88, 1.04)
    return x["drive_l_s"], x["delivered_l_s"] * real, x["eff"] * real, x["beats_min"], x["peak_m"], x["hits_j"][0], max(x["hits_j"][1:]), x["hit_open_j"]
def many(ex, gap=7, drop=2., level=1., h=LIFT, n=30, L=None, bar=True, **kw):
    """drop: the starter magnet and the length of the pipe are set for it. level: share of the drop that the pond still has. bar: the upper magnets are mounted."""
    air, layers = SETTING[drop]; L = L or PIPE[drop]; H = .94 * drop * level; up = table(air, layers) if bar else None; q = np.array(list(ex.map(one, [(gap, L, H, h, s, layers, up, kw) for s in range(n)], chunksize=5))); ok = (q[:, 3] > 5) & (q[:, 1] > .01); w = q[ok] if ok.any() else q * 0; P = lambda c, p: round(float(np.percentile(w[:, c], p)), 3)
    return dict(smallest_gap_mm=gap, pipe_m=L, drop_m=round(H / .94, 2), pressure_m=h, starter_magnet=bar, **kw, runs_pct=round(100 * float(ok.mean())), stream_l_s=[P(0, p) for p in (5, 50, 95)], delivers_l_s=[P(1, p) for p in (5, 50, 95)], eff=[P(2, p) for p in (5, 50, 95)], beats_min=round(P(3, 50)), peak_m=[P(4, 50), P(4, 95)], hit_j=max(P(5, 95), P(6, 95)), hit_valve_1_j=P(5, 95), hit_valves_2_to_4_j=P(6, 95), hit_open_j=P(7, 95), stream_all_l_s=round(float(np.median(q[:, 0])), 2))
def peak_of(a):
    seat, n, seed = a; U = np.random.default_rng(seed + 1).uniform
    return ram(5., .0968, .0066, 3.2e9, SUP, LIFT, 4, .080, .063, .015, moving(.080, OWN), weight=4 * WEIGHT, magnet=4 * 2.35, k0=U(0., .5), f=U(.015, .02), k_in=.3, n=n, seat=seat, low=-3., g0=U(.0035, .006), table=TABLE, dv=DV, spread=U(0, .25), disp=1., T=12.)
def line(t, r): print(f"{t:40s} runs {r['runs_pct']:3d} %  stream {r['stream_all_l_s']:5.2f}  delivers {r['delivers_l_s']}  eff {r['eff']}  beats {r['beats_min']}  peak {r['peak_m']}  hit {r['hit_j']}")
def chart(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(12, 5.4), dpi=130); f.text(.025, .935, "One module: twice the drop gives almost three times the water", fontsize=16, weight="bold"); f.text(.025, .88, "Simulation at 0.96 bar behind the ram. Line = middle, band = 9 of 10 cases with all unknown values at random. Nothing was built", fontsize=10.5, color=C.MUT)
    a = f.add_axes([.06, .13, .36, .67]); t = d["drops"]; x = [q["drop_m"] for q in t]; a.plot(x, [q["delivers_l_s"][1] for q in t], color=C.BLUE, lw=2.4, marker="o", ms=8); a.fill_between(x, [q["delivers_l_s"][0] for q in t], [q["delivers_l_s"][2] for q in t], color=C.BLUE, alpha=.15, lw=0); a.set(xlabel="drop, m", ylabel="presses up, L/s", ylim=(0, 2.1), xlim=(1.3, 4.35)); a.set_title("What a higher drop does", loc="left", fontsize=12)
    for q in t: a.annotate(f"{q['delivers_l_s'][1]:.2f}", (q["drop_m"], q["delivers_l_s"][1]), (9, -13), textcoords="offset points", fontsize=10, ha="left", color=C.INK)
    b = f.add_axes([.68, .13, .29, .67]); F = d["faults"]; n = [q["name"] for q in F][::-1]; v = [q["delivers_l_s"][1] if q["runs_pct"] > 50 else 0. for q in F][::-1]; b.barh(range(len(n)), v, color=[C.BLUE if k == len(n) - 1 else C.ORANGE for k in range(len(n))], height=.62); b.set_yticks(range(len(n)), n); b.set(xlabel="presses up, L/s", xlim=(0, .95)); [b.text(q + .015, k, f"{q:.2f}" if q else "stops", va="center", fontsize=10, color=C.INK) for k, q in enumerate(v)]; b.set_title("What a fault does at 2 m of drop", loc="left", fontsize=12)
    for z in (a, b):
        for k in ("top", "right", "left"): z.spines[k].set_visible(False)
        z.spines["bottom"].set_color("#b8bec6"); z.grid(axis="y" if z is a else "x", color=C.GRID, lw=1); z.set_axisbelow(True); z.tick_params(length=0)
    f.savefig(H_ + "/e5_module.png"); plt.close(f)
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        knob = [many(ex, g) for g in (15, 12, 10, 9, 8, 7)]; [line(f"smallest gap {q['smallest_gap_mm']} mm", q) for q in knob]
        test = [many(ex, g, bar=False) for g in (10, 9, 8, 7)]; [line(f"test without the bar, smallest gap {q['smallest_gap_mm']} mm", q) for q in test]
        pipe = [many(ex, L=L) for L in (3., 4., 5., 6., 8.)]; [line(f"pipe {q['pipe_m']} m", q) for q in pipe]
        drops = [many(ex, drop=h) for h in PIPE]; [line(f"drop {q['drop_m']} m", q) for q in drops]
        tdrop = [many(ex, drop=h, bar=False) for h in PIPE]; [line(f"test without the bar, drop {q['drop_m']} m", q) for q in tdrop]
        steps = [dict(rubber_seat=bool(st), points_along_the_pipe=n, peak_m=round(float(np.median([z["peak_m"] for z in ex.map(peak_of, [(st, n, s) for s in range(10)])])), 1)) for st in (0., SEAT) for n in (30, 60, 120)]; [print(q) for q in steps]
        other = [many(ex, drop=h, disp=1.) for h in (2., 3., 4.)]; [line(f"drop {q['drop_m']} m, discs also push water", q) for q in other]
        press = [many(ex, h=h, n=20) for h in (4., 7., 9.8, 11.5, 15., 20., 30., 45.)]; [line(f"pressure behind the ram {q['pressure_m']} m", q) for q in press]
        press_t = [many(ex, h=h, n=20, bar=False) for h in (4., 7., 9.8, 11.5)]; [line(f"test without the bar, pressure {q['pressure_m']} m", q) for q in press_t]; four = [many(ex, n=20, spread=0., equal="all four", drop=h, bar=False, disp=d) for h in (2., 3., 4.) for d in (0., 1.)]; [line(f"four equal valves, no starter magnet, {q['drop_m']} m", q) for q in four]
        F = [("healthy", {}), ("pond 25 % lower", dict(level=.75)), ("pond 50 % lower", dict(level=.5)), ("sand: gap of 0.2 cm² stays open", dict(leak=2e-5)), ("stone: gap of 1 cm² stays open", dict(leak=1e-4)), ("one disc stuck open", dict(stuck=1)), ("all discs shut", dict(start=0)), ("all discs shut, no starter magnet", dict(start=0, bar=False))]; faults = []
        for t, k in F: r = many(ex, n=20, **k); r["name"] = t; faults.append(r); line(t, r)
        worst_b = {h: many(ex, n=20, spread=0., equal=True, drop=h, disp=1.) for h in (2., 3., 4.)}; [line(f"valves 2 to 4 set alike, second model, {h:g} m", w) for h, w in worst_b.items()]
        worst = {h: many(ex, n=20, spread=0., equal=True, drop=h) for h in (2., 3., 4.)}; [line(f"valves 2 to 4 set alike, {h:g} m", w) for h, w in worst.items()]
        shut = [dict(relief_or_shut_outlet_bar=round(h * .0981, 1), **many(ex, n=16, drop=H, h=h)) for H in (2., 3., 4.) for h in (13.25, 15., 20., 25.5, 30., 40., 50.)]; [line(f"outlet shut: {q['pressure_m']:g} m, drop {q['drop_m']} m", q) for q in shut]
    d = dict(evidence="[SIM]", worst_case_magnets_alike={f"{h:g} m": w for h, w in worst.items()}, outlet_shut=shut, valve_table=dict(opening_mm=[1e3 * x for x in TABLE[0]], loss=TABLE[1], force_share=TABLE[2]), one_valve=dict(moving_kg=OWN, valve_1_kg=FIRST[1], valve_1_two_layers_kg=FIRST[2], weight_in_water_n=WEIGHT, magnet_pull_n=dict(zip(GAPS, PULL))), knob=knob, tests_without_the_bar=test, drops_without_the_bar=tdrop, pipe_length=pipe, drops=drops, second_model_of_the_disc=other, second_model_worst_case={f"{h:g} m": w for h, w in worst_b.items()}, is_the_peak_real=dict(what="second model of the disc at 2 m of drop, finer and finer steps. Without the rubber the peak grows without end, so it is a fault of the calculation; with it the peak stays", runs=steps), pressure=press, pressure_without_the_bar=press_t, first_plan_four_equal_valves=four, faults=faults); json.dump(d, open(H_ + "/e5_module.json", "w"), indent=1); chart(d)
