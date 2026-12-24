"""MG-40 parametric CAD: one build command.

    .venv/bin/python 07-CAD/generator_cad.py            build everything, then drawings and verification
    .venv/bin/python 07-CAD/generator_cad.py --fast     parts, meshes and manifest only
    .venv/bin/python 07-CAD/generator_cad.py id1 id2    rebuild only the named parts (the manifest is completed from its old entries)

Inputs: 03-Engineering/design_params.json and 07-CAD/cad_local_params.json, read at run time.
Evidence level of all masses and dimensions: [CALC] from the CAD model. No part has been made or tested."""
import os, sys, json, time, csv, subprocess, tempfile, shutil
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
from cadlib import *
import parts_tools                                                             # loads parts_core, parts_hydro and parts_elec
PR3 = os.path.join(ROOT, "09-3D-Printing"); OUT = {k: os.path.join(PR3, k) for k in ("STEP", "STL", "3MF")}; OUT["MESH"] = os.path.join(HERE, "meshes")
PRICE = {"ASA": 24.99, "PETG": 24.99}          # EUR/kg, 3DJAKE listing of 2026-12-23, see 13-Bill-of-Materials/bom-generator.md
FLOW = 9.0                                     # mm3/s, effective average including travel, ESTIMATE

def mesh(shape, tol, ang=0.25):
    import trimesh
    v, f = shape.tessellate(tol, ang); m = trimesh.Trimesh([p.toTuple() for p in v], f, process=True); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    return m
def matrix(loc):
    t = loc.wrapped.Transformation(); return [[round(t.Value(r, c), 9) + 0.0 for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]]
def print_estimate(m, p, vol):
    """Deposited volume from wall count, top/bottom layers and infill. ESTIMATE; the slicer gives the real values."""
    if p.prnt["infill"] >= 100: return vol
    nz = np.abs(m.face_normals[:, 2]) > .7; shell = m.area_faces[nz].sum() * 1.2 + m.area_faces[~nz].sum() * .45 * p.prnt["walls"]; shell = min(vol, .92 * shell)
    return shell + (vol - shell) * p.prnt["infill"] / 100
def build(a):
    i, tmp = a; p = REG[i]; t0 = time.time(); s = p.fn(); bb = s.BoundingBox(); vol = s.Volume()
    s.exportBrep(os.path.join(tmp, i + ".brep")); cq.exporters.export(cq.Workplane(obj=s), os.path.join(OUT["STEP"], i + ".step"))
    vm = mesh(s, p.vtol, .17 if max(bb.xlen, bb.ylen, bb.zlen) > 30 else .35); vm.export(os.path.join(OUT["MESH"], i + ".stl")); bx = vm.bounds
    d = dict(id=i, name=p.name, category=p.cat, role=p.role, qty=p.qty or len(p.inst), purpose=p.purpose, material=p.mat, bbox_mm=[round(float(x), 2) for x in bx[1] - bx[0]], bbox_min_mm=[round(float(x), 3) for x in bx[0]],
             volume_mm3=round(vol, 1), mass_g=round(p.mass if p.mass is not None else vol / 1000 * p.rho, 2), mass_basis=p.mass_note or f"CAD volume x {p.rho} g/cm3, solid", mesh=f"meshes/{i}.stl", mesh_triangles=len(vm.faces), step=f"../09-3D-Printing/STEP/{i}.step", valid_brep=bool(s.isValid()), solids=len(s.Solids()))
    if p.prnt:
        ps = s.moved(p.print_loc) if p.print_loc else s; pm = mesh(ps, .02, .15); b = pm.bounds; pm.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])       # mesh bounds: the B-rep box is loose
        pm.export(os.path.join(OUT["STL"], i + ".stl")); pm.metadata["name"] = i; pm.export(os.path.join(OUT["3MF"], i + ".3mf"))
        dep = print_estimate(pm, p, vol); g = dep / 1000 * p.rho
        d.update(stl=f"../09-3D-Printing/STL/{i}.stl", threemf=f"../09-3D-Printing/3MF/{i}.3mf", print=dict(p.prnt, size_mm=[round(x, 1) for x in pm.extents], mass_g_est=round(g, 1), time_h_est=round(dep / FLOW / 3600 + .15, 1), cost_eur_est=round(g / 1000 * PRICE[p.mat], 2)))
    d.update(p.extra); d["build_s"] = round(time.time() - t0, 1); return d

