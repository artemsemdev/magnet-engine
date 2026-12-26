"""Draws the proof charts from the json files of the calculations. Writes ../images/proof_*.png"""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f"{H}/{n}.json"))
BLUE, ORANGE, GRAY, INK, MUT, GRID = "#257de0", "#f47230", "#9aa3ad", "#1b1f24", "#5a6270", "#e4e7eb"
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
def frame(title, sub, box, size=(10, 5.9), grid="x"):
    f = plt.figure(figsize=size, dpi=130); a = f.add_axes(box); f.text(.03, .945, title, fontsize=16, weight="bold"); f.text(.03, .892, sub, fontsize=11.5, color=MUT)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color("#b8bec6"); a.grid(axis=grid, color=GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); return f, a

def loop():
    d = J("loop_sim"); c = {x["name"]: x["gain_kwh"] for x in d["cases"]}
    rows = [("Straight into the battery", d["four_more_modules_kwh"], BLUE), ("Through a 1 m³ tank, real machines", c["tank 1 m3"], ORANGE), ("Through a 10 m³ tank, real machines", c["tank 10 m3"], ORANGE), ("Through a 200 m³ tank, real machines", c["tank 200 m3"], ORANGE), ("Through a 1 m³ tank, no losses at all", c["no losses at all, tank 1 m3, 4 generators"], GRAY)]
    f, a = frame("Pumping water up with the sun throws away most of the electricity", "What the house gains in a year from the same 4 extra solar modules. Simulation, 20 years of weather", [.36, .10, .58, .74])
    for i, (n, v, col) in enumerate(rows): a.barh(-i, v, .56, color=col); a.text(v + 9, -i, f"{v:.0f} kWh", va="center", weight="bold" if i == 0 else "normal")
    a.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], color=INK); a.set(xlim=(0, 720), xlabel="kWh a year"); f.savefig(H + "/../images/proof_loop.png"); plt.close(f)

def ram():
    d = J("check_ram")["points"]; f, a = frame("Our ram simulation against rams measured in 1941", "Water pumped, 4-inch ram, supply head 2.74 m. Dots: measured. Lines: simulated, nothing adjusted to the results", [.085, .11, .88, .70], grid="y")
    for (s, col, txt) in (("4 inch, valve shuts at 3.19 ft/s", BLUE, "0.97 m/s"), ("4 inch, valve shuts at 2.25 ft/s", ORANGE, "0.69 m/s"), ("4 inch, valve shuts at 1.35 ft/s", "#00a884", "0.41 m/s")):
        p = [x for x in d if x["series"] == s]; x = [q["head_m"] for q in p]; a.plot(x, [q["pumped_sim_l_s"] for q in p], color=col, lw=2.4, marker="o", ms=0, label=txt); a.scatter(x, [q["pumped_measured_l_s"] for q in p], color=col, s=60, edgecolor="white", linewidth=1.5, zorder=4)
    a.legend(title="waste valve shuts at", loc="upper right", frameon=False, title_fontsize=11.5, alignment="left", labelcolor=INK, handlelength=1.4)
    a.axvspan(8.8, 11.5, color="#eaf2fd", zorder=0); a.text(12.0, 1.16, "pressure our\ngenerator needs", color=MUT, fontsize=11, va="top"); a.set(xlim=(5, 62), ylim=(0, 1.2), xlabel="delivery head, m", ylabel="liters per second"); f.savefig(H + "/../images/proof_ram.png"); plt.close(f)

def cost():
    d = {w["key"]: w for w in J("economics")["ways"]}
    rows = [("modules", "4 more solar modules, no water", GRAY), ("v1", "Version 1, stream with 11 m of drop", GRAY), ("wheel", "Our generator with a printed wheel, 2 to 3 m", BLUE), ("bought", "Bought low-drop turbine, 2 m, 20 L/s", BLUE), ("ram_made", "5 home-made rams lift the water, 2 m", ORANGE), ("wind", "Version 2, wind, 4 m/s", GRAY), ("ram_bought", "5 bought rams lift the water, 2 m", ORANGE), ("loop", "Sun, pump and 1 m³ tank at 11 m", ORANGE), ("hole_co2_100", "CO2 falling down a 100 m borehole", ORANGE), ("hole_best", "Vapor from a 2,786 m borehole, best fluid", ORANGE), ("hole_deep", "Steam from a 2,786 m borehole", ORANGE)]
    f, a = frame("Every way that lifts the water costs more than using the source directly", "Cost of the parts for each kWh the house gains per year. Each step to the right is ten times more", [.38, .10, .58, .75], (10, 6.6)); a.set_xscale("log")
    for i, (k, n, c) in enumerate(rows):
        v = d[k]["eur_per_yearly_kwh"]; a.plot([.8, v], [-i, -i], color=GRID, lw=2, zorder=1); a.scatter(v, -i, s=95, color=c, zorder=4, edgecolor="white", linewidth=1.5); a.text(v * 1.32, -i, f"{v:,.1f} EUR" if v < 10 else f"{float(f'{v:.2g}'):,.0f} EUR", va="center")
    a.minorticks_off(); a.set_yticks([-i for i in range(len(rows))], [r[1] for r in rows], color=INK); a.set(xlim=(.8, 6e6), xlabel="EUR per yearly kWh, logarithmic scale"); a.set_xticks([1, 10, 100, 1000, 1e4, 1e5, 1e6], ["1", "10", "100", "1,000", "10,000", "100,000", "1 million"])
    h = [plt.Line2D([], [], marker="o", ls="", ms=9, color=c, label=t) for c, t in ((ORANGE, "water is lifted"), (BLUE, "small drop used directly"), (GRAY, "for comparison"))]; a.legend(handles=h, loc="upper right", frameon=False, labelcolor=INK); f.savefig(H + "/../images/proof_cost.png"); plt.close(f)

if __name__ == "__main__": loop(); ram(); cost()
