"""Experiment 1: can we trust the ram model? Energy balance, exact water hammer theory, and a second model written in a different way.   [CHECK]
Writes e1_model.json, about 15 s."""
import json, math, os, sys
import numpy as np
from scipy.integrate import solve_ivp
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_ + "/../studies"]
from ram_model import ram, moving, wave_speed, G, RHO
D, WALL, L, SUP, LIFT, DISC, HOLE, S, OWN, KM, K0, F_, KIN = .1032, .0034, 6., 1.88, 9.8, .075, .063, .025, .16, 1.5, 1., .017, .3; A = math.pi * D * D / 4
w = 4 * OWN * .87 * G
def module(e_mod=1.5e9, hold=50., n=60, T=40., L=L, **k): return ram(L, D, WALL, e_mod, SUP, LIFT, 4, DISC, HOLE, S, moving(DISC, OWN), weight=w, magnet=hold - w, km=KM, k0=K0, f=F_, k_in=KIN, T=T, n=n, low=-60., **k)

# 1. energy: everything that comes from the pond must be found again
bal = []
for n in (30, 60, 120):
    r = module(n=n); e = r["energy"]; parts = dict(zip(("entrance", "pipe_friction", "waste_valves_and_leaving_water", "delivery_valve", "useful_pressure", "change_of_stored_energy"), [round(100 * float(x / e[0]), 2) for x in e[1:]])); bal.append(dict(pipe_sections=n, eff=round(r["eff"], 3), **parts, not_found_pct=round(100 - sum(parts.values()), 2))); print(bal[-1])

# 2. exact theory: sudden stop of flowing water in a pipe without friction gives a x v / g and swings with the period 4 L / a (Joukowsky)
from numba import njit
def stop(v=.05):
    """The same equations as in ram_model, valve shut at once, nothing else."""
    a = wave_speed(D, WALL, 1.5e9); n = 100; dt = L / n / a; B = a / (G * A); q = np.full(n + 1, v * A); p = np.full(n + 1, SUP); q[-1] = 0; P = []
    for s in range(int(6 * 4 * L / a / dt)):
        cp, cm = p[:-1] + B * q[:-1], p[1:] - B * q[1:]; p2, q2 = p.copy(), q.copy(); p2[1:-1] = .5 * (cp[:-1] + cm[1:]); q2[1:-1] = (p2[1:-1] - cm[1:]) / B; p2[0] = SUP; q2[0] = (SUP - cm[0]) / B; q2[-1] = 0; p2[-1] = cp[-1]; p, q = p2, q2; P.append(p[-1] - SUP)
    P = np.array(P); up = np.where((P[1:] > 0) & (P[:-1] <= 0))[0]; return a, P.max(), float(np.mean(np.diff(up)) * dt)
a, peak, per = stop(); jou = dict(wave_speed_m_s=round(a), peak_m=round(float(peak), 4), peak_theory_m=round(a * .05 / G, 4), period_s=round(per, 5), period_theory_s=round(4 * L / a, 5)); print("sudden stop", jou)

# 3. a second model: the water as one stiff column (no waves), solved with a different method. The wave model must run into it when the pipe gets very stiff
def column(hold):
    m = moving(DISC, OWN); Ah, Av = math.pi * HOLE ** 2 / 4, math.pi * DISC ** 2 / 4; loss = F_ * L / D
    def k_valve(x): return K0 + (A / (4 * Ah)) ** 2 * (1.55 + .155 * (HOLE / x) ** 2)
    def run(t, y):                                                # v water, x opening of the discs, u speed of the discs
        v, x, u = y; x = max(x, 2e-5); hb = k_valve(x) * v * abs(v) / (2 * G); F = RHO * G * hb * Av - (w + (hold - w) / (1 + (S - x) / .005) ** 2) / 4
        if hb > LIFT + KM * v: hb = LIFT + KM * v                 # delivery valve takes over
        return [G / L * (SUP - (1 + KIN + loss) * v * abs(v) / (2 * G) - hb) if x > 3e-5 or True else 0, u, -F / m if (x < S or F > 0) else 0]
    shut = lambda t, y: y[1] - 5e-5
    shut.terminal = True; shut.direction = -1
    s = solve_ivp(run, (0, 20), [0., S, 0.], events=shut, rtol=1e-7, atol=1e-9, max_step=2e-3); v1 = s.y[0, -1]; vs, ts = np.maximum(s.y[0], 0), s.t; taken = np.trapezoid(vs * A, ts)
    push = lambda t, y: [G / L * (SUP - (1 + KIN + loss) * y[0] ** 2 / (2 * G) - LIFT - KM * y[0])]; end = lambda t, y: y[0]
    end.terminal = True
    p = solve_ivp(push, (0, 5), [v1], events=end, rtol=1e-8, max_step=1e-3); up = np.trapezoid(p.y[0] * A, p.t)
    return dict(v_shut=round(float(v1), 3), stream_l_s=round(float(1e3 * (taken + up) / (ts[-1] + p.t[-1])), 2), eff=round(float(up * LIFT / ((taken + up) * SUP)), 3))
cmp_ = []
for hold in (30., 50., 70.):
    c = column(hold); r = module(e_mod=1e13, hold=hold, n=30, T=20.); s = module(hold=hold); cmp_.append(dict(hold_n=hold, stiff_column=c, wave_model_very_stiff_pipe=dict(stream_l_s=round(r["drive_l_s"], 2), eff=round(r["eff"], 3)), wave_model_sewer_pipe=dict(stream_l_s=round(s["drive_l_s"], 2), eff=round(s["eff"], 3)))); print(cmp_[-1])
json.dump(dict(evidence="[CHECK]", energy_balance_pct_of_the_pond=bal, sudden_stop=jou, second_model=cmp_), open(H_ + "/e1_model.json", "w"), indent=1)
