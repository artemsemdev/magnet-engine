"""A printed Turgo wheel in place of the printed cross-flow wheel: is the measured 77 % at 3 m believable, how much water does it save, can the belt go?   [CALC], [SIM]
1 checks the Bristol measurements of 2023   2 wheel model, compared with six measured wheels   3 designs for 1.5 to 4 m, with belt and without   4 money, limits, strength
Generator model of version 1, machine of low_drop.py. Writes turgo.json and turgo.png, about 25 s."""
import json, math, os, sys
import numpy as np
from scipy.optimize import least_squares
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../calculations", H + "/../../Magnetic-Generator/05-Simulations"]
import low_drop as L; from house_gain import gain
M, S = L.M, L.S; G, RHO = 9.81, 1000.; CV = .972                      # speed of the free jet / theory: follows from the two charts 7.8 and 7.9 of the thesis, the same at all six heads
MD, MJ = .100, .0307                                                  # pitch circle and nozzle of both tested runners, m

# ---------------------------------------------------------------- 1  What Bristol measured. Points read from the vector charts 7.5, 7.6 and 7.8 of the thesis; head = pressure in front of the nozzle, torque behind the bearings
LOW = {3: "564 668 742 753 768 720 663 514", 4: "472 567 631 669 693 700 690 602", 5: "420 513 571 629 664 679 678 674"}                                                    # 400 to 1,100 rpm, efficiency x 1000, Mark 1
D = lambda txt: [int(x) / 1000 for x in txt.split()]
def charts():
    """High heads: values of the thesis charts, 1,000 to 2,000 rpm in steps of 100."""
    m = {15: "503 531 560 584 601 616 622 621 619 622 617", 17.5: "459 495 526 548 567 583 602 601 610 608 607", 20: "446 473 508 532 558 577 596 603 605 610 615", 22.5: "413 447 480 506 529 551 568 581 593 602 613", 25: "393 423 453 482 504 526 541 557 566 580 584"}
    i = {15: "563 602 643 660 671 693 675 663 664 629 570", 17.5: "523 551 587 608 639 654 653 673 653 646 634", 20: "479 522 552 577 608 620 627 650 645 661 635", 22.5: "468 497 536 564 582 608 631 635 654 651 638", 25: "435 476 514 535 564 592 610 620 640 643 646"}
    P = lambda t, n0: [(h, n0 + 100 * k, e) for h in t for k, e in enumerate(D(t[h]))]
    return P(LOW, 400), P(m, 1000), P(i, 1000)
low, mark1, imported = charts(); ratio = lambda h, n: math.pi * MD * n / 60 / (CV * np.sqrt(2 * G * h))
def believable():
    """Three explanations for the same 79 points: no effect of the head; a constant error of the torque sensor; a real gain at low head."""
    h, n, e = np.array(low + mark1).T; x = ratio(h, n); A = math.pi / 4 * MJ ** 2; f = lambda p, x: p[0] * x + p[1] * x ** 2 + p[2] * x ** 3; per_nm = x / h / (MD / 2 * A * RHO * G * CV); g = np.linspace(.3, .75, 451); out = {}
    for k, m in dict(head_has_no_effect=lambda p: f(p, x), torque_sensor_reads_too_much=lambda p: f(p, x) + p[3] * per_nm, real_gain_at_low_head=lambda p: f(p, x) * (h / 10) ** p[3]).items():
        s = least_squares(lambda p: m(p) - e, np.r_[2., -1., -1., np.zeros(int(k != "head_has_no_effect"))]); peak = float(f(s.x, g).max()); q = float(s.x[3]) if len(s.x) > 3 else 0.; real = k.startswith("real")
        out[k] = dict(rms_points=round(100 * math.sqrt((s.fun ** 2).mean()), 2), number=round(q, 3), best_efficiency={str(a): round(peak * (a / 10) ** q if real else peak, 3) for a in (2, 3, 5, 15, 25)})
    q = CV * A * math.sqrt(2 * G * 3); t = .768 * RHO * G * q * 3 / (800 * math.pi / 30); err = dict(head_m=.082 / 3, torque_nm=.06 / t, flow=.01); tot = math.sqrt(sum(v * v for v in err.values()))
    T = [(ratio(a, b), c / ratio(a, b)) for a, b, c in low]; free = []
    for k in range(3): p = np.polyfit(*zip(*T[8 * k + 4:8 * k + 8]), 1); free.append(-p[1] / p[0])
    return dict(points=len(e), explanations=out, at_3_m=dict(flow_l_s=round(q * 1000, 2), shaft_w=round(.768 * RHO * G * q * 3), torque_nm=round(t, 2), sensor_range_nm=50, relative_errors={a: round(b, 3) for a, b in err.items()}, efficiency_plus_minus=round(.768 * tot, 3)), free_running_speed_ratio=[round(float(v), 2) for v in free])

