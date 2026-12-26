"""Printed propeller turbine with guide vanes and draft tube in place of the cross-flow wheel?   [CALC] model from physics, checked against two published tests.
Blade sections at 5 to 9 radii. The turning of the water comes from a vortex model of thin curved blades in a row, the losses from textbook formulas. Nothing is fitted to the tests; only the water flow of test 1, which its paper does not print, is worked out from the measured torque.
Writes propeller.json and propeller.png, about 35 s."""
import json, math, os, sys
import numpy as np
from types import SimpleNamespace as NS
from scipy.optimize import brentq
H0 = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H0 + "/../calculations", H0 + "/../../Magnetic-Generator/05-Simulations"]
import low_drop as L
import house_gain
M, S = L.M, L.S; G, RHO, NU = 9.81, 1000., 1.3e-6; rad, deg = np.radians, np.degrees; W = math.pi / 30; OUT = {}
PIPE = 1 - L.LOSS                          # share of the drop left after screen and pipe, same value as the reference machine
BELT, RPM_MAX, V_MAX = L.BELT, L.MAX_RPM, 57.

# ---------------------------------------------------------------- 1. physics
def cascade(bi, bo, sig, N=20):
    """Row of thin circular-arc blades, angles from the shaft direction in rad, sig = chord / spacing. Water without friction.
    Returns A, B and s: tan(out) = A + B tan(in); s = tan(in) at which the water meets the front edge without shock."""
    f = lambda x: bi + (bo - bi) * x; m = np.linspace(0, 1, N * 20 + 1); z = np.concatenate([[0], np.cumsum(np.exp(1j * f((m[1:] + m[:-1]) / 2)))]); z *= sig / abs(z[-1])
    at = lambda x: np.interp(x, m, z.real) + 1j * np.interp(x, m, z.imag); k = np.arange(N); zv, zc, an = at((k + .25) / N), at((k + .75) / N), f((k + .75) / N)
    w = -.5j / np.tanh(math.pi * (zc[:, None] - zv[None, :])); n = -np.sin(an)[:, None] * w.real - np.cos(an)[:, None] * w.imag
    g = np.linalg.solve(n, np.stack([np.sin(an), -np.cos(an)], 1)); a, b = g.sum(0); A, B = a / (1 - b / 2), (1 + b / 2) / (1 - b / 2); return A, B, (-2 * g[0, 0] / g[0, 1] - A) / (1 + B)
def metal(ti, to, sig):
    """Blade angles that turn the water from tan ti to tan to with a shock-free front edge."""
    x = np.array([math.atan(ti), math.atan(to)])
    for _ in range(12):
        F = lambda y: (lambda c: np.array([c[2] - ti, c[0] + c[1] * ti - to]))(cascade(y[0], y[1], sig, 12)); f0 = F(x)
        if abs(f0).max() < 1e-4: break
        Jm = np.stack([(F(x + d) - f0) / 1e-4 for d in np.eye(2) * 1e-4], 1); x = np.clip(x - np.clip(np.linalg.solve(Jm, f0), -.15, .15), -1.45, 1.45)
    return x
def drag(w, c, t, blunt, CL, space, h):    # friction of both sides, blunt rear edge, secondary flow, end walls (Howell); all per unit of chord
    return 2 * .455 / np.log10(np.maximum(w * c / NU, 2e4)) ** 2.58 * (1 + 2 * t) + blunt + .018 * CL ** 2 + .020 * space / h

def heads(t, Q, om, cu2, v3, shock=0., ideal=False):
    """All losses in J per kg for given swirl before the runner (cu2) and relative swirl behind it (v3). Euler work + losses = drop used."""
    cx = Q / t.A; u = om * t.r; m = lambda x: float((t.w * x).sum()); v2 = u - cu2; cu3 = u - v3
    if t.radial: gv = .30 * math.hypot(Q / (2 * math.pi * t.radial[0] * t.radial[1]), m(cu2 * t.r) / t.radial[0]) ** 2 / 2      # straight vanes, radial inflow: 0.15 vanes + 0.15 inlet and bend, ESTIMATE
    else: wm = np.hypot(cx, cu2 / 2); CL = 2 * abs(cu2) / wm / t.sg; gv = m(drag(np.hypot(cx, cu2), t.gc, t.gt, t.gb, CL, 2 * math.pi * t.r / t.Zg, t.h) * t.sg * wm ** 3 / 2 / cx)
    wm = np.hypot(cx, (v2 + v3) / 2); CL = 2 * (v3 - v2) / wm / t.sr; blade = m(drag(np.hypot(cx, np.maximum(abs(v2), abs(v3))), t.c, t.t, t.blunt, CL, 2 * math.pi * t.r / t.Z, t.h) * t.sr * wm ** 3 / 2 / cx)
    E = m(u * (cu2 - cu3)); tip = max(E, 0.) * 2 * t.gap / t.h                   # 1 % of the blade height as gap costs 2 % of the work, rule for unshrouded turbines
    c4 = Q / (math.pi / 4 * t.D1 ** 2); c5 = Q / (math.pi / 4 * t.D2 ** 2); draft = (cx - c4) ** 2 / 2 + (1 - t.rec) * (c4 ** 2 - c5 ** 2) / 2 + (c5 ** 2 / 2 if t.D2 > t.D1 or t.open else 0) + t.pipe * c4 ** 2 / 2; swirl = m(cu3 ** 2) / 2
    if ideal: gv = blade = tip = draft = swirl = shock = 0.
    T = RHO * Q * (E - tip) / om - (0. if ideal else t.Tm); H = (E + gv + blade + shock + draft + swirl) / G
    return dict(H=H, T=T, P=T * om, eta=T * om / (RHO * Q * G * H) if H > 0 else 0., euler=E / G, vanes=gv / G, blades=blade / G, shock=shock / G, swirl=swirl / G, draft=draft / G, tip=tip / G, cx=cx, CL=float(CL.max()), om=om, Q=Q)
