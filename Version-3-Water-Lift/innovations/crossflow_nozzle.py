"""A better nozzle and wheel shape for the printed 200 mm cross-flow wheel: what does it bring?   [SIM] strip model, checked against nine published tests.
Writes crossflow_nozzle.json and crossflow_nozzle.png.

The model. The water sheet is cut into 30 strips. Every strip is followed in small steps: nozzle, blade row inward, free space inside the wheel,
blade row outward. In each step the relative speed changes by the centrifugal field, gravity, pressure and wall friction (Haaland, printed roughness).
Losses: blunt blade edges, wrong angle at the blade (the part of the speed across the blade is lost), partial merging of the streams inside, hits on
the shaft, water through the gap at the nozzle. If the blade passages cannot swallow the water, pressure builds up in front of the wheel and the flow
falls. What does not cross stays in the pockets between the blades, is carried around and thrown out. The energy balance closes in every run.

Not first principles, chosen by hand: the shares KEDGE, MIX, KSH, FILL, and two constants that were set after looking at published tests.
CG (few blades guide the water badly) follows blade-number tests of Desai. CE (the water of one blade passage per nozzle arc ends up in the pockets)
follows the 5 m tests of Kaunda. So the model is partly tuned. Nothing was fitted to the efficiency of the other machines."""
import json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE + "/../calculations", HERE + "/../../Magnetic-Generator/05-Simulations"]
import numpy as np
from scipy.optimize import least_squares

from crossflow_model import *

R = {}

# 1. Limiting case with a known answer: no losses, no gravity, blade angle fits the flow: efficiency = cos^2 of the entry angle
a0 = rad(17); u0 = math.cos(a0) / 2; b0 = math.atan2(math.sin(a0), math.cos(a0) - u0)
ideal = dict(H=2., R1=.1, m=.68, N=400, t=0., b1=b0, S=.1 * rad(90) * math.sin(a0), W=1., arc=rad(90), gap=0., phi2=1., kedge=0., mix=0., grav=0., cg=0., ce=0., fk=0., fill=1.)
R["limiting_case"] = dict(model=round(run(jet_rpm(ideal) * u0, **ideal)[0], 4), exact=round(math.cos(a0) ** 2, 4)); print("limiting case", R["limiting_case"])

# 2. Published tests. Geometry: Adhikari and Wood 2018 (Desai, Dakers), Kaunda 2014, Popescu 2017 (also for Mockmore), Harefa (for Sammartano), Jurnal Polimesin 2024.
# Not published and assumed or worked out from the water: gaps, some throats and widths, some blade thicknesses
KAU = dict(H=5., R1=.134, m=.693, N=24, S=.8 * .068, W=.284, arc=rad(90))
POLI = dict(H=2.3, R1=.05, m=.65, N=18, S=.011, W=.080, arc=rad(34), dal=.5, psi0=rad(77), eps=5e-5, ds=.012)      # nozzle and blades scaled from its drawing
TESTS = dict(
    Desai=(dict(H=1.337, mouth=1, R1=.1524, m=.68, N=30, t=.0032, b1=rad(39), S=.089, W=.1016, arc=rad(90), psi0=rad(120)), .88, 199),
    Popescu=(dict(H=1.2, R1=.191, m=.66, N=24, S=.106, W=.462, arc=rad(125), psi0=rad(100), ds=.04), .58, 125),
    Kaunda_3m=(KAU | dict(H=3.), .668, 251), Kaunda_5m=(KAU, .79, 350), Kaunda_10m=(KAU | dict(H=10.), .736, 473),
    Mockmore=(dict(H=4.9, R1=.166, m=.66, N=20, S=.0215, W=.305, arc=rad(27), psi0=rad(75)), .68, None),
    Dakers=(dict(H=10., R1=.158, m=.67, N=20, S=.065, W=.150, arc=rad(69), psi0=rad(65)), .69, 450),
    Sammartano=(dict(H=10., R1=.0805, m=.677, N=35, t=.002, b1=rad(38.9), S=.047, W=.093, arc=rad(90), wide=1.5), .806, 757),
    Printed_100mm=(POLI, .396, 495))
