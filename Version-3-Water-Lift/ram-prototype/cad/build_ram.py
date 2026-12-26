"""Builds all files of the ram module (about 20 seconds):
    ../../../Magnetic-Generator/.venv/bin/python -B build_ram.py
Results: step/ (every part), ram_module.step (everything together), ram_module.glb, ../print/stl and ../print/3mf (printed parts, lying as they are printed), parts.json, verification.json
Then it checks: no two parts overlap (valves open and shut), gaps, print files closed and inside the bed.   [CALC] from the model; nothing has been printed or tested."""
import itertools, json, os, sys, time
sys.dont_write_bytecode = True; import ram_parts; sys.modules["rig_parts"] = ram_parts                  # the helpers of the test rig then work with these parts
import build_rig as B
from ram_parts import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np, trimesh, manifold3d as mf
COLORS = {"block": [200, 198, 192, 90], "chamber_form": [214, 120, 60, 120], "chamber_cap": [240, 128, 48, 160], "pipe_foam": [250, 246, 236, 255], "stirrup": [150, 90, 70, 255], "tie_bar": [150, 90, 70, 255], "riser": [214, 120, 60, 160], "drive_pipe": [120, 126, 134, 255], "vessel": [150, 166, 184, 110], "magnet_ring": [70, 74, 92, 255], "target_washer": [196, 200, 206, 255], "disc": [245, 245, 240, 255], "pipe_joint": [96, 102, 110, 255], "starter_ring": [196, 60, 52, 255], "starter_disc": [52, 92, 196, 255]}
MAT = {"rubber": [40, 42, 46, 255], "steel": [150, 156, 164, 255], "zinc-plated steel": [170, 176, 184, 255], "stainless steel": [198, 203, 209, 255], "PVC-U": [120, 126, 134, 255], "aluminum": [206, 210, 216, 255], "PETG": [240, 128, 48, 255], "iglidur": [225, 205, 120, 255], "copper": [200, 120, 80, 255], "PE foam": [250, 246, 236, 255], "POM": [245, 245, 240, 255]}
def color(i): return COLORS.get(i) or MAT[REG[i].mat]
def glb(path, parts, meshes):
    from trimesh.visual.material import PBRMaterial
    sc = trimesh.Scene(); S = np.diag([.001, .001, .001, 1.]); up = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])                                  # viewers have y up
    for d in parts:
        if not d["copies"]: continue
        i = d["id"]; m = trimesh.Trimesh(*meshes[i], process=False); c = color(i); m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(baseColorFactor=c, metallicFactor=.1, roughnessFactor=.6, alphaMode="BLEND" if c[3] < 255 else "OPAQUE", name=i))
        for k, q in enumerate(d["copies"]): sc.add_geometry(m, geom_name=i, node_name=f"{i}/{k}", transform=up @ S @ np.array(q["place"], float))
    sc.export(path)
