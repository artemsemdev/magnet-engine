"""A resistor that takes over surplus power, and a short-circuit switch as the last stage: may the winding then work at 30 to 45 V in place of 20 V?   [SIM] and [CALC], no physical test
Paper: Scotta, Maidana, Leite, Revista Facultad de Ingenieria Univ. Antioquia 99, 2021. Generator, heat and house models are those of versions 1 and 2.
Writes voltage_limiter.json and voltage_limiter.png, below one minute. E = ESTIMATE."""
import json, math, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../calculations", H + "/../../Magnetic-Generator/05-Simulations", H + "/../../Version-2-Wind/calculations"]
import low_drop as L, house_gain as HG; M, S, W, A = L.M, L.S, HG.W, HG.A
J = lambda p: json.load(open(H + "/../../" + p)); OUT = dict(evidence="[SIM] and [CALC], no physical test"); RPM = 30 / math.pi

# ---------------------------------------------------------------- the machine
W0, WF, P0 = 865 / RPM, 1730 / RPM, 117.4                # best and free-running speed of the generator in rad/s, best shaft power in W
T0 = P0 / W0                                             # Nm. Torque line of the wheel at the generator shaft: T = T0 (2 - w / W0), falls to zero at twice the best speed
J_WHEEL = .012 / 4.1 ** 2 + .0004                        # kg m2: printed wheel with the water in it, seen through the belt, and pulleys, E
JT = S.ME["rotor"]["J_kgm2"] + J_WHEEL
CAP, VTRIP, VMAX_IN = 4e-3, 57.5, 60.                    # F in the box, trip board of version 1, absolute limit of the battery input
TRACK = (16., 50.)                                       # tracking range of the input, data sheet of the battery
WORST = float(L.volt(24, 1730)) / (math.sqrt(3) * S.KE * 24 / 38 * WF)      # strongest magnets, -10 C, discs 0.3 mm too close
CABLE = lambda m=25., mm2=10.: 2 * m * .0178 / mm2       # ohm
VD_NOW, V24 = .85, 21.3; TURNS = {v: round(24 * v / V24) for v in (30, 35, 40, 45)}          # V per diode, E of version 1; the present winding works best at 21.3 V behind this wheel (19.8 V at 865 rpm)
DROP = lambda n: float(S.p_eddy(n)) + float(S.TB(n) * S.W(n)) + float(S.p_wind(n))
def wind(turns): S.VAR.update(k=turns / 38, r=turns / 38 * 7 / (240 / turns))       # always the same 240 wires, so the same copper

def heat(p_cu, rpm, Ta, k=1.):                           # steady coil and magnet temperature, version 1
    pe = float(S.p_eddy(rpm)); return S.thermal(p_cu, pe, DROP(rpm) - pe, rpm, Ta, k)
def best(p_shaft, cable, Ta=35., vmax=TRACK[1]):
    """Working point a perfect tracker finds: most power at the battery, voltage inside the tracking range."""
    Tc, Tm = 55., 45.
    for _ in range(5):
        c = M.curve(p_shaft / M.ETA_R, 10., Tc, Tm); pb = c[:, 3] - c[:, 2] ** 2 * cable; pb = np.where((c[:, 1] >= TRACK[0]) & (c[:, 1] <= vmax), pb, -1); k = int(pb.argmax()); k = min(max(k, 1), len(c) - 2)
        f = np.polyfit(c[k - 1:k + 2, 0], pb[k - 1:k + 2], 2) if pb[k - 1:k + 2].min() > 0 else None; n = float(np.clip(-f[1] / 2 / f[0], c[k - 1, 0], c[k + 1, 0])) if f is not None and f[0] < 0 else float(c[k, 0])
        v, i, dc, cu = (float(np.interp(n, c[:, 0], c[:, q])) for q in (1, 2, 3, 4)); T = heat(cu, n, Ta); Tc, Tm = T[0], T[1]
    return dict(rpm=round(n), volts=v, amps=i, box_w=dc, battery_w=dc - i * i * cable, copper_w=cu, diode_w=2 * S.VD * i, cable_w=i * i * cable, coil_c=Tc)

def higher_voltage():
    """What does a winding for a higher voltage save? Same water and same copper in every row."""
    rows = []; ref = None
    for name, turns, vd in [("today", 24, .85)] + [(f"{v} V", t, .85) for v, t in TURNS.items()] + [("today with Schottky bridge", 24, .50), ("today with MOSFET bridge", 24, .03), ("40 V with MOSFET bridge", TURNS[40], .03)]:
        S.VD = vd; wind(turns); b = best(P0, CABLE()); ref = ref or b
        lo, hi = 60., 130.
        for _ in range(16): m = (lo + hi) / 2; lo, hi = (m, hi) if best(m, CABLE())["battery_w"] < ref["battery_w"] else (lo, m)
        rows.append(dict(name=name, turns=turns, diode_v=vd, open_v_worst=round(float(L.volt(turns, 1730)), 1), **{k: round(x, 2) for k, x in b.items()}, more_w=round(b["battery_w"] - ref["battery_w"], 2), shaft_for_same_power_w=round(hi, 2), water_saved_pct=round(100 * (1 - hi / P0), 1)))
        # the wheel needs water in proportion to the shaft power
        rows[-1]["water_l_s"] = {str(d): round(L.belt_machine(d, "measured")["water_l_s"] * hi / P0, 1) for d in (1.5, 2., 3., 4.)}
    S.VD = VD_NOW; return rows

