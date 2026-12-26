"""A ram without water hammer: the small drop slowly fills a car tire, the tire squeezes a small truck air spring, and that presses less water to 9.8 m. Two tires take turns; magnets make the valve snap.   [SIM]
Follows every stroke in time: water in the pipes, valve rod, springs, magnets, rubber, leaks. Checked against the curves of a maker of piston pumps of the same principle and against exact limits.
Second machine: the same tires turn a crank, no nozzles. Writes diaphragm_pump.json and diaphragm_pump.png, about 70 s, two processes."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
from scipy.optimize import least_squares
H_ = os.path.dirname(os.path.abspath(__file__)); V3 = H_ + "/../.."; sys.dont_write_bytecode = True; sys.path[:0] = [V3 + "/innovations", V3 + "/calculations"]
G, RHO = 9.81, 1000.; W = RHO * G; FT, GAL = .3048, 3.785
Q100, LIFT, SUP, SHAFT = 2.10, 9.8, 1.88, 117.4                    # L/s and m behind the pump for 100 W, m of drop that arrives, W on the generator shaft: brief of the study

# ---------- the machine ----------
# Heads in m above the lower water. A1, A2: working area of tire and air spring, m². s: stroke. Ls, ds: pipe from the open standpipe. Lc, dc, kc: port of a tire. seat, lift: valve discs. mv, F0, g0, fv: valve rod with water, magnet, its gap, friction.
# kt: trigger spring. M: moving frame. Ff: rubber and bearing friction. kel: stiffness of the unloaded tires. C1, C2: volume the rubber gives way per m of head. dk, kk, Vb: check valves of the small pump, water that flows back. All ESTIMATES unless said otherwise.
P = dict(H=SUP, Hd=LIFT, A1=.22, A2=.044, s=.09, Ls=1.5, ds=.19, Lc=.4, dc=.18, kc=1.5, seat=.18, lift=.05, mv=9., F0=300., g0=.003, fv=15., kt=6000., M=80., Ff=200., kel=6000., C1=1.6e-4, C2=1.9e-5, dk=.06, kk=2.5, Vb=3e-5, leak=1e-5, mode=0, om=0., early=0., Cb=4e-5, eps=.004, Cves=0., qn=0.)
KEYS = list(P)
@njit(cache=False)
def _run(p, T, dt, rec, y0, x0):
    H, Hd, A1, A2, s, Ls, ds, Lc, dc, kc, seat, lift, mv, F0, g0, fv, kt, M, Ff, kel, C1, C2, dk, kk, Vb, leak, mode, om, early, Cb, eps, Cves, qn = p
    As = math.pi * ds * ds / 4; Ac = math.pi * dc * dc / 4; Is = Ls / (G * As); Ic = Lc / (G * Ac); ks = 1.5 / (2 * G * As * As); kq = kc / (2 * G * Ac * Ac); Aseat = math.pi * seat * seat / 4; R = math.sqrt(2 * G); ak = math.pi * dk * dk / 4 / math.sqrt(kk); e = s / 2 - early - (F0 + fv) / kt
    def area(l):                                                   # opening of a disc valve: ring gap and hole one after the other
        if l <= 1e-6: return leak
        a = .65 * math.pi * seat * l; b = .82 * Aseat; return a * b / math.sqrt(a * a + b * b) + leak
    def q(a, dh): return a * R * dh / math.sqrt(abs(dh) + eps)
    x, v, y, u = x0, 0., y0 * lift, 0.; hc = H; vL = H if y0 < .5 else 0.; vR = H - vL; pL, pR = vL, vR; Qs = QL = QR = 0.; p1, p2 = Hd, H; b1 = b2 = c1 = c2 = 0.
    N = int(T / dt); n0 = N // 3; E, Ea, Eb = np.zeros(12), np.zeros(12), np.zeros(12); ne = strokes = nsw = k = 0; last = 0; vmax = pmax = pmin = hit = tsw = t0 = 0.; xmax, xmin = -9., 9.; moving = False; every = max(1, int(.002 / dt)); out = np.zeros((max(rec, 1), 9))
    for i in range(N):
        t = i * dt; aLi, aLe = area(lift - y), area(y); qLi, qLe, qRi, qRe = q(aLi, hc - vL), q(aLe, vL), q(aLe, hc - vR), q(aLi, vR)          # y = 0: left tire fills, right tire empties
        d = hc - p1; qs1 = q(ak, d) if d > 0 or b1 > 0 else 0.; d = p1 - Hd; qd1 = q(ak, d) if d > 0 or c1 > 0 else 0.; d = hc - p2; qs2 = q(ak, d) if d > 0 or b2 > 0 else 0.; d = p2 - Hd; qd2 = q(ak, d) if d > 0 or c2 > 0 else 0.
        b1 = min(max(b1 + qs1 * dt, 0.), Vb); b2 = min(max(b2 + qs2 * dt, 0.), Vb); c1 = min(max(c1 + qd1 * dt, 0.), Vb); c2 = min(max(c2 + qd2 * dt, 0.), Vb)
        Qs += dt * (H - ks * Qs * abs(Qs) - hc) / Is; QL += dt * (vL - pL - kq * QL * abs(QL)) / Ic; QR += dt * (vR - pR - kq * QR * abs(QR)) / Ic
        hc += dt * (Qs - qLi - qRi - qs1 - qs2) / Cb; vL += dt * (qLi - qLe - QL) / Cb; vR += dt * (qRi - qRe - QR) / Cb
        F = W * (A1 * (pL - pR) - A2 * (p1 - p2)) - kel * x; ft = kt * (max(0., x - e - y) - max(0., -(x + e) + (y - lift)))                    # ft: trigger springs between frame and valve rod
        mag = F0 / (1 + (lift - y) / g0) ** 2 - F0 / (1 + y / g0) ** 2; fr = fv * u / (abs(u) + 2e-3) + 42. * u * abs(u); u += (ft + mag - fr) / mv * dt; y += u * dt      # the water presses on both discs with the same force in opposite directions
        if y <= 0.: hit = max(hit, .5 * mv * u * u); y = 0.; u = 0. if u > -.05 else -.15 * u
        if y >= lift: hit = max(hit, .5 * mv * u * u); y = lift; u = 0. if u < .05 else -.15 * u
        if mode == 0:
            Fx = F - ft; lim = s / 2 + .025                        # rubber stops 25 mm behind the normal end
            if abs(x) > lim: Fx -= 2e5 * (x - math.copysign(lim, x)) + 2e3 * v
            v += (Fx - Ff * v / (abs(v) + 5e-4)) / M * dt; x += v * dt
        else: th = om * t; v = s / 2 * om * math.sin(th); x = -s / 2 * math.cos(th)
        pL += dt * (QL - A1 * v) / C1; pR += dt * (QR + A1 * v) / C1; p1 += dt * (A2 * v + qs1 - qd1) / C2; p2 += dt * (-A2 * v + qs2 - qd2) / C2
        if i >= n0:                                                # energy book, m of head x m³
            E[0] += Qs * dt; E[1] += (qd1 + qd2) * dt; E[2] += Hd * (qd1 + qd2) * dt; E[3] += ks * abs(Qs) ** 3 * dt; E[4] += ((hc - vL) * qLi + (hc - vR) * qRi + vL * qLe + vR * qRe) * dt; E[5] += kq * (abs(QL) ** 3 + abs(QR) ** 3) * dt
            E[6] += ((hc - p1) * qs1 + (hc - p2) * qs2 + (p1 - Hd) * qd1 + (p2 - Hd) * qd2) * dt; E[7] += Ff * abs(v) / W * dt; E[8] += ft * v / W * dt; E[9] += dt; E[10] += (F * v - Ff * abs(v) - ft * v) / W * dt
            vmax = max(vmax, abs(v)); xmax = max(xmax, x); xmin = min(xmin, x); pmax = max(pmax, max(pL, pR, hc)); pmin = min(pmin, min(pL, pR))
        if Cves > 0.: Hd += dt * (qd1 + qd2 - qn * math.sqrt(max(Hd - 1., 0.))) / Cves          # air vessel and nozzles; without them the head behind the pump is fixed
        side = 1 if y > .97 * lift else (-1 if y < .03 * lift else 0)
        if side == 0 and not moving: moving = True; t0 = t
        if side != 0 and moving:
            moving = False
            if side != last:
                last = side
                if i >= n0:
                    strokes += 1; tsw += t - t0; nsw += 1
                    if side == 1:                                  # count whole cycles only
                        if ne == 0: Ea[:] = E
                        Eb[:] = E; ne += 1
        if rec > 0 and i % every == 0 and i >= N - rec * every and k < rec: out[k, :] = (t, x, y, pL, pR, p1, Qs, qd1 + qd2, qLe + qRe); k += 1
    if ne > 1 and mode == 0: E = Eb - Ea; strokes = 2 * (ne - 1)
    return E, strokes, vmax, xmax, xmin, tsw / max(nsw, 1), hit, pmax, pmin, out
def run(T=30., dt=4e-5, rec=0, y0=0., x0=0., **kw):
    q = dict(P, **kw); E, n, vmax, xmax, xmin, tsw, hit, pmax, pmin, out = _run(np.array([float(q[k]) for k in KEYS]), T, dt, rec, y0, x0); t = E[9]; Ein = max(q["H"] * E[0], 1e-12); L = dict(supply_pipe=E[3], valve=E[4], tire_ports=E[5], check_valves=E[6], rubber_friction=E[7], moving_the_valve=E[8])
    o = dict(drive_l_s=1e3 * E[0] / t, pumped_l_s=1e3 * E[1] / t, eff=E[2] / Ein, eff_shaft=E[10] / Ein if q["mode"] else 0., shaft_w=W * E[10] / t if q["mode"] else 0., strokes_min=60 * n / t, stroke_mm=1e3 * (xmax - xmin), v_max=vmax, switch_s=tsw, hit_j=hit, peak_head_m=pmax, lowest_head_m=pmin, losses_pct={k: round(100 * float(v / Ein), 1) for k, v in L.items()})
    o["energy_gap_pct"] = 100 * (1 - o["eff"] - o["eff_shaft"] - sum(L.values()) / Ein); return (o, out) if rec else o
def tune(want=Q100, lo=.5, hi=3., n=12, **kw):
    """Smallest tire area that delivers `want` L/s at the head Hd. lo, hi: as a share of the area that just balances the forces."""
    A0 = kw.get("A2", P["A2"]) * (kw.get("Hd", LIFT) / kw.get("H", SUP) - 1); lo, hi, b = lo * A0, hi * A0, None
    for _ in range(n):
        A = .5 * (lo + hi); r = run(**dict(kw, A1=A))
        if r["strokes_min"] > 1 and r["pumped_l_s"] >= want: hi = A; b = dict(r, A1=A)
        else: lo = A
    return b
def nozzle(share, rec=0, **kw):
    """Pump, 50 L membrane vessel and nozzles together. share: how much of the 100 W nozzle opening is open. The head finds itself."""
    r = run(T=60. / share, rec=rec, Cves=1.3e-3, qn=Q100 / 1e3 / math.sqrt(8.8) * share, **kw); r, out = r if rec else (r, None); o = dict(r, head_m=r["eff"] * r["drive_l_s"] * SUP / r["pumped_l_s"], share=share); return (o, out) if rec else o
def crank(rpm, turns=10, **kw): om = rpm * math.pi / 30; return run(T=turns * 2 * math.pi / om * 1.5, mode=1, om=om, **dict(dict(A2=0., A1=TIRE, early=.0005), **kw))
def crank_for(watt, lo=4., hi=22., **kw):
    """Slowest speed at which the crank gives `watt`."""
    b = None
    for _ in range(11):
        n = .5 * (lo + hi); r = crank(n, **kw)
        if r["shaft_w"] >= watt: hi = n; b = dict(r, rpm=n)
        else: lo = n
        if hi - lo < .05: break
    return b
def tidy(r): return {k: (round(float(v), 3) if not isinstance(v, (dict, bool, int)) else v) for k, v in r.items()}

# ---------- checks ----------
PX = {140: "102 67.5 165 74.5 205 82.5 286 106.5 326 122.5 366 139.5 407 160.5 440 180", 120: "102 110.5 165 116.5 205 123.5 246 132.5 286 146.5 326 160.5 366 178.5 407 199.5 440 218", 100: "102 150.5 165 157 205 163.5 246 172.5 286 185.5 326 200.5 366 218.5 407 240 440 259.5", 80: "102 191.5 165 197.5 205 204 286 224.5 326 239.5 366 257.5 407 278.5 440 297",
      60: "102 230.5 165 236.5 205 243.5 246 252.5 286 264.5 326 279.5 366 296.5 407 318.5 440 336.5", 40: "102 272.5 165 277.5 205 283.5 246 294 286 305.5 326 322 366 340.5", 25: "102 303.5 165 310 205 318 246 329.5 286 343.5", 14: "102 327.5 165 332.5 205 340.5"}      # High Lifter H49, curves of the maker, read from the picture: pixels
HL = {F: [((x - 98) / .4055, (348.5 - y) / .2715) for x, y in np.array(t.split(), float).reshape(-1, 2)] for F, t in PX.items()}                                                           # fall in ft: [(US gallons a day, lift above the source in ft)]
def lifter_fit(falls):
    """Balance of forces of a 9:1 piston pump: lift = 8 x (fall - friction) - flow loss. Three constants."""
    pts = [(F, q, L) for F in falls for q, L in HL[F]]; return least_squares(lambda c: [8 * (F - c[0] / FT - c[1] * F) - c[2] * (q / 500) ** 2 - L for F, q, L in pts], [1., .05, 100.]).x
def lifter_sim(a):
    F, L, seat, f0, f1 = a; h = F * FT; A1 = .0081                  # 0.946 L of water per stroke, from the chart: 5 gallons a minute at 20 strokes; bore 100 mm ESTIMATE
    return run(T=36., dt=8e-6, H=h, Hd=(L + F) * FT, A1=A1, A2=A1 / 8, s=.1038, Ls=1., ds=.05, Lc=.05, dc=.05, kc=.1, seat=seat, lift=seat * .4, mv=.5, F0=15., fv=1., kt=2000., M=10., Ff=W * A1 * (f0 + f1 * h), kel=0., C1=2e-8, C2=2e-9, dk=.03, Vb=0., Cb=3e-7, eps=.05 * h, x0=-.05, leak=0.)["pumped_l_s"] * 86400 / GAL

# ---------- uncertain values, drawn at random ----------
def sample(seed):
    r = np.random.default_rng(seed); U = r.uniform; k = dict(Ff=U(80, 450), kel=U(1000, 12000), C1=U(.5e-4, 5e-4), C2=U(5e-6, 5e-5), kc=U(1, 3), kk=U(1.5, 5), Vb=U(1e-5, 8e-5), leak=U(0, 6e-5), fv=U(10, 40), seat=U(.17, .18), T=24.); real = U(.80, 1.)      # real: what a home-made machine loses on top of the model, ESTIMATE
    b = tune(n=9, **k); c = crank_for(NEED_CRANK, turns=6, **{a: v for a, v in k.items() if a != "T"}); return (b["eff"] * real if b else np.nan, c["eff_shaft"] * real if c else np.nan)

# ---------- money ----------
GEN, NOZZLES = 1759., 154. + 90.
PUMP = dict(plywood_30mm_5_plates=180, threaded_rods_and_nuts=60, two_scrap_tires=20, four_clamp_rings_of_steel=120, two_air_springs_at_63=126, two_printed_pistons_for_them=60, valve_box_plywood=100, valve_rod_discs_rubber=60, four_pot_magnets_at_14=56, trigger_springs=20, four_check_valves=60, membrane_vessel_50l=60, pipes_to_the_tires=80, straps_bolts_sealing_paint=80, inlet_and_screen=260, pipe_200mm_6m=110, standpipe=30, base_slab=40, pipe_50mm_to_the_generator=40)      # seen: 63.05 air spring, 14.19 magnet, 59.95 vessel; the rest ESTIMATE
CRANK = dict({k: v for k, v in PUMP.items() if k not in ("two_air_springs_at_63", "two_printed_pistons_for_them", "four_check_valves", "membrane_vessel_50l", "pipe_50mm_to_the_generator")}, crank_rod_bearings=130, large_pulley_and_two_belt_stages=220, flap_that_closes_without_power=90)      # ESTIMATE
def draw(d, trace, hl):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(13, 8.2), dpi=125); f.text(.025, .955, "A ram without water hammer: two tires take turns", fontsize=16.5, weight="bold"); f.text(.025, .922, "Simulation, nothing was built", fontsize=11.5, color=C.MUT)
    def ax(box, title, grid="both"):
        a = f.add_axes(box); a.set_title(title, loc="left", fontsize=12, color=C.INK, pad=8)
        for k in ("top", "right", "left"): a.spines[k].set_visible(False)
        a.spines["bottom"].set_color("#b8bec6"); a.grid(axis=grid, color=C.GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); return a
    t = trace[:, 0] - trace[0, 0]
    a = ax([.06, .53, .41, .32], "One cycle: position of the frame and of the valve, mm"); a.plot(t, 1e3 * trace[:, 1], color=C.BLUE, lw=2.4); a.plot(t, 1e3 * trace[:, 2] - 25, color=C.ORANGE, lw=2.); a.set(xlim=(0, t[-1]), ylim=(-62, 74)); a.text(.1, 60, "frame", color=C.BLUE, weight="bold"); a.text(.62, 60, "valve: snaps in %.2f s" % d["design"]["switch_s"], color=C.ORANGE, weight="bold")
    a = ax([.06, .09, .41, .32], "Pressure in the two tires, m of water"); a.plot(t, trace[:, 3], color=C.BLUE, lw=2.2); a.plot(t, trace[:, 4], color=C.GRAY, lw=2.2); a.axhline(SUP, color=C.INK, lw=1, ls=":"); a.text(t[-1], 3.05, "dotted: the drop, 1.88 m", ha="right", fontsize=10.5, color=C.MUT); a.set(xlim=(0, t[-1]), ylim=(-1.2, 3.4), xlabel="seconds"); a.text(.1, 3.05, "left tire", color=C.BLUE, weight="bold"); a.text(.62, 3.05, "right tire", color=C.MUT, weight="bold")
    a = ax([.55, .53, .42, .32], "Check: piston pump of the same principle, curves of its maker")
    for F, col in ((140, "#0d3b70"), (100, C.BLUE), (60, C.ORANGE), (25, "#00a884")):
        p = [x for x in hl if x["fall_ft"] == F]; a.scatter([x["maker"] for x in p], [x["lift_m"] for x in p], s=42, color=col, zorder=3, edgecolor="white"); a.plot([x["sim"] for x in p], [x["lift_m"] for x in p], color=col, lw=2.); a.text(.04, p[0]["lift_m"] - 4, f"{F * FT:.0f} m", fontsize=10.5, color=col, weight="bold")
    a.set(xlim=(0, 3.9), ylim=(0, 340), xlabel="m³ a day. Dots: maker. Lines: simulated. Bold: the drop", ylabel="lift, m")
    a = ax([.69, .09, .28, .32], "Water for 100 W at 2 m of drop, L/s", "x"); rows = d["water_for_100_w"]; names = list(rows)
    for i, k in enumerate(names): lo, m, hi = rows[k]; col = C.BLUE if k.startswith("Tire") else C.GRAY; a.barh(-i, hi - lo, .46, left=lo, color=col, alpha=.38); a.scatter(m, -i, s=62, color=col, zorder=3); a.text(hi + .5, -i, f"{m:.1f}", va="center")
    a.set_yticks([-i for i in range(len(names))], names, color=C.INK); a.set(xlim=(5, 28)); f.savefig(H_ + "/diaphragm_pump.png"); plt.close(f)

TIRE = P['A1']; NEED_CRANK = SHAFT / (.95 * .95 * .97)                 # W at the crank: two belt stages and the crank bearings
if __name__ == "__main__":
    from combined import watts, S100, need, M
    from house_gain import gain
    J = lambda n: json.load(open(f"{V3}/innovations/{n}.json")); O = dict(evidence="[SIM], prices mostly ESTIMATE, nothing was built")
    with ProcessPoolExecutor(2) as ex:
        # 1. checks
        base = nozzle(1.); small = tune(); fine = nozzle(1., dt=1e-5); lim = run(A1=.005 * 4.6, A2=.005, seat=.18, lift=.005, dc=.2, ds=.2, Ff=0., kel=0., C1=1e-6, C2=2e-7, Vb=0., leak=0., F0=6., g0=.001, kt=400., fv=.1, mv=.2, T=60., dt=1e-5, Cb=2e-5, x0=-.044)
        two = lifter_fit((25, 100)); gaps = [8 * (F - two[0] / FT - two[1] * F) - two[2] * (q / 500) ** 2 - L for F in HL if F not in (25, 100) for q, L in HL[F]]; lo, hi = .004, .02
        for _ in range(8): m = math.sqrt(lo * hi); lo, hi = (m, hi) if lifter_sim((100, HL[100][3][1], m, two[0], two[1])) < HL[100][3][0] else (lo, m)
        jobs = [(F, L, m, two[0], two[1]) for F in HL for q, L in HL[F][1:]]; got = list(ex.map(lifter_sim, jobs, chunksize=4)); qs = [q for F in HL for q, L in HL[F][1:]]
        hl = [dict(fall_ft=j[0], lift_m=round(j[1] * FT, 1), maker=round(q * GAL / 1e3, 3), sim=round(float(g) * GAL / 1e3, 3)) for j, q, g in zip(jobs, qs, got)]; rel = np.array([x["sim"] / x["maker"] - 1 for x in hl if x["fall_ft"] not in (25, 100)])
        O["checks"] = dict(energy_gap_pct=round(float(base["energy_gap_pct"]), 2), eff=round(float(base["eff"]), 4), eff_with_step_4_times_finer=round(float(base["eff"] - fine["eff"]), 5), almost_no_losses=dict(sim=round(float(lim["eff"]), 3), most_that_the_areas_allow=round(LIFT / (5.6 * SUP), 3)),
            piston_pump=dict(fitted_on_falls_ft=[25, 100], friction_m=round(float(two[0]), 2), friction_share=round(float(two[1]), 3), lift_error_ft=[round(min(gaps)), round(max(gaps))], water_error_pct=dict(mean=round(100 * float(rel.mean())), lowest=round(100 * float(rel.min())), highest=round(100 * float(rel.max())), points=len(rel)), best_eff_at_100ft=round(max((L + 100) / 900 for q, L in HL[100] if q > 250), 2), curves=hl),
            bunyip_field=[dict(drop_m=h, lift_m=d, period_s=T, per_cycle_l=[a, b], eff_pct=round(100 * a * d / (b * h)), liters_the_tire_needs=round(a / .00754 * .196, 1)) for T, h, d, a, b in ((2.06, 1.2, 22, .205, 10.30), (2.51, 2.0, 50, .251, 12.55), (2.74, 2.0, 60, .184, 13.70), (1.39, 2.2, 36, .232, 12.51))])
        print(json.dumps({k: v for k, v in O["checks"].items() if k != "piston_pump"})); print({k: v for k, v in O["checks"]["piston_pump"].items() if k != "curves"})
        # 2. the pump
        O["design"] = dict(tidy(base), smallest_tire_area_that_still_moves=round(small["A1"], 3)); print("design", O["design"])
        O["changes"] = {n: {k: round(float(r[k]), 3) for k in ("eff", "A1", "pumped_l_s", "strokes_min", "peak_head_m")} for n, r in ((n, tune(**k)) for n, k in {"valve holes 150 mm": dict(seat=.15), "valve holes 200 mm": dict(seat=.2, lift=.055), "stroke 60 mm": dict(s=.06, kt=9000.), "stroke 120 mm": dict(s=.12), "one third of the size, wheelbarrow tire": dict(want=Q100 / 3, A2=.0147, seat=.1, lift=.03, dc=.1, ds=.12, dk=.035, F0=120., kt=2600., mv=2.5, M=25., Ff=70., kel=2500., C1=4e-5, C2=5e-6, Vb=1e-5),
            "no snap: weak magnets, 40 N": dict(F0=40., kt=1200.), "worn seats, 1 cm² open": dict(leak=1e-4), "soft tire, three times": dict(C1=5e-4), "friction twice": dict(Ff=400.)}.items())}
        [print("  ", k, v) for k, v in O["changes"].items()]
        O["less_water"] = [{k: round(float(r[k]), 2) for k in ("share", "head_m", "pumped_l_s", "drive_l_s", "eff", "strokes_min", "peak_head_m")} for r in (nozzle(c) for c in (1., .7, .4, .25))]; print("less water", O["less_water"])
        starts = [run(x0=x, y0=y, Hd=h, Ff=300., fv=30.)["strokes_min"] > 1 for x in np.linspace(-.045, .045, 7) for y in (0., 1.) for h in (0.5, 9.0)]; ys = np.linspace(0, P["lift"], 400)[1:]; push = P["kt"] * np.maximum(0, (P["F0"] + P["fv"]) / P["kt"] - ys) + P["F0"] / (1 + (P["lift"] - ys) / P["g0"]) ** 2 - P["F0"] / (1 + ys / P["g0"]) ** 2
        empty = run(Hd=.5); O["restart"] = dict(starts_tried=len(starts), started=int(sum(starts)), smallest_push_during_the_snap_n=round(float(push.min())), friction_n=P["fv"], spring_energy_j=round((P["F0"] + P["fv"]) ** 2 / 2 / P["kt"], 1), broken_pressure_pipe=dict(strokes_min=round(float(empty["strokes_min"])), drive_l_s=round(float(empty["drive_l_s"]), 1), v_max=round(float(empty["v_max"]), 2), peak_head_m=round(float(empty["peak_head_m"]), 1))); print("restart", O["restart"])
        # 3. crank
        c = crank_for(NEED_CRANK); free = next(n for n in np.arange(c["rpm"], 120, 1.) if crank(n, turns=6)["shaft_w"] <= 0); safe = None
        for kc in np.arange(2., 30., 1.):                          # a fixed throttle in front of the tires tames the speed without load, but costs head
            r = crank_for(NEED_CRANK, kc=kc, turns=6)
            if r and crank(r["rpm"] * 1814 / 865, turns=6, kc=kc)["shaft_w"] <= 0: safe = dict(r, kc=kc); break
        O["crank"] = dict(tidy(c), needs_w=round(NEED_CRANK, 1), gear=round(865 / c["rpm"]), mean_torque_nm=round(c["shaft_w"] / (c["rpm"] * math.pi / 30)), peak_torque_nm=round(W * SUP * TIRE * P["s"] / 2), runs_free_times=round(free / c["rpm"], 1), allowed_times=round(1814 / 865, 1), fixed_throttle_that_makes_it_safe=safe and dict(eff=round(float(safe["eff_shaft"]), 2), water_l_s=round(float(safe["drive_l_s"] * NEED_CRANK / safe["shaft_w"]), 1))); print("crank", O["crank"])
        # 4. uncertainty
        e = np.array(list(ex.map(sample, range(120), chunksize=10))); pc = lambda a: np.percentile(a[~np.isnan(a)], (5, 50, 95)); ep, ec = pc(e[:, 0]), pc(e[:, 1]); O["efficiency"] = dict(pump=[round(float(x), 2) for x in ep], crank=[round(float(x), 2) for x in ec], failed=[int(np.isnan(e[:, i]).sum()) for i in (0, 1)])
    wp = [float(Q100 * LIFT / (x * SUP)) for x in ep[::-1]]; wc = [float(NEED_CRANK / (x * G * SUP)) for x in ec[::-1]]; ram = J("magnet_ram")["water_for_100_w_l_s"]
    O["water_for_100_w"] = {"Wheel of step 7": (18.9, 18.9, 24.1), "New ram": (ram["p5"], 16., ram["p95"]), "Tire pump": [round(x, 1) for x in wp], "Turgo wheel": (M[("Turgo", "hopeful", 2.)], M[("Turgo", "cautious", 2.)], M[("Turgo", "cautious", 2.)]), "Tires and crank": [round(x, 1) for x in wc]}; print(O["efficiency"], O["water_for_100_w"])
    # 5. strength and life
    r = base; peak = W * r["peak_head_m"] * TIRE; a, c0, t = .42, .26, .030; Mr = peak / (4 * math.pi) * (1.3 * math.log(a / c0) + 1 - .7 * c0 ** 2 / (4 * a ** 2)); per_year = r["strokes_min"] / 2 * 525600 / 1e6; pw, ew, tw = .09, 6e6, .003; sag = (3 * W * SUP * pw ** 4 / (64 * ew * tw)) ** (1 / 3)
    O["strength"] = dict(push_of_a_tire_n=round(W * SUP * TIRE), peak_n=round(peak), stress_in_30mm_plywood_mpa=round(6 * Mr / t ** 2 / 1e6, 1), each_of_4_rods_m16_mpa=round(peak / 4 / 157, 1), million_cycles_a_year=round(per_year, 1), million_turns_of_a_car_tire_in_40000_km=round(40e6 / (math.pi * .635) / 1e6, 1), valve_discs_push_n=round(W * SUP * math.pi * P["seat"] ** 2 / 4), flat_epdm_sheet_3mm_90mm_wide=dict(sag_mm=round(1e3 * sag, 1), stretch_by_pressure_pct=round(100 * 8 / 3 * (sag / pw) ** 2, 1), stretch_by_stroke_45mm_pct=round(100 * (math.hypot(1, .045 / pw) - 1), 1), water_lost_per_stroke_l=round(2 / 3 * sag * math.pi * .54 * pw * 1e3, 1))); print("strength", O["strength"])
    O["odd_ideas"] = dict(beam_with_two_buckets=dict(fall_used_m=1.43, eff=round(1.43 / SUP * .95 * .97, 2), water_l_s=round(Q100 * LIFT / (1.43 / SUP * .95 * .97 * SUP), 1), strokes_a_minute_with_40_l=round(60 * Q100 * LIFT / (1.43 / SUP * .95 * .97 * SUP) / 40)), bag_1_2_m_square=dict(push_n=round(W * SUP * 1.44), liters_per_stroke=144, strokes_a_minute=round(60 * .8 * wp[1] / 144, 1), small_side_m2=round(1.44 / 4.9, 2)), overshot_wheel_85_pct_same_gear_l_s=round(NEED_CRANK / (.85 * G * SUP), 1), sliding_seals_in_place_of_rubber_walls_lose_m=round(float(two[0]) * .1 / .53, 2))
    # 6. money
    def line(eur, w, up): k = gain(round(w)); left = k * .33 - up; return dict(eur=round(eur), watts=round(w), kwh_a=round(k), eur_per_yearly_kwh=round(eur / k, 1), payback_y=round(eur / left) if left > 0 else None)
    eur = dict(pump=GEN + sum(PUMP.values()), crank=GEN - NOZZLES + sum(CRANK.values())); X = {"tire pump": (eur["pump"], wp[1], 90), "tires and crank": (eur["crank"], wc[1], 60), "new ram": (3323, 16., 60), "wheel": (2205, 18.9, 40), "Turgo, cautious": (2205, M[("Turgo", "cautious", 2.)], 40)}
    O["parts_eur"] = dict(pump=PUMP, crank=CRANK); O["money_100_w"] = {k: line(v[0], 100, v[2]) for k, v in X.items()}; O["by_water"] = {q: {k: line(v[0], watts(S100 * q / v[1], False), v[2]) for k, v in X.items()} for q in (8, 10, 12, 15, 19)}
    print(O["money_100_w"]); [print(q, {k: (x["watts"], x["eur_per_yearly_kwh"]) for k, x in v.items()}) for q, v in O["by_water"].items()]
    rn = np.random.default_rng(1); n = 200000; ep_, ec_ = e[~np.isnan(e[:, 0]), 0], e[~np.isnan(e[:, 1]), 1]; O["dice"] = {}
    for q in (10, 15): 
        w = lambda need_, k: np.minimum(100 * q / need_, 104); wr = w(rn.triangular(14, 16, 20, n), 0); wt = w(Q100 * LIFT / (rn.choice(ep_, n) * SUP), 0); wk = w(NEED_CRANK / (rn.choice(ec_, n) * G * SUP), 0); ww = w(rn.uniform(15, 24.1, n), 0); cost = lambda x: x * rn.uniform(.85, 1.4, n)
        O["dice"][f"{q} L/s"] = dict(pump_more_power_than_ram_pct=round(100 * float(np.mean(wt > wr))), pump_cheaper_per_watt_than_ram_pct=round(100 * float(np.mean(cost(eur["pump"]) / wt < cost(3323) / wr))), pump_cheaper_per_watt_than_wheel_pct=round(100 * float(np.mean(cost(eur["pump"]) / wt < cost(2205) / ww))), crank_cheaper_per_watt_than_wheel_pct=round(100 * float(np.mean(cost(eur["crank"]) / wk < cost(2205) / ww))))
    print("dice", O["dice"]); test = tune(want=.55, H=2., A2=.0147, seat=.1, lift=.03, dc=.1, ds=.12, dk=.035, F0=120., kt=2600., mv=2.5, M=25., Ff=70., kel=2500., C1=4e-5, C2=5e-6, Vb=1e-5); O["test_piece"] = dict(tidy(test), at_4_l_s_pumped=round(float(4 * 2. * test["eff"] / LIFT), 2), stop_below_58_pct=round(4 * 2. * .58 / LIFT, 2)); print("test piece", O["test_piece"])
    O["build_mm"] = dict(note="ESTIMATE, a starting point for a drawing. Axis x lies flat at the height of the lower water, 0 = middle of the machine", tire="205/65 R15, clamped at 440", tire_bead_distance=[85, 130, 175], air_spring="truck trailer type, working area 0.044 m2, bead plate 229", air_spring_height=[285, 330, 375], stroke=90, middle_box="700 x 700 x 140, two plates of 30, in the gap one chamber and two flaps of 60 for each air spring", moving_plates="2 round plates 560 x 30, inner faces at x = -400 and 400", end_plates="2 plates 700 x 700 x 30, inner faces at x = -560 and 560, port 180 in the middle", fixed_rods="4 x M16, square of 600", moving_rods="4 x M12 on radius 210, through 40 mm sleeves in the middle box", hangers="4 straps, 500 long, no sliding guides",
        valve_box="inside 300 x 300, five chambers in a row 120 / 200 / 200 / 200 / 120: outlet, left tire, inlet, right tire, outlet", valve_seats="4 pipe ends 200 x 4.9, faces of a pair 70 apart", valve_discs="2 discs 205 x 20 with 4 mm rubber on both faces, 370 apart on one rod of 16, travel 50", magnets="pot magnet 48 at both ends of the rod, 3 mm gap, 300 N", trigger_springs="2 x 6 N/mm, touched 7.5 before the middle, 315 N at the end of the stroke", standpipe="open pipe 110, 1.5 m in front of the valve box", vessel="50 L with rubber membrane, 0.8 bar")
    json.dump(O, open(H_ + "/diaphragm_pump.json", "w"), indent=1, default=float)
    _, trace = nozzle(1., rec=2100); draw(O, trace, hl)
