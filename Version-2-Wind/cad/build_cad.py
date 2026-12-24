"""Builds the whole CAD of the wind generator with one command (about one minute):
    ../../Magnetic-Generator/.venv/bin/python -B build_cad.py            all parts, print files, manifest, assembly
    ../../Magnetic-Generator/.venv/bin/python -B build_cad.py id1 id2    only the named parts
Results: step/ (every part; its place in the machine is in the manifest, the whole machine is wind_generator.glb), meshes/, ../print/stl, ../print/3mf (printed parts, lying as they are printed), parts_manifest.json, ../print/print-settings.csv, ../print/README.md
Evidence: sizes and masses are [CALC] from the model. Nothing has been made or tested."""
import csv, re, time, zipfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
from windlib import *
import parts_all; from windlib import _S
from explode import offset
PRT = os.path.join(ROOT, "print"); OUT = dict(step=os.path.join(HERE, "step"), mesh=os.path.join(HERE, "meshes"), stl=os.path.join(PRT, "stl"), mf=os.path.join(PRT, "3mf"))
FLOW, LINE, START = 9.0, .45, .25                                                # mm3/s average with travel, line width mm, hours to heat up and start: ESTIMATE

def mesh(shape, tol, ang=.2):
    import trimesh
    v, f = shape.tessellate(tol, ang); m = trimesh.Trimesh([p.toTuple() for p in v], f, process=True); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); return m
def matrix(loc): t = loc.wrapped.Transformation(); return [[round(t.Value(r, c), 9) + 0.0 for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]]
def estimate(m, p, vol):
    """Volume of plastic from walls, closed layers at top and bottom, and infill."""
    q = p.prnt
    if q["infill"] >= 100: return vol
    flat = np.abs(m.face_normals[:, 2]) > .7; shell = m.area_faces[flat].sum() * q["top_bottom"] * q["layer"] + m.area_faces[~flat].sum() * LINE * q["walls"]; shell = min(vol, .95 * shell); return shell + (vol - shell) * q["infill"] / 100
def write_3mf(path, m, name):
    """Plain 3MF with fixed content, so that a new run gives the same file."""
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices); t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    model = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">{name}</metadata><resources><object id="1" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object></resources><build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 {BED / 2:g} {BED / 2:g} 0"/></build></model>'
    files = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
             "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>', "3D/3dmodel.model": model}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, s in files.items(): i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, s)
def write_step(s, path, name):
    """STEP without the curves that every program can compute itself (half the size), with a header of its own."""
    s.exportStep(path, write_pcurves=False); t = open(path).read(); head = f"HEADER;\nFILE_DESCRIPTION(('{name}'),'2;1');\nFILE_NAME('{name}.step','2026-12-24T00:00:00',('Artem Semenov'),(''),'CadQuery','CadQuery','');\nFILE_SCHEMA"
    t, n = re.subn(r"HEADER;.*?FILE_SCHEMA", lambda m: head, t, count=1, flags=re.S); t = re.sub(r"'Open CASCADE STEP translator[^']*'", f"'{name}'", t); assert n == 1 and "Open CASCADE" not in t, path; open(path, "w").write(t)
def build(a):
    i = a; p = REG[i]; s = p.fn(); write_step(s, os.path.join(OUT["step"], i + ".step"), i)
    vm = mesh(s, p.vtol, max(.1, min(.25, p.ang * 2))); vm.export(os.path.join(OUT["mesh"], i + ".stl")); b = vm.bounds; fine = mesh(s, p.tol, p.ang); vol = float(fine.volume); src = [q for q in p.sources if _S[q.split(".")[0]][q.split(".")[1]].get("source") == "assumed"]
    d = dict(id=i, name=p.name, category=p.cat, role=p.role, qty=p.qty or len(p.inst), material=p.mat, purpose=p.purpose, size_mm=[round(float(x), 1) for x in b[1] - b[0]], volume_cm3=round(vol / 1000, 2), mass_g=round(p.mass if p.mass is not None else vol / 1000 * p.rho, 1), mass_basis=p.mass_note or f"model volume x {p.rho} g/cm3" + (", solid; see print for the real part" if p.prnt else ""),
             center_of_mass_mm=[round(float(x), 1) for x in fine.center_mass], assumed_sizes=src, mesh=f"meshes/{i}.stl", step=f"step/{i}.step", closed_mesh=bool(fine.is_watertight), valid=bool(s.isValid()), solids=len(s.Solids()))
    if p.prnt:
        q = mesh(s.moved(p.print_loc) if p.print_loc else s, p.tol, p.ang); c = q.bounds; q.apply_translation([-(c[0][0] + c[1][0]) / 2, -(c[0][1] + c[1][1]) / 2, -c[0][2]]); q.export(os.path.join(OUT["stl"], i + ".stl")); write_3mf(os.path.join(OUT["mf"], i + ".3mf"), q, i)
        dep = estimate(q, p, vol); d["print"] = dict(p.prnt, size_mm=[round(float(x), 1) for x in q.extents], mass_g=round(dep / 1000 * p.rho, 1), time_h=round(dep / FLOW / 3600 + START, 1)); d.update(stl=f"../print/stl/{i}.stl", threemf=f"../print/3mf/{i}.3mf")
    d.update(p.extra); return d
