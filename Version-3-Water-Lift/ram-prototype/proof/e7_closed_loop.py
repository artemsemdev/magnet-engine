"""Experiment 7: can the ram feed itself? The losses of the finished module are switched off step by step, all together and one after the other. If anywhere more than 100 % comes out, a closed loop is possible.   [SIM]
Writes e7_closed_loop.json and e7_closed_loop.png, about 5 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_ + "/../studies", H_ + "/../../calculations"]
from ram_model import ram, moving, G
from e5_module import TABLE, OWN, WEIGHT, SUP, LIFT
M = moving(.080, OWN)
def module(pipe=1., entrance=1., valve=1., out=1., disc=1., fine=1, T=40.):
    """Every number is the share of this loss that is left. The holding force shrinks with the valve loss, so that the discs still shut at the same speed of the water. Energy that was already in the pipe when the counting started (up to 1.6 %) is taken out, otherwise one run would show 100.5 %."""
    r = ram(5., .0968, .0066, 3.2e9, SUP, LIFT, 4, .080, .063, .015, M * disc, weight=4 * WEIGHT * valve, magnet=4 * 1.57 * valve, g0=.005, f=.0175 * pipe, k_in=-1 + 1.35 * entrance + 1e-6, k0=.25 * valve, km=1.5 * out, low=-60., n=int(30 * fine), T=T, table=(TABLE[0], [k * valve for k in TABLE[1]], TABLE[2]))
    e = r["energy"]; return dict(back_pct=round(100 * float(e[5] / (e[0] - e[6])), 1), found_again_pct=round(100 * float(sum(e[1:]) / e[0]), 2), beats_min=round(r["beats_min"]))
def job(k): return module(**k)
if __name__ == "__main__":
    left = [1., .5, .2, .1, .05, .02, .01]; J = [dict(pipe=s, entrance=s, valve=s, out=s, disc=max(s, .05), fine=1 if s > .03 else 2) for s in left]; one = [("pipe friction", dict(pipe=0.)), ("entrance", dict(entrance=0.)), ("waste valves", dict(valve=.02)), ("delivery valve", dict(out=.01))]
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(job, J + [k for _, k in one]))
    A = [dict(losses_left_pct=round(100 * s), **q) for s, q in zip(left, r)]; B = [dict(without=n, **q) for (n, _), q in zip(one, r[len(left):])]; [print(q) for q in A + B]
    D = {q["drop_m"]: q for q in json.load(open(H_ + "/e5_module.json"))["drops"]}[2.]; Q, q = D["stream_l_s"][1], D["delivers_l_s"][1]; W = json.load(open(H_ + "/e6_money.json"))["systems"][0]["watts"]; t = 1000 / (Q - q)
    loop = dict(tank_l=1000, height_m=2., in_the_tank_wh=round(1000 * G * 2 / 3600, 2), module_takes_l_s=Q, comes_back_l_s=q, empty_after_s=round(t), into_the_battery_wh=round(W * t / 3600, 2), generator_w=round(W), pump_that_lifts_all_water_back_w=round(Q * G * 2 / .6), note="Pump with 60 % efficiency. The generator water runs back into the tank for free, although it would have to stay 2 m higher"); print(loop)
    best = max(q["back_pct"] for q in A + B); json.dump(dict(evidence="[SIM]", all_losses_smaller=A, one_loss_switched_off=B, highest_pct=best, one_tank=loop), open(H_ + "/e7_closed_loop.json", "w"), indent=1)
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(11, 5), dpi=130); f.text(.025, .93, "Even a ram without losses only gives back what it got", fontsize=16, weight="bold"); f.text(.025, .87, "Share of the energy of the falling water that comes out behind the ram. Simulation of the finished module, 2 m of drop", fontsize=10.5, color=C.GRAY); a = f.add_axes([.07, .14, .88, .65])
    x = range(len(A)); a.plot(x, [q["back_pct"] for q in A], color=C.BLUE, lw=2.4, marker="o", ms=7); a.axhline(100, color=C.INK, lw=1.2); a.text(0, 102, "A closed loop needs more than this line", fontsize=10.5, color=C.INK); a.set_xticks(x, [f"{q['losses_left_pct']} %" for q in A]); a.set(ylim=(50, 112), xlabel="losses that are left (100 % = the module as designed)"); a.set_yticks(range(50, 101, 10), [f"{v} %" for v in range(50, 101, 10)])
    for i, q in enumerate(A): a.annotate(f"{q['back_pct']:.0f} %" if q["back_pct"] < 99 else f"{q['back_pct']} %", (i, q["back_pct"]), (0, -18), textcoords="offset points", ha="center", fontsize=10.5, color=C.INK)
    for k in ("top", "right", "left"): a.spines[k].set_visible(False)
    a.spines["bottom"].set_color("#b8bec6"); a.grid(axis="y", color=C.GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); f.savefig(H_ + "/e7_closed_loop.png"); plt.close(f)