# ---------------------------------------------------------------- 2  Wheel model: water threads of a round jet, each meets a blade at its own place, turns on it, and leaves
CROSS = .10                                                           # share of the energy of the motion across and along the radius of the blade that is lost, ESTIMATE. The rest follows the cupped blade
def wheel(D, d, Z, v, xs, al=20., b=None, h=None, b2=12., x0=.5, t=.003, ax=0., ay=0., g=G, ks=.0003, cross=CROSS, nf=9, nph=4, full=False, ideal=False):
    """Shaft work / energy of the jet for every speed ratio in xs. D pitch circle, d jet, Z blades, v jet speed, al jet angle, b blade width, h wheel height, b2 exit angle, t blade thickness, ax and ay aim of the jet, ks roughness. SI units.
    Water keeps its radius on the cupped blade. Losses: blade edges, impact, radial motion, friction of the film, leaving speed; the exit angle grows until the water of the jet fits through the gaps between the blades."""
    al, b2 = math.radians(al), math.radians(b2); R = D / 2; b = b or 1.9 * d; h = h or 1.3 * d; sb = math.pi * D / Z; b1 = math.atan2(math.sin(al), math.cos(al) - x0); vh, vd = v * math.cos(al), v * math.sin(al)
    q = (np.arange(nf) + .5) / nf * 2 - 1; a, c = [u.ravel() for u in np.meshgrid(q, q)]; k = a * a + c * c <= 1; X0, Y0 = a[k] * d / 2 / math.sin(al) + ax, c[k] * d / 2 + ay
    xs = np.asarray(xs, float); om, I, P = np.meshgrid(xs * v / R, np.arange(len(X0)), (np.arange(nph) + .5) / nph, indexing="ij"); X, Y = X0[I], Y0[I]; ri, ro = max(R - b / 2, .12 * D), R + b / 2; m3 = lambda q: q.mean((1, 2)); e = .5 * v * v
    r0 = np.hypot(X, R + Y); u0 = om * r0; w0 = vh * (R + Y) / r0 - u0; inside = (r0 >= ri) & (r0 <= ro); back = inside & (w0 <= 0); under = max(d / math.sin(al) / sb, 1.); be = np.full(len(xs), b2); mean = lambda q, on: np.maximum((q * on).sum((1, 2)) / np.maximum(on.sum((1, 2)), 1), .1 * v)
    for _ in range(8):
        B = be[:, None, None] * np.ones_like(X); rho = h / (math.cos(b1) + np.cos(B)); pe = math.pi - B; s = lambda p: np.clip(rho * (math.cos(b1) - np.cos(p)), 0, h); lo, hi = np.full_like(X, b1), pe.copy()
        gap = lambda p: s(p) / vd * w0 - P * sb - rho * (np.sin(p) - math.sin(b1)); miss = inside & ~back & (gap(hi) < 0)      # free flight to the blade ahead
        for _ in range(22): m = (lo + hi) / 2; ok = gap(m) >= 0; hi = np.where(ok, m, hi); lo = np.where(ok, lo, m)
        p0 = np.where(back, b1, np.where(miss, pe, hi)); Xl = X + vh * s(p0) / vd; rl = np.hypot(Xl, R + Y); u = om * np.minimum(rl, ro); vt, vr = vh * (R + Y) / rl, vh * Xl / rl; vz = np.sqrt(vd * vd + 2 * g * s(p0)); on = inside & ~miss & ~back
        wt = vt - u; wl = np.maximum(wt * np.cos(p0) + vz * np.sin(p0), 0); wn2 = np.maximum(wt ** 2 + vz ** 2 - wl ** 2, 0); w1 = np.sqrt(wl ** 2 + (1 - cross) * (wn2 + vr ** 2))
        film = np.clip(math.pi / 4 * d * d * v / under / (mean(w1, on) * b), .0005, d); cf = 0 * film if ideal else (.41 / np.log(12 * film / ks)) ** 2; w2 = np.sqrt(w1 ** 2 * np.exp(-2 * (cf / film)[:, None, None] * rho * (pe - p0)) + 2 * g * (h - s(p0)))
        if ideal: break
        be = .5 * be + .5 * np.maximum(b2, np.arcsin(np.clip(t / sb + math.pi / 4 * math.sin(al) * d / b * v / mean(w2, on), 0, .95)))      # water that enters must also get out
    c2 = u - w2 * np.cos(B); stop = u0 * w0; fe = 0 * X if ideal else np.clip(t / (sb * np.sin(np.arctan2(vd, np.maximum(w0, .05 * v)))), 0, .9)            # share that hits a blade edge: stopped, thrown off with the wheel
    eta = m3((1 - fe) * np.where(on, u * (vt - c2), np.where(back, stop, 0)) + fe * np.where(inside, stop, 0)) / e
    if not full: return eta
    F = lambda q: m3(np.where(on, (1 - fe) * q, 0)) / e; fric = .5 * w1 ** 2 + g * (h - s(p0)) - .5 * w2 ** 2
    return eta, dict(not_used=m3(np.where(inside & ~miss, np.where(back, e - stop, 0), e)) / e, blade_edges=m3(np.where(on, fe * (e - stop), 0)) / e, impact_and_radial=F(.5 * cross * (wn2 + vr ** 2)), friction=F(fric), leaving_speed=F(.5 * (c2 ** 2 + (w2 * np.sin(B)) ** 2)), minus_height_of_the_wheel=-F(g * h * np.ones_like(X))), np.degrees(be)