def manifest(res):
    parts = []; hinge = tuple(parts_all.XH)
    for i, p in REG.items():
        if i in res: parts.append(dict({k: v for k, v in res[i].items() if k != "instances"}, instances=[dict(name=x["name"], group=x["group"], step=x["step"], explode=offset(x["name"], x["group"], hinge), transform=matrix(x["loc"]), **{k: v for k, v in x.items() if k not in ("name", "loc", "group", "step")}) for x in p.inst]))
    man = dict(meta=dict(name=P["meta"]["name"], units="mm, g", evidence="[CALC] from the model; nothing has been built or tested", made_by="cad/build_cad.py",
                         coordinates="origin where the height of the rotor axis meets the yaw axis, x along the rotor axis into the wind, y to the right for a person who looks downwind, z up; transform = 4 x 4 matrix by rows, part to assembly", explode="exploded view: add factor x explode (mm, assembly coordinates) to the position of the part; generator and hub parts move along the shaft axis", glb="wind_generator.glb, meters, nodes rotor, head, tail, mast and one node per instance name"),
               motion=MOTION(), assumed_sizes=assumed(), parts=parts)
    json.dump(man, open(os.path.join(HERE, "parts_manifest.json"), "w"), indent=1); return man
def MOTION():
    h = HEAD; o = cq.Vertex.makeVertex(0, 0, 0).moved(h).toTuple(); e = cq.Vertex.makeVertex(1, 0, 0).moved(h).toTuple(); r = dict(rotor=dict(point=[round(v, 4) for v in o], axis=[round(b - a, 6) for a, b in zip(o, e)], turn="negative about this axis: clockwise seen from the wind"), head=dict(point=[0, 0, 0], axis=[0, 0, 1], turn="yaw, any angle; groups rotor, head and tail move together"))
    if hasattr(parts_all, "HINGE"): r["tail"] = parts_all.HINGE
    return r
