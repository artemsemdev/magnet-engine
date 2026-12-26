"""Draws scheme.png (the circle and the version with a stream) and result.png (liters that come back) from plant.json and wheels.json."""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); P, W = json.load(open("plant.json")), json.load(open("wheels.json"))
BLUE, ORANGE, GRAY, INK, MUT, WATER, SOFT, GRID = "#257de0", "#f47230", "#9aa3ad", "#1b1f24", "#5a6270", "#8cc4f5", "#eef1f4", "#e4e7eb"
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK})
def box(a, x, y, w, h, t, c=SOFT, tc=INK, fs=12): a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.12", fc=c, ec="none", zorder=4)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", color=tc, fontsize=fs, zorder=5, linespacing=1.2)
def pipe(a, x, y, lw=7): a.plot(x, y, color=WATER, lw=lw, solid_joinstyle="round", zorder=2)
def height(a, x, y0, y1, t): a.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<|-|>", color=MUT, lw=1.2, shrinkA=0, shrinkB=0)); a.text(x - .12, (y0 + y1) / 2, t, color=MUT, rotation=90, va="center", ha="right")
f = plt.figure(figsize=(14, 7.6), dpi=120); f.text(.025, .945, "The artificial stream: the circle runs dry, with a real stream it works", fontsize=18, weight="bold"); f.text(.025, .905, "Pond 4 m above the rams, water lifted to 9.8 m. Calculated and simulated, nothing was built", fontsize=12.5, color=MUT)
A = [f.add_axes([.02, .02, .47, .86]), f.add_axes([.51, .02, .47, .86])]
for a in A: a.set(xlim=(-1, 12), ylim=(-2.1, 11.6)); a.axis("off"); a.add_patch(Rectangle((-1, -.06), 13, .12, color="#cfd5db"))
u = round(P["rounds_l"][1]); a = A[0]; a.text(-.9, 11.1, "In a circle", fontsize=15, weight="bold")
a.add_patch(Rectangle((.3, 3.6), 2.6, .8, fc=WATER, ec=INK, lw=1.5, zorder=3)); a.text(1.6, 4, "pond: 100 L", ha="center", va="center", zorder=5); [a.plot([x, x], [0, 3.6], color=GRAY, lw=3, zorder=1) for x in (.5, 2.7)]
pipe(a, [2.9, 4.1], [3.7, .7], 10); box(a, 3.9, .1, 1.7, 1.2, "rams", ORANGE, "white"); pipe(a, [5.3, 5.3, 6.6], [1.2, 10.1, 10.1], 5); a.text(5.05, 7.3, f"{u} L up", ha="right", color=BLUE, weight="bold", fontsize=13)
a.add_patch(Rectangle((6.6, 9.3), 2, 1, fc="white", ec=INK, lw=1.5, zorder=3)); a.add_patch(Rectangle((6.65, 9.35), 1.9, .6, color=WATER, zorder=3)); a.text(7.6, 10.55, "tank", ha="center"); pipe(a, [7.6, 7.6], [9.3, 6.0], 5); box(a, 6.55, 4.6, 2.1, 1.4, "generators\nor wheels", BLUE, "white")
pipe(a, [6.55, 3.4, 2.4, 2.4], [5.1, 5.1, 5.1, 4.4], 5); a.text(4.95, 4.45, f"{u} L back", ha="right", color=BLUE, weight="bold", fontsize=13); a.annotate("", (9.6, .55), (5.65, .55), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=4)); a.text(7.6, .85, f"{100 - u} L run out", ha="center", color=ORANGE, weight="bold", fontsize=13)
r = P["rounds_l"]; a.text(5.5, -.75, f"Left in the pond: 100, {r[1]:.0f}, {r[2]:.0f}, {r[3]:.0f} L", ha="center", fontsize=13.5, weight="bold", color=ORANGE); c = next(x for x in P["circle"] if x["rams"] == 1 and "bottom" in x["generators_stand"]); a.text(5.5, -1.45, f"1 m³ with one ram: empty after {c['runs_s']:.0f} s, {c['into_battery_wh']:.0f} Wh in the battery", ha="center", color=MUT)
height(a, 10.9, 0, 9.8, "9.8 m"); height(a, -.35, 0, 4, "4 m")
one = next(x for x in P["with_a_stream"] if x["drop_m"] == 4 and x["rams"] == 1); s = next(x for x in P["supply_pipe"] if x["rams"] == 1 and x["slope_pct"] == 3); a = A[1]; a.text(-.9, 11.1, "With a stream", fontsize=15, weight="bold")
a.add_patch(Polygon([(-1, 0), (-1, 4.9), (.1, 4.75), (2.1, 3.4), (3.6, 0)], color="#e3e7eb", zorder=0)); pipe(a, [-1, .3], [4.95, 4.35], 11); a.text(-.9, 6.0, f"supply pipe along the slope\n{s['pipe']}, {s['length_m']} m at {s['slope_pct']} % of slope", va="bottom", linespacing=1.3)
a.add_patch(Rectangle((.3, 3.6), 2.2, .8, fc=WATER, ec=INK, lw=1.5, zorder=3)); a.text(1.4, 4, "small pond", ha="center", va="center", zorder=5); pipe(a, [2.5, 4.3], [3.7, .7], 10); box(a, 4.1, .1, 1.7, 1.2, "1 or 2\nrams", ORANGE, "white")
box(a, 6.1, 1.6, 1.7, 1.5, "air vessel\n0.96 bar", SOFT, INK, 11); pipe(a, [5.0, 5.0, 6.1], [1.2, 2.35, 2.35], 5); pipe(a, [7.8, 9.0, 9.0], [2.35, 2.35, 1.4], 5); box(a, 8.0, .1, 2.2, 1.4, "magnet\ngenerator", BLUE, "white"); a.annotate("", (12, -.45), (4.9, -.45), arrowprops=dict(arrowstyle="-|>", color=WATER, lw=6)); a.text(11.9, -1.0, "", ha="right")
a.text(7.6, 3.45, f"{one['lifted_l_s']:.2f} L/s, as strong\nas from 9.8 m. No tank needed", ha="center", color=BLUE, weight="bold", fontsize=12, linespacing=1.3, va="bottom"); a.text(3.75, 2.9, f"{one['stream_l_s']} L/s", color=BLUE, weight="bold")
a.add_patch(Rectangle((8.4, 8.4), 1.6, .8, fc="none", ec=GRAY, lw=1.3, ls=(0, (4, 3)))); a.text(9.2, 9.45, "open tank only where a hill\nis there already", ha="center", color=MUT, fontsize=11, linespacing=1.3); a.plot([9.2, 9.2], [8.4, 5.3], color=GRAY, lw=1.3, ls=(0, (4, 3)))
two = next(x for x in P["with_a_stream"] if x["rams"] == 2); a.text(5.5, -1.05, f"{one['watts']:.0f} W day and night with one ram, {two['watts']:.0f} W with two", ha="center", fontsize=13.5, weight="bold", color=BLUE); a.text(5.5, -1.75, "The stream brings new water, so nothing has to go back up", ha="center", color=MUT); height(a, 11.4, 0, 4, "4 m")
f.savefig("scheme.png"); plt.close(f)
f = plt.figure(figsize=(11, 6.2), dpi=130); a = f.add_axes([.36, .10, .60, .70]); f.text(.03, .94, "However we build the circle, never more water comes back than was there", fontsize=15.5, weight="bold"); f.text(.03, .885, "Liters back in the pond from 100 L after one round. All energy goes into the pumps, nothing into the battery. Calculated", fontsize=11, color=MUT)
K = [("real parts", ORANGE), ("very good industrial parts", BLUE), ("perfect, no losses at all", GRAY)]; R = W["liters_back_after_one_round"]
for i, x in enumerate(R):
    for k, (n, c) in enumerate(K): y = -i - (k - 1) * .27; a.barh(y, x[n], .24, color=c, label=n if i == 0 else None); a.text(x[n] + 1, y, f"{x[n]:.0f}", va="center", fontsize=10)
a.axvline(100, color=INK, lw=1.4, ls=(0, (4, 3))); a.text(101.5, .72, "needed: more\nthan 100", fontsize=10.5, va="center", linespacing=1.2); a.set_yticks([-i for i in range(len(R))], [x["way"].replace(", ", ",\n", 1).replace(": ", ":\n", 1).replace(" one below", "\none below").replace(" under the", "\nunder the") for x in R], color=INK, fontsize=10.5); a.set(xlim=(0, 122), ylim=(-len(R) + .45, 1.0)); a.legend(frameon=False, ncols=3, loc="lower left", bbox_to_anchor=(-.55, 1.0), fontsize=10.5)
for s in ("top", "right", "left"): a.spines[s].set_visible(False)
a.spines["bottom"].set_color("#b8bec6"); a.grid(axis="x", color=GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0, colors=MUT); a.tick_params(axis="y", labelcolor=INK); f.savefig("result.png"); plt.close(f)