def manifest(res):
    order = list(REG); parts = []
    for i in order:
        if i not in res: continue
        p, d = REG[i], dict(res[i]); cf = {x["config"] for x in p.inst} or {p.extra.get("config", "core")}
        d["configs"] = sorted(cf); d["config"] = "core" if len(cf) > 1 else cf.pop(); d["module"] = p.inst[0]["module"] if p.inst else p.extra.get("module", "tool")
        d["instances"] = [dict(name=x["name"], parent=x["module"], config=x["config"], rotating=x["rotating"], step=x["step"], explode=x["explode"], transform=matrix(x["loc"]), **{k: v for k, v in x.items() if k not in ("name", "loc", "module", "config", "rotating", "step", "explode")}) for x in p.inst]
        parts.append(d)
    man = dict(meta=dict(project=P["meta"]["name"], revision=P["meta"]["revision"], units="mm, g", evidence="[CALC] from CAD; no part has been made or tested", generated_by="07-CAD/generator_cad.py",
                         coordinates="z = shaft axis, z = 0 stator mid plane, +z toward the electronics cap; transform = 4x4 row-major, column vectors, part mesh -> assembly", spin="rotating instances turn about the z axis at generator speed; the jets drive clockwise seen from +z",
                         config_rule="core = generator core and cap, hydro = water drive and the parts that belong to it; the machine is both together", explode_rule="add factor x explode (assembly coordinates, mm) to the instance translation"),
               configs=dict(hydro=dict(title="Generator with Pelton turbine, vertical shaft", show=["core", "hydro"], display_transform=[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -(Z_HB - HO["feet_height"])], [0, 0, 0, 1]], note="z = 0 is the floor under the feet")),
               rotation_axis=[0, 0, 1], parts=parts, assembly_sequence=SEQ)
    json.dump(man, open(os.path.join(HERE, "parts_manifest.json"), "w"), indent=1); return man
SEQ = [dict(step=1, title="Bench: lower rotor", text="Drill and deburr the discs. Glue the magnets to the disc one at a time through the printed template, screw the cage over them. Bolt the hub to the disc, put six M5 bolts with keeper ring, sleeves and shims in place, clamp the shaft with the taper bush. Join both rotors once without the stator with the jack screws, check run-out, balance, mark, and separate them again."),
       dict(step=2, title="Lower end plate", text="Bond the bearing sleeve, insert the lower bearing and the lower cap, screws from outside into trapped nuts."),
       dict(step=3, title="Lower window ring", text="Stand the plate on wooden blocks at least 80 mm high. Insert the six window panels, set the ring on the plate, fit the tie rods with their lower washers and nuts."),
       dict(step=4, title="Insert the lower rotor", text="Lower the shaft with collar and shim ring into the lower bearing. Measure the lower gap: aluminum straightedge over the window ring, feeler gauge to the cage, six places."),
       dict(step=5, title="Stator", text="Slide the potted stator over the tie rods. Turn the lower rotor by hand: no contact."),
       dict(step=6, title="Upper rotor", text="Turn three M6x80 jack screws into the upper disc until 50 mm stand out below, set it on the shaft with the index holes aligned (4 mm pin, not magnetic), lower it evenly. Tighten the six M5 lock nuts from above, remove the jack screws. Measure the upper gap with the gap gauge from outside."),
       dict(step=7, title="Upper window ring", text="Collar, shim ring, window ring with panels; pull the leads through the cable shaft."),
       dict(step=8, title="Upper end plate", text="Fit the plate, core washers and nuts hand-tight, insert the upper bearing, wave washer and cap. Turn the shaft while tightening the core nuts crosswise. Hold point: resistance, insulation and the first run with a drill on the lower shaft end, before the water drive is fitted."),
       dict(step=9, title="Modules", text="Electronics cap on top, casing of the water drive below, each held by its own six nuts that are reached from outside."),
       dict(step=10, title="Drive", text="Slinger, spacer ring, runner with the second hub, nozzles, inspection window, feet."),
       dict(step=11, title="Cover", text="Join the coil leads to the generator cable, close the lid with five screws.")]

