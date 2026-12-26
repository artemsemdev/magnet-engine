"""Everything in a closed loop: tank, ram, generator, and the water goes back up. How long does it run, where do the claims of more than 100 % come from, and which outside heat could keep it going?   [SIM] and [CALC]
Writes closed_loop.json and closed_loop.png, about one minute."""
import json, math, os, sys
import numpy as np
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = HERE + "/../.."; sys.dont_write_bytecode = True; sys.path[:0] = [V3 + "/innovations", V3 + "/calculations"]
from ram_sim import ram as wave_ram
from ram_valves import wave_speed
G, RHO = 9.81, 1000.
RAM = json.load(open(V3 + "/innovations/magnet_ram.json"))["design"]["10 m, 100 W"]      # the ram of the innovations folder, wave model checked against two measured rams

# ---------- A1. the loop ----------
D, LEN, LIFT = .1876, 10., 9.8                                     # m: drive pipe of the magnet ram, pressure behind the ram
PIPE_A = math.pi * D * D / 4; KW = 1. + (PIPE_A / (.55 * math.pi * .075 * .022 * 10)) ** 2      # open waste valves in velocity heads, sizes of the magnet ram
REAL = dict(k=.2 + .015 * LEN / D, kw=KW, km=1.5, t_close=RAM["close_s"], t_open=.10, lost=0.)       # lost: m³ per beat that slip back, fitted below to the wave model
IDEAL = dict(k=0., kw=1e-5, km=1e-4, t_close=1e-3, t_open=1e-3, lost=0.)                        # no friction, no leaking valve
TANK, BASE, FLOOR = 1., 1.5, 1.                                    # m³, height of its bottom above the lower water, m² of floor: water level 2.5 m full, 2.0 m on average
WHEEL_Z, NOZZLE = 3.0, 100 / (2.10 * G * 8.8)                      # m: the wheel stands above the tank so that its water runs back; water in front of the nozzles -> DC, generator of version 1