# ---------------------------------------------------------------- every current pulse: three phases with R and L, diodes, capacitor, limiter, thyristor, speed
@njit(cache=False)
def pulses(K, R, Lp, pp, Vd, JT, T0, W0, bear, eddy, C, vwork, t_off, mode, v1, band, Rl, vtrip, rt, t_flap, flap_s, w, t_end, dt, every):
    """mode bits: 1 limiter, 2 trip board. The battery holds vwork until t_off and then takes nothing. t_flap < 0: the flap never closes."""
    n = int(t_end / dt); m = n // every + 1; t46 = t57 = -1.; rec = np.zeros((m, 6)); i = np.zeros(3); u = np.zeros(3); V = vwork; th = 0.; fired = False; d = 0.; E = np.zeros(8); vpk = 0.; t60 = -1.; ipk = 0.; Tpk = 0.; ph = np.array([0., 2 * np.pi / 3, 4 * np.pi / 3]); a = dt / Lp; e = np.zeros(3); w00 = w; V00 = V
    acc = np.zeros(5)
    for k in range(n):
        t = k * dt; th += w * dt
        for q in range(3): e[q] = K * w * np.sin(pp * th - ph[q])
        h = (V + 2 * Vd) / 2
        for it in range(80):
            vn = ((e[0] - u[0]) + (e[1] - u[1]) + (e[2] - u[2])) / 3; g = 0.
            for q in range(3):
                j = (i[q] + a * (e[q] - u[q] - vn)) / (1 + a * R); x = u[q] + .9 * (1 + a * R) / a * j; x = min(max(x, -h), h); g = max(g, abs(x - u[q])); u[q] = x
            if g < 1e-4: break
        vn = ((e[0] - u[0]) + (e[1] - u[1]) + (e[2] - u[2])) / 3; cu = tm = s = 0.
        for q in range(3): i[q] = (i[q] + a * (e[q] - u[q] - vn)) / (1 + a * R); cu += i[q] ** 2 * R; tm += e[q] * i[q]; s += abs(i[q]); ipk = max(ipk, abs(i[q]))
        idc = s / 2; ll = lm = lt = 0.
        if mode & 1: goal = min(max((V - v1) / band, 0.), .97); d += (goal - d) * dt / 1e-3; lm = d * V / Rl
        if (mode & 2) and not fired and V > vtrip: fired = True
        if fired: lt = max(V - 1.1, 0.) / rt
        if t < t_off: ll = idc - lm - lt
        else: V += dt / C * (idc - lm - lt - V / 1e4)
        water = 1. if t_flap < 0 or t < t_flap else max(0., 1 - (t - t_flap) / flap_s)
        Tw = max(0., T0 * (2 - w / W0)) * water; Tg = tm / max(w, 1.); Tpk = max(Tpk, Tg); fr = bear + eddy * w
        E += dt * np.array([Tw * w, cu, 2 * Vd * idc, fr * w, ll * V, lm * V, lt * V, V * V / 1e4 * (t >= t_off)]); w = max(1., w + dt / JT * (Tw - Tg - fr))
        if t > t_off: vpk = max(vpk, V)
        if t60 < 0 and V > 60.: t60 = t - t_off
        if t57 < 0 and V > 57.5: t57 = t - t_off
        if t46 < 0 and V > 46.: t46 = t - t_off
        acc += np.array([V, cu, lm * V, lt * V, idc])
        if (k + 1) % every == 0: rec[k // every] = np.array([t, acc[0] / every, w, acc[1] / every, acc[2] / every, acc[3] / every]); acc[:] = 0
    kin = .5 * JT * (w * w - w00 * w00) + .5 * C * (V * V - V00 * V00) + .5 * Lp * (i[0] ** 2 + i[1] ** 2 + i[2] ** 2)
    return rec[:n // every], vpk, (t46, t57, t60), ipk, Tpk, fired, (E[0] - E[1:].sum() - kin) / max(E[0], 1.)
def fast(turns, vwork, mode, worst=True, v1=46., band=4., Rl=10., vtrip=VTRIP, rt=1., t_flap=-1., t_end=8., dt=1e-5, w=None, Tc=50., flap_s=5.):
    k = turns / 38; K = S.KE * k * (WORST if worst else float(S.BR_T(40.))); R = S.R_T(Tc) * turns / 38 * 7 / (240 / turns)
    return pulses(K, R, S.LS * k * k, S.pp, VD_NOW, JT, T0, W0, float(S.TB(0)), float(S.p_eddy(1000)) / (1000 / RPM) ** 2, CAP, vwork, .5, mode, v1, band, Rl, vtrip, rt, t_flap + .5 if t_flap >= 0 else -1., flap_s, w or W0, t_end, dt, 1000)

def load_loss(windings):
    """The battery stops taking power. Highest voltage at its input, worst machine. The flap starts to close at the same moment and needs 5 s."""
    rows = []; trace = {}
    for turns in windings:
        v = V24 * turns / 24 * WORST / float(S.BR_T(40.)); rt = (turns / 24) ** 2                       # trip resistor scaled with the winding, so the generator is loaded the same way
        for what, mode, flap in (("nothing acts", 0, -1.), ("flap only", 0, 0.), ("limiter", 1, 0.), ("limiter, flap jams", 1, -1.), ("limiter open, trip board", 2, 0.)):
            r, vpk, ts, ipk, Tpk, fired, err = fast(turns, v, mode, t_flap=flap, rt=rt); assert abs(err) < .01, err
            rows.append(dict(turns=turns, works_at_v=round(v, 1), case=what, peak_v=round(vpk, 1), seconds_to_46_57_60v=[round(x, 2) if x >= 0 else None for x in ts], end_rpm=round(r[-1, 2] * RPM), limiter_w=round(float(r[-50:, 4].mean())), phase_peak_a=round(ipk), torque_peak_nm=round(Tpk, 1), trip_fired=bool(fired), energy_error_pct=round(100 * err, 2))); trace[turns, what] = r
    need = {}
    for turns in windings[1:]:                           # how fast would the flap have to be, if it were the only protection?
        lo, hi = .001, 5.
        for _ in range(9): m = (lo + hi) / 2; lo, hi = (m, hi) if fast(turns, V24 * turns / 24 * WORST / float(S.BR_T(40.)), 0, t_flap=0., flap_s=m, t_end=6., dt=2e-5)[1] < 60 else (lo, m)
        need[turns] = round(lo, 2)
    return rows, trace, need

# ---------------------------------------------------------------- hours: heat of the coils when the water does not stop
def braked(turns, rt, Tc, Tm, law="trip", v1=46., band=4., Rl=10., start=1730.):
    """Speed at which wheel and generator balance with the trip resistor, a dead short (rt = 0.02) or the limiter as only load."""
    wind(turns); prev = None
    for n in np.r_[np.arange(start, 200, -10.), np.arange(200, 9, -2.)]:
        E3 = math.sqrt(3) * S.KE * S.VAR["k"] * S.BR_T(Tm) * S.W(n); vs = np.linspace(0, max(E3 - 2 * S.VD, 1e-3), 400); g = S.gen_at_v(n, vs, Tc, Tm)
        load = np.maximum(vs - 1.1, 0) / rt if law == "trip" else np.clip((vs - v1) / band, 0, .97) * vs / Rl if law == "limiter" else 0 * vs
        d = g["i"] - load; k = int(np.argmax(d <= 0)) if (d <= 0).any() else 399; i, v, cu, di, dc = (float(g[x][k]) for x in ("i", "v", "p_cu", "p_diode", "p_dc")); w = S.W(n)
        if law == "phases": R = float(S.R_T(Tc)) * S.VAR["r"]; Z2 = R * R + (S.pp * w * S.LS * S.VAR["k"] ** 2) ** 2; cu = 1.5 * (E3 / math.sqrt(3)) ** 2 * R / Z2; i = E3 / math.sqrt(6 * Z2); v = di = dc = 0.
        burnt = i * i * rt if law == "trip" else dc
        net = T0 * (2 - w / W0) * w - (cu + di + dc + DROP(n)); now = (n, net, cu, burnt, v, i, di)
        if net >= 0:
            if prev is None: return now
            f = net / (net - prev[1]); return tuple(a + f * (b - a) for a, b in zip(now, prev))
        prev = now
    return now
C_COIL, C_HOUSE, C_ROT = .543 * 385 + .24 * 1100, 2.5 * 1400, 3.6 * 470          # J/K: copper and epoxy of the stator, printed housing, steel rotor, E
def hot(turns, rt, law, Ta=35., hours=6., film=1.):
    """Coil temperature over time. Speeds settle within seconds, so every step uses the balance for the present temperature."""
    G = np.array([20., 60., 100., 150., 200., 260.]); T = np.array([braked(turns, rt, c, Ta + .5 * (c - Ta), law) for c in G]); col = lambda q, c: float(np.interp(c, G, T[:, q])); dt = 5.; n = int(hours * 3600 / dt); Tc, Th = 47., Ta + 12.; rec = []
    for k in range(n):
        rpm, cu = col(0, Tc), col(2, Tc); pe = float(S.p_eddy(rpm)); P = cu + DROP(rpm); Re = S.W(max(rpm, 30)) * .1 ** 2 / 1.6e-5; h = film * max(.333 * math.sqrt(Re) * .027 / .1, 6.); r1 = .0006 / .25 / S.A_st + .5 * .0049 / .6 / S.A_st + 1 / h / S.A_st + .5 / h / S.A_ro; r3 = 1 / (film * 8. * S.A_ho)
        Tm = Th + (cu + pe) * .5 / h / S.A_ro; rec.append((k * dt, Tc, rpm, cu, Tm)); Th += dt / C_HOUSE * (P - (Th - Ta) / r3); Tc = min(Tc + dt / C_COIL * (cu + pe - (Tc - Th) / r1), 260.)
    r = np.array(rec); first = lambda x: round(float(r[np.argmax(r[:, 1] > x), 0]) / 60, 1) if (r[:, 1] > x).any() else None
    end = r[-1]; e = [col(q, end[1]) for q in range(7)]
    return dict(turns=turns, trip_ohm=rt if law == "trip" else None, load=law if law != "trip" else "short behind the bridge" if rt < .1 else "trip resistor", air_c=Ta, minutes_to_65=first(65), minutes_to_100=first(100), minutes_to_155=first(155), coil_end_c=round(float(end[1])), magnet_end_c=round(float(end[4])), rpm_end=round(float(end[2])), copper_w=round(float(end[3]), 1), resistor_w=round(float(e[3])), volts=round(float(e[4]), 1), amps=round(float(e[5]), 1), over_260=bool(end[1] >= 259.9)), r

# ---------------------------------------------------------------- the tracker of the battery with a higher working voltage
@njit(cache=False)
def tracker(K, VDx, R, vlim, pm, WR, J, Tp, dv, hold, pause, drag, t_end=1200., dt=.002):
    """Same logic as anker_mppt.py: perturb and observe, two guesses for the lower end of the input. vlim: here the limiter takes over."""
    w = .99 * WR; vr = min(K * w - VDx, vlim); d = -dv; pl = 0.; nt = Tp; E = 0.; on = True; wait = 0.; stops = 0
    for a in range(int(t_end / dt)):
        t = a * dt; voc = K * w - VDx; i = min(max((voc - vr) / R, 0.), 32.) if on else 0.; p = vr * i; ex = max((voc - vlim) / R, 0.) if (not on or vr >= vlim) else 0.; x = min(w, 238.); q = int(x); f = drag[q] + (x - q) * (drag[q + 1] - drag[q])
        w = max(w + dt * (4 * pm / WR * (1 - w / WR) - f - K * (max(i, ex))) / J, 0.)
        if vr >= vlim: p = 0. if not on else p
        if on and t >= nt:
            if p < pl: d = -d
            vr += d; pl = p; nt += Tp
        voc = K * w - VDx
        if on: vr = min(vr, vlim, max(voc, 16. if hold else 0.))
        if hold: vr = max(vr, 16.)
        else:
            if on and vr < 16.: on = False; stops += 1; wait = t + pause
            if not on and t > wait and voc > 20.5: on = True; vr = min(voc, vlim); pl = 0.; d = -abs(d); nt = t + Tp
        if t > t_end / 2: E += p * dt
    return E / (t_end / 2), stops
def tracking(windings):
    import anker_mppt as AM; drag = np.r_[AM.DRAG, AM.DRAG[-1]]; sets = [(a, b) for a in (.02, .05, .1, .2, .5, 1., 2.) for b in (.1, .2, .5, 1.)]; rows = []
    def line(turns): wind(turns); V0, V1 = S.v_oc(900, 40.), S.v_oc(1700, 40.); K = (V1 - V0) / (800 / RPM); VDx = K * 900 / RPM - V0; g = S.gen_for_p(900., 100.)[0]; return K, VDx, (V0 - g["v"]) / g["i"]
    K, VDx, R = line(24); chk = [tracker(K, VDx, R, 60., 117.4, AM.W_RUN, AM.J, a, b, False, 5., drag, 200.) for a, b in sets]; pb = AM.steady(117.4)[2]; e = [min(100 * c[0] / pb, 100) for c in chk]; old = AM.json.load(open(AM.HERE + "/anker_mppt.json"))["cases"]["95 W"]["input stops below 16 V, 5 s pause"]; check = dict(this_script=[round(min(e)), round(float(np.median(e))), round(max(e))], version_1=[old["lowest"], old["median"], old["highest"]])
    for turns in windings:
        K, VDx, R = line(turns); vlim = 60. if turns == 24 else 47.5; w = np.linspace(20, WF, 3000); dr = np.interp(w, np.arange(len(drag)), drag); i = np.clip((4 * P0 / WF * (1 - w / WF) - dr) / K, 0, None); v = K * w - VDx - R * i; p = np.where((v > 0) & (v <= vlim), v * i, 0); pb = p.max(); q = v[p > .9 * pb]; r = dict(turns=turns, best_v=round(float(v[p.argmax()]), 1), v90=[round(float(q.min()), 1), round(float(q.max()), 1)])
        for name, hold, pause in (("holds 16 V", True, 0.), ("stops below 16 V, 5 s pause", False, 5.), ("stops below 16 V, 60 s pause", False, 60.)):
            e = [min(100 * tracker(K, VDx, R, vlim, P0, WF, JT, a, b, hold, pause, drag)[0] / pb, 100) for a, b in sets]; r[name] = [round(min(e)), round(float(np.median(e))), round(float(np.mean(e))), round(max(e))]
        rows.append(r)
    return rows, check

# ---------------------------------------------------------------- the house: how often is the battery full, how much is left over
@njit(cache=False)
def house(pv, g, base, mon, kwh, pac, cap, pch, idle, lo, ainv, pon, eb, wait):
    """Model of version 2 (wind_house.house) with one more output: what neither house nor battery can take. wait = share of the first hour lost because the flap only tries again after an hour."""
    e = .5 * cap; out = own = 0.; N = len(pv); spill = np.zeros(N); gen = np.zeros(N); blocked = False
    for h in range(N):
        gg = g[h] * (1 - wait if blocked else 1.); L_ = base[h] * kwh; ac = min(L_, pac); d = pv[h] + gg; s = d - ainv * ac - pon; ch = min(min(max(s, 0.), pch), (cap - e) / eb); av = max(e - lo, 0.) * eb; dis = min(max(-s, 0.), av); o = ac if s >= 0 else max(d + dis - pon, 0.) / ainv
        if o < 5.: ch = min(max(d - idle, 0.), (cap - e) / eb); dis = 0.; own += max(idle - d, 0.); o = 0.; sp = max(d - idle, 0.) - ch
        else: sp = max(s, 0.) - ch
        spill[h] = sp; gen[h] = min(sp, g[h]); blocked = gen[h] > .5 * g[h] and g[h] > 0; e += ch * eb - dis / eb; out += o
    return out, own, spill, gen
def surplus(watt=100.):
    dev = A.DEV["SB4"]; ON = HG.ON; y = A.N / 8766; R = []; lost = []; pvspill = []; mon = np.zeros(12); longest = []; hrs = []; ep = []
    for k, s in enumerate(A.S):
        pv = np.minimum(440. * 4 * A.pv(35., 0.)[:A.N, k], dev["pv"]); g = np.maximum(watt * A.TRACK - A.AUX, 0) * ON[:, k]; f = lambda w_: house(pv, g, W.BASE, W.MON, 3500., 800., dev["cap"], dev["pch"], dev["idle"], A.RES * dev["cap"], A.A_INV, A.P_ON, A.ETA_B, w_)
        o, own, sp, gen = f(0.); o2, own2, _, _ = f(.5); old = W.case(4, g, s); assert abs(o * A.PEAKS / y / 1000 - old[0].sum()) < .01, "house model differs from version 2"
        full = gen > 1.; run = np.diff(np.flatnonzero(np.diff(np.r_[0, full.astype(int), 0]))[::1])[::2]; days = full.reshape(-1)[:A.N // 24 * 24].reshape(-1, 24).any(1)
        dd = np.flatnonzero(np.diff(np.r_[0, days.astype(int), 0])); longest.append(int((dd[1::2] - dd[::2]).max())); R.append(gen.sum() / y / 1000); hrs.append(full.sum() / y); ep.append(len(run) / y); lost.append(((o - o2) * A.PEAKS - (own - own2)) / y / 1000); pvspill.append((sp - gen).sum() / y / 1000); mon += np.array([gen[W.MON == m].sum() for m in range(12)]) / y / 1000 / len(A.S)
    m = lambda x: float(np.mean(x)); return dict(generator_w=watt, given_kwh=round(m((watt * A.TRACK - A.AUX) * ON.mean(0)) * 8.766), left_over_kwh=round(m(R)), range_by_place=[round(min(R)), round(max(R))], hours_a_year=round(m(hrs)), times_a_year=round(m(ep)), longest_run_of_days=max(longest), by_month=[round(float(x), 1) for x in mon], also_left_over_from_4_modules_kwh=round(m(pvspill)), lost_because_the_flap_waits_an_hour_kwh=round(m(lost), 1))

# ---------------------------------------------------------------- checks
def checks():
    o = {}
    # 1. limiter circuit of the paper: divider 47 k / 2.49 k, amplifier 1 M / 100 k, TL494 goes from 0 to 97 % while its input moves by 3.0 V (data sheet), resistor from equation 1: 50 V squared / 300 W
    band = 3.0 / (10 * 2.49 / 49.49) / .97; Rp = 50 ** 2 / 300; pts = [(45.88, 26), (46.30, 46), (45.40, 12), (45.96, 30), (45.49, 15), (47.19, 104)]; f = lambda v, v0=45.: (v - v0) / band * v * v / Rp
    o["paper_limiter"] = dict(control_band_v=round(band, 2), resistor_ohm=round(Rp, 2), volts=[p[0] for p in pts], measured_w_read_from_fig_9=[p[1] for p in pts], calculated_w=[round(f(p[0])) for p in pts], mean_error_pct=round(float(np.mean([100 * (f(v) / p - 1) for v, p in pts]))), with_start_at_45p2_v=[round(f(v, 45.2)) for v, _ in pts], can_burn_at_48v_w=round(f(48.)), volts_needed_for_300_w=round(float(next(v for v in np.arange(45, 60, .01) if min((v - 45.) / band, .97) * v * v / Rp >= 300)), 1))
    # 2. free-running voltage against low_drop.py and heat against free_running.json
    r, vpk, *_ = fast(24, 19.8 * WORST, 0, t_end=15.); fr = next(x for x in J("Magnetic-Generator/05-Simulations/free_running.json")["free_running"] if x["rpm"] == 1730 and x["ambient_C"] == 35. and x["film"] == 1.); T = heat(0., 1730, 35.)
    o["free_running"] = dict(volts_before_diodes=round(vpk + 2 * VD_NOW, 1), low_drop_py=52.8, rpm=round(r[-1, 2] * RPM), coil_c=round(float(T[0])), free_running_json_c=fr["coil_C"])
    # 3. trip board with 1 ohm against system_sim.json and audit pass 5 (constant water of version 1: 866 rpm, free 1,623 rpm)
    global T0, W0
    save = T0, W0; d = J("Magnetic-Generator/05-Simulations/system_sim.json")["dynamics"]; wk, wf = 865 / RPM, 1730 * math.sqrt(.88) / RPM; T0, W0 = 117.4 / wk / (1 - wk / wf) / 2, wf / 2; b = braked(24, 1., 60., 40., start=1600.); r1 = fast(24, 48., 2, worst=False, vtrip=40., t_end=12., w=wf * .999)[0]; T = heat(b[2], b[0], 35.)
    r2, *_ = fast(24, 19.76, 0, worst=False, w=wk, t_end=2.); at1 = float(np.interp(1.5, r2[:, 0], r2[:, 2])) * RPM; T0, W0 = save
    o["trip_board"] = dict(rpm_map=round(b[0]), rpm_pulses=round(r1[-1, 2] * RPM), volts=round(b[4], 1), resistor_w=round(b[3]), coil_c_at_35=round(float(T[0])), version_1=dict(rpm=round(d["trip_with_water_on"]["rpm_final"]), volts=round(d["trip_with_water_on"]["dc_V_final"], 1), resistor_w=round(d["trip_with_water_on"]["resistor_W"]), audit_coil_c=81), rpm_1s_after_load_loss=round(at1), version_1_rpm_1s=d["load_lost_water_on"]["rpm_after_1s"])
    # 4. pulses against the average map of version 1 at the working point
    r3 = fast(24, 19.8, 0, worst=False, t_end=.45); wind(24); g = S.gen_at_v(float(r3[0][-1, 2] * RPM), 19.8, 50., 40.); o["pulses_against_map"] = dict(copper_w=[round(float(r3[0][-10:, 3].mean()), 2), round(g["p_cu"], 2)])
    q = fast(24, 22., 2, worst=False, vtrip=5., rt=.02, t_end=6., Tc=100.)[0]; b = braked(24, .02, 100., 68.); o["short_pulses_against_map"] = dict(rpm=[round(float(q[-100:, 2].mean()) * RPM), round(b[0])], copper_w=[round(float(q[-100:, 3].mean()), 1), round(b[2], 1)])
    # 5. perfect machine: no losses means all shaft power arrives
    ls, S.LS, S.VD = S.LS, 1e-9, 1e-6; S.VAR.update(k=24 / 38, r=.05); o["perfect_generator"] = dict(shaft_w=P0, arrives_with_friction_w=round(max(x[3] + DROP(x[0]) for x in M.curve(P0 / M.ETA_R, 10.)), 1)); S.LS, S.VD = ls, VD_NOW; return o

# ---------------------------------------------------------------- money
PARTS = [("Transistor 200 V, driver, control chip, divider, small board, spare transistor", 30, "E; chip and transistor about 1 and 5 EUR, search result only"), ("Tube resistor 10 ohm 300 W", 57.61, "as in version 2, search result only"), ("Steel cage and stone plate, outside", 35, "E, as in version 2"),
         ("Second trip board with its own divider, thyristor and resistor, at the battery", 25, "prices of version 1, small parts E"), ("Capacitors for 160 V in place of 100 V", 15, "E; the open winding gives more than 100 V"), ("Fuse, temperature switch, cable glands", 25, "E")]
def money(rows, s):
    base = next(w for w in J("Version-3-Water-Lift/calculations/economics.json")["ways"] if w["key"] == "wheel"); eur0, kwh0 = base["eur"], HG.gain(100); out = []; x = sum(p[1] for p in PARTS)
    def add(name, eur, more_w, up=0., extra=0.):
        k = HG.gain(100 + more_w) + extra; left = k * .33 - 40 - up; out.append(dict(name=name, eur=round(eur0 + eur), more_w=round(more_w, 1), kwh=round(k), more_kwh=round(k - kwh0, 1), eur_per_yearly_kwh=round((eur0 + eur) / k, 2), payback_y=round((eur0 + eur) / left, 1), eur_per_extra_kwh=round(eur / (k - kwh0), 1) if k - kwh0 > .5 else None))
    add("reference", 0, 0); r = {q["name"]: q for q in rows}
    for v in ("30 V", "35 V", "40 V", "45 V"): add(f"{v} winding, limiter, second trip board", x, r[v]["more_w"], 10)
    add("40 V, thinner cable saves 60 EUR (E)", x - 60, r["40 V"]["more_w"] - (r["40 V"]["amps"] ** 2 * (CABLE(25, 4) - CABLE())), 10); add("MOSFET bridge, winding unchanged, 60 EUR (E)", 60, r["today with MOSFET bridge"]["more_w"]); add("both, MOSFET bridge and 40 V winding with limiter", x + 60, r["40 V with MOSFET bridge"]["more_w"], 10); add("Schottky bridge, winding unchanged, 15 EUR (E)", 15, r["today with Schottky bridge"]["more_w"]); add("limiter added to the winding of today, flap need not pause", x - 40, 0, 10, s["lost_because_the_flap_waits_an_hour_kwh"])
    # how long must the cable be before the higher voltage pays
    far = []
    for m in (10, 25, 50, 100, 150, 200):
        q = dict(cable_m=m)
        for tag, vd in (("diodes", .85), ("mosfet_bridge", .03)):
            S.VD = vd; wind(24); a = best(P0, CABLE(m))["battery_w"]; wind(TURNS[40]); b = best(P0, CABLE(m))["battery_w"]; k = HG.gain(100 + b - a) - kwh0; q[tag] = dict(more_w=round(b - a, 1), more_kwh=round(k), eur_per_extra_kwh=round(x / k, 1))
        S.VD = VD_NOW; far.append(q)
    return dict(parts=[dict(part=p, eur=e, source=n) for p, e, n in PARTS], extra_eur=round(x), rows=out, cable_10mm2=far)
def risk(gain_eur, battery=1499.):
    """Yearly loss expected from a destroyed battery. fail: limiter stops working, per year. dormant: trip board already dead when needed. common: water, lightning, one wrong hand takes both."""
    c = {"careful": (.42, .05, .10), "middle": (.10, .02, .05), "hopeful": (.01, .005, .02)}; return dict(battery_eur=battery, gain_eur_a=round(gain_eur, 1), cases={k: dict(limiter_fails_per_year=a, trip_board_dead=b, both_at_once=d, battery_lost_once_in_years=round(1 / (a * (b + d))), eur_a=round(a * (b + d) * battery, 1)) for k, (a, b, d) in c.items()}, limit_on_a_times_b=round(gain_eur / battery, 4))
def wheel_ratio():
    """When is the present winding no longer enough? Voltage and magnets (1,814 rpm) limit the speed almost at the same point."""
    out = []
    for r in (1.8, 2.0, 2.2, 2.4, 2.6, 2.8): n = min(865., 1814 / r); out.append(dict(free_over_best=r, best_rpm=round(n), open_v_worst=round(float(L.volt(24, n * r)), 1), works_at_v=round(19.8 * n / 865, 1)))
    return out

def chart(trace, heat_):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    BLUE, ORANGE, GREEN, INK, MUT, GRID, RED = "#257de0", "#f47230", "#00a884", "#1b1f24", "#5a6270", "#e4e7eb", "#b3261e"; plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
    f = plt.figure(figsize=(12, 6.2), dpi=130); f.text(.03, .945, "A 40 V winding hands the safety of the battery to electronics", fontsize=16, weight="bold"); f.text(.03, .895, "Simulated, nothing built. Left: strongest magnets, -10 °C, the flap closes within 5 seconds", fontsize=11.5, color=MUT)
    a, b = f.add_axes([.06, .11, .42, .69]), f.add_axes([.56, .11, .41, .69])
    for x in (a, b): [x.spines[s].set_visible(False) for s in ("top", "right", "left")]; x.spines["bottom"].set_color("#b8bec6"); x.grid(axis="y", color=GRID, lw=1); x.set_axisbelow(True); x.tick_params(length=0)
    for key, col, txt, at in (((TURNS[40], "flap only"), ORANGE, "40 V winding,\nonly the flap", (2.3, 94)), ((TURNS[40], "limiter"), GREEN, "40 V winding with limiter", (1.35, 51.2)), ((24, "flap only"), BLUE, "winding of today, only the flap", (1.75, 32.5))): r = trace[key]; a.plot(r[:, 0] - .5, r[:, 1], color=col, lw=2.2); a.text(*at, txt, fontsize=11, va="center")
    a.axhline(60, color=RED, lw=1.4, ls=(0, (5, 3))); a.text(7.4, 61.5, "absolute limit of the battery input, 60 V", color=INK, fontsize=11, ha="right"); a.set(xlim=(-.5, 7.5), ylim=(0, 105), xlabel="seconds after the battery stops taking power"); a.set_title("Volts at the battery input", loc="left", fontsize=12.5, weight="bold")
    for key, col, txt, at in (("dead short", ORANGE, "short-circuit switch\nbehind the bridge", (14, 103)), ("trip resistor", BLUE, "trip board of today, 1 ohm", (62, 79.5)), ("limiter", GREEN, "limiter, 40 V winding", (62, 47.5))): r = heat_[key]; b.plot(r[:, 0] / 60, r[:, 1], color=col, lw=2.2); b.text(*at, txt, fontsize=11)
    b.axhline(65, color=RED, lw=1.4, ls=(0, (5, 3))); b.text(119, 67, "limit of the coil, 65 °C", fontsize=11, ha="right"); b.set(xlim=(0, 120), ylim=(30, 130), xlabel="minutes with the flap jammed open, air 35 °C"); b.set_title("Coil temperature, °C, water keeps running", loc="left", fontsize=12.5, weight="bold"); f.savefig(H + "/voltage_limiter.png"); plt.close(f)

if __name__ == "__main__":
    show = lambda t, x: print("\n" + t, *(x if isinstance(x, list) else [f"{k}: {v}" for k, v in x.items()]), sep="\n   ")
    OUT["checks"] = checks(); show("CHECKS", OUT["checks"])
    OUT["higher_voltage"] = V = higher_voltage(); show("HIGHER VOLTAGE, same water, 25 m of 10 mm2 cable", V)
    OUT["load_loss"], trace, OUT["flap_alone_must_close_in_s"] = load_loss((24, TURNS[30], TURNS[40])); show("THE BATTERY STOPS TAKING POWER, worst machine", OUT["load_loss"]); print("   flap alone must close in", OUT["flap_alone_must_close_in_s"], "s")
    H_ = {}; rows = []
    for name, a in {"trip resistor": (24, 1., "trip"), "dead short": (24, .02, "trip"), "limiter": (TURNS[40], 1., "limiter"), "free running": (24, 1., "nothing"), "short at the three phases": (24, 0., "phases"), "40 V winding, trip resistor 1 ohm": (TURNS[40], 1., "trip"), "40 V winding, trip resistor 3.5 ohm": (TURNS[40], 3.5, "trip"), "40 V winding, dead short": (TURNS[40], .02, "trip"), "40 V winding, limiter transistor shorted, 10 ohm": (TURNS[40], 10., "trip")}.items(): q, H_[name] = hot(*a); rows.append(dict(case=name, **q))
    rows.append(dict(case="dead short, air 10 C", **hot(24, .02, "trip", Ta=10.)[0])); rows.append(dict(case="limiter, cooling 40 % worse", **hot(TURNS[40], 1., "limiter", film=.6)[0])); OUT["water_does_not_stop"] = rows; show("WATER DOES NOT STOP", rows)
    p = next(x for x in rows if x["case"] == "limiter")["resistor_w"]; OUT["resistor"] = dict(power_w=p, surface_c_at_35=round(35 + 375 * (p / 300) ** .8), note="375 K at 300 W from the derating line of the maker (100 % at 25 C, 0 % at 400 C), exponent 0.8 E"); show("RESISTOR", OUT["resistor"])
    OUT["tracking"], OUT["checks"]["tracking"] = tracking((24, *TURNS.values())); show("TRACKER, share of the best power: lowest, median, mean, highest of 28 settings", OUT["tracking"]); print("   check", OUT["checks"]["tracking"])
    OUT["surplus"] = surplus(); show("WHAT IS LEFT OVER", OUT["surplus"]); OUT["wheel_ratio"] = wheel_ratio(); show("OTHER WHEELS", OUT["wheel_ratio"])
    OUT["money"] = money(V, OUT["surplus"]); show("MONEY", OUT["money"]["rows"] + OUT["money"]["cable_10mm2"]); OUT["risk"] = risk(next(r for r in OUT["money"]["rows"] if r["name"].startswith("40 V winding"))["more_kwh"] * .33); show("RISK", OUT["risk"])
    json.dump(OUT, open(H + "/voltage_limiter.json", "w"), indent=1, default=float); chart(trace, H_)
