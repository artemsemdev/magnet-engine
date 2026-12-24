"""Single source of truth: writes design_params.json. Chief engineer only.
INPUT values are design decisions. DERIVED values are computed here from the core model [CALC].
Coordinates: z = shaft axis (vertical in use), z = 0 at the stator mid plane, +z up (electronics), -z down (drive module)."""
import os, sys, json, math
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../04-Calculations"))
from afpm_core import Geom, build, coil_data, hole_width, dc_operating_point

P = dict(
  meta=dict(name="MG-40 modular axial-flux generator", revision="A", date="2026-12-23", units="mm unless stated", evidence="[CALC], no physical test"),
  magnets=dict(article="Maqna SB-25x7-N42-N (drop-in alternative: supermagnete S-25-07-N)", grade="N42", shape="disc", diameter=25.0, thickness=7.0, count_per_rotor=16, count_total=32, Br_T=1.28, Br_max_T=1.32,
               max_temp_C=80, mass_g=25.8, center_radius=78.0, pole_pitch_deg=22.5, polarity="N/S alternating around the ring; opposite poles face each other across the stator (N faces S)",
               magnet_to_stator_gap=2.0, pocket_diameter=25.2, lip_thickness=0.6, lip_inner_diameter=22.5),
  rotor=dict(count=2, disc_material="S235 ready-made disc 200x4 mm, 20 mm hole, drilled at home with a printed jig", disc_od=200.0, disc_thickness=4.0, disc_bore=20.0, disc_spacing=29.0, cage_od=200.0, cage_id=118.0,
             cage_thickness=7.6, cage_material="ASA", cage_note="polycarbonate recommended for long free running, same files; no rim, no press fit on steel: ASA grows about 0.46 mm more than steel at +40 K", cage_screw="M3x14 countersunk", cage_screw_count=8, cage_screw_radius=91.0, cage_screw_phase_deg=11.25,
             spacer_count=6, spacer_pcd=78.0, spacer_bolt="M5x45", spacer_bolt_washer_t=1.0, spacer_sleeve_od=10.0, spacer_sleeve_len=25.0, spacer_shim_mm=[1.0, 1.0, 1.0, 1.0],
             jack_screw="3 x M6 tapped holes in the upper disc", jack_pcd=78.0, centering="metal ring 12 mm bore / 20 mm OD x 4 mm in each disc bore, plus two 4 mm dowel pins per joint, drilled and reamed with the rings in place", balance="balance the complete bolted rotor on its own shaft, limit 120 g.mm", access_holes=2, access_hole_d=8.0, access_hole_pcd=33.7, access_note="reach the two grub screws of the taper bush; present in both discs so that one DXF fits both"),
  stator=dict(coils=12, phases=3, connection="star, 4 coils per phase in series", coil_order="A B C repeated", thickness=11.0, skin=0.6, od=240.0, id=100.0,
              coil_hole_tangential=10.0, coil_hole_radial=20.0, coil_gap=1.0, wire_d_bare=0.5, wire_d_insulated=0.57, strands=7, turns=38, strand_twist_pitch=30.0, strand_note="twist the strands one full turn every 30 mm: untwisted strands can lose 0.9 to 8 W in circulating current", lead_groove="slot through the 0.6 mm carrier floor for the inner coil lead, wide enough for 10 strands side by side (07-CAD/cad_local_params.json)", fill_factor=0.55, wire_class="grade 2, class 180 or better",
              main_winding="anker60", winding_note="turns and strands above are only the 38 x 7 reference from which the simulations scale. WIND THE MACHINE WITH main_winding; its values: derived.windings",
              winding_variants=dict(anker60=dict(turns=24, strands=10, use="charges a solar input of an Anker SOLIX battery (60 V absolute maximum, tracking up to 50 V on the newer model). For sites with 10 to 11 m of static drop (water surface at the intake to the nozzle); other drops: 05-Simulations/free_running.json")),
              clamp_inner_radius=105.0),
  hub=dict(type="chain sprocket 06B-1 Z20 for taper bush 1008, used as a flange hub", article="STW-022709 + taper bush STW-024776", bore=12.0, flange_od=64.6, flange_t=5.3, boss_od=46.0, length=22.3,
           bush="1008-12", bush_od=35.0, bush_length=22.3, bolt_pcd=44.0, bolts=4, bolt="M4x8 button head", tapped_depth=5.3, slip_torque_Nm=29.0,
           placement="between the discs, flange face on the upper side of the lower disc, boss pointing up", note="drill and tap 4 x M4 at home; check from which side the bush enters before drilling"),
  shaft=dict(diameter=12.0, z_top=45.0, z_bottom=-103.0, length=148.0, material="hardened and ground precision shaft, h6"),
  bearings=dict(type="6201-2Z", type_lower_hydro="6201-2RS (wet side)", bore=12.0, od=32.0, width=10.0, z_upper=36.5, z_lower=-36.5, C_N=7280, C0_N=3100, preload="wave washer for a 32 mm bore at the upper bearing, about 30 N"),
  collars=dict(type="DIN 705 A 12", bore=12.0, od=22.0, width=12.0, count=2, shim="DIN 988 12x18x1, one per side", note="collar + shim = 13 mm act as compression spacers between disc and bearing; axial location does not depend on the set screws"),
  housing=dict(od=240.0, inner_radius=106.0, plate_inner_z=26.0, plate_thickness=6.0, bolt_groove_depth=2.5, boss_od=48.0, boss_z=44.5, tie_rods=6, tie_rod="M5", tie_rod_radius=113.0, window_count=6,
               window_sheet="3.0 mm clear polycarbonate, burst guard; drop test at 11 J before running above 300 rpm", feet_height=60.0),
  hydro=dict(runner_pitch_diameter=150.0, buckets=18, bucket_width=30.0, runner_od=186.0, z_runner=-75.0, casing_od=240.0, casing_height=75.0, nozzles=2, nozzle_diameters=[4.6, 6.5, 7.9, 9.2, 10.5], nozzle_fitted=10.5,
             net_head_m=10.0, design_rpm=796.0, runaway_rpm=1730.0, seal="non-contact labyrinth plus slinger; vertical shaft, runner below"),
  electronics_cap=dict(od=240.0, height=62.0),
  limits=dict(rated_rpm=800, max_operating_rpm=1200, runaway_design_rpm=1750, burst_design_rpm=2500, coil_max_C=65, magnet_max_C=60, main_winding_open_voltage_max_V=55.0, main_winding_open_voltage_target_V=[47.0, 53.0], main_winding_open_voltage_note="peak voltage without load at the free-running speed of the site and room temperature = (DC reading + 1 V) x free-running speed / measured speed, test J5", main_winding_input_absolute_max_V=60.0, max_static_drop_m=11.0, max_runaway_rpm=1815, max_operating_rpm_note="with load; without load the wheel runs free up to max_runaway_rpm, a normal state of the Anker version (05-Simulations/free_running.json)"),
)