def run(t, Q, om):
    """Any water flow and speed, with the real blades."""
    cx = Q / t.A; cu2 = cx * (t.CG[0] if t.CG is not None else t.swirl) * t.turn; v2 = om * t.r - cu2; A, B, s = t.CR; return heads(t, Q, om, cu2, cx * A + B * v2, float((t.w * ((v2 - cx * s) * np.cos(rad(t.bi))) ** 2).sum()) / 2)
def at_head(t, H, om, Qref):
    f = lambda q: run(t, q, om)["H"] - H; hi = Qref * 1.2
    while f(hi) < 0: hi *= 1.3
    qs = np.linspace(hi, .05 * hi, 45); y = np.array([f(q) for q in qs]); k = np.flatnonzero(y < 0)
    return run(t, brentq(f, qs[k[0]], qs[k[0] - 1], xtol=1e-7) if k.size else qs[y.argmin()], om)      # no crossing: far too fast, the runner throttles the flow
def free_speed(t, H, Qref, n0): return brentq(lambda n: at_head(t, H, n * W, Qref)["T"], n0, 4 * n0, xtol=1)
def best_at_head(t, H, Qref, n0, key="P"): return max((at_head(t, H, n * W, Qref) for n in np.linspace(.55 * n0, 1.6 * n0, 40)), key=lambda d: d[key])
def base(r, gap, **k):
    t = NS(r=r, gap=gap, radial=None, CG=None, D1=.142, D2=.142, rec=.75, open=True, pipe=0., Tm=.05, turn=1., gt=.12, gb=.002, t=.15, blunt=.002); vars(t).update(k)
    w = r.copy(); w[0] /= 2; w[-1] /= 2; t.w = w / w.sum(); t.h = r[-1] - r[0]; t.A = math.pi * ((r[-1] + gap) ** 2 - r[0] ** 2); s = 2 * math.pi * r; t.sr = t.Z * t.c / s; t.sg = t.Zg * t.gc / s if t.gc is not None else None; return t
rows = lambda bi, bo, sig: np.array([cascade(a, b, x) for a, b, x in zip(rad(bi), rad(bo), sig)]).T

# ---------------------------------------------------------------- 2. limiting cases with a known answer
def limits():
    A, B, s = cascade(.5, .5, .01); v = math.tan(.6); got = abs(A + B * v - v); exact = math.pi * .01 * math.hypot(1, v) * math.sin(.1)      # single flat plate: lift 2 pi sin(angle)
    A2, B2, _ = cascade(rad(20.), rad(60.), 6.); t = shinshu(); d = heads(t, .02, 60., t.r * 0 + 1., 60. * t.r, ideal=True); r = run(t, .0274, 60.)
    o = dict(flat_plate_lift_ratio=round(got / exact, 3), dense_row_follows_blade=round(float(A2 / math.tan(rad(60.))), 3), dense_row_forgets_inlet=round(float(B2), 6), no_losses_efficiency=round(d["eta"], 6),
             energy_balance_error=abs(r["H"] - sum(r[k] for k in ("euler", "vanes", "blades", "shock", "swirl", "draft"))) + max(0., r["P"] / (RHO * G * r["Q"]) - r["euler"]))
    assert abs(o["flat_plate_lift_ratio"] - 1) < .03 and abs(o["no_losses_efficiency"] - 1) < 1e-9 and o["energy_balance_error"] < 1e-9; return o

# ---------------------------------------------------------------- 3. test 1: printed runner, Shinshu University 2022, all blade angles published
SH = np.array([(55.6, .429, 1.400), (65.1, .593, 1.646), (71.5, .740, 1.838), (76.9, .775, 1.779), (81.9, .781, 1.674), (87.4, .781, 1.553), (93.7, .773, 1.418), (99.6, .774, 1.315), (107.2, .756, 1.174), (114.1, .731, 1.045), (131.2, .670, .793), (141.6, .633, .672), (152.7, .586, .556)])      # unit speed, efficiency, torque in Nm, read from the vector drawing in the PDF (runner without ring)
def shinshu(gap=.0005):
    K = np.array([.03225, .051875, .0715]); r = np.linspace(K[0], K[2], 9); q = lambda a: deg(np.arctan(np.polyval(np.polyfit(K, np.tan(rad(a)), 2), r)))      # hub 64.5 mm measured from the drawing, not stated in the text
    t = base(r, gap, Z=5, Zg=9, c=np.interp(r, K, [.03704, .03404, .04427]), gc=np.interp(r, K, [.02485, .03942, .05407]), D1=.144, D2=.144, open=False, pipe=.02 * .4 / .144, Tm=.03)
    t.bi, t.bo = q([8.92, 51.8, 64.64]), q([49.98, 63.42, 70.39]); t.CG, t.CR = rows(0 * r, q([45.96, 35.04, 34.84]), t.sg), rows(t.bi, t.bo, t.sr); return t
