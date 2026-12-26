"""Experiment 6: from the stream to the kWh of the house, and what it costs. Fair comparison: every machine gets the same generator, the same simple box, the same savings and the same water.   [SIM], prices partly ESTIMATE
Ram: e5_module.json. Prices and heat of the coils: studies/cheaper.py. The power of the generator is calculated a second time here, with other formulas, as a check. Writes e6_money.json and e6_money.png, about 20 s."""
import json, math, os, sys
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_ + "/../studies", H_ + "/../../calculations"]
import cheaper as K
import charts as C
from house_gain import gain
D = {q["drop_m"]: q for q in json.load(open(H_ + "/e5_module.json"))["drops"]}; os.chdir(H_)
def own_watts(q, head, share=.65):
    """Second way to the watts: average voltage of a bridge with a perfect sine, copper with the direct current, no tables. Schottky diodes 0.35 V + 12 mohm."""
    m, free = K.M22, K.NRUN * math.sqrt(head); shaft = share * q * 9.81 * head; best = 0.
    for x in np.linspace(.25, .8, 400):
        n = free * x; w = n * math.pi / 30; p = 4 * shaft * x * (1 - x) - m["eddy"] * (n / 1000) ** 2 - 1.3 * n / 822; e = 3 * math.sqrt(3) / math.pi * m["ke"] * .985 * w
        if p > 0: i = p / e; v = e - 2.2 * m["R"] * i - 3 / math.pi * m["p"] * w * m["L"] * i - 2 * (.35 + .012 * i); best = max(best, v * i if v >= 16 else 0.)
    return best
def short_copper(q, head, share=.65):
    """Watts in the copper when the three wires touch each other and the water keeps running."""
    m, w0 = K.M22, K.NRUN * math.sqrt(head) * math.pi / 30; ps = 4 * share * q * 9.81 * head; lo, hi = 1e-6, .5
    for _ in range(60): x = (lo + hi) / 2; E, X, R = m["ke"] * .96 * w0 * x, m["p"] * w0 * x * m["L"], 1.18 * m["R"]; cu = 1.5 * E * E * R / (R * R + X * X); lo, hi = (x, hi) if cu < ps * x * (1 - x) else (lo, x)
    return cu
S, same, check = [], [], []
rng = np.random.default_rng(5)
def system(h, n):
    """n modules at h m of drop with all the water they like."""
    d = D[h]; r = K.ram(h, n * d["stream_l_s"][1], full=True, price="parts_list"); r = dict(machine=f"{n} ram module" + "s" * (n > 1), drop_m=h, stream_l_s=round(n * d["stream_l_s"][1], 1), **r); own = 5. - r["own_use_w"]
    f = rng.triangular(d["delivers_l_s"][0], d["delivers_l_s"][1], d["delivers_l_s"][2], 2000) / d["delivers_l_s"][1] * rng.triangular(.60, .65, .70, 2000) / .65; grid = np.linspace(.6, 1.4, 17); cap = 200. if r["watts"] > 104 else 104.; kw = np.array([gain(min(r["watts"] * g, cap) + own / .92) for g in grid]); e = r["eur"] * rng.uniform(.85, 1.25, 2000) / np.interp(f, grid, kw)
    r["watts_5_95"] = [round(float(min(cap, x * r["watts"]))) for x in np.percentile(f, (5, 95))]; r["eur_per_yearly_kwh_5_95"] = [round(float(x), 1) for x in np.percentile(e, (5, 95))]; q = r["to_nozzles_l_s"]; hd = K.net(9.8, q, r["nozzles"], True); a, b = own_watts(q, hd), K.run(K.M22, .65 * q * 9.81 * hd, K.free(hd))["dc"]; check.append(dict(machine=r["machine"], drop_m=h, watts=round(b, 1), watts_second_way=round(a, 1), shorted_wires_copper_w=round(short_copper(q, hd), 1))); return r
