"""Writes wind_generator.glb: one file, meters, colors by material. Nodes: wind_generator > rotor, head, tail, mast > one node for every part, named like in parts_manifest.json.
The top node turns the CAD axes (z up) to the axes of glTF (y up). Below it all coordinates are the assembly coordinates of the manifest divided by 1000; pivots and axes for the motion are in the manifest under "motion"."""
import json, os, sys
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
COL = {"ASA": (.86, .36, .10, 1, 0, .6), "PETG": (.95, .62, .20, 1, 0, .5), "plain bearing filament": (.95, .92, .55, 1, 0, .5), "steel": (.56, .59, .63, 1, .8, .45), "stainless steel": (.74, .76, .79, 1, .9, .3), "cast iron": (.35, .37, .40, 1, .6, .6), "aluminum": (.80, .82, .85, 1, .85, .35), "aluminum composite": (.93, .94, .95, 1, .1, .4),
       "NdFeB": (.78, .79, .84, 1, 1, .2), "copper": (.80, .42, .20, 1, .9, .35), "epoxy resin": (.90, .84, .58, .55, 0, .2), "carbon fiber": (.07, .07, .08, 1, .2, .4), "glass fiber rod": (.88, .92, .80, 1, 0, .5), "rubber": (.06, .06, .06, 1, 0, .8), "POM": (.96, .96, .94, 1, 0, .4)}
def main():
    man = json.load(open(os.path.join(HERE, "parts_manifest.json"))); sc = trimesh.Scene(base_frame="wind_generator"); up = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float); mats = {}
    for g in ("rotor", "head", "tail", "mast"): sc.graph.update(frame_to=g, frame_from="wind_generator", matrix=up)
    for d in man["parts"]:
        if not d["instances"]: continue
        m = trimesh.load(os.path.join(HERE, d["mesh"])); m.apply_scale(.001); m = trimesh.graph.smooth_shade(m, angle=np.radians(30)); r, gr, b, a, me, ro = COL[d["material"]]
        if d["material"] not in mats: mats[d["material"]] = trimesh.visual.material.PBRMaterial(name=d["material"], baseColorFactor=[r, gr, b, a], metallicFactor=me, roughnessFactor=ro, alphaMode="BLEND" if a < 1 else "OPAQUE", doubleSided=a < 1)
        m.visual = trimesh.visual.TextureVisuals(material=mats[d["material"]])
        for x in d["instances"]: t = np.array(x["transform"], float); t[:3, 3] /= 1000; sc.add_geometry(m, node_name=x["name"], geom_name=d["id"], parent_node_name=x["group"], transform=t)
    f = os.path.join(HERE, "wind_generator.glb"); open(f, "wb").write(sc.export(file_type="glb", include_normals=True, tree_postprocessor=lambda t: t["asset"].update(generator="CadQuery", copyright="Artem Semenov, Magnet Engine License"))); s = os.path.getsize(f) / 1e6; q = trimesh.load(f); e = q.extents; print(f"wind_generator.glb {s:.1f} MB, {len(q.graph.nodes_geometry)} part nodes, size {np.round(e, 2)} m")
    assert s < 12 and all(g in q.graph.nodes for g in ("rotor", "head", "tail", "mast")); return s
if __name__ == "__main__": main()