def check_shinshu():
    t = shinshu(); Dm = t.r[0] + t.r[-1]; Q = .022
    for _ in range(4):                     # flow is not printed in the paper: the one flow that fits the torque of the 7 middle points
        c = [run(t, Q, n * W) for n in np.arange(300, 1500, 20)]; c = [d for d in c if d["T"] > 0 and d["H"] > 0]; n11 = np.array([d["om"] / W * Dm / math.sqrt(d["H"]) for d in c]); Tm = np.interp(SH[3:10, 0], n11, [d["T"] for d in c]); Q *= math.sqrt(float(np.mean(SH[3:10, 2] / Tm)))
    eta = np.interp(SH[:, 0], n11, [d["eta"] for d in c]); T = np.interp(SH[:, 0], n11, [d["T"] for d in c]); b = max(c, key=lambda d: d["eta"]); k = (SH[:, 0] > 75) & (SH[:, 0] < 120)
    fm = np.polyfit(SH[-3:, 0], SH[-3:, 2], 1); best_n = 85.; dd = [run(t, Q, x * W) for x in np.arange(300, 1500, 20)]; free = float(np.interp(0, [-d["T"] for d in dd if d["H"] > .02], [d["om"] / W * Dm / math.sqrt(d["H"]) for d in dd if d["H"] > .02]))
    bm = run(t, Q, brentq(lambda n: n * Dm / math.sqrt(run(t, Q, n * W)["H"]) - best_n, 300, 900) * W)
    OUT["check_shinshu"] = dict(flow_derived_l_s=round(Q * 1000, 1), at_best_point=dict(drop_m=round(bm["H"], 2), rpm=round(bm["om"] / W), shaft_w_measured=round(float(np.interp(best_n, SH[:, 0], SH[:, 2])) * bm["om"])), best_measured=.785, best_model=round(b["eta"], 3), best_speed_measured="77 to 100, flat top", best_speed_model=round(b["om"] / W * Dm / math.sqrt(b["H"])),
        efficiency_error_points_working_range=round(100 * float(np.mean((eta - SH[:, 1])[k])), 1), efficiency_error_points_fast=round(100 * float(np.mean((eta - SH[:, 1])[-3:])), 1), efficiency_error_points_stalled=round(100 * float(np.mean((eta - SH[:, 1])[:2])), 1), torque_error_fast_pct=[round(100 * float(x)) for x in (T / SH[:, 2] - 1)[-3:]],
        free_running_measured_carried_on=round(float(-fm[1] / fm[0])), free_running_model=round(free), free_over_best_measured=round(float(-fm[1] / fm[0]) / best_n, 2), specific_speed_nq=round(bm["om"] / W * math.sqrt(Q) / bm["H"] ** .75), loss_m={k: round(bm[k], 3) for k in ("H", "euler", "vanes", "blades", "shock", "swirl", "draft", "tip")})
    return n11, np.array([d["eta"] for d in c]), np.array([d["T"] for d in c])

# ---------------------------------------------------------------- 4. test 2: Nepal 2014, blade angles not published, rebuilt from the design rules in the paper
NEP = {25.3: [(640, 1.468), (633, 1.597), (605, 1.769), (552, 1.899), (654, 1.555)], 20.6: [(623, 1.122), (511, 1.511), (550, 1.424), (634, 1.251), (539, 1.403)], 9.2: [(348, .431), (310, .539), (283, .647), (283, .604), (283, .647)]}      # rpm, Nm, read from the vector drawing
NEP_ETA = {25.3: [(98.4, 53.3), (106.3, 57.4), (112.2, 60.6), (109.8, 59.4), (106.6, 57.6)], 20.6: [(73.1, 48.9), (80.7, 54.0), (81.8, 54.8), (83.1, 55.6), (79.0, 52.9)], 9.2: [(15.7, 23.7), (17.5, 26.3), (19.2, 28.9), (17.9, 27.0), (19.2, 28.9)]}      # W, %
def nepal(gap=.001):
    K = np.array([.040, .05375, .0675]); r = np.linspace(K[0], K[2], 7); Q, H, eta = .025, 1., .755; t = base(r, gap, Z=5, Zg=8, c=np.interp(r, K, [.0604, .0675, .075]), gc=None, radial=(.071, .054), D1=.142, D2=.286, t=.06, blunt=.2 * .06)
    cx = Q / t.A; u = 995 * W * r; w3 = np.sqrt(u * u - cx * cx); c2 = u - w3 + G * H * eta / u; t.swirl = c2 / cx; t.bi, t.bo = deg(np.arctan((u - c2) / cx)), deg(np.arctan(w3 / cx)); t.CR = rows(t.bi, t.bo, t.sr); return t      # W3 = U and circular arcs, as the paper says