def geom(p=P, **kw):
    m, r, s = p["magnets"], p["rotor"], p["stator"]
    d = dict(poles=m["count_per_rotor"], coils=s["coils"], r_mean=m["center_radius"], shape="disc", mag_t=m["diameter"], mag_r=m["diameter"], mag_h=m["thickness"], Br=m["Br_T"],
             stator_h=s["thickness"], skin=s["skin"], clear=m["magnet_to_stator_gap"], iron_h=r["disc_thickness"], coil_gap=s["coil_gap"], hole_t=s["coil_hole_tangential"],
             hole_r=s["coil_hole_radial"], wire_d=s["wire_d_bare"], enamel=s["wire_d_insulated"] - s["wire_d_bare"], strands=s["strands"], fill=s["fill_factor"], turns=s["turns"])
    d.update(kw); return Geom(**d)

def main():
    g = geom(); m = build(g); c = m.coil; s = P["stator"]
    sp = P["rotor"]["spacer_sleeve_len"] + sum(P["rotor"]["spacer_shim_mm"])
    assert abs(sp - P["rotor"]["disc_spacing"]) < 1e-9 and abs(P["rotor"]["disc_spacing"] - (2 * P["magnets"]["thickness"] + g.gap_mm)) < 1e-9, "axial stack does not close"
    r_, h_ = P["rotor"], P["housing"]; tip = -(P["rotor"]["disc_spacing"] / 2 + r_["disc_thickness"]) - r_["spacer_bolt_washer_t"] + float(r_["spacer_bolt"].split("x")[1])
    assert tip + 1.0 < h_["plate_inner_z"] + h_["bolt_groove_depth"], f"spacer bolt tip at z {tip} hits the end plate"        # audit finding C-01
    assert c["fill_actual"] <= s["fill_factor"] + 1e-6, f"turns do not fit: {c['fill_actual']:.3f}"
    P["derived"] = dict(
        coil=dict(leg_width=round(c["leg"], 2), axial_height=round(g.coil_h, 2), r_inner=round(c["r_in"], 2), r_outer=round(c["r_out"], 2),
                  hole_width_inner_end=round(float(hole_width(g, g.r_mean - g.hole_r / 2)), 2), hole_width_outer_end=round(float(hole_width(g, g.r_mean + g.hole_r / 2)), 2),
                  mean_turn_length=round(c["mlt"], 1), insulated_fill_actual=round(c["fill_actual"], 3), copper_area_mm2=round(c["a_cu"], 4),
                  bundle_length_per_coil_m=round(c["turns"] * c["mlt"] / 1e3, 2), strand_length_total_m=round(c["wire_len_m"] * g.coils, 0)),
        phase_resistance_20C_ohm=round(m.R20, 4), phase_resistance_70C_ohm=round(m.R(70), 4), ke_phase_peak_Vs_per_rad=round(m.ke_ph_pk, 5),
        phase_emf_rms_V_per_krpm=round(m.emf_rms(1000), 2), rectified_open_circuit_V_per_krpm=round(m.vdc0(1000), 2), Km_70C=round((1.5 * m.ke_ph_pk ** 2 / m.R(70)) ** .5, 4),
        B_midgap_peak_T=round(m.B_gap_pk, 4), axial_attraction_N=round(m.F_axial, 0), eddy_loss_W_at_1000rpm=round(m.p_eddy(1000), 3),
        flux_linkage_harmonics_rel={int(n): round(float(x), 5) for n, x in zip(m.ns, m.lam_h / m.lam_h[0])}, mass_magnets_kg=round(m.m_mag, 3), mass_copper_kg=round(m.m_cu, 3))
    LEAD = 0.45                                                                     # m of bundle per coil for both leads, ESTIMATE
    def winding(v):                                                                 # same coil body, other turns and strands
        w = build(geom(turns=v["turns"], strands=v["strands"]), fast=True); q = w.coil; assert q["fill_actual"] <= s["fill_factor"] + 1e-6, f"winding does not fit: {q['fill_actual']:.3f}"
        return dict(turns=v["turns"], strands=v["strands"], wires_in_window=v["turns"] * v["strands"], insulated_fill=round(q["fill_actual"], 3), phase_resistance_20C_ohm=round(w.R20, 4), phase_resistance_70C_ohm=round(w.R(70), 4), ke_phase_peak_Vs_per_rad=round(w.ke_ph_pk, 5),
                    phase_emf_rms_V_per_krpm=round(w.emf_rms(1000), 2), line_emf_rms_V_per_krpm=round(w.emf_rms(1000) * 3 ** .5, 2), bundle_per_coil_without_leads_m=round(v["turns"] * q["mlt"] / 1e3, 2), bundle_per_coil_with_leads_m=round(v["turns"] * q["mlt"] / 1e3 + LEAD, 2),
                    wire_total_with_leads_m=round((v["turns"] * q["mlt"] / 1e3 + LEAD) * v["strands"] * g.coils, 0), mass_copper_kg=round(w.m_cu, 3), eddy_loss_W_at_1000rpm=round(w.p_eddy(1000), 3))
    P["derived"]["windings"] = {k: winding(v) for k, v in s["winding_variants"].items()}
    json.dump(P, open(os.path.join(HERE, "design_params.json"), "w"), indent=1)
    print(json.dumps(P["derived"], indent=1))
if __name__ == "__main__": main()
