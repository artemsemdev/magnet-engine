"""Main winding "anker60" of the MG-40 generator (24 turns x 10 strands) on a solar input with 60 V absolute maximum: open voltage, load table, fit of the wires.   [CALC] and [SIM], no physical test
The load table uses the generator model of system_sim.py. DC power is measured at the output of the rectifier.
Run from the project root: .venv/bin/python -B 05-Simulations/winding_anker60.py      Output: 05-Simulations/winding_anker60.json"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import system_sim as S
ST, HY, LIM = S.P["stator"], S.P["hydro"], S.P["limits"]; NAME = ST["main_winding"]; W = S.P["derived"]["windings"][NAME]; CAD = json.load(open(os.path.join(HERE, "../07-CAD/cad_local_params.json")))
S.use_winding(NAME); S.VD = .85; DD = 1.0          # V per diode of a silicon bridge module under load, ESTIMATE as in stream_map.py; V for two diodes at almost no current
RUN, HEAD, VMAX, VLIM = .65, HY["net_head_m"], LIM["main_winding_input_absolute_max_V"], LIM["main_winding_open_voltage_max_V"]      # runner efficiency ESTIMATE
# worst case (audit pass 4, K-03): strongest magnets of the grade, -10 C, distance of the discs 0.3 mm too small, no diode drop
sys.path[:0] = [os.path.join(HERE, "../03-Engineering"), os.path.join(HERE, "../04-Calculations")]
import make_params as MP
from afpm_core import build
MG = S.P["magnets"]; ke = lambda add: build(MP.geom(turns=W["turns"], strands=W["strands"], clear=MG["magnet_to_stator_gap"] + add / 2), fast=True).ke_ph_pk
nom = lambda rpm: 2 ** .5 * W["line_emf_rms_V_per_krpm"] * rpm / 1000; PARTS = dict(Br=MG["Br_max_T"] / MG["Br_T"], cold=float(S.BR_T(-10.)), spacing=ke(-.3) / ke(0.)); worst = lambda rpm: nom(rpm) * PARTS["Br"] * PARTS["cold"] * PARTS["spacing"]
def load(p, rpm=HY["design_rpm"], Ta=25.):
    Tc, Tm = 45., 35.
    for _ in range(60):
        g, pmax = S.gen_for_p(rpm, p, Tc, Tm)
        if g is None: return dict(dc_W=p, reachable=False, dc_max_W=round(pmax))
        pe, pb, pw = float(S.p_eddy(rpm)), float(S.TB(rpm) * S.W(rpm)), float(S.p_wind(rpm)); T = S.thermal(g["p_cu"], pe, pb + pw, rpm, Ta)
        if abs(T[0] - Tc) < .01: break
        Tc, Tm = T[0], T[1]
    pin = g["p_dc"] + g["p_diode"] + g["p_cu"] + pe + pb + pw
    return dict(dc_W=p, reachable=True, dc_V=round(g["v"], 1), dc_A=round(g["i"], 2), phase_A_rms=round(g["irms"], 2), coil_C_at_25=round(Tc), torque_Nm=round(pin / float(S.W(rpm)), 2), shaft_W=round(pin), shaft_to_dc=round(p / pin, 2), water_L_s=round(pin / RUN / 9.81 / HEAD, 2))
def fit():
    """Do the wires fit: winding window, slot of the inner lead, wire channel, cable shaft."""
    d, n = ST["wire_d_insulated"], W["strands"]; r0, r1, gw = CAD["stator"]["lead_groove"]["value"]; c0, c1, cz = CAD["stator"]["channel"]["value"]; bundle = d * math.sqrt(n / .68)
    # wire channel: coils 1 to 12 stand every 30 deg (A B C repeated), the cable shaft at 128 deg. Each phase starts at the coil next to the shaft and runs once around
    exit_, busy = 120 + CAD["stator"]["conduit_offset_deg"]["value"], [0] * 360
    def run(a, b):
        for k in range(int(round(b - a))): busy[int(a + k) % 360] += 1
    for start in (180, 120, 150):                                    # A3 (coil 7), B2 (coil 5), C2 (coil 6)
        run(min(start, exit_), max(start, exit_)); run(start, start + 270)
    run(30, 90); run(60, exit_)                                      # star point: joins the ends at 90, 30, 60 deg, then the test wire
    per_layer = int((c1 - c0) // bundle); cap = per_layer * int(cz // bundle)
    return dict(wires=W["wires_in_window"], fill=W["insulated_fill"], fill_limit=ST["fill_factor"], window_ok=W["insulated_fill"] <= ST["fill_factor"], lead_slot_mm=gw, strands_side_by_side_mm=round(n * d, 2), lead_slot_ok=n * d + .3 <= gw,
                bundle_diameter_mm=round(bundle, 2), channel_bundles_max=max(busy), channel_capacity=cap, channel_ok=max(busy) <= cap, cable_shaft_mm=CAD["stator"]["conduit_d"]["value"], three_sleeved_leads_need_mm=round(2.155 * (bundle + .6), 1), cable_shaft_ok=2.155 * (bundle + .6) < CAD["stator"]["conduit_d"]["value"] - 1)
def terminal(w):
    """Phase resistance as it is measured: four coils plus their links and leads."""
    r_link = (CAD["stator"]["channel"]["value"][0] + CAD["stator"]["channel"]["value"][1]) / 2e3; extra = 3 * math.pi / 2 * r_link + .4                      # m: three links of 90 deg, inner leads, ways to cable shaft and star point (0.4 m ESTIMATE)
    q = extra / (4 * w["turns"] * S.D["coil"]["mean_turn_length"] / 1e3); return dict(coils_only_ohm=w["phase_resistance_20C_ohm"], links_and_leads_m=round(extra, 2), expected_ohm=round(w["phase_resistance_20C_ohm"] * (1 + q), 3))
def main():
    at_n = lambda v, r: v * r / LIM["max_runaway_rpm"] - DD             # DC reading at a lower test speed; the diode drop does not scale
    drop = lambda v: HEAD * (v / worst(HY["runaway_rpm"])) ** 2; HL, NL = LIM["max_static_drop_m"], LIM["max_runaway_rpm"]; assert HL <= drop(57.); cold = lambda v: v * PARTS["cold"]
    out = dict(evidence="[CALC] and [SIM]; no physical test", winding=dict(name=NAME, **W), open_voltage_V=dict(rectified_no_load={f"{r} rpm, {T} C": round(nom(r) * float(S.BR_T(float(T))) - DD, 1) for r, T in ((796, 40), (1730, 5), (1750, 20), (1750, -10), (NL, -10))}, line_peak_20C={f"{r} rpm": round(nom(r), 1) for r in (1730, 1750, NL)}, worst_case_no_diode_drop={f"{r} rpm": round(worst(r), 1) for r in (796, 1000, 1730, 1750, NL)}, worst_case_factors={a: round(b, 4) for a, b in PARTS.items()}, machine_that_just_passes_the_test_at_minus10C=round(cold(VLIM), 1)),
               limit=dict(input_absolute_max_V=VMAX, static_drop_for_57V_worst_case_m=round(drop(57.), 1), static_drop_for_60V_worst_case_m=round(drop(60.), 1), static_drop_limit_m=HL, runaway_rpm_at_that_drop=NL, rule="the static drop counts: water surface at the intake to the nozzle, no flow. Runaway speed at most 1,730 rpm x sqrt(static drop / 10 m), jet speed at the pitch circle. The magnet cage sets the limit of 11 m, the voltage would allow a little more: free_running.json", open_voltage_target_V=LIM["main_winding_open_voltage_target_V"], open_voltage_never_above_V=VLIM, at_rpm="free-running speed of the site", same_limit_at_1000rpm_V=round(at_n(VLIM, 1000), 1), scaling=f"(measured DC voltage + {DD:.0f}) x free-running speed / measured speed"),
               stage_C={str(r): dict(phase_V=round(W["phase_emf_rms_V_per_krpm"] * r / 1000, 2), line_V=round(W["line_emf_rms_V_per_krpm"] * r / 1000, 2), dc_open_V=round(nom(r) - DD, 1), dc_open_limit_V=round(at_n(VLIM, r), 1)) for r in (100, 300, 500, 800, 1000)},
               phase_resistance_20C={n: terminal(w) for n, w in S.P["derived"]["windings"].items()}, load_796rpm=[load(p) for p in (40, 60, 80, 100, 120)], load_note="resistance of the coils only; links and leads lower the voltage by about 0.1 V; runner efficiency 65 % and net head 10 m; bearing drag, film coefficients and runner efficiency are ESTIMATES", fit=fit())
    json.dump(out, open(os.path.join(HERE, "winding_anker60.json"), "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