def check_nepal():
    t = nepal(); vane = lambda D, Dh, Q, N, H, ro, h: deg(math.atan((lambda u, cx: u - math.sqrt(u * u - cx * cx) + G * H * .755 / u)(N * W * (D + Dh) / 4, Q / (math.pi / 4 * (D ** 2 - Dh ** 2))) * 2 * math.pi * ro * h / Q))
    P = {q: [n * W * T for n, T in v] for q, v in NEP.items()}; o = dict(implied_drop_from_chart_m={q: round(float(np.mean([p / (.01 * e) / (G * q) for p, e in v])), 3) for q, v in NEP_ETA.items()}, implied_drop_from_text_m={q: round(p / e / (G * q), 3) for q, p, e in ((25.3, 106.61, .5762), (20.6, 82.85, .5382), (9.2, 17.93, .3395))},
        reference_power_w=round(106.61 / .5762, 1), against_full_1_m={q: round(p / (G * q), 3) for q, p in ((25.3, 106.61), (20.6, 82.85), (9.2, 17.93))}, least_drop_for_the_power_m={q: round(p / (G * q), 3) for q, p in ((25.3, 106.61), (20.6, 82.85), (9.2, 17.93))},
        vane_angle_rebuilt=dict(prototype=round(float(vane(.190, .114, .070, 1000, 2., .150, .076)), 1), prototype_table=71, model=round(float(vane(.135, .080, .025, 995, 1., .1065, .054)), 1), model_table=77), draft_tube=dict(half_angle_from_table=round(math.degrees(math.atan((.286 - .142) / 2 / 1.35)), 1), stated=4, outlet_by_scale_mm=round(465 * 27 / 38)))
    c = [run(t, .0253, n * W) for n, _ in NEP[25.3]]; o["model_at_measured_flow_and_speed"] = dict(torque_ratio=round(float(np.mean([d["T"] / T for d, (_, T) in zip(c, NEP[25.3])])), 2), drop_needed_m=round(float(np.mean([d["H"] for d in c])), 2))
    fr = brentq(lambda n: run(t, .0248, n * W)["T"], 700, 1500); f1 = free_speed(t, 1., .025, 700); o["free_running"] = dict(model_at_measured_flow=round(fr), measured=1058, error_pct=round(100 * (fr / 1058 - 1)), drop_needed_at_that_flow_m=round(run(t, .0248, fr * W)["H"], 2), model_at_full_1_m=round(f1))
    o["scaled_to_117_w_shaft"] = {H: dict(tube_mm=round(k * 142), water_l_s=round(25.3 * k * k * math.sqrt(H * PIPE), 1), free_rpm_from_measured=round(1058 / k * math.sqrt(H * PIPE)), free_rpm_at_fixed_drop=round(f1 / k * math.sqrt(H * PIPE))) for H in (1., 1.5, 2.) for k in [math.sqrt(117.4 / 106.6) / (H * PIPE) ** .75]}
    for H in (1., .745):
        b = best_at_head(t, H, .025, 700); o[f"model_at_{H}_m"] = dict(best_shaft_w=round(b["P"]), rpm=round(b["om"] / W), water_l_s=round(b["Q"] * 1000, 1), efficiency=round(b["eta"], 3))
    o["build_factor"] = round(o["against_full_1_m"][25.3] / o["model_at_1.0_m"]["efficiency"], 2); OUT["check_nepal"] = o; return [at_head(t, 1., n * W, .025) for n in np.arange(350, 1150, 25)], [at_head(t, .745, n * W, .025) for n in np.arange(350, 1010, 25)]

# ---------------------------------------------------------------- 5. test 3: Indonesia 2025, is 72 % possible?
SUB = {1: ((18, 21, 24, 26, 29, 32), (940, 1149, 1274, 1429, 1632, 1733), (302, 322, 442, 469, 514, 535), (60, 125, 185, 197, 224, 242)), 2: ((22, 24, 26, 28, 30, 32, 34), (1241, 1272, 1347, 1459, 1553, 1603, 1771), (373, 404, 435, 469, 503, 535, 566), (183, 190, 196, 208, 227, 236, 255)),
       3: ((15, 16, 17, 18, 19, 20, 21, 22, 23), (1186, 1217, 1223, 1434, 1589, 1633, 1676, 1800, 1881), (255, 258, 289, 302, 320, 336, 345, 370, 376), (174, 180, 193, 202, 224, 243, 249, 261, 270)), 4: ((16, 18, 20, 22, 24, 26, 28), (1198, 1228, 1415, 1488, 1656, 1819, 1891), (288, 300, 324, 393, 405, 438, 469), (170, 176, 204, 214, 225, 266, 272))}      # L/s, rpm, water W, electric W, read from the vector drawing
def check_indonesia():
    o = {}
    for k, (q, n, ph, pe) in SUB.items():
        q, n, ph, pe = map(np.array, (q, n, ph, pe)); o[f"runner_{k}"] = dict(drop_used_by_authors_m=[round(float(x), 2) for x in (ph / q / G)[[0, -1]]], rpm_per_l_s=[round(float(x), 1) for x in (n / q)[[0, -1]]], power_grew=round(float(pe[-1] / pe[0]), 2), power_should_grow=round(float((q[-1] / q[0]) ** 3), 2), best_electric_efficiency=round(float((pe / ph).max()), 2))
    q, n, ph, pe = SUB[3]; h = ph[-1] / q[-1] / G; low = h * (q[0] / q[-1]) ** 2; o["runner_3_lowest_flow"] = dict(drop_by_similarity_m=round(low, 2), water_power_w=round(low * q[0] * G), electric_w_reported=pe[0])
    r = np.linspace(.0325, .065, 200); w = r / r.sum(); Q = .023; cx = Q / (math.pi / 4 * (.130 ** 2 - .065 ** 2)); c4 = Q / (math.pi / 4 * .131 ** 2); u = 1881 * W * r; skin = .010 * .5 * float((w * (u ** 2 + cx ** 2) ** 1.5).sum()) / 2 / cx      # best case: very smooth blades that cover half of the ring
    rest = ((cx - c4) ** 2 / 2 + .25 * c4 ** 2 / 2 + .03 * (cx ** 2 + (.7 * G * h / u.mean()) ** 2) / 2) / (G * h) + .02 + .01; top = 1 - skin / (G * h) - rest      # hub wake, draft tube 75 %, vanes 3 %, tip gap 2 %, bearing 1 %
    o["runner_3_best_case"] = dict(blade_friction_share=round(skin / (G * h), 3), other_losses_share=round(rest, 3), shaft_efficiency_at_most=round(top, 2), electric_at_most_with_80_pct_generator=round(top * .8, 2), turbine_efficiency_needed_for_72_pct=round(.72 / .8, 2)); OUT["check_indonesia"] = o

