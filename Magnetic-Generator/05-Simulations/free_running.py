"""The generator without load for days (battery full during a power cut): rotor temperature, strength of the magnet cage, highest drop, winding for other drops, voltage trim by washers.   [CALC] and [SIM], no physical test
No current flows. Heat comes only from eddy currents in the winding, bearings and air drag. Film coefficients, bearing drag, runner efficiency and glue strength are ESTIMATES.
STATIC DROP = height from the water surface at the intake to the nozzle, no flow. It sets the runaway speed, because the pipe loss disappears when valves are closed or small nozzles are fitted (audit pass 4, K-01).
Run from the project root after make_params.py, mechanics.py, winding_anker60.py and stream_map.py: .venv/bin/python -B 05-Simulations/free_running.py      Output: 05-Simulations/free_running.json"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.join(HERE, "../03-Engineering"), os.path.join(HERE, "../04-Calculations")]
import system_sim as S, make_params as MP, water_inlet as WI
from afpm_core import build
P, ME, M, HY, LIM = S.P, S.ME, S.P["magnets"], S.P["hydro"], S.P["limits"]; MAT = json.load(open(os.path.join(HERE, "../04-Calculations/materials/allowables.json"))); CAGE = ME["printed_cage"]; W = S.W
WA = json.load(open(os.path.join(HERE, "winding_anker60.json"))); WND = P["derived"]["windings"][P["stator"]["main_winding"]]; N0, H0, NRUN = HY["design_rpm"], HY["net_head_m"], HY["runaway_rpm"]; WORST = math.prod(WA["open_voltage_V"]["worst_case_factors"].values())
runaway = lambda drop: NRUN * math.sqrt(drop / H0); drop_of = lambda n: H0 * (n / NRUN) ** 2                          # upper bound: jet speed at the pitch circle

S.VD = .85; DD = 1.0                                                                                                # V per diode of a silicon bridge module under load, ESTIMATE as in stream_map.py; V for two diodes at almost no current

# ---- creep strength of printed ASA and PC for any time and temperature: the ABS pipe equation used in 04-Calculations/materials/derive_allowables.py, shifted by the difference of the glass temperature
rupture = lambda hours, T: 10 ** ((math.log10(hours) + 154.8961 - 55180.34 / (T + 273.15)) / (98.73749 - 35935.57 / (T + 273.15)))
creep = lambda mat, hours, T: MAT[mat]["uts_xy_MPa"] * .7 * rupture(hours, T + dict(ASA=3, PC=-12)[mat]) / rupture(.03, 23) / 2          # print factor 0.7, safety factor 2
for m_ in ("ASA", "PC"): assert all(abs(creep(m_, 8760, T) - MAT[m_][f"allow_creep_xy_{T}C_MPa"]) < .03 for T in (40, 60)), m_

# ---- rotor temperature without load
def rotor(rpm, Ta, film=1.0):
    drag = ME["windage_W"]["1750"] * (rpm / 1750) ** 2.5; Tc, Tm, _ = S.thermal(0., float(S.p_eddy(rpm)), float(S.TB(rpm) * W(rpm)) + drag, rpm, Ta, film); return float(Tc), float(Tm)
stress = lambda rpm: CAGE["fe2d_peak_MPa"]["1750"] * (rpm / 1750) ** 2                                               # no glue: the cage carries the magnets alone
def case(rpm, Ta, film):
    Tc, Tm = rotor(rpm, Ta, film); s = stress(rpm); t = 8760.
    while creep("ASA", t, Tm) < s and t > 1: t /= 1.05
    return dict(rpm=rpm, ambient_C=Ta, film=film, coil_C=round(Tc), rotor_C=round(Tm), cage_stress_without_glue_MPa=round(s, 2), ASA_limit_7_days_MPa=round(creep("ASA", 168, Tm), 2), ASA_limit_1_year_MPa=round(creep("ASA", 8760, Tm), 2), PC_limit_1_year_MPa=round(creep("PC", 8760, Tm), 2), ASA_allowed_without_glue="one year or more" if t >= 8760 else f"{t / 24:.0f} days")
def highest(mat, Ta=35., burst=1.25):                                                                                # bare cage for one year at 35 C air, and burst speed at least 1.25 x runaway speed
    n = 1200.
    while stress(n + 1) <= creep(mat, 8760, rotor(n + 1, Ta)[1]) and (n + 1) * burst <= LIM["burst_design_rpm"]: n += 1
    return dict(speed_rpm=round(n), static_drop_m=round(drop_of(n), 1), rotor_C=round(rotor(n, Ta)[1]), cage_stress_MPa=round(stress(n), 2), set_by="cage" if n * burst + burst < LIM["burst_design_rpm"] else "burst speed 2,500 rpm = 1.25 x runaway speed")

# ---- site: drop, pipe, nozzles -> water, power
def net(static, d, n_open=2, bore=51.4, length=25.):                                                                 # head at the nozzle while water runs
    h = static
    for _ in range(300):
        q = WI.flow(d, h, n_open); branch = sum(WI.loss(q / n_open, b, k) for _, s, b, k in WI.NEW if s == .5); h = .5 * h + .5 * (static - WI.pipe(q, bore, length) - WI.loss(q, bore, 2.3) - branch)
    return h, q
def dc_from_shaft(shaft, rpm, t, s, Ta=25.):
    S.VAR.update(k=t / 38, r=t / 38 * 7 / s); lo, hi, r = 1., 200., None
    def run(p):
        Tc, Tm = 45., 35.
        for _ in range(60):
            g, _m = S.gen_for_p(rpm, p, Tc, Tm)
            if g is None: return None
            pe, o = float(S.p_eddy(rpm)), float(S.TB(rpm) * W(rpm) + S.p_wind(rpm)); T = S.thermal(g["p_cu"], pe, o, rpm, Ta); Tc, Tm = T[0], T[1]
            if Tc > 200: return None
        return g, Tc, g["p_dc"] + g["p_diode"] + g["p_cu"] + pe + o
    for _ in range(40):
        p = (lo + hi) / 2; q = run(p); lo, hi = (p, hi) if q and q[2] < shaft else (lo, p); r = q or r
    q = run(lo); return lo, q[0]["v"], q[1]
def site(static, t, s, d, bore, name, n_open=2):
    h, q = net(static, d, n_open, bore); shaft = WI.RUN * 9.81 * h * q; rpm = N0 * math.sqrt(h / H0); p, v, Tc = dc_from_shaft(shaft, rpm, t, s)
    return dict(static_drop_m=static, pipe_25m=name, nozzles=f"{n_open} x {d:g} mm", buckets="wide" if 30 / d < 3.2 else "standard", net_head_m=round(h, 1), water_L_s=round(q, 2), working_rpm=round(rpm), shaft_W=round(shaft), dc_W=round(p), dc_V=round(v, 1), coil_C_at_25=round(Tc))
SMALL = {float(r["static_drop_m"]): (r["turns"], r["strands"]) for r in json.load(open(os.path.join(HERE, "stream_map.json")))["sites"] if r["static_drop_m"] < 10}      # one source for the windings of small drops
def winding_row(H):
    t, s = SMALL[H] if H in SMALL else (24, 10) if H <= 11 else (math.floor(24 * math.sqrt(WA["limit"]["static_drop_for_57V_worst_case_m"] / H)), 10); w = build(MP.geom(turns=t, strands=s), fast=True); n = runaway(H)        # the lead slot takes 10 strands side by side
    vp = 3 ** .5 * w.ke_ph_pk * W(n); r = site(H, t, s, HY["nozzle_fitted"], 51.4, "63 mm"); lead = s * P["stator"]["wire_d_insulated"] + .3 <= 6.3
    return dict(static_drop_m=H, turns=t, strands=s, wires=t * s, fill=round(w.coil["fill_actual"], 3), lead_slot_ok=lead, phase_resistance_20C_ohm=round(w.R20, 4), runaway_rpm=round(n), open_dc_V_at_runaway_20C=round(vp - DD, 1), worst_open_V=round(vp * WORST, 1), working_rpm=r["working_rpm"], water_L_s=r["water_L_s"], dc_W=r["dc_W"], dc_V=r["dc_V"], coil_C_at_25=r["coil_C_at_25"], cages="ASA or PC" if H <= LIM["max_static_drop_m"] else "PC")

# ---- trim: more washers on the spacer sleeves = larger distance of the discs = less voltage
def trim():                                                                                                          # at the free-running speed of 11 m static drop; peak voltage before the diodes, as in test J5
    NL = LIM["max_runaway_rpm"]; sq = NL * math.pi / 30 * 3 ** .5; v = lambda add: build(MP.geom(turns=WND["turns"], strands=WND["strands"], clear=M["magnet_to_stator_gap"] + add / 2), fast=True).ke_ph_pk * sq
    v0 = v(0.); r, sp = P["rotor"], P["rotor"]["disc_spacing"]; room = (-(sp / 2 + r["disc_thickness"]) - r["spacer_bolt_washer_t"] + 45.0) - (sp / 2 + r["disc_thickness"] + 1.0 + 5.0)
    return dict(volts_per_0p1mm_washers=round((v(.6) - v0) / 6, 2), percent_per_0p1mm=round((v(.6) / v0 - 1) / 6 * 100, 2), peak_V_at_1815rpm_20C={f"+{a:.1f} mm": round(v(a), 1) for a in (0., .2, .4, .6)}, most_added_mm=.6, thread_left_over_the_nut_mm=round(room - .6, 1),
                note="add the same washers to all six stacks; the running gap above the stator grows by the same amount, so take the same amount out of the 12 x 18 shim ring under the upper collar")

def main():
    asa, pc = highest("ASA"), highest("PC"); HL, NL = LIM["max_static_drop_m"], LIM["max_runaway_rpm"]; assert HL <= asa["static_drop_m"] and HL <= WA["limit"]["static_drop_for_57V_worst_case_m"] and 0 <= NL - runaway(HL) < 3
    Fc = M["mass_g"] / 1e3 * W(NL) ** 2 * M["center_radius"] / 1e3; tau = Fc / (math.pi / 4 * M["diameter"] ** 2); P50, P63 = 40.8, 51.4
    out = dict(evidence="[CALC] and [SIM]; no physical test", free_running=[case(n, Ta, f) for n in (1730, NL) for Ta, f in ((25., 1.0), (35., 1.0), (35., .6))], film_note="film 0.6 = heat transfer 40 % worse than assumed, the bad end of the ESTIMATE",
        glue=dict(centrifugal_force_per_magnet_N=round(Fc, 1), shear_in_the_glue_MPa=round(tau, 3), test_load_for_one_joint_kg=40, test_load_over_real_load=round(40 * 9.81 / Fc, 1), cage_stress_with_sound_glue_MPa=round(CAGE["fe2d_peak_magnets_bonded_MPa"]["1750"] * (NL / 1750) ** 2, 2), note="the magnets are glued to the steel disc with epoxy (assembly guide, step 2). Strength of the joint is not known: make one test joint"),
        highest_static_drop=dict(ASA_cage=asa, PC_cage=pc, voltage_57V_worst_case_m=WA["limit"]["static_drop_for_57V_worst_case_m"], voltage_60V_worst_case_m=WA["limit"]["static_drop_for_60V_worst_case_m"], rule_m=HL, runaway_rpm_at_rule=NL, margin_to_burst_speed=round(LIM["burst_design_rpm"] / NL, 2), window_drop_test_over_magnet_energy=round(11 / (ME["containment"]["magnet_energy_J"]["1750"] * (NL / 1750) ** 2), 1), criterion="magnet cage alone, no help from the glue, one year without load at 35 C air, safety factor 2; burst speed at least 1.25 x runaway speed"),
        sites=[site(*a) for a in ((11.0, 24, 10, 9.2, P50, "50 mm"), (11.0, 24, 10, 10.5, P50, "50 mm"), (11.0, 24, 10, 6.5, P63, "63 mm"), (11.0, 24, 10, 7.9, P63, "63 mm"), (11.0, 24, 10, 9.2, P63, "63 mm"), (11.0, 24, 10, 10.5, P63, "63 mm"), (11.0, 24, 10, 10.5, P63, "63 mm", 1), (11.0, 24, 10, 9.2, P63, "63 mm", 1), (11.0, 24, 10, 4.6, P63, "63 mm"))],
        winding_per_drop=[winding_row(h) for h in (4., 5., 6., 8., 10., 11., 12., 13.)], winding_rule="below 10 m: windings of stream_map.json (worst case 57 V); 10 to 11 m: 24 x 10, the winding of the drawings; above: turns = 24 x sqrt(11.7 m / static drop), rounded down; about 240 wires per coil, at most 10 strands. Table for two 10.5 mm nozzles, wide buckets and 25 m of 63 mm pipe", trim_by_washers=trim())
    json.dump(out, open(os.path.join(HERE, "free_running.json"), "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