def aimed(*a, **k):
    """The jet is moved to its best place, as a builder does."""
    d = a[1]; best = None
    for ax in (0, -.4, -.8):
        for ay in (0, -.15, -.3):
            e = wheel(*a, ax=ax * d, ay=ay * d, **k)
            if best is None or e.max() > best[0].max(): best = (e, ax * d, ay * d)
    return best
XS = np.linspace(.2, .9, 15)
MARK1 = dict(b=.0596, b2=8., t=.0025, h=.040, al=22.5); IMPORTED = dict(b=.0596, b2=15., t=.002, h=.040, al=22.5)      # width, angle and 14 blades from the thesis; height, and exit angle and thickness of the imported one: ESTIMATE
def compare():
    lim = wheel(20., .02, 2000, 10., [.35, .5, .541], b2=.01, x0=.541, ideal=True, g=0., cross=0., h=.02); ca = math.cos(math.radians(20)); law = [2 * x * (ca - x + math.sqrt(1 - 2 * x * ca + x * x)) for x in (.35, .5)]; out = dict(limiting_case=dict(speed_ratio=[.35, .5], model=[round(float(v), 3) for v in lim[:2]], exact_theory=[round(v, 3) for v in law]))
    e, l, _ = wheel(MD, MJ, 14, 16.7, [.45, .55], full=True, **MARK1); out["energy_adds_up_to"] = [round(float(e[k] + sum(v[k] for v in l.values())), 4) for k in (0, 1)]
    roomy = [("Cobb and Sharp 2013, plastic, 169 mm, jet 9.5 mm", .85, (.169, .00953, 20, 20.), dict(b=.038, h=.03, t=.0025)), ("Cobb and Sharp 2013, plastic, 131 mm, jet 12.7 mm", .81, (.131, .0127, 18, 20.), dict(b=.038, h=.03, t=.0025)), ("Williamson 2013, 3.5 m, wheel = 7.5 jets, 9 blades", .91, (.15, .02, 9, 8.1), dict(b=.035, h=.04, t=.002)), ("Williamson 2013, 1.0 m, larger jet", .87, (.15, .025, 9, 4.3), dict(b=.044, h=.04, t=.002)), ("Lakdawala 2025, PRINTED in PLA, 100 mm, two 14 mm jets, 10 m", .6655 / CV ** 2, (.1, .014, 19, 13.6), dict(b=.034, h=.018, b2=15., t=.002))]
    rows = []; _, _, a, k = roomy[0]; peak = lambda al: float(aimed(*a, XS, al=al, **k)[0].max()); out["wrong_jet_angle_points"] = dict(angles_deg=[14, 24], measured_about=[-10, -10], model=[round(100 * (peak(al) - peak(20.)), 1) for al in (14., 24.)])
    for n, meas, a, k in roomy: e = aimed(*a, XS, **k)[0]; rows.append(dict(wheel=n, pitch_circle_per_jet=round(a[0] / a[1], 1), measured_jet_to_shaft=round(meas, 3), model=round(float(e.max()), 3), best_speed_ratio=round(float(XS[e.argmax()]), 2)))
    fit = {}
    for n, k, pts in (("Mark 1", MARK1, mark1), ("Imported", IMPORTED, imported)):
        e = aimed(MD, MJ, 14, 16.7, XS, **k)[0]; h, r, m = np.array(pts).T; y = CV ** 2 * np.interp(ratio(h, r), XS, e); c = float((m * y).sum() / (y * y).sum()); fit[n] = dict(factor=c, model_over=float((y - m).mean()), rms=float((((c * y - m) ** 2).mean()) ** .5), y=y, m=m, peak=float(CV ** 2 * e.max()), meas=float(m.max()))
    c = fit["Mark 1"]["factor"]; out.update(roomy_wheels=rows, compact_wheels={n: dict(model_head_to_shaft=round(f["peak"], 3), measured_head_to_shaft=round(f["meas"], 3), model_too_high_by_points=round(100 * f["model_over"], 1), rms_after_own_factor_points=round(100 * f["rms"], 1)) for n, f in fit.items()}, crowding_factor=round(c, 3), imported_with_the_factor_of_mark1_points=round(100 * float((c * fit["Imported"]["y"] - fit["Imported"]["m"]).mean()), 1))
    return out, c, rows[-1]["measured_jet_to_shaft"] / rows[-1]["model"]