# ---------------------------------------------------------------- 6. design for our drops
def design_point(t, Q, om, H):
    """Free vortex, no swirl behind the runner, shock-free: which work is left at drop H and flow Q?"""
    E = .7 * H
    for _ in range(40):
        d = heads(t, Q, om, G * E / (om * t.r), om * t.r); n = E + .7 * (H - d["H"])
        if abs(n - E) < 1e-5: break
        E = max(n, .02)
    return d
def shape(D, nu, Q, om, E, gap, Z=5, Zg=7, L_tube=1.0):
    """Chords from a lift limit of 0.9; tested runners stalled at about 1.3."""
    r = np.linspace(nu * D / 2, D / 2 - gap, 5); cx = Q / (math.pi / 4 * D ** 2 * (1 - nu ** 2)); u = om * r; cu = G * E / u; s = 2 * math.pi * r; wm = np.hypot(cx, u - cu / 2)
    sr = np.clip(2 * cu / wm / .9, .5, 2.); sg = np.clip(2 * cu / np.hypot(cx, cu / 2) / .9, .8, 2.); D2 = D + 2 * L_tube * math.tan(rad(4)); t = base(r, gap, Z=Z, Zg=Zg, c=sr * s / Z, gc=sg * s / Zg, D1=D, D2=D2, L_tube=L_tube); t.need = float((2 * cu / wm / .9).max()); t.cu, t.cx, t.nu = cu, cx, nu; return t
def tube_length(drop): return min(1.0, drop - .55 + .35)                         # runner 0.55 m below the upper water, outlet 0.35 m below the lower water
def fit(D, nu, n, drop, P, fb, gap=.0008, Z=4, Zg=5):
    """Flow that gives P watts on the shaft; fb = real power / power of the model."""
    H = drop * PIPE; om = n * W; Q = P / (RHO * G * H * .6 * fb); E = .7 * H
    for _ in range(25):
        t = shape(D, nu, Q, om, E, gap, Z, Zg, tube_length(drop)); d = design_point(t, Q, om, H); E = d["euler"]
        if d["P"] <= 0 or Q > .2: return None
        q = Q * (P / fb / d["P"]) ** .8
        if abs(q / Q - 1) < 1e-3: break
        Q = q
    if t.need > 2. or t.cu[0] > 1.15 * om * t.r[0] or t.cu[0] / t.cx > 2.2 or om * t.r[-1] / t.cx > 5. or d["eta"] <= 0: return None      # too much turning for real blades, or blades nearly flat across the flow
    return t, d
def finish(t, d, H):
    """Real blade angles, free-running speed, narrowest opening."""
    u = d["om"] * t.r; g = np.array([metal(0., c / t.cx, s) for c, s in zip(t.cu, t.sg)]); b = np.array([metal((a - c) / t.cx, a / t.cx, s) for a, c, s in zip(u, t.cu, t.sr)]); t.gi, t.go, t.bi, t.bo = deg(g[:, 0]), deg(g[:, 1]), deg(b[:, 0]), deg(b[:, 1])
    t.CG, t.CR = rows(t.gi, t.go, t.sg), rows(t.bi, t.bo, t.sr); t.free = free_speed(t, H, d["Q"], d["om"] / W); t.opening = 1000 * min(2 * math.pi * t.r[0] / t.Zg * math.cos(rad(t.go[0])) - min(.08 * t.gc[0], .005), 2 * math.pi * t.r[0] / t.Z * math.cos(rad(t.bo[0])) - min(.10 * t.c[0], .005)); return t      # at the hub, blades at most 5 mm thick
SHAFT = {}
def shaft_for_100(n):
    if n not in SHAFT: M.wind(24, 10); s = S.steady(n, 100., Ta=25.); SHAFT[n] = 100 / s["efficiency"]
    return SHAFT[n]