rows = []
for k, (c, e, n) in TESTS.items():
    me, mn, mu = best(**c); o = run(mn, **c)[2]; assert abs(o[11]) < 1e-9, "energy balance"
    rows.append(dict(name=k, wheel_mm=round(2000 * c["R1"]), head_m=c["H"], sheet_share_of_diameter=round(c["S"] / 2 / c["R1"], 3), measured=e, model=round(me, 3), measured_over_model=round(e / me, 2), rpm_measured=n, rpm_model=round(mn), free_run_over_best_model=round(free_run(c, mn) / mn, 2)))
    print(rows[-1])
dev = np.array([100 * (r["model"] - r["measured"]) for r in rows])
R["tests"] = rows; R["test_deviation_points"] = dict(mean=round(float(dev.mean()), 1), typical=round(float(np.sqrt((dev ** 2).mean())), 1), worst=round(float(dev[np.argmax(abs(dev))]), 1)); print(R["test_deviation_points"])

MK = {3.: (.44, .59, .635, .668, .647), 5.: (.52, .65, .73, .79, .768)}; OPEN = (.2, .4, .6, .8, 1.); sheets = []      # Kaunda, table 5: same wheel, nozzle opened step by step
for H, me in MK.items():
    for o, e in zip(OPEN, me):
        S = o * .068; b = best(**(KAU | dict(H=H, S=S, arc=min(rad(90), S / (.134 * math.sin(rad(17)))))))
        sheets.append(dict(head_m=H, sheet_mm=round(1000 * S, 1), sheet_share=round(S / .268, 3), measured=e, model=round(b[0], 3)))
R["kaunda_sheet_series"] = sheets; print("Kaunda, nozzle opening", [(s["head_m"], s["sheet_mm"], s["measured"], s["model"]) for s in sheets])
R["blade_number_check"] = {n: round(best(**(TESTS["Desai"][0] | dict(N=n)))[0], 3) for n in (15, 20, 25, 30, 35, 40)}; print("blades", R["blade_number_check"])
LINES = {"20 %": (0, -.0030, .0658, 10.8), "40 %": (0, -.0060, .1519, 11.6), "60 %": (0, -.0086, .2251, 13.2), "80 %": (-.0003, -.0029, .2735, 13.4), "100 %": (-.0008, .0098, .2258, 14.)}      # torque lines printed in figure 16 of Kaunda, best speed from its table
R["kaunda_free_run_over_best"] = {k: round(float(max(np.roots([a, b, c])) if a else -c / b) / nb, 2) for k, (a, b, c, nb) in LINES.items()}; print("free run / best speed, measured lines", R["kaunda_free_run_over_best"])

# 3. Why did the printed 100 mm wheel reach only 39.6 %? Two unknowns, nozzle quality and throat, are fitted to its torque line and water; seal friction and gap are varied
TQ = np.array([(787, .27), (560, .56), (495, .65), (458, .69), (428, .72), (411, .72)]) * (1, .980665); Q0 = 220 / 60000; budgets = []
for seal in (.03, .08):
    for gap in (.001, .0015):
        def torque(n, x):
            e, Q, o = run(n, **(POLI | dict(S=x[1] / 1000, phi2=x[0], gap=gap))); return e * G * 2.3 * Q * 1000 / (n * math.pi / 30) - seal, Q, o
        x = least_squares(lambda x: [20 * (torque(n, x)[0] - T) for n, T in TQ[:4]] + [5000 * (torque(495, x)[1] - Q0)], [.75, 8.], bounds=([.4, 5], [1, 14]), diff_step=.02).x
        T, Q, o = torque(495, x); hyd = G * 2.3 * Q * 1000; w = 495 * math.pi / 30; ns = np.arange(600, 1400, 5)
        pts = dict(shaft=T * w / hyd, nozzle=1 - o[12], blunt_edges=o[1], wrong_angle_first_pass=o[2], pocket_water=o[6], second_pass_and_inside=o[4] + o[5], blade_friction=o[3], leaving_speed=o[7], gap=o[8], seals=seal * w / hyd)
        budgets.append(dict(seal_nm=seal, gap_mm=gap * 1000, nozzle_quality=round(float(x[0]), 2), throat_mm=round(float(x[1]), 1), water_l_s=round(Q * 1000, 2), torque_model=[round(float(torque(n, x)[0]), 3) for n in TQ[:, 0]], free_run_rpm=int(ns[np.argmax([torque(n, x)[0] < 0 for n in ns])]), crossing_share=round(float(o[10]), 2), points={k: round(100 * float(v), 1) for k, v in pts.items()}))
        print(budgets[-1], "sum", round(sum(budgets[-1]["points"].values()), 1))
