"""Experiment 2b: does the improved ram model still agree with two rams that others measured?   [CHECK]
Three versions of the model: the old one; the closing force from the flow simulation (about 45 % of pressure x area when open); also the water that the discs push. Writes e2b_measured_rams.json, about 10 s."""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../studies", H + "/../../innovations", H + "/../../calculations"]
import magnet_ram as M; from ram_model import ram
VERSIONS = {"old model": (1., 0.), "closing force from flow simulation": (.45, 0.), "and discs push water": (.45, 1.)}
def adapter(share, disp):
    """The checks in magnet_ram.py call the ram with a slot (cd x rim x opening). Here the same slot is given to the new model as a table."""
    def f(L, d, wall, e_mod, H_, h, valves, disc, S, m, weight=0., cd=.55, own_weight=True, **k):
        x = np.linspace(S / 40, S, 40); hole = disc * .9; K = (math.pi * hole ** 2 / 4 / (cd * math.pi * disc * x)) ** 2; return ram(L, d, wall, e_mod, H_, h, valves, disc, hole, S, m, weight=weight * (share if own_weight else 1.), table=(x, K, 1 - (1 - share) * x / S), disp=disp, **k)
    return f
def steel(v): M.ram = adapter(*VERSIONS[v]); return M.check_steel()                                    # its weight belongs to the measured speed at which the valve starts to close
def plastic(a): v, st, h, km, Vb = a; g = adapter(*VERSIONS[v]); M.ram = lambda *b, **k: g(*b, own_weight=False, **k); return M.warwick((st, h, km, Vb))
if __name__ == "__main__":
    out = {}; grid = [(km, vb) for km in (3, 5, 7, 9, 11) for vb in (0., 2e-5, 4e-5, 6e-5)]; hs = (6, 10, 14, 20); others = [(30, h) for h in (6, 10, 14, 20)] + [(48.5, h) for h in (10, 14, 20)]
    with ProcessPoolExecutor(5) as ex:
        ST = {v: ex.submit(steel, v) for v in VERSIONS}; G_ = {v: list(ex.map(plastic, [(v, 40, h, *x) for x in grid for h in hs], chunksize=4)) for v in VERSIONS}
        for v in VERSIONS:
            r = ST[v].result(); d = [x["eff_sim"] - x["eff_measured"] for x in r]; e = [sum((q["eff_sim"] - q["eff_measured"]) ** 2 for q in G_[v][4 * i:4 * i + 4]) for i in range(len(grid))]; fit = grid[int(np.argmin(e))]
            pl = list(ex.map(plastic, [(v, st, h, *fit) for st, h in others])); dp = [x["eff_sim"] - x["eff_measured"] for x in pl]; mm = lambda q: [round(float(100 * z), 1) for z in (min(q), sum(q) / len(q), max(q))]
            out[v] = dict(steel_ram_1941=dict(points=len(d), nothing_fitted=True, error_points_min_mean_max=mm(d), closing_time_s_simulated=[x["close_sim_s"] for x in r], measured=[x["close_measured_s"] for x in r]), plastic_ram_1993=dict(fitted_on_4_points=dict(delivery_loss_m_per_m_s=fit[0], backflow_ml=round(fit[1] * 1e6)), points_not_fitted=len(dp), error_points_min_mean_max=mm(dp))); print(v, "\n   steel", out[v]["steel_ram_1941"], "\n   plastic", out[v]["plastic_ram_1993"])
    json.dump(dict(evidence="[CHECK]", versions=out), open(H + "/e2b_measured_rams.json", "w"), indent=1)
