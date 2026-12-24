"""Which stream gives which power, and which winding belongs to it. MG-40, 150 mm runner, two nozzles, silicon bridge.   [CALC]
The Anker chooses the working point: the best DC power over all speeds. Speeds follow the head; the winding is chosen so that the free-running voltage stays the same."""
import json, math, os
import numpy as np
import system_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); G, RHO, ETA_R, CD, NRUN = 9.81, 1000., .65, .97, 1730 / math.sqrt(10)      # runner efficiency at its best speed ESTIMATE; nozzle; free-running rpm per root meter
NOZ, D_MAX, WIRES, PIPE = 2, .0105, 240, .80      # nozzles; largest nozzle; copper wires per coil; share of the static drop left at the nozzle at full flow, ESTIMATE (generator guide: 10.0 of 12.6 m)
S.VD = .85                                        # V per diode of a silicon bridge module at 5 A, ESTIMATE
def wind(turns, strands): S.VAR.update(k=turns / 38, r=turns / 38 * 7 / strands)
def v_worst(turns, static_m, t_mag=-10.): return math.sqrt(3) * S.KE * turns / 38 * S.BR_T(t_mag) * S.W(NRUN * math.sqrt(static_m)) * 1.32 / 1.28 * 1.021      # strongest magnets, disc spacing 0.3 mm too small, no diode drop
def losses(n): return float(S.p_eddy(n)) + float((S.TB(n)) * S.W(n)) + float(S.p_wind(n))

def curve(hyd_w, net_m, Tc=50., Tm=40.):
    """DC power and voltage for every speed. hyd_w = water power at the nozzles."""
    nr = NRUN * math.sqrt(net_m); out = []
    for n in np.linspace(.2 * nr, .98 * nr, 90):
        sh = 4 * ETA_R * hyd_w * (n / nr) * (1 - n / nr); v0 = float(S.v_oc(n, Tm)); vs = np.linspace(.25 * v0, .999 * v0, 160); g = S.gen_at_v(n, vs, Tc, Tm); tot = g["p_dc"] + g["p_cu"] + g["p_diode"] + losses(n); k = np.flatnonzero(tot <= sh)
        if k.size == 0 or k[0] == 0: continue
        j = k[0]; f = (sh - tot[j]) / (tot[j - 1] - tot[j]); mix = lambda a: float(a[j] + f * (a[j - 1] - a[j])); out.append((n, mix(vs), mix(g["i"]), mix(g["p_dc"]), mix(g["p_cu"]), sh))
    return np.array(out)

def best(hyd_w, net_m, floor=None, Ta=25.):
    """Best point, or with floor the point where the voltage sits at the lower limit of the input (misled tracker). Coil temperature is iterated."""
    Tc, Tm = 50., 40.
    for _ in range(6):
        c = curve(hyd_w, net_m, Tc, Tm)
        if len(c) == 0: return None
        a = c[c[:, 3].argmax()] if floor is None else np.array([np.interp(floor, c[:, 1], c[:, q]) for q in range(6)]); T = S.thermal(a[4], float(S.p_eddy(a[0])), losses(a[0]) - float(S.p_eddy(a[0])), a[0], Ta); Tc, Tm = T[0], T[1]
    return dict(rpm=round(float(a[0])), volts=round(float(a[1]), 1), amps=round(float(a[2]), 1), dc_w=round(float(a[3]), 1), shaft_w=round(float(a[5]), 1), coil_c=round(float(Tc)))

def flow(hyd_w, net_m): return hyd_w / (RHO * G * net_m) * 1000
def hyd_for(dc, net_m, **k):
    lo, hi = dc, dc * 4
    for _ in range(24):
        m = (lo + hi) / 2; b = best(m, net_m, **k); lo, hi = (m, hi) if b is None or b["dc_w"] < dc else (lo, m)
    return hi

if __name__ == "__main__":
    wind(24, 10); tab = []; NET = PIPE * 11.                         # largest allowed static drop
    for dc in (40, 70, 100):
        h = hyd_for(dc, NET); b, f, hot, fh = best(h, NET), best(h, NET, floor=16.), best(h, NET, Ta=35.), best(h, NET, floor=16., Ta=35.); tab.append(dict(b, dc_w=dc, water_l_s=round(flow(h, NET), 2), coil_35c=hot["coil_c"], floor_w=f["dc_w"], floor_a=f["amps"], floor_coil_35c=fh["coil_c"], floor_rpm=f["rpm"])); print(tab[-1])
    rows = []
    for Hs in (4, 5, 6, 8, 10, 11):                                  # above 11 m the magnet cage sets the limit, free_running.json
        net = PIPE * Hs; turns = 24 if Hs >= 10 else next(t for t in range(80, 5, -1) if v_worst(t, Hs) <= 57.); strands = WIRES // turns; wind(turns, strands); qmax = NOZ * math.pi / 4 * D_MAX ** 2 * CD * math.sqrt(2 * G * net) * 1000; h = RHO * G * net * qmax / 1000; lim = "nozzles"; b = best(h, net, Ta=35.)
        while b and (b["coil_c"] > 65 or b["dc_w"] > 125): h *= .97; lim = "coil temperature" if b["coil_c"] > 65 else "120 W rating"; b = best(h, net, Ta=35.)
        rows.append(dict(static_drop_m=Hs, turns=turns, strands=strands, free_running_rpm=round(NRUN * math.sqrt(Hs)), worst_open_v=round(float(v_worst(turns, Hs)), 1), max_dc_w=round(b["dc_w"]), water_l_s=round(flow(h, net), 2), volts=b["volts"], rpm=b["rpm"], coil_35c=b["coil_c"], limit=lim)); print(rows[-1])
    print("24 turns: worst case at 10 m", round(v_worst(24, 10.), 1), "57 V at", round(10 * (57 / v_worst(24, 10.)) ** 2, 1), "m, 60 V at", round(10 * (60 / v_worst(24, 10.)) ** 2, 1), "m")
    json.dump(dict(winding=[24, 10], net_head_m=NET, static_drop_m=11., operating=tab, sites=rows, worst_open_v_10m=round(v_worst(24, 10.), 1), drop_for_57v_m=round(10 * (57 / v_worst(24, 10.)) ** 2, 1), drop_for_60v_m=round(10 * (60 / v_worst(24, 10.)) ** 2, 1), runner_efficiency=ETA_R, pipe_share=PIPE, diode_v=S.VD), open(os.path.join(HERE, "stream_map.json"), "w"), indent=1)
