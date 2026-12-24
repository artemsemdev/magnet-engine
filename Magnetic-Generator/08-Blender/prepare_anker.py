"""One block with every size and every number used in the Anker scene, its pictures and its clip.
Run: .venv/bin/python 08-Blender/prepare_anker.py     Output: 08-Blender/data/anker_scene.json

Numbers come from the project files named in SOURCES, nothing is typed in twice. After a change there: run this file, then compose_anker.py
(numbers only, no new rendering) or build_anker.py, render_anker.py and compose_anker.py (sizes)."""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SOURCES = dict(house="05-Simulations/anker_house.json", design="03-Engineering/design_params.json", stream="05-Simulations/stream_map.json", netlist="06-Electronics/anker/anker-netlist.csv")
H, P, W = (json.load(open(os.path.join(ROOT, SOURCES[k]))) for k in ("house", "design", "stream"))
CASE, SUN, DEV = "sun_gen_100", "sun_sb4", "SB4"                                   # case of all pictures: 4 modules + 1 generator with 100 W, one battery

C, S0 = H["cases"][CASE], H["cases"][SUN]; gen = C["generator_w"]; run = next(q for q in W["operating"] if q["dc_w"] == gen); MODULE_W = 440.
numbers = dict(
    case=C["name"], modules=C["modules"], module_W=MODULE_W, solar_W=C["modules"] * MODULE_W, generator_W=gen, water_L_s=run["water_l_s"], drop_m=W["static_drop_m"], generator_rpm=run["rpm"],
    battery_Wh=H["model"]["devices"][DEV]["cap"], output_W=800., backup_W=2500.,          # 800 W: limit for plug-in devices in Germany; 2,500 W: backup terminal, user guide of the battery
    house_kwh=H["house_kwh"], to_house_kwh=C["to_house_kwh"], lowest=C["lowest"], highest=C["highest"], share_pct=C["share_pct"], mains_kwh=H["house_kwh"] - C["to_house_kwh"], solar_alone_kwh=S0["to_house_kwh"], generator_adds_kwh=C["to_house_kwh"] - S0["to_house_kwh"],
    december_kwh_day=C["december_kwh_day"], july_kwh_day=C["july_kwh_day"], outage_h=H["outage_hours"][DEV], outage_h_reserve_30=H["outage_hours"][DEV + "_reserve"]["30"])
dimensions = dict(
    battery_mm=[460., 305., 355.],            # width, depth, height: user guide of the Solarbank 4 E5000 Pro, page "Equipment Dimensions" (solarcamp24.de, opened 2026-12-24)
    module_mm=[1762., 1134., 30.], tilt_deg=35., capacitor_mm=[18., 35.5],                             # 13-Bill-of-Materials
    box_mm=[400., 200., 130.], bridge_mm=[28.5, 28.5, 10.], resistor_mm=[65., 47.5, 26.],                # connection box as drawn. The real cabinet is 400 x 300 x 150 mm of steel; bridge, thyristor and trip resistor sit on an aluminum sheet on its side wall. The picture shows them next to each other for a clear view. Resistor: usual size of a 100 W aluminum housing, ESTIMATE
    supply_box_mm=[110., 130., 75.], arrester_box_mm=[110., 110., 60.], buffer_battery_mm=[65., 151., 95.],  # small boxes in the house: 24 V supply on the wall, surge arrester and damper at the battery, ESTIMATE; one of the two 12 V 7 Ah batteries, bom-anker.md
    fuse_holder_mm=[18., 80., 60.], isolator_mm=[36., 82., 68.], controller_mm=[72., 90., 60.],        # DIN rail devices, usual sizes, ESTIMATE
    motor_valve_mm=[105., 70., 105.], pipe_mm=63., hose_mm=33., slab_mm=[400., 400., 50.], slabs=28,      # width, depth, height of the drive of a 1 inch motorized valve, ESTIMATE; 63 mm PE pipe; 25 mm hose with its wall; slabs as in bom-anker.md
    drop_drawn_m=1.95)
parts = {r["ref"]: r["value"] for r in csv.DictReader(open(os.path.join(ROOT, SOURCES["netlist"]))) if r["ref"] in ("C1", "R2", "F1", "Q1", "PS1", "BT1", "H1")}                       # values for the labels of the connection box
out = dict(note="Made by prepare_anker.py, do not edit. Evidence: [CALC] and [SIM], nothing has been built or tested.", sources=SOURCES, dimensions=dimensions, numbers=numbers, parts=parts)
json.dump(out, open(HERE + "/data/anker_scene.json", "w"), indent=1); print(json.dumps(dict(numbers, **parts), indent=1))
