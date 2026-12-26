"""A new hydraulic ram for the generator of version 1: one large plastic drive pipe, many small waste valves held open by magnets, outlet under water. How much water does it need, what does it cost?   [SIM]
Checks the model against a steel ram (Illinois, 1941) and a plastic ram (Warwick, 1993), then changes one thing after the other. Writes magnet_ram.json, magnet_ram.png and magnet_ram_sketch.png, about 35 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_, H_ + "/../calculations"]
from ram_valves import ram, moving, wave_speed, RHO, G
from check_ram import SERIES, FT, LB
from house_gain import gain
PVC = 3.2e9                                                       # stiffness for short pulses, Pa, ESTIMATE within the usual 2.8 to 3.6e9
V1 = {p["dc_w"]: p["water_l_s"] for p in json.load(open(H_ + "/../../Magnetic-Generator/05-Simulations/stream_map.json"))["operating"]}      # L/s at the nozzles of version 1 for 40, 70 and 100 W
DROP, SUP, LIFT = 2., 2. * .94, 9.3 + .5                          # m: drop of the place, what arrives at the pipe, pressure behind the ram. 0.5: the wheel box stands above the lower water, ESTIMATE

# ---------- 1. checks ----------
def check_steel():
    """4-inch ram of 1941. Nothing fitted: stroke, disc, stiffness of the rubber and holding weight from the report; 30 mL of water flowing back through the delivery valve is an ESTIMATE."""
    A, Av = .0884 * FT ** 2, .371 * FT ** 2; D = math.sqrt(4 * Av / math.pi); C = RHO * G * Av ** 2 / (500000 * LB * G / FT); out = []
    for name, stroke, t in (("4 inch, valve shuts at 3.19 ft/s", .0301, .117), ("4 inch, valve shuts at 2.25 ft/s", .0204, .095)):
        g, v0, _, rows = SERIES[name]; S = stroke * FT; kw = 15.5 - 1.5 - .02 * g["L"] / g["d"]; hold = RHO * G * kw * (v0 * FT) ** 2 / (2 * G) * Av
        for h, Q, q, _, cyc in rows:
            if h / 9 > 7.1: continue                              # up to 7 times the drop; we need 5
            r = ram(g["L"], g["d"], g["wall"], 2e11, g["H"], h * FT, 1, D, S, 174 / G + moving(D, 0), weight=hold, Av=Av, f=.02, k_in=.5, k0=1e-9, cd=A / math.sqrt(kw) / (math.pi * D * S), km=g["km"], Vb=3e-5, C=C, T=60)
            out.append(dict(ratio=round(h / 9, 1), eff_measured=round(q * (h - 9) / (Q * 9), 3), eff_sim=round(r["eff_rankine"], 3), pumped_measured=round(q * LB / 60, 3), pumped_sim=round(r["delivered_l_s"], 3), close_measured_s=t, close_sim_s=round(r["close_s"], 3), hit_j=round(r["hit_j"], 1)))
    return out
WARWICK = {30: {6: (19.2, .359), 8: (21.6, .412), 10: (22.2, .447), 12: (24.6, .497), 14: (25.5, .515), 16: (25.5, .491), 18: (24.9, .479), 20: (22.2, .426)},      # stroke mm: {delivery head m: (power W, efficiency)}, read from the diagrams of TR12, drop 1.5 m
           40: {6: (22.7, .308), 8: (27.2, .373), 10: (29.4, .406), 12: (28.6, .443), 14: (28.1, .471), 16: (30.5, .494), 18: (31.1, .485), 20: (31.3, .466)}, 48.5: {10: (30.2, .375), 12: (33.3, .396), 14: (34.3, .399), 16: (33.9, .413), 18: (35.8, .415), 20: (35.8, .421)}}
def warwick(a):
    """Plastic ram, pipe of 110 mm. The holding weight is set so that the drive flow is the measured one; length 12 m, disc and moving mass ESTIMATE."""
    st, h, km, Vb = a; P, e = WARWICK[st][h]; d = .1016; Q = P / e / (RHO * G * 1.5) * 1e3; free = .8 * math.pi * d * d / 4 * st / 48.5; lo, hi, b = 4., 110., None
    for _ in range(9):
        W = .5 * (lo + hi); r = ram(12., d, .0042, PVC, 1.5, h, 1, .10, st / 1e3, 2.1, weight=W, Av=.0070, f=.017, k_in=.3, k0=1., cd=.62 * free / (math.pi * .1 * st / 1e3), km=km, Vb=Vb, T=30)
        lo, hi = (lo, W) if r["beats_min"] < 5 or r["drive_l_s"] > Q else (W, hi)
        if r["beats_min"] > 5 and (b is None or abs(r["drive_l_s"] - Q) < abs(b["drive_l_s"] - Q)): b = r
    return dict(stroke_mm=st, head_m=h, drive_l_s=round(Q, 2), eff_measured=e, eff_sim=round(b["eff"], 3) if b else 0., delivered_measured=round(P / (RHO * G * h) * 1e3, 3), delivered_sim=round(b["delivered_l_s"], 3) if b else 0.)

# ---------- 2. the new ram ----------
PIPE = dict(d=.1876, wall=.0062, e_mod=PVC); LEN = 10.             # 200 x 6.2 mm PVC-U, 8 bar, sold in 5 m pieces
BACK = 2e-4                                                       # m³ that flows back through the delivery valve at each beat, ESTIMATE: flap area 200 cm² x 10 mm
NEW = dict(valves=10, disc=.075, S=.022); OWN = .18               # kg per disc with rod, ESTIMATE
def tune(a):
    """Turns the screw: smallest holding force that delivers `want` L/s, or that takes `drive` L/s from the stream. More force means more water, but a lower efficiency."""
    kind, want, drive, kw = a; lo, hi, best = 10., 320., None
    for _ in range(10):
        F = math.sqrt(lo * hi); r = ram(kw.get("L", LEN), kw.get("d", PIPE["d"]), kw.get("wall", PIPE["wall"]), kw.get("e_mod", PVC), kw.get("H", SUP), kw.get("h", LIFT), **variant(kind, F, kw), **{k: kw[k] for k in ("km", "Vb", "k0", "cd", "k_in", "f", "T", "n", "spread", "low") if k in kw})
        got = r["delivered_l_s"] if want else r["drive_l_s"]; ok = r["beats_min"] > 5 and got >= (want or drive)
        if ok: best = dict(r, hold_n=F)
        lo, hi = (lo, F) if ok or r["beats_min"] <= 5 else (F, hi)
    return best
def variant(kind, F, kw):
    if kind == "warwick": return dict(valves=1, disc=.185, S=.074, m=13., Av=.024, weight=F)                                                                    # the plastic ram made 1.85 times as large
    if kind == "weight": D = .206; return dict(valves=1, disc=D, S=.060, m=moving(D, F / G / .87), weight=F)
    if kind == "magnet": D = .206; return dict(valves=1, disc=D, S=.060, m=moving(D, 2.2), weight=2.2 * .87 * G, magnet=max(F - 2.2 * .87 * G, 0.))
    n, D, S = kw.get("valves", NEW["valves"]), NEW["disc"], NEW["S"]; w = n * OWN * .87 * G
    return dict(valves=n, disc=D, S=S, m=moving(D, OWN), weight=w, magnet=max(F - w, 0.))
BASE = dict(km=1.5, Vb=BACK, n=60, low=-3.)                       # low: a small air valve opens at 3 m of suction and protects the pipe
def steps(fit):
    warm = dict(km=fit[0], Vb=fit[1] * 1.85 ** 2, n=60, H=SUP - .25, cd=.62 * .8 * PIPE["d"] ** 2 / 4 / (.185 * .074), k0=1.)
    return [("Plastic ram of 1993, enlarged", "warwick", warm), ("Large delivery valve", "warwick", dict(warm, km=1.5, Vb=BACK)), ("Outlet under water", "warwick", dict(warm, km=1.5, Vb=BACK, H=SUP)),
            ("Wide waste valve", "weight", BASE), ("Magnet in place of the weight", "magnet", BASE), ("Ten small magnet valves", "many", dict(BASE, spread=.15))]
def sample(seed):
    r = np.random.default_rng(seed); U = r.uniform; b = tune(("many", V1[100], None, dict(e_mod=U(2.6e9, 3.6e9), km=U(1., 3.5), Vb=U(1e-4, 4e-4), k0=U(.7, 1.8), cd=U(.45, .65), k_in=U(.15, .5), f=U(.013, .02), spread=U(0, .25), n=40, T=25, low=-3.)))
    return b and b["eff"] * U(.90, 1.10)                          # and the model itself: its gap to the measurements

# ---------- 3. money ----------
GEN_EUR = 2003.54 - 244.50                                         # generator of version 1 with box, nozzles and valves, without its long pipe and screen
PARTS = dict(drive_pipe_10m_200mm_at_48=484, freight_long_pipes=100, steel_box_and_valve_plate=300, ten_discs_magnets_rubber_screws=80, delivery_valve=60, air_vessel_with_foam=120, concrete_anchor=60, arm_that_restarts=60, inlet_and_screen=260, pipe_50mm_to_the_generator=40)      # pipe: 40.70 EUR/m seen, plus 19 % tax; everything else ESTIMATE
COST = GEN_EUR + sum(PARTS.values())
def money(cost, watts, upkeep): k = gain(round(watts)); left = k * .33 - upkeep; return dict(eur=round(cost), watts=round(watts), kwh_a=round(k), eur_per_yearly_kwh=round(cost / k, 1), payback_y=round(cost / left) if left > 0 else None)
def little_water(eff):
    """Watts and money when the stream has less than the machine wants. Wheel at 39.6 % and at 31 %, the lowest value the test of 2024 allows."""
    from combined import watts, S100; need = {"new ram": V1[100] * LIFT / (eff * SUP), "wheel, 39.6 %": 18.9, "wheel, 31 %": 18.9 * .396 / .31}; T = []
    for q in (10, 12, 15, 19): T.append(dict(water_l_s=q, **{k: money(round(COST) if k == "new ram" else 2205., watts(S100 * q / n, False), 60 if k == "new ram" else 40) for k, n in need.items()}))
    return T
def dice(effs, gen_eur, wheel_eur, n=200000):
    """The new ram or the wheel, at the water a place has. Ranges of the wheel and the generator as in economics.py."""
    r = np.random.default_rng(1); U = lambda a, b: r.uniform(a, b, n); out = {}
    for q in (10, 12, 15, 19):
        gen = U(.82, .87); w_ram = np.minimum(9.81 * q * DROP * .94 * r.choice(effs, n) * U(.50, .75) * gen * .96, 104); w_wheel = np.minimum(9.81 * q * U(1.60, 1.75) * U(.30, .55) * U(.92, .97) * gen, 104)
        e_ram = gen_eur * U(.9, 1.15) + sum(PARTS.values()) * U(.75, 1.5); e_wheel = wheel_eur * U(.85, 1.40)
        out[f"{q} L/s"] = dict(median_w=[round(float(np.median(w_ram))), round(float(np.median(w_wheel)))], ram_more_power_pct=round(100 * float(np.mean(w_ram > w_wheel))), ram_cheaper_per_watt_pct=round(100 * float(np.mean(e_ram / w_ram < e_wheel / w_wheel))))
    return out

def draw(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(12, 5.6), dpi=130); f.text(.025, .94, "What makes a plastic ram good", fontsize=16, weight="bold"); f.text(.025, .885, "Share of the water energy that arrives as pressure. Simulation, nothing was built", fontsize=11.5, color=C.MUT)
    a = f.add_axes([.235, .12, .29, .70]); s = d["steps"]
    for i, x in enumerate(s): a.barh(-i, 100 * x["eff"], .58, color=C.GRAY if i == 0 else C.BLUE); a.text(100 * x["eff"] + 1.2, -i, f"{100 * x['eff']:.0f} %", va="center", weight="bold" if i == len(s) - 1 else "normal")
    a.set_yticks([-i for i in range(len(s))], [x["what"] for x in s], color=C.INK); a.set(xlim=(0, 90), xlabel="percent, same stream: 15 L/s, 2 m, pipe 200 mm x 10 m")
    b = f.add_axes([.60, .12, .38, .70]); w = d["check_plastic_1993"]["points"]
    for st, col in ((30, C.BLUE), (40, C.ORANGE), (48.5, "#00a884")):
        p = [x for x in w if x["stroke_mm"] == st]; X = [x["head_m"] for x in p]; b.plot(X, [100 * x["eff_sim"] for x in p], color=col, lw=2.2, label=f"stroke {st} mm"); b.scatter(X, [100 * x["eff_measured"] for x in p], color=col, s=48, edgecolor="white", lw=1.2, zorder=3)
    b.set(xlim=(5, 21), ylim=(0, 62), xlabel="delivery head, m", ylabel="percent"); b.legend(frameon=False, loc="lower right", ncol=3, labelcolor=C.INK, handlelength=1.3, fontsize=10.5); b.text(5.3, 57.5, "Check: plastic ram of 1993, dots measured, lines simulated", fontsize=11, color=C.INK)
    for x, g in ((a, "x"), (b, "y")):
        for k in ("top", "right", "left"): x.spines[k].set_visible(False)
        x.spines["bottom"].set_color("#b8bec6"); x.grid(axis=g, color=C.GRID, lw=1); x.set_axisbelow(True); x.tick_params(length=0)
    f.savefig(H_ + "/magnet_ram.png"); plt.close(f)

def sketch():
    import charts as C
    from matplotlib.patches import Rectangle as R, Polygon as P, FancyArrowPatch as Ar
    plt = C.plt; W, WL, ST, MG, RU = "#cfe4fb", "#257de0", "#6b7480", "#d8372a", "#2b2f36"; f = plt.figure(figsize=(13, 7), dpi=130); f.text(.025, .945, "The magnet ram", fontsize=17, weight="bold"); f.text(.025, .905, "Not to scale. Nothing was built", fontsize=11.5, color=C.MUT)
    a = f.add_axes([.015, .03, .615, .85]); a.set(xlim=(0, 16), ylim=(0, 10.2)); a.axis("off"); add = a.add_patch
    arrow = lambda ax, p, q, col=WL, lw=2.2, m=15: ax.add_patch(Ar(p, q, arrowstyle="-|>", mutation_scale=m, color=col, lw=lw, zorder=9)); say = lambda ax, x, y, t, **k: ax.text(x, y, t, fontsize=k.pop("fs", 11), color=k.pop("color", C.INK), zorder=12, **k)
    add(R((0, 5.6), 2.5, 2.2, color=W)); a.plot([0, 2.5], [7.8, 7.8], color=WL, lw=1.6); add(R((0, 5.3), 2.5, .3, color="#b9ab98")); add(P([(2.5, 5.3), (2.9, 5.3), (2.9, 8.3), (2.5, 8.3)], color="#b9ab98"))      # pond and dam
    add(R((5.6, .7), 10.2, 2.5, color=W)); a.plot([5.6, 15.8], [3.2, 3.2], color=WL, lw=1.6); add(R((5.6, .4), 10.2, .3, color="#b9ab98"))                                      # lower water
    add(P([(2.2, 6.05), (2.2, 6.75), (8.35, 2.10), (8.35, 1.30)], fc="#e9edf2", ec=ST, lw=1.6, zorder=4)); arrow(a, (3.3, 5.6), (6.6, 3.05), m=20, lw=3)                                      # drive pipe
    add(R((8.3, 1.0), 5.2, 1.25, fc="#e9edf2", ec=ST, lw=2, zorder=5))                                                                                                                # valve box
    for i, x in enumerate((10.4, 11.3, 12.2, 13.1)): a.plot([x - .28, x + .28], [2.25, 2.25], color="#e9edf2", lw=3.4, zorder=6); add(R((x - .33, 1.72), .66, .14, color=RU, zorder=7)); a.plot([x, x], [1.8, 3.0], color=ST, lw=1.8, zorder=7); add(R((x - .2, 2.62), .4, .13, color=MG, zorder=7)); add(R((x - .2, 2.86), .4, .1, color=ST, zorder=8)); arrow(a, (x + .30, 1.95), (x + .46, 2.62), lw=1.5, m=9)
    add(R((8.75, 2.25), .95, 3.1, fc="#e9edf2", ec=ST, lw=1.8, zorder=5)); add(R((8.8, 2.45), .85, 1.35, color=W, zorder=5.5)); add(R((8.75, 2.25), .95, .13, color=RU, zorder=6)); add(R((8.86, 4.5), .73, .72, fc="#fff3c9", ec="#c9a83a", lw=1, zorder=6)); arrow(a, (9.22, 1.6), (9.22, 3.1), lw=2.6)      # delivery valve, air vessel, foam
    a.plot([9.7, 12.1, 12.1], [3.55, 3.55, 4.35], color=ST, lw=7, zorder=4, solid_joinstyle="round"); a.plot([9.7, 12.1, 12.1], [3.55, 3.55, 4.35], color=W, lw=4, zorder=4.5, solid_joinstyle="round"); arrow(a, (10.3, 3.55), (11.6, 3.55), lw=1.6, m=12)
    add(R((11.2, 4.35), 3.6, 1.75, fc="#eaf2fd", ec=C.BLUE, lw=1.8, zorder=5)); say(a, 13.0, 5.22, "Generator of version 1,\nunchanged: 100 W", ha="center", va="center", weight="bold", fs=10.2); arrow(a, (14.35, 4.35), (14.35, 3.3), lw=1.6, m=12)
    a.annotate("", (4.6, 7.8), (4.6, 3.2), arrowprops=dict(arrowstyle="<->", color=C.MUT, lw=1.3)); a.plot([2.9, 4.8], [7.8, 7.8], color=C.MUT, lw=.8, ls=":"); a.plot([4.4, 5.6], [3.2, 3.2], color=C.MUT, lw=.8, ls=":"); say(a, 4.75, 6.1, "2 m", weight="bold")
    n = lambda x, y, k: a.text(x, y, k, fontsize=10.5, weight="bold", color="white", ha="center", va="center", zorder=13, bbox=dict(boxstyle="circle,pad=.28", fc=C.INK, ec="none"))
    n(3.65, 5.95, "1"); n(9.95, 1.27, "2"); n(9.98, 2.98, "3"); n(8.35, 4.0, "4"); n(14.6, 1.5, "5"); n(8.35, 5.0, "6")
    for i, t in enumerate(("1  One plastic pipe, 200 mm wide, 10 m long. The water in it gathers speed", "2  Ten small discs under the lid, four drawn. Fast water pulls them shut", "3  A magnet holds each disc open and lets go at once. A nut sets the speed", "4  Large delivery valve: the stopped water pushes about 1/7 of itself through it", "5  The lid lies under the lower water, so no drop is lost", "6  Air vessel with foam makes an even flow. No tank, no tower")): say(a, 5.6, 9.95 - .47 * i, t, fs=10.6, va="center")
    b = f.add_axes([.65, .03, .34, .85]); b.set(xlim=(0, 8), ylim=(0, 10.2)); b.axis("off"); say(b, 0.1, 9.75, "One valve, open and shut", weight="bold", fs=13)
    for x0, up, title in ((2.0, 0., "Open: water runs out"), (6.0, 1.5, "Shut: the magnet is far away")):
        b.add_patch(R((x0 - 1.8, .9), 3.6, 5.0, color=W, zorder=1)); b.add_patch(R((x0 - 1.8, 3.6), .95, .35, color=ST, zorder=5)); b.add_patch(R((x0 + .85, 3.6), .95, .35, color=ST, zorder=5))
        b.add_patch(R((x0 - 1.15, 1.75 + up), 2.3, .32, color=RU, zorder=6)); b.plot([x0, x0], [1.9 + up, 7.0 + up * .98], color="#8c96a3", lw=5, zorder=5, solid_capstyle="butt")
        for s_ in (-1, 1): b.plot([x0 + s_ * 1.35, x0 + s_ * 1.35], [3.95, 6.0], color=ST, lw=4, zorder=4); b.add_patch(R((x0 + (.12 if s_ > 0 else -.62), 6.12), .5, .32, color=MG, zorder=7))
        b.add_patch(R((x0 - 1.42, 5.9), 2.84, .22, color=ST, zorder=6)); b.add_patch(R((x0 - .62, 6.55 + up), 1.24, .2, color=ST, zorder=8)); b.add_patch(R((x0 - .27, 6.75 + up), .54, .25, color="#c9a83a", zorder=8)); say(b, x0, .35, title, ha="center", fs=10.8, weight="bold")
        if not up:
            for s_ in (-1, 1): b.add_patch(Ar((x0 + s_ * 1.5, 1.3), (x0 + s_ * .45, 4.7), connectionstyle=f"arc3,rad={s_ * -.12}", arrowstyle="-|>", mutation_scale=14, color=WL, lw=2.2, zorder=9))
        else: arrow(b, (x0, 1.2), (x0, 3.1), lw=3, m=18)
    say(b, 3.05, 7.05, "nut sets\nthe gap", fs=9.8, color=C.MUT, va="center"); b.plot([2.32, 2.95], [6.88, 7.0], color=C.MUT, lw=.8); say(b, .15, 7.45, "steel washer", fs=9.8, color=C.MUT); b.plot([1.0, 1.5], [7.35, 6.72], color=C.MUT, lw=.8); say(b, 3.15, 6.2, "magnet", fs=9.8, color=MG); b.plot([2.66, 3.1], [6.28, 6.3], color=MG, lw=.8); say(b, 2.0, 1.32, "rubber disc, 75 mm", fs=9.8, color=C.MUT, ha="center", va="center"); say(b, 4.0, 3.62, "lid", fs=9.8, color=C.MUT, ha="center", bbox=dict(fc="white", ec="none", pad=1.5))
    f.savefig(H_ + "/magnet_ram_sketch.png"); plt.close(f)

if __name__ == "__main__":
    eco = json.load(open(H_ + "/../calculations/economics.json")); E = {w["key"]: w for w in eco["ways"]}; steel = check_steel()
    print("steel ram 1941, efficiency simulated - measured:", [round(x["eff_sim"] - x["eff_measured"], 3) for x in steel], "| closing time", [(x["close_measured_s"], x["close_sim_s"]) for x in steel])
    with ProcessPoolExecutor(6) as ex:
        grid = [(km, Vb) for km in (3, 5, 7, 9, 11) for Vb in (0., 2e-5, 4e-5)]; hs = (6, 10, 14, 20); g = list(ex.map(warwick, [(40, h, *x) for x in grid for h in hs], chunksize=4))      # two unknown properties of its delivery valve, from four points of one series
        fit = grid[min(range(len(grid)), key=lambda i: sum((x["eff_sim"] - x["eff_measured"]) ** 2 for x in g[4 * i:4 * i + 4]))]; pts = list(ex.map(warwick, [(st, h, *fit) for st in WARWICK for h in WARWICK[st]]))
        other = [x["eff_sim"] - x["eff_measured"] for x in pts if x["stroke_mm"] != 40]; print("plastic ram 1993: fitted on stroke 40 mm:", fit, "| other two series, simulated - measured: mean", round(float(np.mean(other)), 3), "from", round(min(other), 3), "to", round(max(other), 3))
        st = steps(fit); res = list(ex.map(tune, [(k, None, 15., kw) for _, k, kw in st])); chain = []
        for (what, kind, kw), r in zip(st, res): r = {k: round(float(v), 3) for k, v in r.items()}; r["eff_own_drop"] = r["eff"]; r["eff"] = round(r["eff"] * kw.get("H", SUP) / SUP, 3); chain.append(dict(what=what, **r)); print("  ", what, chain[-1])
        lens = list(ex.map(tune, [("many", V1[w], None, dict(BASE, spread=.15, L=L)) for L in (5., 10., 15.) for w in (40, 70, 100)])); design = {}
        for (L, w), r in zip([(L, w) for L in (5, 10, 15) for w in (40, 70, 100)], lens):
            if r: design[f"{L} m, {w} W"] = dict(water_l_s=round(V1[w] * LIFT / (r["eff"] * SUP), 1), **{k: round(float(v), 3) for k, v in r.items()}); print("  ", L, "m,", w, "W:", design[f"{L} m, {w} W"])
        drops = [dict(drop_m=h, water_l_s=round(V1[100] * LIFT / (r["eff"] * h * .94), 1), eff=round(r["eff"], 3), pipes=1) if r else dict(drop_m=h, water_l_s=None, pipes=2) for h, r in zip((1.5, 2., 2.5, 3., 4.), ex.map(tune, [("many", V1[100], None, dict(BASE, spread=.15, H=h * .94)) for h in (1.5, 2., 2.5, 3., 4.)]))]; print("  other drops", drops)
        eff = np.array([x for x in ex.map(sample, range(240), chunksize=8) if x]); q100 = V1[100] * LIFT / (eff * SUP)
        rig = list(ex.map(tune, [(k, None, 3.5, dict(km=1.5, Vb=6e-5, n=60, low=-3., d=.0994, wall=.0053, H=2.0, L=5., valves=3, spread=.15)) for k in ("many",)]))[0]
    r1 = ram(LEN, PIPE["d"], PIPE["wall"], PVC, SUP, LIFT, **variant("many", res[-1]["hold_n"], {}), start=1, spread=.15, **BASE); r0 = ram(LEN, PIPE["d"], PIPE["wall"], PVC, SUP, LIFT, **variant("many", res[-1]["hold_n"], {}), start=0, spread=.15, **BASE)
    d10 = design["10 m, 100 W"]; swing = (d10["peak_m"] - d10["low_m"]) * G / 100; A = math.pi * PIPE["d"] ** 2 / 4
    facts = dict(wave_speed_m_s=round(wave_speed(PIPE["d"], PIPE["wall"], PVC)), beats_a_year_million=round(d10["beats_min"] * 525600 / 1e6, 1), pressure_swing_bar=round(swing, 2), equivalent_pressure_bar=round(swing / .38, 1), pipe_rating_bar=8,
                 vacuum_that_folds_the_pipe_bar=round(2 * PVC / (1 - .38 ** 2) * (PIPE["wall"] / (.2 - PIPE["wall"])) ** 3 / 1e5, 2), restart_force_one_disc_n=round(RHO * G * SUP * math.pi * NEW["disc"] ** 2 / 4), restart_force_one_big_valve_n=round(RHO * G * SUP * math.pi * .206 ** 2 / 4),
                 runs_after_one_disc_is_opened=bool(r1["beats_min"] > 5), runs_if_all_stay_shut=bool(r0["beats_min"] > 5), push_on_the_anchor_n=round(d10["peak_m"] * RHO * G * A), piston_generator_peak_w=round(LIFT * RHO * G * A * d10["v_max"]), piston_generator_mean_w=round(V1[100] * LIFT * G))
    print("facts", facts); q = np.percentile(q100, (5, 50, 95)); print(f"water for 100 W: {q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f} L/s (5, 50, 95 %), efficiency {np.percentile(eff, 5):.2f} / {np.median(eff):.2f} / {np.percentile(eff, 95):.2f}, {len(eff)} of 240 deliver enough")
    m = dict(new_ram=money(COST, 100, 60), wheel=money(E["wheel"]["eur"], 100, 40), old_rams=money(E["ram_made"]["eur"], 100, 60)); dd = dice(eff, GEN_EUR, E["wheel"]["eur"])
    lw = little_water(float(np.median(eff))); [print("  ", x) for x in lw]; print("money", m); print("dice", dd); print("test piece", rig)
    out = dict(evidence="[SIM], prices mostly ESTIMATE", check_steel_1941=steel, check_plastic_1993=dict(fitted_on="stroke 40 mm, heads 6, 10, 14, 20 m", delivery_loss_m_per_m_s=fit[0], backflow_l=fit[1] * 1e3, points=pts), steps=chain, design=design, other_drops=drops, facts=facts, water_for_100_w_l_s=dict(p5=round(q[0], 1), median=round(q[1], 1), p95=round(q[2], 1)), efficiency=dict(p5=round(float(np.percentile(eff, 5)), 2), median=round(float(np.median(eff)), 2), p95=round(float(np.percentile(eff, 95)), 2)), parts_eur=PARTS, money=m, little_water=lw, dice=dd, test_piece={k: round(float(v), 3) for k, v in rig.items()})
    json.dump(out, open(H_ + "/magnet_ram.json", "w"), indent=1); draw(out); sketch()