def winding(n, ratio):
    """Most power of the generator at another speed with the best number of turns: 57 V without load, coil 65 C at 35 C air, at least 16 V."""
    b = None
    for turns in range(14, 80, 2):
        v = float(L.volt(turns, n * ratio))
        if v > V_MAX or n * ratio > RPM_MAX: break
        M.wind(turns, 240 // turns); lo, hi = 10., 126.
        while hi - lo > .5: p = (lo + hi) / 2; s = S.steady(n, p, Ta=35.); lo, hi = (p, hi) if s.get("reachable") and s["T_coil"] <= 65 else (lo, p)
        s = S.steady(n, lo, Ta=35.)
        if s.get("reachable") and s["v_dc"] >= 16. and (b is None or lo > b["dc_w"] + .5): b = dict(rpm=n, turns=turns, dc_w=round(lo), volts=round(s["v_dc"], 1), open_v_worst=round(v, 1))
    return b
def choose(drop, fb, direct, opening=12., DD=(.08, .09, .10, .11, .12, .13, .14, .15, .16, .18, .20)):
    """Smallest water need that respects 1,814 rpm without load. Direct: the unchanged generator needs 760 to 865 rpm for 100 W."""
    H = drop * PIPE; L1 = []
    for D in DD:
        for nu in (.4, .5, .6):
            for n in ((760, 800, 865, 930, 1000, 1080) if direct else (500, 600, 700, 800, 900, 1000, 1150, 1300, 1500, 1700, 2000, 2300)):
                x = fit(D, nu, n, drop, shaft_for_100(n) if direct else shaft_for_100(800) / BELT, fb)
                if x: L1.append((x[1]["Q"], D, nu, n, *x))
    for Q, D, nu, n, t, d in sorted(L1, key=lambda a: a[0]):
        finish(t, d, H); ratio = t.free / n; gen = n if direct else min(865., RPM_MAX / ratio * .99)
        if t.opening < opening or abs(at_head(t, H, n * W, Q)["P"] / d["P"] - 1) > .04: continue      # leaves must pass; the real blades must give what the design promises
        if gen * ratio <= RPM_MAX and gen >= 755 and float(L.volt(24, gen * ratio)) <= V_MAX: return t, d, n, gen, ratio
    return None
def pipe(Q, drop):
    """Smallest intake pipe of 6 m that loses less than 5 % of the drop; price per ESTIMATE."""
    for D, e in ((.2, 110), (.25, 170), (.315, 250), (.4, 380)):
        if (1.5 + .02 * 6 / D) * (Q / (math.pi / 4 * D * D)) ** 2 / 2 / G < .05 * drop: return round(D * 1000), e
    return round(D * 1000), e
def row(drop, fb, direct, opening=12.):
    c = choose(drop, fb, direct, opening)
    if not c: return dict(drop_m=drop, build_factor=fb, direct=direct, possible=False)
    t, d, n, gen, ratio = c; t.direct = direct; M.wind(24, 10); s = S.steady(gen, 100., Ta=35.); Q = d["Q"]; H = drop * PIPE; free = gen * ratio; Vi = Q / (math.pi / 4 * (1.4 * t.D1) ** 2); w_tip = math.hypot(t.cx, d["om"] * t.r[-1]); z_run = drop - .55
    c5 = Q / (math.pi / 4 * t.D2 ** 2); suction = z_run + (t.cx ** 2 - c5 ** 2) / 2 / G * .75; dp = RHO * (G * d["euler"] + G * d["blades"] - (t.cu ** 2 * t.w).sum() / 2)
    c = max((at_head(t, H, x * t.free * W, Q) for x in np.linspace(.4, .95, 34)), key=lambda e: e["P"]); PS = pipe(Q, drop)
    return dict(drop_m=drop, build_factor=fb, direct=direct, possible=True, intake_pipe_mm=PS[0], rpm_of_most_power=round(c["om"] / W), most_power_over_design=round(c["P"] / d["P"], 2), tube_mm=round(t.D1 * 1000), hub_mm=round(t.D1 * t.nu * 1000), rpm=n, generator_rpm=round(gen), belt_ratio=round(gen / n, 2), water_l_s=round(Q * 1000, 1), turbine_eff=round(d["eta"] * fb, 3), water_to_dc=round(100 / (Q * 1000 * G * drop), 3), free_over_working=round(ratio, 2), generator_free_rpm=round(free), open_v_worst=round(float(L.volt(24, free)), 1), volts=round(s["v_dc"], 1), coil_35c=round(s["T_coil"]),
        specific_speed_nq=round(n * math.sqrt(Q) / H ** .75), blade_in_hub_mid_tip=[round(float(t.bi[k])) for k in (0, 2, 4)], blade_out_hub_mid_tip=[round(float(t.bo[k])) for k in (0, 2, 4)], vane_out_hub_mid_tip=[round(float(t.go[k])) for k in (0, 2, 4)], chord_hub_tip_mm=[round(1000 * float(t.c[k])) for k in (0, 4)], narrowest_opening_mm=round(t.opening, 1), draft_tube_mm=[round(t.L_tube * 1000), round(t.D2 * 1000)],
        loss_share={k: round(d[k] / H, 3) for k in ("vanes", "blades", "tip", "draft")}, thrust_n=round(float(dp) * t.A + RHO * G * H * math.pi / 4 * (t.D1 * t.nu) ** 2 * .5), thrust_max_n=round(RHO * G * H * math.pi / 4 * t.D1 ** 2), suction_at_runner_m=round(suction, 2), pressure_left_m=round(10.1 - suction - .5 * w_tip ** 2 / 2 / G - .2, 1), water_over_vanes_m=round(1.4 * t.D1 * (1 + 2.3 * Vi / math.sqrt(G * 1.4 * t.D1)), 2)), t, d

# ---------------------------------------------------------------- 7. half the water, gap, draft tube, plate of the generator, money
def dc_from_shaft(p): return float(np.interp(p, [7.5, 47.5, 81.9, 117.4], [0, 40, 70, 100]))      # generator of version 1; the first pair is its idle loss, ESTIMATE
def variants(t, d, drop, fb):
    H = drop * PIPE; n = d["om"] / W; o = {}; ref = best_at_head(t, H, d["Q"], n, "eta")["eta"]
    for name, k in (("gap 0.5 mm", dict(gap=.0005)), ("gap 1.5 mm", dict(gap=.0015)), ("gap 3 mm", dict(gap=.003)), ("no draft tube cone", dict(D2=t.D1)), ("draft tube recovers 50 %", dict(rec=.5)), ("plain sheet blades, blunt edge", dict(t=.06, blunt=.012)), ("vanes turn the water 20 % less", dict(turn=.8))):
        x = NS(**vars(t)); vars(x).update(k); o[name] = round(100 * (best_at_head(x, H, d["Q"], n, "eta")["eta"] - ref), 1)
    q = d["Q"] / 2; low = max((run(t, q, x * W) for x in np.linspace(.2 * n, 1.2 * n, 60)), key=lambda e: e["P"]); tenth = max((run(t, .9 * d["Q"], x * W) for x in np.linspace(.5 * n, 1.2 * n, 40)), key=lambda e: e["P"]); half = dict(ten_percent_less_water_dc_w=round(dc_from_shaft(tenth["P"] * fb)), same_parts_level_falls=dict(drop_left_m=round(low["H"], 2), dc_w=round(dc_from_shaft(low["P"] * fb))))
    f = lambda x: best_at_head(NS(**{**vars(t), "CG": np.array([t.CG[0] * x, t.CG[1], t.CG[2]])}), H, d["Q"], n); xs = np.linspace(1, 3.2, 9); y = [f(x) for x in xs]; k = [e["Q"] for e in y]; j = int(np.argmin([abs(a - q) for a in k])); half["other_vanes_same_runner"] = dict(swirl_factor=round(float(xs[j]), 2), water_l_s=round(k[j] * 1000, 1), dc_w=round(dc_from_shaft(y[j]["P"] * fb)))
    P = 60.; c = [x for nu in (.4, .5, .6) for m in ((760, 800, 865, 930, 1000, 1080) if t.direct else (900, 1000, 1150, 1300, 1500, 1700, 2000)) if (x := fit(t.D1, nu, m, drop, P, fb))]; b = min(c, key=lambda x: x[1]["Q"]) if c else None; half["second_runner_and_vanes_same_tube"] = dict(water_l_s=round(b[1]["Q"] * 1000, 1), dc_w=round(dc_from_shaft(P))) if b else None; return dict(points_of_efficiency_against=dict(base=round(ref, 3), **o), half_water=half)
def plate(F, a=.106, b=.024, h=.006, E=2.379e9 / 3, nu=.38):
    """Printed end plate of the generator, rim clamped, stiff boss, load F: sag in mm. E / 3 for creep over years, ESTIMATE."""
    D = E * h ** 3 / 12 / (1 - nu ** 2); r = np.linspace(b, a, 2000); p = F / (8 * math.pi * D) * r * (2 * np.log(r) - 1); A = np.array([[a, 1 / a], [b, 1 / b]]); c = np.linalg.solve(A, -np.array([p[-1], p[0]])); s = p + c[0] * r + c[1] / r; return abs(float(np.sum((s[1:] + s[:-1]) / 2 * np.diff(r)))) * 1000
COST = dict(reference=2205, belt=dict(inlet_box_and_fine_screen=180, plastic_pipe=110, printed_runner_vanes_draft_tube_ASA_5kg=125, smooth_tube_for_the_runner=25, open_flume_box=90, shaft_20mm_thrust_bearing_water_bush=110, toothed_belt_and_pulleys=80, flap_that_closes_without_power=90, bolts_paint_sealing=45)); COST["direct"] = {k: v for k, v in COST["belt"].items() if k != "toothed_belt_and_pulleys"} | dict(claw_coupling=25)      # all E
GEN = 2205 - 690
def money(eur, w, upkeep): k = house_gain.gain(w) if w > 5 else 0.; left = k * .33 - upkeep; return dict(eur=round(eur), dc_w=round(w), kwh_a=round(k), eur_per_yearly_kwh=round(eur / k, 1) if k else None, payback_y=round(eur / left) if left > 0 else None)
def by_water(drop, q, eff, belt): return min(100., dc_from_shaft(RHO * G * q / 1000 * drop * PIPE * eff * (BELT if belt else 1)))
def reference_w(drop, q): net = L.net_head(drop, .2); return min(100., dc_from_shaft(RHO * G * q / 1000 * net * L.ETA_WHEEL["measured"] * BELT))

if __name__ == "__main__":
    OUT["limiting_cases"] = limits(); print(OUT["limiting_cases"]); sh = check_shinshu(); print(OUT["check_shinshu"]); ne = check_nepal(); print(json.dumps(OUT["check_nepal"], indent=0)); check_indonesia(); print(json.dumps(OUT["check_indonesia"]))
    fb = OUT["check_nepal"]["build_factor"]; tab = []; keep = {}
    for direct in (True, False):
        for f, name in ((fb, "cautious"), (1., "hopeful")):
            for drop in (.8, 1., 1.5, 2., 3., 4.):
                x = row(drop, f, direct); x, t, d = x if isinstance(x, tuple) else (x, None, None); x["case"] = name; tab.append(x); keep[direct, name, drop] = (t, d); print({k: v for k, v in x.items() if k not in ("loss_share",)})
    OUT["designs"] = tab
    OUT["variants_2m_belt"] = {c: variants(*keep[False, c, 2.], 2., f) for c, f in (("cautious", fb), ("hopeful", 1.)) if keep[False, c, 2.][0]}; OUT["variants_1m_direct"] = {c: variants(*keep[True, c, 1.], 1., f) for c, f in (("cautious", fb), ("hopeful", 1.)) if keep[True, c, 1.][0]}; print(json.dumps(OUT["variants_2m_belt"], default=float)); print(json.dumps(OUT["variants_1m_direct"], default=float))
    x = row(2., fb, True, 0.); OUT["direct_at_2m_without_the_12_mm_rule"] = {k: x[0][k] for k in ("tube_mm", "rpm", "water_l_s", "turbine_eff", "narrowest_opening_mm", "generator_free_rpm")} if isinstance(x, tuple) else x; print("2 m direct, leaves ignored:", OUT["direct_at_2m_without_the_12_mm_rule"]); OUT["new_winding"] = [winding(n, 1.8) for n in (500, 600, 700, 760)]; print(OUT["new_winding"])
    r = np.random.default_rng(1); n = 200000; e = [x["turbine_eff"] / fb for x in tab if x["drop_m"] == 2. and x["case"] == "cautious" and not x["direct"]][0]; prop = 1 / (e * r.uniform(.60, 1.04, n) * 2. * PIPE); wheel = 1 / (r.uniform(.30, .55, n) * L.net_head(2., .2))      # wheel range as in economics.py; propeller from below Nepal to the model error of test 1
    OUT["random_draws_2m"] = dict(propeller_needs_less_water_pct=round(100 * float(np.mean(prop < wheel))), median_water_ratio=round(float(np.median(prop / wheel)), 2)); print(OUT["random_draws_2m"])
    c = OUT["check_shinshu"]; k, h = (.100 / .144) ** 2, .5 / c["at_best_point"]["drop_m"]; OUT["test_rig"] = dict(tube_mm=100, drop_m=.5, water_l_s=round(c["flow_derived_l_s"] * k * math.sqrt(h), 1), shaft_w=round(c["at_best_point"]["shaft_w_measured"] * k * h ** 1.5), rpm=round(c["at_best_point"]["rpm"] * 1.44 * math.sqrt(h))); print(OUT["test_rig"])      # copy of the runner of test 1, scaled
    OUT["end_plate_sag_mm"] = {F: round(plate(F), 2) for F in (100, 200, 300)}; print("sag of the printed end plate in mm, running clearance 1.4 mm:", OUT["end_plate_sag_mm"])
    eur_b, eur_d = GEN + sum(COST["belt"].values()), GEN + sum(COST["direct"].values()); pick = {}
    for x in tab:                          # per drop and case the variant that needs less water; the belt must save more than 5 %, else direct
        k = (x["drop_m"], x["case"])
        if x["possible"] and (k not in pick or x["water_l_s"] < .95 * pick[k]["water_l_s"]): pick[k] = x
    eur = lambda x: (eur_d if x["direct"] else eur_b) + dict([(200, 0), (250, 60), (315, 140), (400, 270)])[x["intake_pipe_mm"]]; mon = [dict(case="reference, enough water", **money(2205, 100, 40))]
    for (drop, c), x in sorted(pick.items()): mon.append(dict(case=f"propeller {c}, {drop} m, {'direct' if x['direct'] else 'belt'}, enough water", water_l_s=x["water_l_s"], **money(eur(x), 100, 45)))
    for drop, qs in ((.8, (20, 30)), (1., (10, 15, 20, 25)), (1.5, (10, 15, 20)), (2., (8, 10, 12, 15)), (3., (6, 8, 10))):
        for q in qs:
            r = reference_w(drop, q) if drop >= 1.5 else 0.; mon.append(dict(drop_m=drop, water_l_s=q, reference=money(2205, r, 40) if r else "too wide", **{c: money(eur(pick[drop, c]), by_water(drop, q, pick[drop, c]["turbine_eff"], not pick[drop, c]["direct"]), 45) for c in ("cautious", "hopeful") if (drop, c) in pick}))
    OUT["money"] = mon; OUT["cost"] = dict(COST, belt_total=eur_b, direct_total=eur_d); [print(m) for m in mon]
    OUT["reference_at_low_drops"] = [{k: L.belt_machine(d, "measured")[k] for k in ("drop_m", "water_l_s", "wheel_width_mm", "wheel_rpm", "belt_ratio")} for d in (.8, 1., 1.5, 2., 3., 4.)]; print(OUT["reference_at_low_drops"])
    OUT["turbine_efficiency_at_equal_water"] = {d: dict(direct=round(117.4 / (RHO * G * d * PIPE * L.belt_machine(d, "measured")["water_l_s"] / 1000), 3), belt=round(117.4 / BELT / (RHO * G * d * PIPE * L.belt_machine(d, "measured")["water_l_s"] / 1000), 3)) for d in (1.5, 2., 3., 4.)}; print(OUT["turbine_efficiency_at_equal_water"])
    json.dump(OUT, open(H0 + "/propeller.json", "w"), indent=1, default=float)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2)); a = ax[0]; a.plot(SH[:, 0], 100 * SH[:, 1], "o", color="#1f5fa8", label="measured, printed runner 143 mm"); a.plot(sh[0], 100 * sh[1], "-", color="#c8511b", label="our model, nothing fitted"); a.axvspan(50, 72, color="#dddddd", lw=0); a.text(51, 12, "blades stall,\nmodel not valid", fontsize=8); a.set(xlim=(50, 220), ylim=(0, 90), xlabel="speed (rpm x middle diameter in m / root of the drop in m)", ylabel="efficiency between the pressure taps, %", title="Test 1, Shinshu University 2022"); a.legend(frameon=False, loc="lower center")
    a = ax[1]; a.plot([n for n, _ in NEP[25.3]], [n * W * T for n, T in NEP[25.3]], "o", color="#1f5fa8", label="measured at 25.3 L/s"); a.plot([1058], [0], "s", color="#1f5fa8", label="measured without load"); a.plot([d["om"] / W for d in ne[0]], [d["P"] for d in ne[0]], "-", color="#c8511b", label="model, 1 m of drop"); a.plot([d["om"] / W for d in ne[1]], [d["P"] for d in ne[1]], "--", color="#c8511b", label="model, 0.745 m of drop"); a.set(xlim=(300, 1200), ylim=(0, 160), xlabel="rpm", ylabel="shaft power, W", title="Test 2, Nepal 2014, blade angles rebuilt"); a.legend(frameon=False, loc="lower left")
    for a in ax: a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.25)
    fig.tight_layout(); fig.savefig(H0 + "/propeller.png", dpi=130)