# ---------------------------------------------------------------- 3  The machine
RUN, FREE = .52, 1.03                                                 # speed ratio at work, a little above the best point; without load: highest value in the thesis data at 3 to 5 m
CLEAR, LOSS = L.CLEAR, L.LOSS; K_FORK = 1.5; PIPE_D = .104            # as for the cross-flow wheel; loss of tee and bends in front of two or more nozzles, in speed heads of a DN 110 pipe: ESTIMATE
def crowd(q, c): return float(np.interp(q, [MD / MJ, 7.5], [c, 1.]))  # measured at 3.26 (Mark 1), none seen at 7.5 (Williamson); straight line between: ESTIMATE
def sector(q): return math.degrees(2 * math.atan(1 / math.sin(math.radians(20)) / q) + 2 * 1.7 / q)      # part of the turn that one jet and its draining water need
def hydraulic(drop, d, q1, n, h): v = q1 / (math.pi / 4 * PIPE_D ** 2); return drop * (1 - LOSS) - CLEAR - h - (.47 * d + .004) - (K_FORK * v * v / 2 / G if n > 1 else 0)      # head at the nozzle; the nozzle has to stand .47 d + 4 mm above the wheel
def generator(n, want=100., ratio_free=FREE / RUN):
    """Best winding for this speed: open voltage below 57 V, magnets below 1,814 rpm, coil below 65 C at 35 C air."""
    if n * ratio_free > L.MAX_RPM: return None
    best = None; top = max([t for t in range(10, 120) if L.volt(t, n * ratio_free) <= 57.], default=0)
    for strands in range(2, 25):
        t = min(240 // strands, top)
        if t < 10 or 240 // t != strands: continue
        M.wind(t, strands); lo, hi = 5., want + .4
        while hi - lo > .3: p = (lo + hi) / 2; s = S.steady(n, p, Ta=35.); ok = s.get("reachable") and s["T_coil"] <= 65 and s["v_dc"] >= 16.; lo, hi = (p, hi) if ok else (lo, p)
        p = min(lo, want); s = S.steady(n, p, Ta=35.)
        if s.get("reachable") and (best is None or (round(p, 1), s["efficiency"]) > (best["dc_w"], best["eff"])): best = dict(rpm=round(n), turns=t, dc_w=round(p, 1), eff=s["efficiency"], shaft_w=p / s["efficiency"], volts=round(s["v_dc"], 1), coil_35c=round(s["T_coil"]), open_v_worst=round(float(L.volt(t, n * ratio_free)), 1))
    return best
GRID = {}
def curve(n):
    """The same generator read from a table in steps of 50 rpm. Fast, only for the search; the chosen design is calculated again without it."""
    if not GRID: GRID.update({k: generator(k) for k in range(250, 916, 50)})
    k = sorted(GRID); f = lambda a: float(np.interp(n, k, [GRID[j][a] for j in k])); return None if n * FREE / RUN > L.MAX_RPM else dict(dc_w=round(f("dc_w"), 1), shaft_w=f("shaft_w"))
def shape_table(c):
    """Best number of blades and wheel height for each size ratio at the jet of the 2 m machine."""
    T = {}
    for q in (MD / MJ, 4., 5., 6., 7.5):
        best = None
        for Z in (7, 9, 11, 14):
            for hh in (1., 1.3, 1.6):
                d = .035; e, ax, ay = aimed(q * d, d, Z, 5.6, [.45, .5, RUN, .55], h=hh * d); y = float(e[2]) * (2 * (1 - LOSS) - CLEAR - hh * d)
                if best is None or y > best[0]: best = (y, Z, hh, float(e[2]), ax / d, ay / d)
        T[q] = dict(blades=best[1], height_per_jet=best[2], jet_to_shaft=best[3], aim=best[4:6], crowding=crowd(q, c))
    return T
def machine(drop, n, q, T, quality, gen=None, water=None, belt=True, shaft=None):
    """n jets, q = pitch circle / jet. Either the shaft power is given or it follows from the generator at the speed that comes out."""
    t = T[q]; d, need = .035, shaft or 117.4
    for it in range(40):
        h = t["height_per_jet"] * d; q1 = math.pi / 4 * d * d * CV * math.sqrt(2 * G * 1.6 * drop / 2) if it == 0 else flow / n; net = hydraulic(drop, d, q1, n, h); v = CV * math.sqrt(2 * G * net); D = q * d; om = 2 * RUN * v / D
        if gen is not None: g = gen(om * 30 / math.pi) if it % 8 == 0 else g; need = g["shaft_w"] if g else 119.
        eta = t["jet_to_shaft"] * t["crowding"] * quality * CV ** 2; flow = (need / (L.BELT if belt else 1) + (.06 * om if belt else 0)) / (eta * RHO * G * net); d = .5 * d + .5 * math.sqrt(4 * flow / (n * math.pi * v))
    r = dict(drop_m=drop, jets=n, jet_mm=round(d * 1000, 1), pitch_circle_mm=round(D * 1000), outer_mm=round((D + 1.9 * d) * 1000), wheel_height_mm=round(h * 1000), blades=t["blades"], rpm=round(om * 30 / math.pi), jet_speed=round(v, 2), head_at_nozzle_m=round(net, 2), head_to_shaft=round(eta, 3), water_l_s=round(flow * 1000, 1), torque_nm=round(need / (L.BELT if belt else 1) / om, 2))
    dc = 100. if gen is None else g["dc_w"] if g else 0.; r["water_to_dc"] = round(dc / (flow * 1000 * G * drop), 3)
    if gen is not None: r.update(generator={k: (round(x, 3) if isinstance(x, float) else x) for k, x in g.items()} if g else None, dc_w=dc)
    return r

# ---------------------------------------------------------------- 4  Money, parts, strength
BASE = 2205.; UPKEEP, PRICE = 40., .33; REF_WATER = dict(L.LOW_DROP_DRIVE) if hasattr(L, "LOW_DROP_DRIVE") else dict(inlet_box_and_screen=150, pipe=110, printed_parts=125, shaft_bearings_seals=90, belt_and_pulleys=80, flap=90, bolts_paint_sealing=45)
TURGO_BELT = dict(inlet_box_and_screen=150, pipe=90, fork_tee_and_bends=45, printed_parts=90, hub_disc=20, shaft_bearings_seals=90, belt_and_pulleys=70, flap=90, bolts_paint_sealing=45)      # all ESTIMATE: DN 160 pipe in place of 200, 3.5 kg of ASA in place of 5
TURGO_DIRECT = dict(TURGO_BELT, shaft_bearings_seals=0, belt_and_pulleys=0, hub_disc=35)                             # wheel hangs on the shaft of the generator, as in version 1
def money(eur, w):
    k = gain(w); left = k * PRICE - UPKEEP; return dict(eur=round(eur), dc_w=round(w, 1), kwh_a=round(k), eur_per_yearly_kwh=round(eur / k, 1), payback_y=round(eur / left) if left > 0 else None)
def watts(water, per100):
    """DC power from this water. per100 = L/s for 100 W; at part power the generator of version 1 needs 47.5 W of shaft power for 40 W, 81.9 for 70 and 117.4 for 100. One generator gives 104 W at most."""
    return float(np.interp(water / per100 * 117.4, [0, 47.5, 81.9, 117.4, 122.2], [0, 40, 70, 100, 104]))
def strength(m, T_blade=.004):
    """One blade takes the whole jet; blade as a thin arc between hub and outer ring, or standing free."""
    d = m["jet_mm"] / 1000; v = m["jet_speed"]; q = m["water_l_s"] / m["jets"]; F = 1.9 * q * v; run = F * (1 - RUN); b = 1.9 * d; h = m["wheel_height_mm"] / 1000; a = math.radians(70); r = h / (2 * math.sin(a)) * 1.3
    I = T_blade * r ** 3 * (a + math.sin(a) * math.cos(a) - 2 * math.sin(a) ** 2 / a); y = r * (1 - math.sin(a) / a * math.cos(a)) if a > 1.2 else r * (math.sin(a) / a - math.cos(a)); s = lambda M_: 2 * M_ * y / I / 1e6
    return dict(force_blocked_wheel_n=round(F), force_running_n=round(run), stress_free_blade_mpa=round(s(run * b / 2), 2), stress_with_outer_ring_mpa=round(s(run * b / 8), 2), stress_free_blade_blocked_mpa=round(s(F * b / 2), 2), allowed_mpa=dict(ASA_fatigue_1e8_40C=2.2, ASA_short=15.3), cycles_a_year=f"{m['jets'] * m['rpm'] * 60 * 8760:.1e}")

def chart(B, designs, ref):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    BLUE, ORANGE, GRAY, INK, MUT, GRID = "#257de0", "#f47230", "#9aa3ad", "#1b1f24", "#5a6270", "#e4e7eb"; plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 11.5, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
    f, ax = plt.subplots(1, 2, figsize=(12.6, 5.7), dpi=130); f.subplots_adjust(left=.055, right=.985, top=.80, bottom=.115, wspace=.16)
    for a in ax:
        for s in ("top", "right", "left"): a.spines[s].set_visible(False)
        a.grid(axis="y", color=GRID); a.set_axisbelow(True); a.tick_params(length=0); a.spines["bottom"].set_color("#b8bec6")
    a = ax[0]; hs = np.linspace(1.5, 26, 120); E = B["explanations"]; t, r = E["torque_sensor_reads_too_much"], E["real_gain_at_low_head"]; k = t["number"] * .55 / (MD / 2 * math.pi / 4 * MJ ** 2 * RHO * G * CV)
    a.plot(hs, 100 * (t["best_efficiency"]["2"] + k / hs), color=GRAY, lw=2, ls=(0, (5, 3))); a.plot(hs, 100 * r["best_efficiency"]["15"] * (hs / 15) ** r["number"], color=BLUE, lw=2); a.axhline(100 * t["best_efficiency"]["2"], color=ORANGE, lw=2)
    pk = [(h, max(D(LOW[h]))) for h in LOW] + [(h, max(e for a_, _, e in mark1 if a_ == h)) for h in (15, 17.5, 20, 22.5, 25)]; a.scatter(*zip(*[(h, 100 * e) for h, e in pk]), s=64, color=INK, zorder=5, edgecolor="white", linewidth=1.5)
    a.annotate("measured at 3 m: 77 %", (3, 76.8), (5.2, 80.5), color=INK, arrowprops=dict(arrowstyle="-", color=MUT, lw=.8), va="center"); a.text(9.0, 67.6, "blue: a real gain at low head, cause unknown\ngray, dashed: sensor reads 0.4 Nm too much ...", color=MUT, fontsize=10.5); a.text(9.0, 55.4, "orange: ... then this is the true efficiency", color=MUT, fontsize=10.5)
    a.axvspan(1.5, 2.5, color="#eaf2fd", zorder=0); a.text(2.7, 51.0, "our 2 m", color=MUT, fontsize=10); a.set(xlim=(1, 26), ylim=(50, 85), xlabel="head at the nozzle, m", ylabel="best efficiency, %"); a.text(0, 1.045, "Two explanations fit the same measurements", transform=a.transAxes, fontsize=13, weight="bold")
    a = ax[1]
    for key, col, lab in (("cautious", ORANGE, "cautious"), ("hopeful", BLUE, "hopeful")):
        p = sorted((m["rpm"], m["water_l_s"], q) for q, m in designs[key].items()); a.plot([x[0] for x in p], [x[1] for x in p], color=col, lw=2, marker="o", ms=7, mec="white", mew=1.3); a.text(p[-1][0] + 9, p[-1][1], lab, va="center", color=INK)
    a.scatter([ref["wheel_rpm"]], [ref["water_l_s"]], s=80, color=GRAY, zorder=5, edgecolor="white"); a.text(ref["wheel_rpm"] + 12, ref["water_l_s"], "cross-flow wheel of the concept", va="center"); a.axvspan(750, 860, color="#fdeee6", zorder=0); a.text(805, 3.0, "100 W\nwithout belt\nonly here", ha="center", color=MUT, fontsize=10.5)
    a.text(242, 7.1, "roomy wheel, 7.5 jets wide", color=MUT, fontsize=10); a.text(445, 11.8, "compact wheel, 3.3 jets wide", color=MUT, fontsize=10); a.set(xlim=(170, 860), ylim=(0, 21), yticks=(0, 5, 10, 15, 20), xlabel="speed of the wheel at 2 m of drop, rpm (two jets, with belt)", ylabel="water for 100 W, L/s"); a.text(0, 1.045, "The faster the wheel, the more water it needs", transform=a.transAxes, fontsize=13, weight="bold")
    f.text(.02, .945, "The Turgo wheel saves water at 2 m, but it does not replace the belt there", fontsize=16, weight="bold"); f.savefig(H + "/turgo.png"); plt.close(f)

if __name__ == "__main__":
    out = dict(evidence="[CALC] and [SIM]; measurements by others are named"); B = out["bristol_check"] = believable(); print(json.dumps(B, indent=1)); V, C, PRINTED = compare(); out["wheel_model"] = V; print(json.dumps(V, indent=1)); print("crowding", round(C, 3), "printed", round(PRINTED, 3))
    T = shape_table(C); out["shapes"] = {f"{q:.2f}": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()} for q, t in T.items()}; print(out["shapes"]); CASE = dict(cautious=PRINTED, hopeful=1.); out["cases"] = dict(cautious=f"model x {PRINTED:.2f}: as far below the model as the only printed Turgo with an open test report", hopeful="model x 1.00: as good as the plastic and metal wheels of Oregon and Bristol")
    ref = {d: L.belt_machine(d, "measured") for d in (1.5, 2., 3., 4.)}; hoped = {d: L.belt_machine(d, "hoped") for d in (1.5, 2., 3., 4.)}
    Q = 6.; out["with_belt"] = {k: [machine(d, 2, Q, T, f) for d in (1.5, 2., 3., 4.)] for k, f in CASE.items()}; out["size_study_2m"] = {k: {f"{q:.2f}": machine(2., 2, q, T, f) for q in T} for k, f in CASE.items()}; out["jets_study_2m_cautious"] = {n: machine(2., n, Q, T, PRINTED) for n in (1, 2, 3)}
    for k in CASE:
        for m in out["with_belt"][k]: m["belt_ratio"] = round(865 / m["rpm"], 1); m["against_cross_flow_l_s"] = ref[m["drop_m"]]["water_l_s"]; m["water_saved"] = round(1 - m["water_l_s"] / ref[m["drop_m"]]["water_l_s"], 2); print(k, m)
    f = FREE / RUN; out["free_running_with_belt"] = dict(generator_rpm=round(865 * f), open_v_worst=round(float(L.volt(24, 865 * f)), 1), limits=[1814, 60]); print(out["free_running_with_belt"])
    out["without_belt"] = {}
    for k, fac in CASE.items():
        rows = []
        for d in (1.5, 2., 3., 4.):
            c = [(machine(d, n, q, T, fac, gen=curve, belt=False), n, q) for n in (1, 2) for q in T if n * sector(q) <= 360]; c = [x for x in c if x[0]["dc_w"]]; full = [x for x in c if x[0]["dc_w"] >= 99.9]; b = min(full, key=lambda x: x[0]["water_l_s"]) if full else max(c, key=lambda x: (x[0]["dc_w"], -x[0]["water_l_s"])); b = machine(d, b[1], b[2], T, fac, gen=generator, belt=False); b["cross_flow_l_s_same_power"] = round(float(np.interp(b["dc_w"], [40, 70, 100], [L.belt_machine(d, "measured", w)["water_l_s"] for w in (40, 70, 100)])), 1); rows.append(b); print("direct", k, b)
        out["without_belt"][k] = rows
    out["more_jets_do_not_replace_the_belt_2m_cautious"] = {f"{n} jets, wheel {q:.1f} jets wide": {k: v for k, v in machine(2., n, q, T, PRINTED, gen=curve, belt=False).items() if k in ("rpm", "dc_w", "water_l_s", "jet_mm")} for n, q in ((2, MD / MJ), (3, 5.), (4, 6.), (5, 7.5))}; print(out["more_jets_do_not_replace_the_belt_2m_cautious"])
    out["sector_deg"] = {f"{q:.2f}": round(sector(q)) for q in T}; out["generator_by_speed"] = [generator(n) for n in (300, 400, 500, 600, 700, 750, 800)]
    e, l, be = wheel(Q * .035, .035, T[Q]["blades"], 5.6, [RUN], h=T[Q]["height_per_jet"] * .035, ax=T[Q]["aim"][0] * .035, ay=T[Q]["aim"][1] * .035, full=True); out["losses_2m"] = dict(jet_to_shaft=round(float(e[0]), 3), exit_angle_deg=round(float(be[0]), 1), **{k: round(float(v[0]), 3) for k, v in l.items()}); print(out["losses_2m"])
    d, t = .035, T[Q]; one = lambda ax=0., ay=0., al=20., **k: round(100 * float(wheel(Q * d, d, t["blades"], 5.6, [RUN], h=t["height_per_jet"] * d, ax=t["aim"][0] * d + ax, ay=t["aim"][1] * d + ay, al=al, **k)[0] - e[0]), 1)
    out["points_lost_2m"] = dict(jet_10_mm_too_far_in=one(ay=-.01), jet_10_mm_too_far_out=one(ay=.01), jet_10_mm_along_the_rim=[one(ax=-.01), one(ax=.01)], jet_angle_15_and_25_deg=[one(al=15.), one(al=25.)], exit_angle_9_and_16_deg=[one(b2=9.), one(b2=16.)], blades_5_mm_thick=one(t=.005), rough_print_1_mm=one(ks=.001), finer_grid_check=one(nf=21, nph=10)); print(out["points_lost_2m"])
    two = {k: out["with_belt"][k][1] for k in CASE}; m2 = two["cautious"]; run = .12; out["jet_bending_2m"] = dict(free_length_m=run, sag_mm=round(500 * G * (run / m2["jet_speed"]) ** 2, 1), extra_angle_deg=round(math.degrees(G * run / m2["jet_speed"] ** 2), 1))
    s_b = math.pi * m2["pitch_circle_mm"] / m2["blades"]; cs = math.pi * MD * 1000 / 14; out["passages_mm"] = dict(cross_flow_slot=14, jet=m2["jet_mm"], between_blades_inlet=round(s_b * math.sin(math.atan2(math.sin(math.radians(20)), math.cos(math.radians(20)) - RUN)) - 3), between_blades_outlet=round(s_b * math.sin(math.radians(out["losses_2m"]["exit_angle_deg"])) - 3), compact_tested_runner_outlet=round(cs * math.sin(math.radians(8)) - 2.5, 1)); print(out["jet_bending_2m"], out["passages_mm"])
    out["strength_2m"] = strength(m2); print(out["strength_2m"])
    # money
    P_REF, P_BELT, P_DIR = sum(REF_WATER.values()), sum(TURGO_BELT.values()), sum(TURGO_DIRECT.values()); gen_part = BASE - P_REF; out["parts_estimate"] = dict(cross_flow=REF_WATER, turgo_belt=TURGO_BELT, turgo_direct=TURGO_DIRECT, sums=[P_REF, P_BELT, P_DIR]); R = out["money"] = dict(reference=money(BASE, 100), turgo_belt_100w=money(gen_part + P_BELT, 100), turgo_direct_2m=money(gen_part + P_DIR, out["without_belt"]["cautious"][1]["dc_w"]), turgo_direct_3m=money(gen_part + P_DIR, out["without_belt"]["cautious"][2]["dc_w"]), turgo_direct_4m=money(gen_part + P_DIR, out["without_belt"]["cautious"][3]["dc_w"]))
    R["two_generators_same_water_18_9"] = {k: money(gen_part + P_BELT + 1300 + 100, min(2 * watts(18.9 / 2, two[k]["water_l_s"]), 208)) for k in CASE}                     # second generator with box 1,300 and second belt 100: ESTIMATE
    R["second_generator_eur_per_extra_yearly_kwh"] = {k: round((R["two_generators_same_water_18_9"][k]["eur"] - BASE) / (R["two_generators_same_water_18_9"][k]["kwh_a"] - R["reference"]["kwh_a"]), 1) for k in CASE}
    for k in R: print(k, R[k])
    tab = []
    for q in (6., 8., 10., 12., 15., 19.):
        w = dict(cross_flow=watts(q, ref[2.]["water_l_s"]), cross_flow_50=watts(q, hoped[2.]["water_l_s"]), turgo_cautious=watts(q, two["cautious"]["water_l_s"]), turgo_hopeful=watts(q, two["hopeful"]["water_l_s"])); r = dict(water_l_s=q, watts={k: round(v) for k, v in w.items()}, kwh_a={k: round(gain(v)) for k, v in w.items()}); r["eur_per_yearly_kwh"] = {k: round((BASE if "cross" in k else gen_part + P_BELT) / max(gain(v), 1), 1) for k, v in w.items()}; r["extra_eur_a_cautious"] = round((gain(w["turgo_cautious"]) - gain(w["cross_flow"])) * PRICE); tab.append(r); print(r)
    out["by_water_2m"] = tab
    sens = []; hn = m2["head_at_nozzle_m"]
    for e in (.35, .40, .45, .50, .55, .60, .65, .70, .75, .80): sens.append(dict(head_to_shaft=e, water_100w_l_s=round((117.4 / .95 + 1.5) / (e * G * hn), 1), watts_at_10_l_s=round(watts(10, (117.4 / .95 + 1.5) / (e * G * hn)))))
    need = lambda q: (117.4 / .95 + 1.5) / (q * G * hn); out["sensitivity_2m"] = dict(rows=sens, draws_level_with_cross_flow_at=round(need(ref[2.]["water_l_s"]), 3), draws_level_with_a_50_percent_cross_flow_at=round(need(hoped[2.]["water_l_s"]), 3), saves_a_quarter_of_the_water_at=round(need(.75 * ref[2.]["water_l_s"]), 3)); print(out["sensitivity_2m"])
    d, v = .030, CV * math.sqrt(2 * G * 2.); q = math.pi / 4 * d * d * v; w = q * RHO * G * 2; stop = out["sensitivity_2m"]["saves_a_quarter_of_the_water_at"]; out["test_rig"] = dict(head_at_nozzle_m=2., jet_mm=30, pitch_circle_mm=180, flow_l_s=round(q * 1000, 2), rpm=round(60 * RUN * v / math.pi / .180), water_w=round(w), stop_below_shaft_w=round(stop * w), cautious_shaft_w=round(two["cautious"]["head_to_shaft"] * w), hopeful_shaft_w=round(two["hopeful"]["head_to_shaft"] * w), free_running_at_most=round(L.MAX_RPM / 865, 2)); print(out["test_rig"])
    chart(B, {k: {q: out["size_study_2m"][k][f"{q:.2f}"] for q in T} for k in CASE}, ref[2.]); json.dump(out, open(H + "/turgo.json", "w"), indent=1)
