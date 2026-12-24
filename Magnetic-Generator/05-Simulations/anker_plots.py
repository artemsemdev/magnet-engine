"""Pictures for the report from anker_house.json and stream_map.json -> plots/house_energy.png, plots/generator_balance.png"""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(HERE, "anker_house.json"))); M = json.load(open(os.path.join(HERE, "stream_map.json"))); C, Q = J["cases"], J["model"]
BG, INK, MUT, GRID, COL = "#ffffff", "#191919", "#666666", "#e7e7e7", ("#257de0", "#f47230", "#00b894")
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial"], "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "figure.facecolor": BG, "axes.facecolor": BG})
def bare(ax): [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]; ax.tick_params(length=0, colors=MUT)

def house():
    a, b, c = (np.array(C[k]["monthly_kwh"], float) for k in ("sun_sb4", "sun_gen_100", "sun_gens_2")); d = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]); doy = np.cumsum(d) - d / 2; need = J["house_kwh"] * d / 365.25 * (1 + .15 * np.cos(2 * np.pi * (doy - 15) / 365.25)); x = np.arange(12)
    fig, ax = plt.subplots(figsize=(10, 5.4)); bot = np.zeros(12); W = .62
    for v, col, n in ((a, COL[0], "4 solar modules"), (b - a, COL[1], "+ first magnet generator, 100 W"), (c - b, COL[2], "+ second magnet generator")): ax.bar(x, v, W, bottom=bot, color=col, edgecolor=BG, linewidth=1.6, label=n, zorder=3); bot = bot + v
    for i, n in enumerate(need): ax.plot([i - .42, i + .42], [n, n], color=INK, lw=2, zorder=4, solid_capstyle="round", label="need of the house" if i == 0 else None)
    for i in (0, 11): ax.text(i, bot[i] + 5, f"{100 * bot[i] / need[i]:.0f} %", ha="center", fontsize=10.5, color=INK)
    ax.set_xticks(x, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()); ax.set_ylabel("kWh per month", color=MUT); ax.set_ylim(0, 440); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); bare(ax)
    ax.legend(loc="upper left", ncols=4, frameon=False, fontsize=10, bbox_to_anchor=(-.01, 1.02), handlelength=1.2, columnspacing=1.6)
    fig.suptitle("In December one generator more than doubles the energy", x=.075, y=.965, ha="left", fontsize=15, weight="bold"); fig.text(.075, .885, "Energy from the Anker battery for a house with 3,500 kWh a year, the mains supplies the rest. Simulation, not tested.", fontsize=10, color=MUT)
    fig.subplots_adjust(left=.075, right=.985, top=.85, bottom=.07); fig.savefig(os.path.join(HERE, "plots/house_energy.png"), dpi=150); plt.close(fig)

def balance():
    o = M["operating"][-1]; hyd = o["water_l_s"] * 9.81 * M["net_head_m"]; full = o["water_l_s"] * 9.81 * M["static_drop_m"]
    run = Q["uptime"] * (1 - Q["frost_days_pct"] / 100)
    S = [("Water, 11 m of drop", full), ("At the nozzles", hyd), ("Shaft", o["shaft_w"]), ("Generator output, DC", o["dc_w"]), ("Taken by the Anker", o["dc_w"] * Q["tracker"]), ("Average over the year, minus valves", (o["dc_w"] * Q["tracker"] - Q["water_stop_w"]) * run)]
    fig, ax = plt.subplots(figsize=(10, 4.1)); y = np.arange(len(S))[::-1]; ax.barh(y, [v for _, v in S], .56, color=COL[0], zorder=3)
    for k, (n, v) in zip(y, S): ax.text(v + 3, k, f"{v:.0f} W", va="center", fontsize=11, weight="bold" if "output" in n else "normal")
    ax.set_yticks(y, [n for n, _ in S], fontsize=11, color=INK); ax.set_xlim(0, 260); ax.set_xticks([]); bare(ax); ax.spines["bottom"].set_visible(False); ax.tick_params(axis="y", colors=INK)
    fig.suptitle("From the stream to the battery: one generator at full load", x=.02, y=.96, ha="left", fontsize=15, weight="bold"); fig.text(.02, .855, f"{o['water_l_s']} L/s. Runner efficiency 65 %, tracker 92 %, running time {100 * run:.0f} % are estimates. Simulation, not tested.", fontsize=10, color=MUT)
    fig.subplots_adjust(left=.29, right=.985, top=.82, bottom=.03); fig.savefig(os.path.join(HERE, "plots/generator_balance.png"), dpi=150); plt.close(fig); print(S)
if __name__ == "__main__": house(); balance()