def load(): g = trimesh.load(os.path.join(HERE, "ram_module.glb")).geometry; return {i: (np.asarray(m.vertices, float), np.asarray(m.faces)) for i, m in g.items()}
def check(parts, meshes):
    R, bad = {}, []; sol = {i: mf.Manifold(mf.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32))) for i, (v, f) in meshes.items()}
    def test(ok, name, value): R[name] = value; print(("ok   " if ok else "FAIL ") + name, value); bad.extend([] if ok else [name])
    test(all(d["valid"] and d["closed_mesh"] and (d["solids"] == 1 or d["id"] in ("rubber_template", "pipe_foam")) for d in parts), "all parts are one closed solid", "yes")
    cast = ("rod_lid", "rod_vessel", "anchor_vessel", "collar", "chamber_form", "chamber_cap", "riser", "riser_floor_a", "riser_floor_b", "drive_pipe", "snifter_tube", "stirrup", "tie_bar"); fixed_ok = [(i, "block") for i in cast] + [("rod_vessel", "anchor_vessel"), ("rod_lid", "starter_post"), ("top_plate", "gauge"), ("lid", "sensor_plug"), ("top_plate", "vent_cock"), ("collar", "drive_pipe"), ("pipe_foam", "block"), ("pipe_foam", "collar"), ("pipe_foam", "drive_pipe")]      # cast together or pressed on purpose. Pipes, reinforcing steel and rods are still checked against each other
    for name, wz, dz in (("waste valves open, delivery shut", 0., 0.), ("waste valves shut, delivery open", SW, SD), ("half way", SW / 2, SD / 2)):
        P = []
        for d in parts:
            for k, c in enumerate(d["copies"]):
                M = np.array(c["place"], float)[:3].copy(); deliv = M[0, 3] < -150
                if d["turns"] and M[2, 3] < FACE - 1: M[2, 3] += dz if deliv else wz      # the upper magnets stand still
                P.append((d["id"], k, sol[d["id"]].transform(M)))
        hit = {}
        for (a, i, p), (b, j, q) in itertools.combinations(P, 2):
            if (a, b) in fixed_ok or (b, a) in fixed_ok: continue
            x, y = p.bounding_box(), q.bounding_box()
            if any(x[t] > y[t + 3] or y[t] > x[t + 3] for t in range(3)): continue
            v = (p ^ q).volume()
            if v > (3. if "spring" not in (a, b) else 1e9): hit[f"{a}#{i} x {b}#{j}"] = round(v, 1)
        test(not hit, f"overlaps, mm3: {name}", hit or "none")
        discs = [q for i, k, q in P if i in ("disc", "disc_rubber")]; wall = next(q for i, k, q in P if i == "chamber_form"); foot = next(q for i, k, q in P if i == "cage_delivery"); dd = [q for i, k, q in P if i in ("disc_delivery", "rubber_delivery")]; ves = next(q for i, k, q in P if i == "vessel")
        R[f"gaps, mm: {name}"] = dict(waste_disc_to_chamber_wall=round(min(q.min_gap(wall, 60.) for q in discs), 1), delivery_disc_to_cage=round(min(q.min_gap(foot, 60.) for q in dd), 1), delivery_disc_to_vessel=round(min(q.min_gap(ves, 60.) for q in dd), 1)); print("    ", R[f"gaps, mm: {name}"])
    test(abs(FACE - (START + CUP + SW) - GAP_S) < .01, "air between the starter magnets, valve 1 shut / open, mm", [round(FACE - START - CUP - SW, 2), round(FACE - START - CUP, 2)]); test(True, "stroke waste / delivery, mm", [round(HW1 + 3 - (WO + WT + LS) + SW, 2), round(HUB0 - (Z1 + RUBD + DTD + WT + STOP), 2)])
    for d in parts:
        if d.get("print"):
            m = trimesh.load(os.path.join(ROOT, "print/stl", d["id"] + ".stl")); test(m.is_watertight and max(m.extents[:2]) <= 248 and m.extents[2] <= 248, f"print file {d['id']}, mm", [round(float(x), 1) for x in m.extents])
    m = {d["id"]: d["mass_g"] if "mass_g" in d else d["volume_cm3"] * REG[d["id"]].rho for d in parts}; WV = dict(disc=1, disc_rubber=1, stem_waste=1, tube_waste=1, tube_waste_in=1, washer_thick=2, washer_24=2, magnet_ring=1, knob=1, knob_nuts=2); mv = sum(m[i] * n for i, n in WV.items()); vol = sum(next(d["volume_cm3"] for d in parts if d["id"] == i) * n for i, n in WV.items())
    R["one waste valve, moving parts, g"] = round(mv); top = m["knob"] + m["magnet_ring"] + 2 * m["knob_nuts"] + m["washer_24"]; cup = m["starter_cup"] + m["starter_ring"] + m["starter_disc"] + m["starter_nut"]; high = m["starter_cup_high"] + 2 * (m["starter_ring"] + m["starter_disc"]) + m["starter_nut"]; first = mv - top - m["tube_waste"] + m["tube_first"] - m["stem_waste"] + m["stem_first"]; R["valve 1 with the starter magnet, moving parts, g"] = round(first + cup); R["the same with two layers of magnets, g"] = round(first + high); R["its weight in water, N"] = round((mv - vol) * 9.81 / 1000, 2); R["of it, g"] = dict(disc_and_rubber=round(m["disc"] + m["disc_rubber"], 1), knob_with_magnet_and_nuts=round(top, 1), rod_tubes_washers_nuts=round(mv - m["disc"] - m["disc_rubber"] - top, 1), valve_1_cup_with_magnets=round(cup, 1), valve_1_cup_with_two_layers=round(high, 1), printed_knob=round(m["knob"], 1), printed_cup=round(m["starter_cup"], 1), printed_cup_two_layers=round(m["starter_cup_high"], 1), one_starter_ring=round(m["starter_ring"], 1), one_starter_disc=round(m["starter_disc"], 1), one_knob_magnet=round(m["magnet_ring"], 1)); mvd = m["disc_delivery"] + m["rubber_delivery"] + m["stem_delivery"] + m["tube_delivery"] + m["tube_delivery_in"] + 3 * m["washer_thick"] + m["stroke_ring"] + m["stroke_rubber"]; R["one delivery valve, moving parts, g"] = round(mvd); R["block, kg"] = round(m["block"] / 1000); print({k: v for k, v in R.items() if "moving parts" in k or "of it" in k or "weight" in k or "block, kg" in k})
    json.dump(dict(evidence="[CALC] in the model; nothing has been printed or tested", failed=bad, **R), open(os.path.join(HERE, "verification.json"), "w"), indent=1); return bad
if __name__ == "__main__":
    t0 = time.time(); [os.makedirs(p, exist_ok=True) for p in B.OUT.values()]
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(B.build, REG))
    parts = [d for d, _, _ in r]; meshes = {d["id"]: (v, f) for d, v, f in r}; json.dump(dict(evidence="[CALC] from the model", parts=parts), open(os.path.join(HERE, "parts.json"), "w"), indent=1); glb(os.path.join(HERE, "ram_module.glb"), parts, meshes); bad = check(parts, meshes)
    a = cq.Assembly(name="ram_module")
    for i, p in REG.items():
        for k, c in enumerate(p.inst): a.add(p.fn() if k == 0 else a.objects[f"{i}_0"].obj, name=f"{i}_{k}", loc=c["loc"])
    f = os.path.join(HERE, "ram_module.step"); a.export(f) if hasattr(a, "export") else a.save(f); t = open(f).read(); t = B.re.sub(r"HEADER;.*?FILE_SCHEMA", lambda m: "HEADER;\nFILE_DESCRIPTION(('ram_module'),'2;1');\nFILE_NAME('ram_module.step','2026-12-26T00:00:00',('Artem Semenov'),(''),'CadQuery','CadQuery','');\nFILE_SCHEMA", t, count=1, flags=B.re.S); open(f, "w").write(t); print(f"{time.time() - t0:.0f} s, failed: {bad or 'none'}"); sys.exit(bool(bad))
