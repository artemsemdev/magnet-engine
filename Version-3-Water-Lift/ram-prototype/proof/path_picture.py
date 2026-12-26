"""Draws the research path of the ram module from the results of the experiments. Writes ../images/research_path.png"""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f"{H}/{n}.json")); M, L, K, S = J("e5_module"), J("e7_closed_loop"), J("e4b_strength"), J("e6_money")
BLUE, ORANGE, GREEN, INK, MUT, SOFT = "#257de0", "#f47230", "#00a884", "#1b1f24", "#5a6270", "#eef1f4"; plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "text.color": INK})
k = {q["smallest_gap_mm"]: q for q in M["knob"]}; V, W = J("e4d_valve_hit"), J("e8_restart"); one = next(o for o in S["same_water"] if o["drop_m"] == 4. and o["stream_l_s"] == 6.)
R = [("Has somebody solved it already?", "Makers, papers, patents", "Good pumps, but 10 W of electricity at most", "Own design", "Copy the proven details", BLUE),
     ("Can we trust our ram model?", "Energy, theory, 2nd model, 2 real rams", "Within 5 points of the measured rams", "Go on", "With a safety factor for reality", BLUE),
     ("Do small valves in a wide box help?", "Flow simulation, 24 cases and one in 3D", "Only a third of the force arrives", "Changed", "Wide chamber, 15 mm stroke", BLUE),
     ("Do magnets save water?", "Magnet field and 300 random cases", f"No. But they set {k[15]['stream_l_s'][1]:.1f} to {k[7]['stream_l_s'][1]:.1f} L/s by hand", "Kept", "As tuning knobs", BLUE),
     ("Is it strong enough?", f"Worst case, {K['million_beats_a_year']} million beats a year", f"First valve rod breaks in days: {V['hits'][0]['rod_swing_mpa']:.0f} MPa", "Changed", "Tube around it: 21 MPa at most", BLUE),
     ("Can it push a wheel as well?", "Two models", "8 W from the waste water", "Stopped", "A plain slow wheel is better", ORANGE),
     ("Can it feed itself in a closed loop?", "All losses switched off", f"{L['highest_pct']} % at best, never more than 100 %", "Stopped", "A law of nature", ORANGE),
     ("Does it start again by itself?", "20 random cases, and 3 tests that must fail", f"{W['restart_from_standstill'][3]['starts']} with a magnet, {W['restart_from_standstill'][0]['starts']} without", "Solved", "Starter magnet, no electricity", BLUE),
     ("Does it survive a hostile check?", "20 objections, each one calculated again", "Knobs could slide, the safety valve was too high", "Changed", "New knob, cup, valve and flap", BLUE),
     ("Is it cheaper than a wheel?", "From the stream to the kWh of the house", f"No. But {one['ram']['watts']:.0f} in place of {one['wheel']['watts']:.0f} W at 6 L/s, 4 m", "Build one", "Measure it, then decide", GREEN)]
f = plt.figure(figsize=(14, 11.69), dpi=120); a = f.add_axes([0, 0, 1, 1]); a.set(xlim=(0, 14), ylim=(-3.09, 8.6)); a.axis("off"); a.text(.35, 8.13, "The path to our ram", fontsize=18, weight="bold"); a.text(.35, 7.78, "Ten questions, each answered by a test on the computer. Nothing was built", fontsize=12.5, color=MUT); a.plot([.65, .65], [6.8, -2.47], color="#cfd5db", lw=3, zorder=1)
for x, t in ((1.15, "Question"), (4.7, "How we tested it"), (8.0, "What we found"), (11.55, "Decision")): a.text(x, 7.3, t, fontsize=11.5, color=MUT)
for i, (q, h, r, d, why, c) in enumerate(R):
    y = 6.8 - i * 1.03; a.add_patch(FancyBboxPatch((1., y - .4), 12.75, .8, boxstyle="round,pad=0,rounding_size=.1", fc="#eafaf5" if c == GREEN else SOFT, ec="none", zorder=0)); a.add_patch(Circle((.65, y), .24, fc=c, ec="white", lw=2, zorder=3)); a.text(.65, y, str(i + 1), color="white", ha="center", va="center", weight="bold", fontsize=11.5, zorder=4)
    a.text(1.15, y, q, va="center", weight="bold", fontsize=11.5); a.text(4.7, y, h, va="center", fontsize=11); a.text(8.0, y, r, va="center", fontsize=11); a.text(11.55, y + .14, d, va="center", weight="bold", fontsize=11.5); a.text(11.55, y - .14, why, va="center", fontsize=10, color=MUT)
f.savefig(H + "/../images/research_path.png"); plt.close(f)
