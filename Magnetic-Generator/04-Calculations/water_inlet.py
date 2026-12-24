"""Water side of the hydro drive: nozzle size for a given flow, does the bucket take the jet, head lost in the fittings.   [CALC], no physical test
Answers audit pass 3, finding C-08, and the question which nozzle 2.35 L/s needs at 10 m.
Loss factors K and the bores of the bought fittings are ESTIMATES (textbook order of size) until the parts are measured.
Run from the project root: .venv/bin/python -B 04-Calculations/water_inlet.py      Output: 04-Calculations/water_inlet.json"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda p: json.load(open(os.path.join(HERE, "..", p)))
P = J("03-Engineering/design_params.json")["hydro"]; L = J("07-CAD/cad_local_params.json")["hydro"]
G, NU, CV, RUN = 9.81, 1.3e-6, .97, .65                                   # water 10 C; nozzle velocity coefficient; runner efficiency ESTIMATE
DROP = J("03-Engineering/design_params.json")["limits"]["max_static_drop_m"]                      # static drop, water surface at the intake to the nozzle
N, HEAD, D = P["nozzles"], P["net_head_m"], P["runner_pitch_diameter"]; RULE_B, RULE_D = 3.2, 10.0        # rules of thumb: bucket width and pitch circle in jet diameters, two nozzles
STD = (P["bucket_width"], L["bucket_depth"]["value"], L["notch_w"]["value"]); WIDE = tuple(L[k]["value"] for k in ("wide_bucket_width", "wide_bucket_depth", "wide_notch_w"))
jet = lambda h=HEAD: CV * math.sqrt(2 * G * h); flow = lambda d, h=HEAD, n=N: n * math.pi / 4 * (d / 1e3) ** 2 * jet(h) * 1e3; size = lambda q, h=HEAD, n=N: 1e3 * math.sqrt(4 * q / 1e3 / n / math.pi / jet(h))
area = lambda bore: math.pi / 4 * (bore / 1e3) ** 2
def loss(q, bore, K): return K * (q / 1e3 / area(bore)) ** 2 / 2 / G
def pipe(q, bore=40.8, length=25.0):                                      # smooth plastic pipe, Blasius, plus 10 % for joints and age (ESTIMATE)
    v = q / 1e3 / area(bore); return 1.1 * .316 / (v * bore / 1e3 / NU) ** .25 * length / (bore / 1e3) * v * v / 2 / G
#      part, share of the flow, bore mm, K
OLD = [("one 1/2 in tee and nipple for the whole flow", 1.0, 15.0, 2.0)]                          # reproduces the 5.8 m of the audit
NEW = [("intake screen and entry", 1.0, 40.8, 1.0), ("tee 50 mm x 1 1/2 in, into the branch", 1.0, 40.8, 1.3), ("reducer 1 1/2 in to 1 in", .5, 25.0, .3), ("ball valve 1 in, full bore", .5, 25.0, .1), ("hose tail 1 in", .5, 20.0, .3),
       ("hose 25 mm, 0.6 m, one bend", .5, 25.0, 1.0), ("hose tail 3/4 in", .5, 19.0, .4), ("printed nozzle body", .5, 16.6, .15), ("entry of the nozzle insert", .5, 14.5, .15)]
fittings = lambda q, parts: sum(loss(q * s, b, k) for _, s, b, k in parts)
def bucket(d, b): return dict(width_over_jet=round(b[0] / d, 2), width_ok=b[0] >= RULE_B * d, depth_over_jet=round(b[1] / d, 2), notch_over_jet=round(b[2] / d, 2))
def main():
    q1 = 2.35; tab = []
    for d in P["nozzle_diameters"]:
        q = flow(d); tab.append(dict(nozzle_mm=d, flow_L_s=round(q, 2), hydraulic_W=round(q * G * HEAD), shaft_W_at_65pct=round(q * G * HEAD * RUN), pitch_circle_over_jet=round(D / d, 1), pitch_circle_ok=D >= RULE_D * d, standard_bucket_30mm=bucket(d, STD), wide_bucket_34mm=bucket(d, WIDE),
                                     speed_in_insert_bore_mps=round(q / 2e3 / area(14.5), 1), pipe_loss_25m_m=round(pipe(q), 2), fittings_loss_m=round(fittings(q, NEW), 2), gross_drop_for_10m_net_m=round(HEAD + pipe(q) + fittings(q, NEW), 1), drop_allowed=HEAD + pipe(q) + fittings(q, NEW) <= DROP))
    o = dict(evidence="[CALC]; loss factors, fitting bores and runner efficiency are ESTIMATES", note=f"table for 10 m of NET head and 25 m of 50 mm pipe. The machine allows {DROP:g} m of STATIC drop; what it really gives there, also with 63 mm pipe: 05-Simulations/free_running.json", net_head_m=HEAD, nozzles=N, jet_speed_mps=round(jet(), 2),
             rules=["bucket width 3.2 x jet with two nozzles, pitch circle at least 10 x jet: lecture slides, https://www.slideshare.net/ukasha1/pelton-turbine-1 (accessed 2026-12-24)", "another text asks for a width of 4 to 5 x the jet: https://archive.nptel.ac.in/content/storage2/courses/112104117/chapter_7/7_5.html (accessed 2026-12-24)"],
             nozzle_for_2p35_L_s=dict(two_nozzles_mm=round(size(q1), 2), chosen_mm=10.5), largest_jet_by_the_width_rule=dict(standard_bucket_mm=round(STD[0] / RULE_B, 1), flow_L_s=round(flow(STD[0] / RULE_B), 2), wide_bucket_mm=round(WIDE[0] / RULE_B, 1)), nozzles_table=tab,
             fittings_check=[dict(flow_L_s=q, old_half_inch_loss_m=round(fittings(q, OLD), 1), new_loss_m=round(fittings(q, NEW), 2)) for q in (.9, 1.33, q1)],
             motorized_valve_extra_loss_m=dict(note="one more valve per branch, 2 x 10.5 mm nozzles at 11 m static drop, 2.21 L/s in total; bore not stated by the maker, loss factor 1 is an ESTIMATE", **{f"bore_{b}_mm": round(loss(2.21 / 2, b, 1.0), 2) for b in (15, 20, 25)}), new_fittings_at_2p35_L_s={n: round(loss(q1 * s, b, k), 2) for n, s, b, k in NEW})
    json.dump(o, open(os.path.join(HERE, "water_inlet.json"), "w"), indent=1); print(json.dumps(o, indent=1))
if __name__ == "__main__": main()