def tables(man):
    pr = [d for d in man["parts"] if d.get("print")]; f = os.path.join(PRT, "print-settings.csv")
    with open(f, "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow("part file qty material size_mm orientation layer_mm walls infill_pct infill_type supports brim_mm notes mass_g_each time_h_each".split())
        for d in pr: q = d["print"]; w.writerow([d["name"] + (" [tool]" if d["role"] == "tool" else ""), d["id"] + ".3mf", d["qty"], d["material"], " x ".join(f"{x:g}" for x in q["size_mm"]), q["orient"], f"{q['layer']:.2f}", q["walls"], q["infill"], q["pattern"], q["supports"], q["brim"], q["notes"], q["mass_g"], q["time_h"]])
    open(os.path.join(PRT, "README.md"), "w").write(readme(pr)); return pr
README = """# 3D printing: files, order, settings

**No part has been printed yet.** Shape, fit and closed surface were checked in the model only `[CALC]`.

![All printed parts in print position](../images/cad_printed_parts.png)

- [stl](stl) and [3mf](3mf) hold one file per part, in mm, already in print position. One part fits one bed of {bed:g} x {bed:g} x {bed:g} mm. No supports.
- [print-settings.csv](print-settings.csv) holds all settings with a note for each part.
- Everything comes from `../cad/build_cad.py`. Change the sizes there, not in the files.

## Print these first

1. **`gap_gauge`** ({t_gauge:g} h). Measure the three tongues with a caliper: {tongues} mm. They show whether your printer hits the height.
2. **`magnet_holder`, one piece** ({t_holder:g} h). A magnet must fall in or need light finger pressure.
3. **A blade joint.** In the slicer keep only the last 30 mm of `blade_segment_4` and the first 30 mm of `blade_segment_5`. The tongue, the two 4 mm pins and the 10 mm rod must slide in without force, with a gap for glue.
4. **`stator_carrier`, one piece** ({t_stator:g} h). It is the most sensitive part, see below.

Then print the tools, then all other parts.

## Parts

| File | Pieces | Material | Walls | Infill | Position on the bed | Mass, g each | Time, h each |
|---|---:|---|---:|---:|---|---:|---:|
{rows}

**Together: {n} pieces, {time:,.0f} h of printing, {mass:.1f} kg of plastic (ESTIMATE):** {by}. Buy about 15% more for tests and failed parts.

Layer 0.20 mm, line 0.45 mm, 5 closed layers at top and bottom. Mass = (walls + closed layers + infill) x density. Time = volume of plastic / {flow:g} mm³/s + {start:g} h per part. The {flow:g} mm³/s are an ESTIMATE for a fast printer with an enclosure; a slow one needs twice the time. Take the values of your slicer once you have them.

## What decides the quality

| Part | What matters | Accept |
|---|---|---|
| Blades | Layers must bond: dry filament, warm enclosure, little or no fan. All three blades from the same spools | A test piece breaks through the wall, not cleanly between two layers |
| Blades | Weigh the segments and share out the three of each kind, so that the three blades weigh nearly the same | Balance the rotor afterwards in any case |
| Stator carrier | The floor is only {skin:g} mm. Level the bed, hold the part against a light | Thickness {ts:g} ±0.1 mm, flat within 0.3 mm, no holes |
| Magnet holders | Flat, corners of the pockets clean | 8.0 ±0.1 mm. They must stay lower than the {mh:g} mm magnets |
| Slide bushes | Filament for plain bearings. PETG is only good for a fitting test | Turns freely on the mast tube of {mast:g} mm |
| Front dome | 248 mm wide on a bed of {bed:g} mm: brim 3 mm, no more | |

ASA shrinks by roughly 0.4 to 0.7% (ESTIMATE). Print a bar of 200 mm, measure it and enter the scale in the slicer. The gaps for glue and magnets are already in the files: do not add them again.
Dry ASA at 70 °C for 6 to 7 h. It gives off fumes: use an enclosure and air the room. No PLA: it gets soft in the sun.
"""
def readme(pr):
    pr = sorted(pr, key=lambda d: d["role"] != "tool"); q = lambda i, k: next(d for d in pr if d["id"] == i)["print"][k]; rows = []
    for r, h in (("tool", "Tools"), ("product", "Machine")): rows += [f"| **{h}** | | | | | | | |"] + [f"| [`{d['id']}`](stl/{d['id']}.stl) | {d['qty']} | {d['material']} | {d['print']['walls']} | {d['print']['infill']}% | {d['print']['orient']} | {d['print']['mass_g']:.0f} | {d['print']['time_h']:.1f} |" for d in pr if d["role"] == r]
    assert len(rows) == len(pr) + 2; m = {}; [m.__setitem__(d["material"], m.get(d["material"], 0) + d["qty"] * d["print"]["mass_g"] / 1000) for d in pr]
    return README.format(bed=BED, rows="\n".join(rows), n=sum(d["qty"] for d in pr), time=sum(d["qty"] * d["print"]["time_h"] for d in pr), mass=sum(m.values()), by=", ".join(f"{k} {v:.2f} kg" for k, v in sorted(m.items(), key=lambda q: -q[1])), flow=FLOW, start=START, skin=G["stator_skin"], ts=G["stator_thickness"], mh=10, mast=S("yaw.mast_od"),
                         t_gauge=q("gap_gauge", "time_h"), t_holder=q("magnet_holder", "time_h"), t_stator=q("stator_carrier", "time_h"), tongues=", ".join(f"{x:g}" for x in L("tools.gauge")[:-1]) + f" and {L('tools.gauge')[-1]:g}")
def main():
    t0 = time.time(); only = [a for a in sys.argv[1:] if not a.startswith("-")]; [os.makedirs(d, exist_ok=True) for d in OUT.values()]; mf = os.path.join(HERE, "parts_manifest.json"); old = {d["id"]: d for d in json.load(open(mf))["parts"]} if os.path.exists(mf) else {}
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex: res = {d["id"]: d for d in ex.map(build, list(only or REG))}
    man = manifest({**old, **res} if only else res); pr = tables(man); print(f"{len(res)} parts, {time.time() - t0:.0f} s"); print("not one closed valid solid:", [d["id"] for d in res.values() if not (d["valid"] and d["solids"] == 1 and d["closed_mesh"])] or "none")
    import export_glb; export_glb.main()
    if not only:
        for k, e in (("step", ".step"), ("mesh", ".stl"), ("stl", ".stl"), ("mf", ".3mf")):
            for f in os.listdir(OUT[k]):
                n = f[:-len(e)]
                if f.endswith(e) and (n not in REG or (k in ("stl", "mf") and not REG[n].prnt)): os.remove(os.path.join(OUT[k], f))
    print(f"done in {time.time() - t0:.0f} s")
if __name__ == "__main__": main()