v_in = Q0 / (190 / 60000 / 3.095); H_tot = 2.3 + v_in ** 2 / 2 / G                       # its simulation gives 3.095 m/s for 190 L/min in the inlet pipe
slope = np.polyfit(TQ[:4, 0], TQ[:4, 1], 1)[0]
R["printed_wheel"] = dict(torque_measured=[round(float(t), 3) for t in TQ[:, 1]], fits=budgets, inlet_speed_m_s=round(v_in, 2), efficiency_if_gauge_showed_static_pressure_only=round(32.8 / (G * Q0 * 1000 * H_tot), 3),
    second_pass_factor_from_torque_line=round(float(-slope) * 30 / math.pi / (Q0 * 1000 * .05 ** 2) - 1, 2))      # 1 = both passes perfect, 0 = the second pass does nothing
print({k: v for k, v in R["printed_wheel"].items() if k != "fits"})

# 4. Our wheel, 200 mm, shaft power for 100 W
import low_drop as LD
SHAFT = LD.POINTS[100]["shaft_w"] / LD.BELT; TM = .12                                    # bearing and seal friction at the wheel, Nm: ESTIMATE

def ours(drop=2., D=.2, shaft=SHAFT, u=None, **k):
    """Width is chosen so that the shaft gives the wanted power"""
    H = LD.net_head(drop, D); c = dict(H=H, R1=D / 2, m=.68, W=.1, eps=1e-4, ds=.1 * D) | k
    for _ in range(4):
        b = best(**c); n = b[1] if u is None else jet_rpm(c) * u; e, Q, o = run(n, **c); hyd = G * Q * 1000 * H; net = hyd * e - TM * n * math.pi / 30; f = shaft / net; c["W"] *= f
    c["W"] /= f; return dict(eff=net / hyd, rpm=n, u=n / jet_rpm(c), water_l_s=Q * 1000 * f, width_mm=c["W"] * f * 1000, c=c, o=o)

OLD = dict(S=.014, arc=rad(27), psi0=rad(75), N=18, t=.0025); NEW = dict(S=.045, arc=rad(90), psi0=rad(50), N=24, t=.002, b1=rad(33), gap=.001)
steps, st = [("Present concept: 14 mm, straight", ours(**OLD)["eff"])], dict(OLD)
for name, ch in (("Throat 45 mm, wrapped 90 degrees around the wheel", dict(S=.045, arc=rad(90), psi0=rad(50))), ("24 blades instead of 18", dict(N=24)), ("Blade angle 33 instead of 30 degrees", dict(b1=rad(33))), ("Blades 2 mm instead of 2.5", dict(t=.002)), ("Gap 1 mm instead of 1.5", dict(gap=.001))):
    st |= ch; steps.append((name, ours(**st)["eff"]))
R["steps"] = [dict(step=a, eff=round(b, 3), gain_points=round(100 * (b - steps[i - 1][1]), 1) if i else 0) for i, (a, b) in enumerate(steps)]
for s in R["steps"]: print(s)
new = ours(**NEW); E0 = new["eff"]; fr_new = free_run(new["c"], new["rpm"]) / new["rpm"]
R["new_shape"] = dict(eff_model=round(E0, 3), rpm=round(new["rpm"]), rim_over_jet=round(new["u"], 2), water_l_s=round(new["water_l_s"], 1), width_mm=round(new["width_mm"]), free_run_over_best_model=round(fr_new, 2), losses={k: round(100 * float(v), 1) for k, v in zip(("edges", "angle", "friction", "inside_and_shaft", "second_entry", "pocket_water", "leaving", "gap"), new["o"][1:9])}); print(R["new_shape"])