def write_settings(man):
    with open(os.path.join(PR3, "print-settings-template.csv")) as f: cols = next(csv.reader(f))
    with open(os.path.join(PR3, "print-settings.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); tot = [0, 0, 0]
        for d in man["parts"]:
            if d["category"] != "printed": continue
            q, p = d["qty"], d["print"]; tag = {"tool": " [tool]", "option": " [other nozzle set]"}.get(d["role"], "") + ("" if d["config"] == "core" else " [water drive]")
            w.writerow([d["name"] + tag, q, d["material"], " x ".join(f"{x:g}" for x in p["size_mm"]), p["orient"], f"{p['layer']:.2f}", p["walls"], p["infill"], p["pattern"], p["supports"], p["notes"], p["mass_g_est"], p["time_h_est"], p["cost_eur_est"]])
        w.writerow([]); w.writerow(["# mass_g, print_time_h, filament_cost_eur are ESTIMATES per piece. Size from CAD. mass = deposited volume x density; deposited volume = walls x 0.45 mm + 1.2 mm top/bottom + infill share of the rest"]); w.writerow([f"# time = deposited volume / {FLOW:g} mm3/s + 0.15 h (average flow is an ESTIMATE); cost = mass / 1000 x 24.99 EUR/kg (3DJAKE ASA and easyPETG, 2026-12-23). Replace all three with slicer values"])

def assembly_step(tmp):
    asm = cq.Assembly(name="MG-40"); col = dict(printed=(.25, .28, .32), magnet=(.75, .76, .8), coil=(.8, .42, .18), metal=(.62, .64, .67), fastener=(.45, .46, .48), cover=(.7, .85, .95, .35))
    for i, p in REG.items():
        if not p.inst: continue
        s = cq.Shape.importBrep(os.path.join(tmp, i + ".brep"))
        for x in p.inst: asm.add(s, name=x["name"], loc=x["loc"], color=cq.Color(*col[p.cat]))
    f = "_assembly_hydro.step"; asm.export(os.path.join(OUT["STEP"], f)); return f

def plates():
    """Simple shelf packing of printed parts per material on 256 x 256 mm plates (6 mm spacing), written as 3MF. Buckets and nozzle inserts have their own plates, one set for each jet."""
    import trimesh; jet = lambda d: d["id"].startswith(("pelton_bucket", "nozzle_insert"))
    man = json.load(open(os.path.join(HERE, "parts_manifest.json"))); [os.remove(os.path.join(OUT["3MF"], f)) for f in os.listdir(OUT["3MF"]) if f.startswith("plate_")]; info = []
    for group, sel in (("core", lambda d: d["config"] == "core" and d["role"] == "product"), ("hydro", lambda d: d["config"] == "hydro" and not jet(d)), ("jet_10p5", lambda d: d["id"] in ("pelton_bucket_wide", "nozzle_insert_10p5")), ("jet_9p2", lambda d: d["id"] in ("pelton_bucket", "nozzle_insert_9p2")), ("tools", lambda d: d["role"] == "tool")):
        for mat in ("ASA", "PETG"):
            items = sorted([(d["id"], *d["print"]["size_mm"][:2]) for d in man["parts"] if d["category"] == "printed" and d["material"] == mat and sel(d) for _ in range(d["qty"])], key=lambda q: -q[2]); shelves = []
            for i, w, h in items:                                     # shelf: [plate, y, height, x_used]
                for s in shelves:
                    if h <= s[2] and s[3] + w <= 252: s[4].append((i, s[3], s[1], w, h)); s[3] += w + 6; break
                else:
                    pl = max([s[0] for s in shelves], default=0); y = sum(s[2] + 6 for s in shelves if s[0] == pl)
                    if y and y + h > 252: pl, y = pl + 1, 0
                    shelves.append([pl, y, h, w + 6, [(i, 0, y, w, h)]])
            for pl in sorted({s[0] for s in shelves}):
                sc = trimesh.Scene(); n = 0; names = []
                for s in shelves:
                    if s[0] != pl: continue
                    for i, x, y, w, h in s[4]:
                        g = trimesh.load(os.path.join(OUT["STL"], i + ".stl")); tr = np.eye(4); tr[:3, 3] = (x + w / 2 + 2, y + h / 2 + 2, 0); n += 1; names.append(i); sc.add_geometry(g, geom_name=f"{i}_{n}", node_name=f"{i}_{n}", transform=tr)
                fn = f"plate_{group}_{mat}_{pl + 1}.3mf"; sc.export(os.path.join(OUT["3MF"], fn)); info.append(dict(file=fn, material=mat, parts=names))
    json.dump(info, open(os.path.join(OUT["3MF"], "plates.json"), "w"), indent=1); return info

def main():
    t0 = time.time(); fast = "--fast" in sys.argv; only = [a for a in sys.argv[1:] if not a.startswith("-")]; [os.makedirs(d, exist_ok=True) for d in OUT.values()]
    ids = only or list(REG); tmp = tempfile.mkdtemp(prefix="mg40cad_"); old = {}
    mf = os.path.join(HERE, "parts_manifest.json")
    if os.path.exists(mf): old = {d["id"]: d for d in json.load(open(mf))["parts"] if d["id"] in REG}
    try:
        with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex:
            res = {d["id"]: d for d in ex.map(build, [(i, tmp) for i in ids])}
            if only: res = {**old, **res}
            man = manifest(res); write_settings(man); print(f"{len(ids)} parts built, manifest written ({time.time() - t0:.0f} s)")
            bad = [d["id"] for d in res.values() if not d["valid_brep"] or d["solids"] != 1]; print("invalid or multi-body:", bad or "none")
            if not fast and not only: print("assembly STEP:", assembly_step(tmp)); print("plates:", len(plates()))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    if not only:                                                          # remove files of parts that no longer exist
        for k, ext in (("STEP", ".step"), ("STL", ".stl"), ("3MF", ".3mf"), ("MESH", ".stl")):
            for f in os.listdir(OUT[k]):
                if f.endswith(ext) and not f.startswith(("_", "plate_")) and (f[:-len(ext)] not in REG or (k in ("STL", "3MF") and not REG[f[:-len(ext)]].prnt)): os.remove(os.path.join(OUT[k], f))
    if not fast and not only:
        for s in ("drawings.py", "verify_cad.py"):
            if os.path.exists(os.path.join(HERE, s)): subprocess.run([sys.executable, os.path.join(HERE, s)], check=False)
    print(f"done in {time.time() - t0:.0f} s")
if __name__ == "__main__": main()
