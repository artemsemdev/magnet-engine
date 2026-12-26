"""Six diodes, six Schottky diodes or six controlled MOSFETs between the generator and the battery?   [SIM], no physical test
Time simulation of the three-phase source (EMF, resistance, inductance of the version 1 generator) with six arms and a DC bus.
Every arm is a voltage-current law; a MOSFET arm also has a body diode, a gate that needs time, and a controller that decides.
Each time step solves the three phase voltages and the star point exactly (monotone equations), so no arm can create energy.
Writes mosfet_rectifier.json and mosfet_rectifier.png, about 45 s."""
import json, math, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path[:0] = [H + "/../calculations", H + "/../../Magnetic-Generator/05-Simulations"]
import low_drop as LD                       # machine of the study: wheel, belt, water
import house_gain as HG                     # watts to kWh for the house
M, S = LD.M, LD.S; M.wind(24, 10)           # generator model of version 1 with its winding
G = 9.81; FREE = 865 * LD.RUNAWAY; YEAR_ON = float(HG.ON.mean())      # share of the year in which the generator runs

# ------------------------------------------------------------------ parts, all values per arm
# diode: V0 + r * I, read from the typical curves of the data sheets at 40 C junction, between 2 and 7 A
# reg: voltage that the controller holds across a top MOSFET; ron: MOSFET at 50 C plus 1 mOhm for leads and solder
# ton, toff: time to charge the gate to its threshold and to empty it again; own: every arm has its own controller
PARTS = dict(
    model   = dict(v0=.85, r=1e-4, name="Silicon bridge as in the generator model, 0.85 V"),
    silicon = dict(v0=.82, r=.019, name="Silicon bridge VS-36MT160, data sheet curve"),
    cheap   = dict(v0=.545, r=.011, name="Schottky MBR20L100CT, both halves in parallel"),
    schottky= dict(v0=.31, r=.016, name="Schottky V60100C, both halves in parallel"),
    lt4320  = dict(v0=.58, r=.010, ron=.0050, reg=.040, ton_t=94e-6, toff_t=12e-6, ton_b=16e-6, toff_b=12e-6, logic=1, ctrl_a=3 * 1.1e-3, name="MOSFETs IRFB4110, three LT4320-1"),
    lt4322  = dict(v0=.58, r=.010, ron=.0050, reg=.025, ton_t=94e-6, toff_t=2e-6, ton_b=94e-6, toff_b=2e-6, logic=3, ctrl_a=6 * 1.5e-3, name="MOSFETs IRFB4110, six LT4322"),
    gates_off=dict(v0=.58, r=.010, name="MOSFETs with a dead controller, body diodes only"))
def law(p, **k):
    q = dict(dict(v0=.85, r=1e-4, ron=.005, reg=0., ton_t=0., toff_t=0., ton_b=0., toff_b=0., logic=0, short=-1, thr=2.5, tf=0.), **{a: b for a, b in p.items() if a not in ("name", "ctrl_a")}); q.update(k)
    return np.array([q[n] for n in ("v0", "r", "ron", "reg", "ton_t", "toff_t", "ton_b", "toff_b", "logic", "short", "thr", "tf")], float)

@njit(cache=False)
def arm(v, on, v0, r, ron, reg):
    """current through one arm at the forward voltage v, slope, and the part of it that runs through the body diode"""
    i, g, d = 0., 0., 0.
    if v > v0: d = (v - v0) / r; i, g = d, 1 / r
    if on == 1:                                                     # the controller holds at least reg; below zero volts the open channel lets current back
        if v < 0: i += v / ron; g += 1 / ron
        elif v > reg:
            a, b = (v - reg) / 1e-4, v / ron
            if a < b: i += a; g += 1e4
            else: i += b; g += 1 / ron
    return i, g, d

@njit(cache=False)
def phase(rhs, z, vb, ot, ob, P, u):
    """terminal voltage u of one phase from z * i(u) + u = rhs; returns u, current, d(i)/d(rhs)"""
    v0, r, ron, reg = P[0], P[1], P[2], P[3]; lo, hi = min(-3., rhs - 3.), max(vb + 3., rhs + 3.); u = min(max(u, lo), hi)
    for _ in range(80):
        a, ga, _d = arm(u - vb, ot, v0, r, ron, reg); b, gb, _d = arm(-u, ob, v0, r, ron, 0. if P[8] < 3 else reg); i = a - b + 5e-6 * u; g = ga + gb + 5e-6      # 5e-6 S: input current of the controller
        f = z * i + u - rhs
        if abs(f) < 1e-10: break
        if f > 0: hi = u
        else: lo = u
        n = u - f / (z * g + 1); u = n if lo < n < hi else .5 * (lo + hi)
    return u, i, g / (z * g + 1)