mm = lambda v: f"{v * 1000:g} mm"; dg = lambda v: f"{deg(v):.0f} deg"
scan = lambda key, vals, show=str: {show(v): round(ours(**(NEW | {key: v}))["eff"], 3) for v in vals}
R["scans"] = dict(
    throat={mm(s): round(ours(**(NEW | dict(S=s, arc=min(rad(90), s / (.1 * math.sin(rad(16.7)))))))["eff"], 3) for s in (.007, .014, .02, .03, .045, .06, .07)},
    arc_at_45_mm=scan("arc", [rad(a) for a in (45, 60, 75, 90, 105)], dg), blades=scan("N", (12, 16, 18, 20, 24, 28, 32)), blade_angle=scan("b1", [rad(a) for a in (25, 30, 33, 36, 39)], dg),
    inner_ratio=scan("m", (.60, .64, .68, .72, .76)), blade_thickness=scan("t", (.0015, .002, .0025, .003), mm), gap=scan("gap", (.0005, .001, .002, .003, .004), mm), roughness=scan("eps", (2e-5, 1e-4, 3e-4), mm),
    nozzle_quality=scan("phi2", (.80, .85, .90, .95)), blunt_edge_loss=scan("kedge", (.25, .5, 1.)), wheel_diameter={mm(D): round(ours(D=D, **(NEW | dict(S=.225 * D)))["eff"], 3) for D in (.1, .15, .2, .25)},
    speed={f"{f:.2f} x best": round(ours(u=new["u"] * f, **NEW)["eff"], 3) for f in (.7, .8, .9, 1., 1.1, 1.2, 1.3)})
for k, v in R["scans"].items(): print(k, v)
# How bad may the nozzle be? The share of the head that becomes speed is the deciding unknown. Printed 100 mm wheel: mean of the fits above
bad = float(np.mean([b["nozzle_quality"] for b in budgets])); xs = np.arange(.50, .96, .025); ys = [ours(**(NEW | dict(phi2=x)))["eff"] for x in xs]
R["nozzle_decides"] = dict(printed_wheel_nozzle=round(bad, 2), present_shape_with_that_nozzle=round(ours(**(OLD | dict(phi2=bad)))["eff"], 3), new_shape_with_that_nozzle=round(ours(**(NEW | dict(phi2=bad)))["eff"], 3),
    needed_nozzle_quality={f"{100 * goal:.1f} % if our wheel reaches {r:.2f} of the model": (round(float(np.interp(goal / r, ys, xs)), 2) if goal / r < ys[-1] else None) for goal in (.396, .50, .60) for r in (.68, .85, 1.)}); print(R["nozzle_decides"])
# Not in the model: water that escapes sideways between the nozzle cheeks and the wheel discs. A narrow wheel has much edge for little opening
side = lambda gap, W, S=.045, r=.1, press=.10: 2 * gap * rad(90) * r / (S * W) * math.sqrt(press)      # press: share of the head still pressure at the edge, ESTIMATE
R["side_gap_share_of_water"] = {f"wheel 200 mm, {w} mm wide, gap {g} mm": round(side(g / 1000, w / 1000), 3) for w in (47, 60) for g in (.5, 1, 2)} | {f"wheel 100 mm, 25 mm wide, gap {g} mm": round(side(g / 1000, .025, .0225, .05), 3) for g in (.5, 1)}; print(R["side_gap_share_of_water"])
g = np.random.default_rng(1); c0, n0 = new["c"], new["rpm"]
mc = [run(n0 * g.normal(1, .05), **(c0 | dict(gap=g.uniform(.0007, .0025), t=g.uniform(.0018, .0026), b1=rad(g.normal(33, 1.5)), S=g.normal(.045, .001), eps=g.uniform(5e-5, 3e-4), dal=g.normal(0, .15), kedge=g.uniform(.3, 1.), phi2=g.uniform(.91, .96))))[0] for _ in range(400)]
R["printing_errors"] = dict(spread_points=round(100 * float(np.std(mc)), 1), worst_5_pct_points=round(100 * float(np.percentile(mc, 5) - np.median(mc)), 1)); print("printing errors", R["printing_errors"])