if __name__ == "__main__":
    S = [system(h, n) for h, n in ((2., 1), (2., 2), (2., 3), (3., 1), (3., 2), (4., 1), (4., 2))]
    for s in S: print(f"{s['drop_m']:g} m, {s['machine']}: {s['stream_l_s']} L/s, {s['watts']} W {s['watts_5_95']}, {s['eur']} EUR, {s['kwh_a']} kWh, {s['eur_per_yearly_kwh']} {s['eur_per_yearly_kwh_5_95']} EUR per yearly kWh, back after {s['payback_y']} years, box {s['box']}")
    print("check:", check)
    for h in (2., 3., 4.):
        for q in (6., 12., 19.):
            o = dict(drop_m=h, stream_l_s=q, ram=K.ram(h, q, full=True, price="parts_list"), wheel=K.wheel(h, q, cut=True, full=True))
            if h == 2.: o["slow_wheel"] = K.wheel(h, min(q, 12.), slow=True, full=True)
            else: o["slow_wheel_without_a_price"] = dict(watts=K.wheel(h, min(q, 12.), slow=True)["watts"], watts_cautious=K.wheel(h, min(q, 12.), slow=True, eff=.55)["watts"], note="filled from above, it would have to be about as tall as the drop; nobody has designed or priced it")
            same.append(o); print(f"{h:g} m {q:g} L/s | " + " | ".join(f"{k} {v['watts']} W {v.get('eur')} EUR {v.get('eur_per_yearly_kwh')}" for k, v in o.items() if isinstance(v, dict)))
    first, more = K.MODULE["parts_list"]
    json.dump(dict(evidence="[SIM], prices partly ESTIMATE", first_module_eur=first, further_module_eur=round(more, 2), generator_eur=round(S[0]["eur_parts"]["generator"]), box_eur=S[0]["eur_parts"]["box"], check_of_the_generator=check, systems=S, same_water=same), open("e6_money.json", "w"), indent=1)
    plt = C.plt; f = plt.figure(figsize=(12, 5), dpi=130); f.text(.025, .93, "The wheel makes the cheaper electricity. With little water the ram is closest", fontsize=16, weight="bold"); f.text(.025, .87, "EUR for each kWh the house gains per year with the same water, less is better. Simulation and estimated prices. Nothing was built", fontsize=10.5, color=C.MUT); top = 1.12 * max(o[k]["eur_per_yearly_kwh"] for o in same for k in ("ram", "wheel", "slow_wheel") if k in o)
    for i, h in enumerate((2., 3., 4.)):
        a = f.add_axes([.045 + .32 * i, .08, .285, .59]); R = [o for o in same if o["drop_m"] == h]; x = np.arange(3); series = [("ram", "Ram", C.BLUE), ("wheel", "Wheel of step 7", C.GRAY)] + ([("slow_wheel", "Slow wheel, filled from above", "#5a626d")] if h == 2. else []); wd = .8 / 3
        for k, (key, name, c) in enumerate(series):
            v = [round(o[key]["eur_per_yearly_kwh"], 1) for o in R]; p = x + (k - (len(series) - 1) / 2) * wd; a.bar(p, v, wd * .92, color=c, label=name); [a.text(u, y + top * .013, f"{y:.1f}", ha="center", fontsize=9.5, color=C.INK) for u, y in zip(p, v)]
        a.set_xticks(x, [f"{o['stream_l_s']:g} L/s" for o in R]); a.set(ylim=(0, top)); a.set_title(f"{h:g} m of drop", loc="left", fontsize=12); a.legend(frameon=False, fontsize=9.5, loc="lower left", ncols=3, bbox_to_anchor=(-.03, 1.13)) if i == 0 else None
        for k in ("top", "right", "left"): a.spines[k].set_visible(False)
        a.spines["bottom"].set_color("#b8bec6"); a.grid(axis="y", color=C.GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0)
    f.savefig("e6_money.png"); plt.close(f)