@njit(cache=False)
def _loop(v_close, h, k, kw, km, t_close, t_open, lost, L, A, V, base, floor, constant, gen_z, gen_eta, pump_back, T, dt, every):
    """One solid column of water in the drive pipe. gen_z < 0: the wheel stands exactly at the water level. pump_back: the generator drives a perfect pump that lifts the waste water. Returns a record and the energy book, J."""
    v = 0.; state = 0; tc = 0.; tau = 1.; bat = fric = waste_out = 0.; swallow = lost; beats = 0; Vw = Vd = Vq = 0.; n = int(T / dt); rec = np.zeros((n // every + 2, 6)); j = 0; g = 9.81; E0 = 1000 * g * V * (base + V / (2 * floor)); aw = A / math.sqrt(kw); vmax = 0.; t = 0.
    for s in range(n):
        t = s * dt; H = base + V / floor
        if s % every == 0: rec[j, 0] = t; rec[j, 1] = 1000 * g * V * (base + V / (2 * floor)); rec[j, 2] = bat; rec[j, 3] = v; rec[j, 4] = Vq; rec[j, 5] = Vd; j += 1
        if V <= 2e-3: break
        lo, hi = 0., 2e3                                            # pressure at the ram, m, from the balance of the flows
        for _ in range(44):
            p = .5 * (lo + hi); q = tau * aw * math.sqrt(2 * g * p) + (A * (p - h) / km if p > h else 0.)
            if q < v * A: lo = p
            else: hi = p
        qd = A * (p - h) / km if p > h else 0.; qw = v * A - qd; dv = (g * (H - p) - k * v * abs(v) / 2) / L * dt; v2 = max(v + dv, 0.); vm = .5 * (v + v2); m = vm * A * dt; f = qd / (v * A) if v > 0 else 0.
        md = m * f; mw = m - md; fric += 1000 * m * k * vm * vm / 2 + 1000 * mw * g * p + 1000 * md * g * (p - h)
        if swallow > 0 and md > 0: take = min(swallow, md); swallow -= take; md -= take; mw += take; fric += 1000 * take * g * h
        if not constant: V += md - m
        Vq += m; Vd += md; Vw += mw; back = H if gen_z < 0 else gen_z; e = 1000 * md * g * max(h - back - (0. if gen_z < 0 else .5), 0.) * gen_eta; bat += e; fric += 1000 * md * g * (h - H) - e
        if pump_back and not constant: V += mw; bat -= 1000 * mw * g * H
        v = v2; vmax = max(vmax, v)
        if state == 0 and v >= v_close: state = 1; tc = 0.
        if state == 1:
            tc += dt; tau = max(1 - (tc / t_close) ** 2, 0.)
            if tau <= 0: state = 2
        elif state == 2 and v <= 0: state = 3; swallow = lost; beats += 1
        if state == 3:
            tau = min(tau + dt / t_open, 1.)
            if tau >= 1: state = 0
    kin = 1000 * A * L * v * v / 2; E = 1000 * g * V * (base + V / (2 * floor))
    return rec[:j], np.array([E0, E, kin, bat, fric, Vq, Vd, Vw, t, beats, vmax])

def loop(p, h=LIFT, v_close=1.5, gen=True, constant=None, pump_back=False, T=400., dt=2e-4):
    """constant: water level held at this height, used to compare with other models."""
    perfect = p is IDEAL; V, base, floor = (TANK, BASE, FLOOR) if constant is None else (1., constant - 1e-9, 1e9)
    rec, b = _loop(v_close, h, p["k"], p["kw"], p["km"], p["t_close"], p["t_open"], p["lost"], LEN, PIPE_A, V, base, floor, constant is not None, -1. if perfect else WHEEL_Z, (1. if perfect else NOZZLE) if gen else 0., pump_back, T, dt, 500)
    E0, E, kin, bat, fric, Vq, Vd, Vw, t, beats, vmax = b
    r = dict(tank_full_wh=round(E0 / 3600, 2), runs_s=round(t, 1), battery_wh=round(bat / 3600, 3), lost_wh=round(fric / 3600, 3), returned_share=round(Vd / Vq, 3), drive_l_s=round(Vq / t * 1e3, 1), delivered_l_s=round(Vd / t * 1e3, 2), beats_min=round(beats / t * 60, 1), energy_book_gap_pct=round(100 * (E0 - E - kin - bat - fric) / E0, 3) if constant is None else None)
    if constant: r["eff"] = round(Vd * h / (Vq * constant), 3)
    return r, rec

def study_loop():
    best = None                                                     # two numbers are fitted, so that this simple model uses and lifts as much water as the wave model: the screw of the ram and the water that slips back at each beat
    for lost_grid, v_grid in ((np.arange(0., 5e-4, 1e-4), np.arange(.8, 1.7, .1)), (np.arange(-6e-5, 7e-5, 2e-5), np.arange(-.06, .07, .02))):
        l0, v0 = (0., 0.) if best is None else (best[2], best[1])
        for lost in np.maximum(lost_grid + l0, 0.):
            for v in v_grid + v0:
                r, _ = loop(dict(REAL, lost=lost), constant=1.88, v_close=v, T=20.); gap = abs(r["drive_l_s"] / RAM["drive_l_s"] - 1) + abs(r["delivered_l_s"] / RAM["delivered_l_s"] - 1)
                if best is None or gap < best[0]: best = (gap, v, lost)
    v = best[1]; REAL["lost"] = float(best[2]); chk, _ = loop(REAL, constant=1.88, v_close=v, T=60.); chk = {k: chk[k] for k in ("drive_l_s", "delivered_l_s", "returned_share", "beats_min", "eff")}; ideal, _ = loop(IDEAL, constant=2., v_close=v, T=60., dt=5e-5)
    wave = [dict(v_close=x, eff=round(wave_ram(LEN, D, 2., LIFT, x, wall=.0062, e_mod=3.2e9, f=0., k_in=0., k_waste=1e-3, km=1e-3, t_close=1e-3, t_open=1e-3, n=60)["eff_useful"], 3)) for x in (.2, .5, 1., 1.5)]
    out = dict(checks=dict(solid_column_real_ram=dict(chk, v_close=round(float(v), 2), slips_back_l=round(REAL["lost"] * 1e3, 2)), wave_model_same_ram=dict(eff=RAM["eff"], drive_l_s=RAM["drive_l_s"], delivered_l_s=RAM["delivered_l_s"]), perfect_ram_returned_share=ideal["returned_share"], perfect_ram_exact=round(2. / LIFT, 3), wave_model_without_losses=wave))
    out["real parts, generator"], rec1 = loop(REAL, v_close=v); out["real parts, no generator, lift 3.3 m"], rec2 = loop(REAL, h=3.3, v_close=v, gen=False)
    out["perfect parts, generator"], rec3 = loop(IDEAL, v_close=v, dt=5e-5); out["perfect parts, the generator pumps all waste water back up, 10 minutes"], _ = loop(IDEAL, v_close=v, pump_back=True, T=600., dt=1e-4)
    for k in ("real parts, generator", "real parts, no generator, lift 3.3 m"): s = out[k]["returned_share"]; out[k]["energy_left_pct_after_round"] = [round(100 * s ** n, 1) for n in range(6)]
    e = out["real parts, generator"]["tank_full_wh"]; out["tank"] = dict(m3=TANK, wh=e, worth_cent=round(e / 1000 * 33, 2), seconds_of_100_w_if_perfect=round(e * 36))
    return out

# ---------- A2. the loopholes ----------
def loopholes():
    v, a = 1.5, wave_speed(D, .0062, 3.2e9); m = RHO * PIPE_A * LEN; dp = RHO * a * v; o = {}
    o["water_hammer"] = dict(pressure_bar=round(dp / 1e5, 1), energy_of_the_flow_j=round(m * v * v / 2, 1), energy_in_the_squeezed_water_and_pipe_j=round(dp ** 2 / (2 * RHO * a * a) * PIPE_A * LEN, 1), extra_water_squeezed_in_l=round(dp / (RHO * a * a) * PIPE_A * LEN * 1e3, 2))
    o["rams_in_a_row"] = [round(100 * RAM["eff"] ** n, 1) for n in range(1, 6)]
    h = 10.; p0 = 101325.; z = np.linspace(0, h, 200001); lift = np.trapezoid(RHO * G * p0 / (p0 + RHO * G * z), z); press = p0 * math.log(1 + RHO * G * h / p0)
    o["air_bubbles_1_m3_of_air_10_m_deep"] = dict(work_to_press_it_down_wh=round(press / 3600, 3), work_it_gives_rising_wh=round(lift / 3600, 3), with_compressor_60_and_airlift_32_pct=round(100 * .60 * .32, 1))
    o["atmosphere_m_of_water"] = round(101325 / (RHO * G), 1)
    o["magnets"] = dict(energy_in_1_kg_of_n42_j=round(334e3 / 2 / 7500, 1), seconds_of_100_w=round(334e3 / 2 / 7500 / 100, 2))
    w = 865 * 2 * math.pi / 60; J = .5 * 10 * .25 ** 2; o["flywheel_10_kg_0.5_m_865_rpm"] = dict(joule=round(J * w * w / 2), seconds_of_100_w=round(J * w * w / 2 / 100, 1))
    Q = 20; o["resonance_Q_20"] = dict(energy_stored_in_cycles_of_input=round(Q / (2 * math.pi), 1), out_per_in_at_most=1.0)
    c = 35 / 58.44 * 2 * 1000; T = 288.; salt = 8.314 * T * (2 * (c / 2) * math.log(2)) / 3.6e6
    o["salt"] = dict(best_case_kwh_per_m3_fresh_and_m3_sea=round(salt, 2), heat_to_separate_again_by_evaporation_kwh=round(2.46e6 * 1000 / 3.6e6), share_pct=round(100 * salt / (2.46e6 * 1000 / 3.6e6), 2))
    o["evaporation_11_m"] = dict(heat_j_per_kg=2460000, fall_j_per_kg=round(G * 11), share_pct=round(100 * G * 11 / 2.46e6, 4))
    P = []
    for up, lost, H, src in ((.02, .08, 40., 10.), (.02833, .07167, 30., 10.)): P.append(dict(lift_ft=H, drop_ft=src, patent_formula_pct=round(100 * up * H / (lost * src), 1), usual_formula_pct=round(100 * up * H / ((up + lost) * src)), height_gained_over_height_lost_pct=round(100 * up * (H - src) / (lost * src))))
    o["patents_us_9739268_and_9915179"] = dict(examples=P, a_perfect_ram_in_the_patent_formula_pct={f"lift {r} x drop": round(100 * r / (r - 1)) for r in (1.2, 1.5, 2., 3., 4.)})
    return o

# ---------- A3. the table experiment ----------
HEADS, OUT = [30, 60, 90, 120, 150], [60, 120, 180, 240, 300, 360, 420, 480, 540, 600]      # cm, Manohar et al. 2019, ram of brass valves and 32 mm plastic pipe, parts 26 USD   [MEASURED]
UP = [[3600, 2700, 1200, 700, 100, 0, 0, 0, 0, 0], [5600, 4800, 3800, 2700, 1600, 1000, 400, 200, 0, 0], [7000, 6800, 6000, 4800, 4200, 3100, 2000, 1500, 700, 400], [8000, 7800, 6600, 5200, 4400, 4000, 3280, 2400, 1900, 1800], [8800, 8400, 8200, 5600, 4800, 4400, 4000, 3000, 2400, 2200]]      # mL/min
WASTE = [[11600, 11200, 16400, 10600, 10500, 0, 0, 0, 0, 0], [12800, 12800, 15000, 12600, 12600, 12600, 12400, 12400, 12400, 12400], [13800, 13800, 13600, 13600, 13600, 13400, 13400, 13200, 13200, 13200], [14800, 15200, 12800, 15000, 14800, 14400, 14400, 14400, 14400, 14400], [16000, 16000, 11000, 16400, 16000, 15600, 15200, 15000, 14800, 14400]]
def table_experiment():
    P = [dict(drop_cm=H, lift_cm=h, water_up_pct=round(100 * u / (u + w), 1), energy_pct=round(100 * u * h / ((u + w) * H), 1)) for H, a, b in zip(HEADS, UP, WASTE) for h, u, w in zip(OUT, a, b) if u > 0 and h > H]
    s = next(p for p in P if p["drop_cm"] == 60 and p["lift_cm"] == 120)["water_up_pct"] / 100; hand = []
    for name, d, wall, e in (("garden hose 19 mm", .019, .0025, 30e6), ("PE pipe 25 x 2.3 mm", .0204, .0023, 8e8)):               # stiffness ESTIMATE
        for tc in (.05, .10, .20):
            for v in (.5, .7):
                r = wave_ram(5., d, .6, 1.2, v, wall=wall, e_mod=e, f=.03, k_in=.5, k_waste=1.5, km=1.5, t_close=tc, t_open=tc, T=60.)
                if r: hand.append(dict(pipe=name, close_s=tc, v_close=v, water_up_pct=round(100 * r["delivered_l_s"] / r["drive_l_s"], 1), energy_pct=round(100 * r["eff_useful"], 1), drive_l_min=round(r["drive_l_s"] * 60, 1), beats_min=round(r["beats_min"])))
    return dict(measured_points=len(P), highest_energy_pct=max(p["energy_pct"] for p in P), lowest_energy_pct=min(p["energy_pct"] for p in P), at_60_cm_drop_120_cm_lift=dict(water_up_pct=round(100 * s, 1), energy_pct=round(200 * s, 1)), liters_left_from_10_l_after_round=[round(10 * s ** n, 2) for n in range(5)], ten_liters_at_60_cm_j=round(10 * G * .6), hand_valve_sim=hand, points=P)

# ---------- B1. heat that the house makes anyway ----------
HOURS = 1500                                                       # full-load hours of a heating season: 2,000 h at 75 %, assumption of Frauscher Motors
WHEEL = 100 / (18.9 * G * 2.); HIGH = 100 / (2.10 * G * 9.8)       # lifted water -> DC: low-drop wheel of step 7; ram pressure -> nozzles -> generator
N_TEG = math.ceil(100 / (.9 * 6.99 * (150 / 220.) ** 2)); TEG_EUR = 30.62 * 1.19                                     # modules for 100 W with 150 K between hot and cold side, converter 90 %; 30.62 EUR plus tax from 10 pieces on
STOVE_EUR = round(N_TEG * TEG_EUR + 575, -1)                       # 575 EUR for spreader plates, water blocks, pump, converter, safety valve: ESTIMATE
KIT_EUR = round(699 / 1.0704 * 1.22 + 150, -1)                      # bought kit "60 W", 699 USD without pump, import tax as in economics.py, 150 EUR for pump, hoses, converter: ESTIMATE
_m = json.load(open(V3 + "/innovations/magnet_ram.json"))["parts_eur"]; LOOP_EUR = round(1759 + sum(_m.values()) - _m["inlet_and_screen"] + 1500, -1)      # generator, ram without screen, liquid-piston pump 1,500 EUR ESTIMATE
def heat():
    pulso = 2544.4 / (477.5 * (1184. - 28.)); fluid = 16. / 3600 * RHO * G * 3.7 / 4400.; coffee = 1. * G * .25 / (900 * 360.); r38 = .84      # pulsometer: 477.5 lb of steam per hour and water horsepower at 72 psi; Fluidyne 16,000 L/h, 3.7 m, 4,400 W; coffee maker: 1 L, 0.25 m, 900 W, 6 min, ESTIMATE; ram at 3.7 m of drop from magnet_ram.json
    rows = [("coffee maker, steam bubbles lift the water", coffee, WHEEL, "heat to water: ESTIMATE"), ("pulsometer steam pump, 1876", pulso, HIGH, "MEASURED"), ("small liquid-piston pump, 150 mm", 1.7 / 3600 * RHO * G * 3.0 / 300., WHEEL, "MEASURED, largest flow and largest lift taken together"), ("largest liquid-piston pump, 300 mm, with wheel", fluid, WHEEL, "MEASURED pump, CALC wheel"), ("the same with a ram and the nozzle generator", fluid, r38 * HIGH, "MEASURED pump, SIM ram"),
            ("sound engine, air, lab burner", .019, 1., "MEASURED to electricity"), ("40 cheap Peltier elements in a stove, pumps taken off", 119 / (4250. + 137), 1., "MEASURED to electricity"), ("Stirling engine Gen70, laboratory", 1201 / 4256., 1., "MEASURED by the maker")]
    R = [dict(what=n, heat_to_water_or_electricity_pct=float(f"{100 * e:.3g}"), then_to_dc=round(c, 3), dc_w_from_5_kw=float(f"{5000 * e * c:.3g}"), dc_w_from_10_kw=float(f"{10000 * e * c:.3g}"), kwh_season_5_kw=float(f"{5 * e * c * HOURS:.3g}"), evidence=ev) for n, e, c, ev in rows]
    one = 161.3 * r38 * HIGH; teg = lambda dT: 6.99 * (dT / 220.) ** 2; n = N_TEG; cost = n * TEG_EUR
    pel = 9.26 / 100 / .90; T0, T1 = 373., 432.; boom = 10 * 4200 * ((T1 - T0) - T0 * math.log(T1 / T0))
    return dict(full_load_hours=HOURS, rows=R, liquid_piston_300_mm=dict(heat_w=4400, water_l_s=round(16 / 3.6, 2), lift_m=3.7, water_power_w=round(16. / 3600 * RHO * G * 3.7), efficiency_pct=round(100 * fluid, 2), dc_w_with_wheel=round(161.3 * WHEEL), dc_w_with_ram_and_nozzles=round(one), kwh_season=round(one * HOURS / 1000)),
                module_gm250=dict(w_by_temperature_difference={str(t): round(teg(t), 1) for t in (80, 100, 150, 200, 220)}, efficiency_at_220_pct=5.0, modules_for_100_w_at_150_k=n, modules_eur=round(cost), heat_through_them_w=round(n * 139.8 * 150 / 220.)),
                electricity_from_pellets_eur_kwh=round(pel, 3), steam_10_l_at_5_bar=dict(energy_kj=round(boom / 1000), like_a_car_of_1000_kg_at_km_h=round(math.sqrt(2 * boom / 1000) * 3.6)))
def other_sources():
    tap = 1000 * 4e5 / 1e3 / 3600; dc = tap * HIGH / 1000; q = 160 * 4186 * 20 / 86400.; carnot = 20 / 308.
    return dict(tap_water=dict(wh_per_m3_at_4_bar=round(tap), dc_wh_per_m3=round(dc * 1000), m3_per_kwh=round(1 / dc, 1), eur_per_kwh_water_only=round(2.06 / dc)), warm_waste_water_4_people=dict(heat_w=round(q), carnot_pct=round(100 * carnot, 1), dc_w_at_15_pct_of_carnot=round(q * carnot * .15, 1)), neighbour_1_m3_from_11_m=dict(dc_wh=round(100 / (2.2 * 3.6), 1), cent=round(100 / (2.2 * 3.6) / 1000 * 33, 2)), sun_heats_the_liquid_piston_pump=dict(pct=round(100 * .5 * .037 * WHEEL, 2), solar_module_pct=20))

# ---------- B3. what is a winter kWh worth? ----------
@njit(cache=False)
def _island(pv, g, load, cap, etab):
    """Constant load, battery of cap Wh of which 90 % are used. Returns the share of the energy that is missing."""
    e = .5 * cap; lo = .1 * cap; miss = 0.
    for h in range(len(pv)):
        d = pv[h] + g[h] - load
        if d >= 0: e = min(e + d * etab, cap)
        else:
            give = min(-d, (e - lo) * etab); e -= give / etab; miss += -d - give
    return miss / (load * len(pv))
def winter():
    from house_gain import W, A, F, gain, ON
    os.chdir(HERE); N, S = A.N, A.S; cold = np.stack([np.repeat(np.nan_to_num(A.Z[s + "_tday"].astype(float), nan=5.) < 8., 24)[:N] for s in S], 1); hour = np.arange(N) % 24; stove = cold & ((hour >= 14) & (hour < 23))[:, None]; h_a = stove.mean() * 8766
    Z0 = np.zeros(N); WIN = [10, 11, 0, 1]; b4 = [W.case(4, Z0, s) for s in S]; R = {}
    def add(name, res, eur): y = float(np.mean([F(r) - F(b) for r, b in zip(res, b4)])); w = float(np.mean([r[0][WIN].sum() - b[0][WIN].sum() for r, b in zip(res, b4)])); R[name] = dict(house_gains_kwh=round(y), of_it_november_to_february=round(w), eur=eur, eur_per_yearly_kwh=round(eur / y, 1), eur_per_winter_kwh=round(eur / w, 1))
    add("4 more solar modules", [W.case(8, Z0, s) for s in S], 760); add("wheel in the stream, 100 W", [W.case(4, np.maximum(100 * A.TRACK - A.AUX, 0) * ON[:, k], s) for k, s in enumerate(S)], 2205)
    for name, w, eur in (("35 thermoelectric modules in the stove, 100 W", 100., STOVE_EUR), ("bought thermoelectric kit, 60 W as advertised", 60., KIT_EUR), ("closed water loop: stove, liquid-piston pump, ram, generator, 67 W", 67., LOOP_EUR)): add(name, [W.case(4, w * stove[:, k], s) for k, s in enumerate(S)], eur); y = R[name]["house_gains_kwh"]; R[name].update(saves_eur_a_year_after_fuel=round(y * (.33 - 9.26 / 90)))
    pv = 440. * A.pv(70., 0.)[:N]; load = 1.06 * 100 + 15; caps, mods = [2.5, 5, 7.5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100], list(range(1, 37)); isl = {}
    for name, g in (("sun and battery only", np.zeros((N, len(S)))), ("with 100 W from the stove while it burns", 100. * stove), ("with 67 W from the closed water loop on the stove", 67. * stove), ("with 100 W from the wheel in the stream", np.maximum(100 * A.TRACK - A.AUX, 0) * ON)):
        M = np.array([[np.mean([_island(pv[:, k] * n, g[:, k], load, 1000. * c, A.ETA_B) for k in range(len(S))]) for c in caps] for n in mods]); q = {}
        for lim in (.05, .01, .002):
            c = min((190 * n + 410 * cp, n, cp) for i, n in enumerate(mods) for j, cp in enumerate(caps) if M[i, j] <= lim); q[f"{100 * (1 - lim):g} % covered"] = dict(eur=round(c[0]), modules=c[1], battery_kwh=c[2])
        isl[name] = q
    worth = {k: {c: isl["sun and battery only"][c]["eur"] - v[c]["eur"] for c in v} for k, v in isl.items() if k != "sun and battery only"}
    return dict(stove_hours_a_year=round(h_a), with_mains=R, without_mains_100_w_day_and_night=isl, without_mains_the_source_may_cost_eur=worth, prices_eur=dict(solar_module=190, battery_kwh=410))

def draw(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(13, 5.8), dpi=130); f.text(.025, .94, "A loop without a source stops. With stove heat it could run, but the water is the detour", fontsize=16, weight="bold"); f.text(.025, .885, "Simulation, and efficiencies measured by others. Nothing was built", fontsize=11.5, color=C.MUT)
    a = f.add_axes([.055, .13, .36, .64]); L = d["loop"]; x = range(6); a.set_title("Energy left in the tank after each round", loc="left", fontsize=12.5, color=C.INK, pad=14)
    for y, c, t in (([100] * 6, C.GRAY, "perfect parts, nothing for the battery"), (L["real parts, no generator, lift 3.3 m"]["energy_left_pct_after_round"], C.BLUE, "real ram that only lifts its water back"), (L["real parts, generator"]["energy_left_pct_after_round"], C.ORANGE, "real ram, and a generator takes its share")): a.plot(x, y, color=c, lw=2.4, marker="o", ms=7, mec="white", label=t)
    a.legend(frameon=False, loc="upper right", labelcolor=C.INK, fontsize=11, bbox_to_anchor=(1.0, .84), handlelength=1.4)
    a.set(xlim=(-.1, 5.2), ylim=(0, 114), xlabel="rounds", ylabel="percent"); a.set_yticks([0, 25, 50, 75, 100])
    b = f.add_axes([.655, .13, .325, .64]); K = [(1, "Steam pump of 1876", C.ORANGE), (3, "Liquid-piston pump and wheel", C.ORANGE), (4, "Liquid-piston pump, ram, nozzles", C.ORANGE), (5, "Sound engine, no water", C.BLUE), (6, "Peltier elements, no water", C.BLUE), (7, "Stirling engine, no water", C.BLUE)]; b.set_xscale("log"); b.set_title("Electricity from 5 kW of stove heat", loc="left", fontsize=12.5, color=C.INK, pad=14)
    for i, (k, n, c) in enumerate(K): w = d["heat"]["rows"][k]["dc_w_from_5_kw"]; b.plot([5, w], [-i, -i], color=C.GRID, lw=2, zorder=1); b.scatter(w, -i, s=95, color=c, edgecolor="white", linewidth=1.5, zorder=4); b.text(w * 1.25, -i, f"{float(f'{w:.2g}'):,.0f} W", va="center")
    b.minorticks_off(); b.set_yticks([-i for i in range(len(K))], [k[1] for k in K], color=C.INK); b.set(xlim=(5, 5000), ylim=(-5.6, .6), xlabel="watts, each step to the right is ten times more"); b.set_xticks([10, 100, 1000], ["10", "100", "1,000"]); h = [plt.Line2D([], [], marker="o", ls="", ms=8, color=c, label=t) for c, t in ((C.ORANGE, "water goes in a circle"), (C.BLUE, "heat to electricity directly"))]; b.legend(handles=h, loc="lower right", frameon=False, labelcolor=C.INK, fontsize=10.5, bbox_to_anchor=(1.04, .80))
    for q, g in ((a, "y"), (b, "x")):
        for k in ("top", "right", "left"): q.spines[k].set_visible(False)
        q.spines["bottom"].set_color("#b8bec6"); q.grid(axis=g, color=C.GRID, lw=1); q.set_axisbelow(True); q.tick_params(length=0)
    f.savefig(HERE + "/closed_loop.png"); plt.close(f)

if __name__ == "__main__":
    d = dict(evidence="[SIM] loop and house, [CALC] the rest; prices partly ESTIMATE; nothing was built", loop=study_loop(), loopholes=loopholes(), table_experiment=table_experiment(), heat=heat(), other_sources=other_sources(), winter=winter())
    json.dump(d, open(HERE + "/closed_loop.json", "w"), indent=1); draw(d)
    for k in d: print("\n==", k, "\n", json.dumps({a: b for a, b in d[k].items() if a != "points"} if isinstance(d[k], dict) else d[k], indent=1)[:9000])