# 5. Planning value: model result times the share of the model that real machines reached. The model alone is not trusted
ratio = {r["name"]: r["measured_over_model"] for r in rows}; low = {k: ratio[k] for k in ("Desai", "Popescu", "Kaunda_3m", "Printed_100mm")}      # the four tests at 3 m of drop and less
PLAN = dict(measured=.396, cautious=.50, hopeful=.63)
R["planning"] = dict(low_drop_tests={k: dict(measured_over_model=v, our_wheel=round(E0 * v, 2)) for k, v in low.items()}, chosen=PLAN); print(R["planning"])
RIM = .49; table = []                                                                     # rim speed / jet speed: best point of Kaunda at 5 m and of the model
for drop in (1.5, 2., 3., 4.):
    for k, e in PLAN.items():
        H = LD.net_head(drop, .2); jet = math.sqrt(2 * G * H); u = LD.RIM if k == "measured" else RIM; n = 60 / (math.pi * .2) * u * jet; q = SHAFT / e / (1000 * G * H)
        W = LD.width(q, H, .2) if k == "measured" else q / (.97 * jet * .045); gen = LD.POINTS[100]["rpm"]
        table.append(dict(drop_m=drop, case=k, wheel_eff=e, water_l_s=round(q * 1000, 1), water_to_dc=round(100 / (q * 1000 * G * drop), 3), wheel_rpm=round(n), belt=round(gen / n, 1), width_mm=round(W * 1000), throat_mm=14 if k == "measured" else 45, torque_nm=round(SHAFT / (n * math.pi / 30), 1))); print(table[-1])
R["our_machine"] = table; gen = LD.POINTS[100]["rpm"]; v2 = float(LD.volt(24, gen * 2))
R["free_run_limits"] = dict(allowed_by_magnets=round(LD.MAX_RPM / gen, 2), open_v_at_2_0=round(v2, 1), allowed_by_57_v=round(2 * 57 / v2, 2), measured_thick_sheets=[R["kaunda_free_run_over_best"][k] for k in ("80 %", "100 %")], model=round(fr_new, 2)); print(R["free_run_limits"])
R["reference_water_2m_if_static_gauge"] = round(SHAFT / R["printed_wheel"]["efficiency_if_gauge_showed_static_pressure_only"] / (G * LD.net_head(2., .2)), 1); print("water at 2 m if the old test used static pressure", R["reference_water_2m_if_static_gauge"])

# 6. Money: same machine, same water. 2,205 EUR as in economics.py; the narrower wheel saves about 1.4 kg of filament (ESTIMATE)
from house_gain import gain
pts = sorted(LD.POINTS); H2 = LD.net_head(2., .2); money = []
def dc_of(shaft):
    """Generator output for a shaft power; above 100 W the electronics cap it, below 40 W straight line to zero (kind to the weak case)"""
    return float(np.interp(shaft, [0.] + [LD.POINTS[p]["shaft_w"] for p in pts], [0.] + pts))
for q in (8, 10, 12, 15, 19):
    for k, e in PLAN.items():
        w = dc_of(q * G * H2 * e * LD.BELT); kwh = gain(w); eur = 2205 if k == "measured" else 2170; left = kwh * .33 - 40
        money.append(dict(water_l_s=q, case=k, dc_w=round(w), kwh_a=round(kwh), eur=eur, eur_per_yearly_kwh=round(eur / kwh, 1), payback_y=round(eur / left) if left > 0 else None)); print(money[-1])
R["money_2m"] = money