@njit(cache=False)
def run(E1, pp, w0, R, L, vb, C, iload, P, dt, n, keep, J, T0, wf, drag, eddy, toff_load, every):
    """E1: EMF peak per rad/s. C = 0: stiff bus. J = 0: fixed speed, else a water wheel with a straight torque line drives the rotor. Averages over the last keep steps."""
    i = np.zeros(3); u = np.zeros(3); vn = 0.; th = 0.; w = w0; on = np.zeros(6, np.int64); tm = np.zeros(6); A = np.zeros(12); tr = np.zeros((n // every + 1, 7)); m = 0; peak = 0.; ip = 0.
    ph = np.array([0., 2 * math.pi / 3, 4 * math.pi / 3]); logic = int(P[8]); short = int(P[9]); z = L / dt + R
    for k in range(n):
        th += pp * w * dt; e = E1 * w * np.sin(th - ph); lo, hi = -400., 400.; ut = u.copy(); inew = np.zeros(3)
        for _ in range(80):
            s = 0.; ds = 0.
            for q in range(3):
                ut[q], inew[q], d = phase(e[q] - vn + L / dt * i[q], z, vb, on[q], on[q + 3], P, ut[q]); s += inew[q]; ds += d
            if abs(s) < 1e-9: break
            if s > 0: lo = vn
            else: hi = vn
            x = vn + s / ds; vn = x if lo < x < hi else .5 * (lo + hi)
        u = ut; idc = 0.; la = 0.; lb = 0.; back = 0.
        for q in range(3):
            v = u[q] - vb; a, g, d = arm(v, on[q], P[0], P[1], P[2], P[3]); idc += a; la += a * v; lb += d * v; back += min(a, 0.) * dt
            v = -u[q]; a, g, d = arm(v, on[q + 3], P[0], P[1], P[2], 0. if logic < 3 else P[3]); la += a * v; lb += d * v
        pe = e[0] * inew[0] + e[1] * inew[1] + e[2] * inew[2]; cu = R * (inew ** 2).sum(); leak = 5e-6 * (u ** 2).sum(); mag = .5 * L * ((inew ** 2).sum() - (i ** 2).sum()) + .5 * L * ((inew - i) ** 2).sum()
        i = inew.copy(); t = k * dt; ld = iload * min(1., vb / 8) if t < toff_load else 0.          # the load gives up when the bus breaks down
        # gates
        if logic:
            for q in range(6):
                v = u[q] - vb if q < 3 else -u[q - 3]
                if q < 3 or logic == 3: want = v > P[3]; keep_on = v > .5 * P[3]                                   # top arms, and every arm with its own controller: look at the voltage across the arm
                else:
                    a, b = u[(q - 2) % 3], u[(q - 1) % 3]; want = (a > P[10] and b > P[10]) if logic == 1 else (a > P[10] or b > P[10]); keep_on = want      # bottom arms: look at the other phases. 1: both must be high. 2: one is enough, the wrong wiring
                if on[q] == 0: tm[q] = tm[q] + dt if want else 0.; lim = P[4] if q < 3 else P[6]
                else: tm[q] = 0. if keep_on else tm[q] + dt; lim = P[5] if q < 3 else P[7]
                if tm[q] >= lim and (want if on[q] == 0 else not keep_on): on[q] = 1 - on[q]; tm[q] = 0.
        if logic and vb < 6.6: on[:] = 0                              # below 6.6 V the controllers switch all gates off, data sheet
        if short >= 0 and t >= P[11]: on[short] = 1
        if C > 0: vb += dt / C * (idc - ld)
        if J > 0: w = max(w + dt / J * (T0 * (1 - w / wf) / (1 - w0 / wf) - pe / max(w, 1.) - drag - eddy * w), 1.)
        peak = max(peak, vb); ip = max(ip, abs(i[0]))
        if k >= n - keep:
            A[0] += pe; A[1] += cu; A[2] += la; A[3] += lb; A[4] += idc; A[5] += vb * idc; A[6] += leak; A[7] += mag / dt; A[8] += (i ** 2).sum() / 3; A[9] += back / dt; A[10] += vb
        if k % every == 0: tr[m, 0] = t; tr[m, 1] = vb; tr[m, 2] = w; tr[m, 3] = i[0]; tr[m, 4] = u[0]; tr[m, 5] = e[0]; tr[m, 6] = on[0] + 2 * on[3]; m += 1
    return A / keep, peak, ip, tr[:m]

SC = 1.                                                                      # 1.0: magnets of the drawing
def source(rpm, Tc, Tm): return S.KE * S.VAR["k"] * S.BR_T(Tm) * SC, float(S.W(rpm)), S.R_T(Tc) * S.VAR["r"], S.LS * S.VAR["k"] ** 2
def steady(part, rpm, vb, Tc=50., Tm=40., cyc=5, steps=6000, every=10 ** 9, **k):
    p = PARTS[part]; E1, w, R, L = source(rpm, Tc, Tm); T = 2 * math.pi / (S.pp * w); dt = T / steps
    A, peak, ip, tr = run(E1, S.pp, w, R, L, vb, 0., 0., law(p, **k), dt, cyc * steps, 2 * steps, 0., 0., 1., 0., 0., 1e9, every)
    ctrl = p.get("ctrl_a", 0.) * vb; err = A[0] - A[1] - A[2] - A[5] - A[6] - A[7]
    return dict(v=vb, i=A[4], p_em=A[0], p_cu=A[1], p_arms=A[2], p_body=A[3], p_ctrl=ctrl, p_dc=A[5] - ctrl, i_rms=math.sqrt(A[8]), back_mA=-1000 * A[9], balance_error_W=err, trace=tr, T=T)
def at_shaft(part, rpm, shaft, Ta=25., **k):
    """same water, same speed: the bus voltage at which the rectifier takes exactly the shaft power; temperatures of the coil iterated"""
    fix = float(S.p_eddy(rpm)) + float(S.TB(rpm) * S.W(rpm)) + float(S.p_wind(rpm)); Tc, Tm = 50., 40.
    for _ in range(3):
        a, b = 17., 25.; f = lambda v: steady(part, rpm, v, Tc, Tm, cyc=3, steps=3000, **k)["p_em"] + fix - shaft; fa, fb = f(a), f(b)
        for _ in range(12):
            c = b - fb * (b - a) / (fb - fa); c = min(max(c, 12.), 30.); fc = f(c)
            if fa * fc < 0: b, fb = c, fc; fa *= .5
            else: a, fa = c, fc; fb *= .5
            if abs(fc) < .01: break
        s = steady(part, rpm, c, Tc, Tm, **k); T = S.thermal(s["p_cu"], float(S.p_eddy(rpm)), fix - float(S.p_eddy(rpm)), rpm, Ta); Tc, Tm = T[0], T[1]
    s.update(T_coil=T[0], shaft=shaft, rpm=rpm); return s

# ------------------------------------------------------------------ 1. checks
def checks():
    o = {}; d = []
    for rpm, v in ((822, 19.644), (851, 19.909), (865, 19.761), (865, 16.), (1200, 24.)):
        a, b = steady("model", rpm, v, 60., 40.), S.gen_at_v(rpm, v, 60., 40.); d.append(dict(rpm=rpm, volts=v, amps_here=a["i"], amps_map=b["i"], dev_pct=100 * (a["i"] / b["i"] - 1), rms_dev_pct=100 * (a["i_rms"] / b["irms"] - 1)))
    o["against_rectifier_map"] = d
    P = law(dict(v0=1e-6, r=1e-5)); E = 10.; w = 2 * math.pi * 50; n = 20000; dt = .02 / n; A, *_ = run(E / w, 1, w, 1e-6, 1e-8, 16., 20e-6, 1., P, dt, 5 * n, n, 0., 0., 1., 0., 0., 1e9, 10 ** 9)
    o["ideal_bridge_mean_volts"] = dict(simulated=A[10], formula=3 * math.sqrt(3) / math.pi * E)
    # demo board DC2465A: 5 V per phase, 25 A, six MOSFETs of 3.3 mOhm. Frequency and source of the test are not stated in the copy we saw: 60 Hz, small source inductance assumed
    E = 5 * math.sqrt(2); q = []
    for f, Ls, ron in ((60, 5e-6, .0033), (60, 1e-6, .0033), (60, 20e-6, .0033), (400, 5e-6, .0033), (400, 1e-6, .0033), (60, 5e-6, .0043)):
        w = 2 * math.pi * f; n = 6000; dt = 1 / f / n; p = dict(PARTS["lt4320"], ron=ron, ton_t=55e-6, ton_b=9e-6); A, *_ = run(E / w, 1, w, .001, Ls, 11., 11e-6, 25., law(p), dt, 6 * n, 3 * n, 0., 0., 1., 0., 0., 1e9, 10 ** 9); q.append(dict(hertz=f, source_uH=Ls * 1e6, arm_mohm=ron * 1e3, efficiency=100 * (A[5] - p["ctrl_a"] * A[10]) / (A[5] + A[2]), diode_drop_that_gives_84=.16 * (A[5] + A[2]) / A[4] / 2))
    o["demo_board_5V_25A"] = dict(here=q, published=dict(mosfet=97., diodes=84.))
    a, b = (steady("lt4320", 865, 21.3, steps=s) for s in (6000, 18000)); o["time_step_three_times_finer"] = dict(dc_change_w=b["p_dc"] - a["p_dc"], loss_change_w=b["p_arms"] - a["p_arms"])
    # table on the last page of the LT4320 data sheet: single phase, 24 V AC, BSC031N06NS3, 10 A, 3.3 mF -> 1.6 W; two phases of the solver, the third one open
    s = {}
    for zs in (.05, .15):
        w = 2 * math.pi * 60; n = 8000; dt = 1 / 60 / n; A = single(24 * math.sqrt(2), w, zs, 100e-6, 30., 3.3e-3, 10., law(dict(PARTS["lt4320"], ron=.0025, reg=.020, ton_t=94e-6)), dt, 12 * n, 2 * n); s[f"source {zs} ohm"] = A[2] + 1.1e-3 * A[10]
    o["data_sheet_24Vac_10A_W"] = dict(here=s, published=1.6); return o
@njit(cache=False)
def single(E, w, R, L, vb, C, iload, P, dt, n, keep):
    """single phase bridge: both arms of a pair carry the same current; the controller sees the voltage of the pair"""
    i = 0.; A = np.zeros(12); on = 0; tm = 0.; z = L / dt + R
    for k in range(n):
        e = abs(E * math.sin(w * k * dt)); lo, hi = 0., 2000.; x = i
        rhs = e - vb + L / dt * i
        for _ in range(60):                                       # bisection on the current, z * x + v(x) = rhs, v: top arm plus bottom arm
            x = .5 * (lo + hi); vt = min(max(P[3], P[2] * x), P[0] + P[1] * x) if on else P[0] + P[1] * x; vl = min(P[2] * x, P[0] + P[1] * x) if on else P[0] + P[1] * x
            if z * x + vt + vl > rhs: hi = x
            else: lo = x
        i = x if x > 1e-9 else 0.; tm = tm + dt if i > 0 else 0.; on = 1 if tm > P[4] else 0
        vb += dt / C * (i - iload)
        if k >= n - keep: A[2] += (vt + vl) * i; A[5] += vb * i; A[10] += vb
    return A / keep

# ------------------------------------------------------------------ 2. the machine
def machine():
    SH = {p["dc_w"]: (p["rpm"], S.steady(p["rpm"], p["dc_w"])["p_shaft"]) for p in LD.V1["operating"]}; o = []
    for part in ("model", "silicon", "cheap", "schottky", "lt4320", "lt4322", "gates_off"):
        for dc, (rpm, sh) in SH.items():
            a = at_shaft(part, rpm, sh); loss = a["p_arms"] + a["p_ctrl"]; tw = 0.
            o.append(dict(part=part, water_for_w=dc, rpm=rpm, shaft_w=sh, dc_w=a["p_dc"], volts=a["v"], amps=a["i"], loss_w=loss, body_diode_w=a["p_body"] if "ron" in PARTS[part] else 0., controller_w=a["p_ctrl"], reverse_mA=a["back_mA"], copper_w=a["p_cu"], coil_c=a["T_coil"], drop_per_arm_v=loss / 2 / a["i"], balance_error_w=a["balance_error_W"]))
    return o
def tracker(drop, turns=24):
    """best DC power over all speeds with the wheel's own torque line (free running at twice the best speed), water of the reference"""
    M.wind(turns, 240 // turns); keep = S.VD, M.NRUN; S.VD, M.NRUN = drop, FREE; b = M.best(REF_SHAFT / M.ETA_R, 1., Ta=35.); S.VD, M.NRUN = keep; M.wind(24, 10); return b
def for_100(drop):
    """less water in place of more watts: shaft power, water and coil for 100 W at 865 rpm"""
    keep = S.VD; S.VD = drop; a, b = S.steady(865, 100.), S.steady(865, 100., Ta=35.); S.VD = keep; return a["p_shaft"], b["T_coil"], a["i_dc"]
def water(shaft, drop, eta): return shaft / LD.BELT / eta / (1000 * G * LD.net_head(drop, .2)) * 1000

# ------------------------------------------------------------------ 3. what can go wrong
def fault(part, tend=4., **k):
    """100 W, then the fault at 0.05 s. The water goes on, the battery takes what it still gets."""
    E1, w, R, L = source(865, 50., 40.); s = at_shaft(part, 865, REF_SHAFT); dt = 2e-6; n = int(tend / dt); wf = float(S.W(FREE)); ed = float(S.p_eddy(865)) / w ** 2
    A, peak, ip, tr = run(E1, S.pp, w, R, L, s["v"], 4e-3, s["i"], law(PARTS[part], tf=.05, **k), dt, n, n // 8, S.JR, REF_SHAFT / w, wf, float(S.TB(865)), ed, 1e9, 200)
    rpm = float(tr[-1, 2]) * 30 / math.pi; tc = float(S.thermal(A[1], float(S.p_eddy(rpm)), 1., rpm, 35.)[0]); return dict(peak_phase_amps=ip, highest_v=peak, end_rpm=rpm, end_bus_v=A[10], end_dc_w=A[5], end_copper_w=A[1], end_arms_w=A[2], coil_c_if_nobody_stops_the_water=tc)
def faults():
    return {"no fault, LT4320-1": fault("lt4320"), "one MOSFET shorted": fault("lt4320", short=0), "one diode shorted, silicon bridge": fault("silicon", short=0), "one diode shorted, Schottky bridge": fault("schottky", short=0), "wrong wiring: one high phase keeps the bottom MOSFETs on": fault("lt4320", logic=2)}
def sensitivity():
    """MOSFET bridge at 100 W: one value changed at a time"""
    c = {"as calculated": {}, "MOSFET 10 mOhm": dict(ron=.010), "controller holds 55 mV, its largest value": dict(reg=.055), "gates three times slower": dict(ton_t=282e-6, toff_t=36e-6, ton_b=48e-6, toff_b=36e-6), "input threshold 1.3 V": dict(thr=1.3), "input threshold 3.7 V": dict(thr=3.7)}; c["all bad values together"] = dict(ron=.010, reg=.055, ton_t=282e-6, toff_t=36e-6, ton_b=48e-6, toff_b=36e-6, thr=3.7)
    o = {}
    for n, k in c.items(): a = at_shaft("lt4320", 865, REF_SHAFT, **k); o[n] = dict(loss_w=a["p_arms"] + a["p_ctrl"], body_diode_w=a["p_body"], dc_w=a["p_dc"])
    return o
def load_lost(C, worst, tend, part="lt4320"):
    """the battery input stops taking power at 100 W; the wheel speeds up to its free-running speed"""
    global SC; SC = 1.; E1, w, R, L = source(865, 50., 40.); s = at_shaft(part, 865, REF_SHAFT) if C > 1e-3 else steady(part, 865, 21.2); v, i = s["v"], s["i"]; T0 = REF_SHAFT / w; wf = float(S.W(FREE))
    if worst: E1 = 52.8 / math.sqrt(3) / wf                                # strongest and coldest magnets, smallest gap, as in low_drop.py
    dt = 2e-6; dr = float(S.TB(865)); ed = float(S.p_eddy(865)) / w ** 2
    _, peak, ip, tr = run(E1, S.pp, w, R, L, v * (1.13 if worst else 1.), C, i, law(PARTS[part]), dt, int(tend / dt), 1000, S.JR, T0, wf, dr, ed, .05, 100)
    return dict(capacitor_uF=C * 1e6, highest_v=peak, highest_in_the_first_20_ms=float(tr[(tr[:, 0] > .05) & (tr[:, 0] < .07), 1].max()), volts_before=float(tr[(tr[:, 0] > .03) & (tr[:, 0] < .05), 1].mean()), rpm_end=float(tr[-1, 2] * 30 / math.pi)), tr

# ------------------------------------------------------------------ 4. money: parts that replace or join the bridge of 11.50 EUR, VAT included
BRIDGE = 11.50                                                              # VS-36MT160, Reichelt
SHIP = 18.                                                                  # DigiKey charges this below 50 EUR, search result only
COST = dict(
    cheap=dict(six_MBR20L100CT=6 * .76, foils_and_bushings=6 * (.64 + .07), screws_wire=3.),                                                      # Reichelt; screws ESTIMATE
    schottky=dict(six_V60100C=6 * 4.00, foils_and_bushings=6 * (.64 + .07), screws_wire=3., parcel=SHIP),                                          # DigiKey one-off price
    lt4322=dict(six_LT4322=6 * 5.60, six_IRFB4110=6 * 2.13, foils_and_bushings=6 * (.64 + .07), circuit_board=20., small_parts_and_surge_diode=10., coating=5., parcel=SHIP),      # DigiKey, Reichelt; board, small parts, coating ESTIMATE
    lt4320=dict(three_LT4320IN8_1=3 * 12.31 * 1.19, six_IRFB4110=6 * 2.13, foils_and_bushings=6 * (.64 + .07), circuit_board=20., small_parts_and_surge_diode=10., coating=5., parcel=SHIP),
    ready_board=dict(DC2465A=212.63, parcel=0.))
def money(watt, eur, base_w=100., base_eur=2205., upkeep=0.):
    k = HG.gain(watt) - HG.gain(base_w); save = k * .33 - upkeep; return dict(more_w=watt - base_w, more_kwh_a=k, extra_eur=eur, eur_per_w=eur / (watt - base_w) if watt != base_w else None, eur_per_yearly_kwh=eur / k if k > 0 else None, payback_y=eur / save if save > 0 else None, machine_eur_per_yearly_kwh=(base_eur + eur) / HG.gain(watt))

def chart(TR):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    INK, MUT, GRID = "#1b1f24", "#5a6270", "#e4e7eb"; plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
    f = plt.figure(figsize=(12, 5.6), dpi=130); a, b = f.add_axes([.06, .12, .40, .64]), f.add_axes([.55, .12, .41, .64])
    f.text(.03, .945, "Silicon diodes waste more than twice as much voltage as Schottky diodes", fontsize=16, weight="bold"); f.text(.03, .885, "Simulation at 100 W and 865 rpm, not a measurement", fontsize=11.5, color=MUT)
    for part, col, txt, ty in (("silicon", "#f47230", "silicon bridge", 1.0), ("schottky", "#257de0", "Schottky diodes V60100C", .46), ("lt4320", "#00a884", "MOSFETs with LT4320-1", .08)):
        s = at_shaft(part, 865, REF_SHAFT); t = steady(part, 865, s["v"], cyc=5, every=6)["trace"]; q = t[:, 0] / s["T"]; k = q > 4; x = (q[k] - 4) * 360; v = t[k, 4] - t[k, 1]; c = t[k, 3] > .02; y = np.where(c, v, np.nan); a.plot(x, y, color=col, lw=2.2); a.text(94, ty, txt, color=INK, ha="center", fontsize=11.5)
    a.set(xlim=(20, 170), ylim=(0, 1.12), xlabel="electrical angle, degrees"); a.set_title("Voltage lost in one arm while it carries current, V", loc="left", fontsize=12, color=INK)
    for n, col, txt in (("4 x 1000 uF as built", "#257de0", "usual magnets"), ("4 x 1000 uF, worst magnets", "#f47230", "strongest magnets, frost")): t = TR[n]; b.plot(t[:, 0] - .05, t[:, 1], color=col, lw=2.2, label=txt)
    for y, txt in ((57.5, "trip board fires, 57.5 V"), (60, "battery input, 60 V"), (72, "MOSFET chip LT4320, 72 V, absolute limit 80 V")): b.axhline(y, color=MUT, lw=1, ls=(0, (4, 3))); b.text(2.93, y + .9 if y != 57.5 else y - 3.6, txt, ha="right", color=MUT, fontsize=11)
    b.legend(loc="lower right", frameon=False, labelcolor=INK); b.set(xlim=(-.05, 2.95), ylim=(0, 84), xlabel="seconds after the battery stops taking power"); b.set_title("Voltage behind the rectifier, V", loc="left", fontsize=12, color=INK)
    for q in (a, b):
        for s in ("top", "right", "left"): q.spines[s].set_visible(False)
        q.spines["bottom"].set_color("#b8bec6"); q.grid(axis="y", color=GRID, lw=1); q.set_axisbelow(True); q.tick_params(length=0)
    f.savefig(H + "/mosfet_rectifier.png"); plt.close(f)

def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items() if k != "trace"}
    if isinstance(o, (list, tuple)): return [clean(x) for x in o]
    return float(f"{o:.5g}") if isinstance(o, (float, np.floating)) else o

if __name__ == "__main__":
    out = dict(evidence="[SIM], parts from data sheets, no physical test", parts=PARTS)
    REF_SHAFT = S.steady(865, 100.)["p_shaft"]; REF_COIL = S.steady(865, 100., Ta=35.)["T_coil"]
    out["checks"] = checks(); print("checks"); [print("  ", k, clean(v)) for k, v in out["checks"].items()]
    mach = machine(); out["same_water_same_speed"] = mach; print("\nsame water, same speed"); [print("  ", clean({k: r[k] for k in ("part", "water_for_w", "dc_w", "volts", "amps", "loss_w", "body_diode_w", "controller_w", "reverse_mA", "copper_w", "coil_c", "drop_per_arm_v", "balance_error_w")})) for r in mach]
    row = {(r["part"], r["water_for_w"]): r for r in mach}; dv = {p: row[p, 100]["drop_per_arm_v"] for p in PARTS}
    out["loss_per_year_kwh"] = {p: {w: row[p, w]["loss_w"] * YEAR_ON * 8.766 for w in (40, 70, 100)} for p in ("model", "cheap", "schottky", "lt4320", "lt4322")}; out["hours_share_running"] = YEAR_ON; print("\nloss kWh a year", clean(out["loss_per_year_kwh"]), "running share", round(YEAR_ON, 3))
    out["best_speed"] = {p: tracker(dv[p]) for p in ("model", "cheap", "schottky", "lt4320")}; print("\nbest speed with the wheel's torque line, 35 C"); [print("  ", k, v) for k, v in out["best_speed"].items()]
    # other windings: lower voltage gives more margin below 60 V, and costs little only with a low drop
    out["windings"] = [dict(turns=t, worst_open_v=float(LD.volt(t, FREE)), **{p: (lambda b: [b["dc_w"], b["volts"], b["coil_c"]])(tracker(dv[p], t)) for p in ("model", "cheap", "schottky", "lt4320")}) for t in (18, 20, 22, 24, 25)]; print("\nwindings: DC watts, volts, coil C"); [print("  ", clean(x)) for x in out["windings"]]
    out["water_for_100_w"] = []
    for p in ("model", "cheap", "schottky", "lt4320"):
        sh, tc, i = for_100(dv[p]); out["water_for_100_w"].append(dict(part=p, shaft_w=sh, amps=i, coil_35c=tc, **{f"{d} m, wheel {e}": water(sh, d, e) for d in (1.5, 2., 3., 4.) for e in LD.ETA_WHEEL.values()}))
    print("\nwater for 100 W, L/s"); [print("  ", clean(x)) for x in out["water_for_100_w"]]
    out["faults"] = faults(); print("\nfaults at 100 W, water goes on"); [print("  ", k, clean(v)) for k, v in out["faults"].items()]
    out["sensitivity_mosfet"] = sensitivity(); print("\nsensitivity"); [print("  ", k, clean(v)) for k, v in out["sensitivity_mosfet"].items()]
    lost = {}; TR = {}
    for n, C, w, t in (("4 x 1000 uF as built", 4e-3, False, 3.), ("4 x 1000 uF, worst magnets", 4e-3, True, 3.), ("only the 11 uF the chip asks for, worst magnets", 11e-6, True, 3.)): lost[n], TR[n] = load_lost(C, w, t)
    out["battery_stops_taking_power"] = lost; print("\nbattery stops taking power"); [print("  ", k, clean(v)) for k, v in lost.items()]
    # trip board: 1 ohm on the bus, about 7.6 A at 9.1 V (system_sim.json). The controllers need 9 V, below 6.2 to 7.0 V their gates are off
    it = 7.59; pb = 2 * it * (.58 + .01 * it); out["trip_state"] = dict(amps=it, body_diode_total_w=pb, per_mosfet_w=pb / 6, rise_without_heat_sink_k=pb / 6 * 62, rise_on_sheet_k=pb * 1.4 + pb / 6 * 1.0); print("\ntrip state", clean(out["trip_state"]))
    # money, and a careful and a hopeful case. Careful: silicon at 0.80 V, Schottky 0.05 V worse than typical, MOSFET bridge as warm as the photo of the maker says. Hopeful: silicon from its curve
    base = row["model", 100]["dc_w"]; W = {p: 100 + row[p, 100]["dc_w"] - base for p in PARTS}; I = row["model", 100]["amps"]; EUR = {k: sum(v.values()) - BRIDGE for k, v in COST.items()}; EUR["ready_board"] = sum(COST["ready_board"].values()) - BRIDGE
    PH = 10 / 48 * 2 * 5 * .71                                              # photo: 10 K against 48 K with diodes of 0.71 V at 5 A; if warmth follows loss, the MOSFET bridge loses this much
    low = dict(schottky=100 + (1.60 - 2 * (dv["schottky"] + .05)) * I, lt4322=100 + 1.60 * I - PH, lt4320=100 + 1.60 * I - PH, cheap=100 + (1.60 - 2 * (dv["cheap"] + .05)) * I); sil = row["silicon", 100]["loss_w"] / row["silicon", 100]["amps"]
    high = {p: 100 + sil * I - row[p, 100]["loss_w"] for p in ("schottky", "lt4322", "lt4320", "cheap")}; out["cost_parts"] = COST; out["photo_loss_w"] = PH; mon = {}
    for p in ("cheap", "schottky", "lt4322", "lt4320"): mon[p] = dict(main=money(W[p], EUR[p]), careful=money(low[p], EUR[p] * 1.4 + 5), hopeful=money(high[p], EUR[p] * .85))
    mon["ready_board"] = dict(main=money(W["lt4320"], EUR["ready_board"]))
    step = lambda a, b: dict(main=money(100 + W[b] - W[a], EUR[b] - EUR[a]), careful=money(100 + low[b] - low[a], (EUR[b] - EUR[a]) * 1.4), hopeful=money(100 + high[b] - high[a], (EUR[b] - EUR[a]) * .85))
    mon["step V60100C over MBR20L100CT"] = step("cheap", "schottky"); mon["step MOSFETs over V60100C"] = step("schottky", "lt4320"); mon["step MOSFETs over MBR20L100CT"] = step("cheap", "lt4320")
    for w in (40, 70): mon[f"at_{w}_w"] = {p: money(w + row[p, w]["dc_w"] - row["model", w]["dc_w"], EUR[p], float(w)) for p in ("cheap", "schottky", "lt4320")}
    out["money"] = mon
    print("\nmoney"); [print("  ", k, clean(v)) for k, v in mon.items()]
    # where does the answer flip? Price of a complete MOSFET bridge at which its step from V60100C costs 4.4 and 1.2 EUR per yearly kWh; and the same step at 10 A
    st = mon["step MOSFETs over V60100C"]["main"]; kw = st["more_kwh_a"]; full = EUR["schottky"] + BRIDGE; w10 = 2 * 10 * (.31 + .016 * 10) - 2 * 10 * .050 - .6
    out["flip"] = dict(kwh_step=kw, eur_a_year_step=kw * .33, price_schottky_bridge=full, price_mosfet_bridge=EUR["lt4320"] + BRIDGE, mosfet_bridge_may_cost_for_4_4=full + 4.4 * kw, for_1_2=full + 1.2 * kw, step_at_10_A_w=w10, silicon_drop_at_which_V60100C_costs_4_4_v=dv["schottky"] + EUR["schottky"] / 4.4 / 4.95 / 2 / I, house_kwh_lost_in_silicon_bridge=HG.gain(100 + row["model", 100]["loss_w"]) - HG.gain(100), step_at_10_A_eur_per_kwh=(EUR["lt4320"] - EUR["schottky"]) / (w10 * kw / st["more_w"])); print("\nflip", clean(out["flip"]))
    # wind, one remark: bridge 1.4 V and blocking diode 0.5 V at 26.5 V, 369 kWh a year at the reference place; same rotor speed
    wd = lambda b: 369 * ((26.5 + 1.9) / (26.5 + b + .5) - 1); out["wind_remark"] = dict(share_lost_now=1.9 / 28.4, kwh_more_schottky=wd(2 * .40), kwh_more_mosfet=wd(.10)); print("\nwind", clean(out["wind_remark"])); chart(TR)
    json.dump(clean(out), open(H + "/mosfet_rectifier.json", "w"), indent=1)