# 7. The test that decides: A is a full copy of the published wheel and nozzle (first fit above), B is our shape at half size, gap .5 mm
T = dict(H=2., R1=.05, m=.68, N=24, t=.0015, b1=rad(33), eps=1e-4, ds=.010, gap=.0005); seal = budgets[0]["seal_nm"]
A = POLI | dict(H=2., S=budgets[0]["throat_mm"] / 1000, phi2=budgets[0]["nozzle_quality"], gap=.001); B = T | dict(S=.0225, W=.025, arc=rad(90)); test = {}
for k, c in dict(A_nozzle_as_published=A, B_new_nozzle=B).items():
    e, n, u = best(**c); Q = run(n, **c)[1]; w = n * math.pi / 30; hyd = G * 2 * Q * 1000; P = e * hyd - seal * w
    test[k] = dict(water_l_s=round(Q * 1000, 1), rpm=round(n), torque_nm=round(P / w, 2), shaft_w=round(P, 1), eff_model=round(P / hyd, 3))
err = dict(water=.015, head=.01, torque=.02, speed=.002); test["error_relative"] = round(math.sqrt(sum(v * v for v in err.values())), 3); R["test"] = test; print(test)
json.dump(R, open(HERE + "/crossflow_nozzle.json", "w"), indent=1)

# 8. Picture
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, ORANGE, INK, MUT, GRID, GREY = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7", "#7b8490"
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
f = plt.figure(figsize=(10, 5.9), dpi=130); a = f.add_axes([.075, .115, .895, .68])
f.text(.03, .945, "A thick water sheet works better than a thin one", fontsize=16, weight="bold")
f.text(.03, .892, "Measured efficiency of cross-flow wheels. Lines: one 268 mm wheel, its nozzle opened step by step (Kaunda, 2014)", fontsize=11.5, color=MUT)
for s in ("top", "right", "left"): a.spines[s].set_visible(False)
a.spines["bottom"].set_color("#c2c2c2"); a.grid(axis="y", color=GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0)
for H, col in ((5., BLUE), (3., ORANGE)):
    p = [s for s in sheets if s["head_m"] == H]; a.plot([100 * s["sheet_share"] for s in p], [100 * s["measured"] for s in p], color=col, lw=2, marker="o", ms=8, mec="white", mew=1.5, label=f"268 mm wheel, {H:.0f} m of drop", zorder=4)
for k, txt, dx, dy, ha in (("Printed_100mm", "Printed, 100 mm, 2.3 m", .5, -1.0, "left"), ("Mockmore", "332 mm, 4.9 m", -.4, -1.0, "right"), ("Popescu", "382 mm, 1.2 m", .5, -1.0, "left"), ("Dakers", "316 mm, 10 m", -.4, .1, "right"), ("Desai", "305 mm, 1.3 m", .5, -1.0, "left"), ("Sammartano", "161 mm, about 10 m", .5, -1.0, "left")):
    r = next(r for r in rows if r["name"] == k); s = np.mean([b["throat_mm"] for b in budgets]) if k == "Printed_100mm" else 100 * r["sheet_share_of_diameter"]
    a.scatter(s, 100 * r["measured"], s=70, color=GREY, edgecolor="white", linewidth=1.5, zorder=5); a.text(s + dx, 100 * r["measured"] + dy, txt, ha=ha, fontsize=11, color=INK, zorder=6)
for v, t in ((7, "present concept,\n14 mm"), (22.5, "proposed,\n45 mm")): a.axvline(v, color=MUT, lw=1.5, ls=(0, (6, 4)), zorder=1); a.text(v + .25, 31.0, t, color=MUT, fontsize=11, va="bottom")
a.scatter([], [], s=70, color=GREY, label="other wheels, each at its best point"); a.legend(loc="lower left", bbox_to_anchor=(-.012, .985), ncol=3, frameon=False, labelcolor=INK, handlelength=1.6, columnspacing=1.8)
a.set(xlim=(2.2, 35.5), ylim=(30, 95), xlabel="thickness of the water sheet at the nozzle, % of the wheel diameter", ylabel="efficiency, %"); f.savefig(HERE + "/crossflow_nozzle.png"); plt.close(f)
