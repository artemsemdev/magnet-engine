"""The view of the whole system: scene/wind_system.glb without its landscape and without the machine, which comes from the CAD in parts that can be clicked.
In the scene the mast stands 21 m from the house, as it should. Here mast, ropes, connection box and heater are moved close to the house, so that all is visible on a phone. The page says so."""
import json, math, os, re, struct
from collect import V1, fail, need, path

FOOT, WIND = (-3.5, -9.0), -152.0          # place of the mast here (x, z) and direction from which the wind comes: 0 = east, counterclockwise
KEEP = ("Battery", "House", "Loads", "Solar", "Cables", "Wind connection", "Wind generator")
DROP = re.compile(r"^(mast_place|wind_conduit|guy_rope_)")          # the ropes are drawn as lines, the long cable is drawn here
GROUP = ((r"heater_", "Dump load"), (r"wind_box|box_post|earth_rod|earth_wire_mast|mast_cable", "Connection box"), (r"guy_|mast_", "Mast"), (r"buffer_|wind_line", "Buffer battery"), (r"converter", "Converter"))
AWAY = ("Mast", "Connection box", "Dump load")
PATHS = ("backup", "backup_2", "backup_3", "to_meter", "house_circuits", "mains")          # routes of the energy flow in the house, as in version 1
# middle of the cables in the house, along which the energy flows (x, y up, z)
INSIDE = dict(line=[(-.02, .20, -2.93), (.08, .19, -2.87), (.15, .24, -2.76), (.42, .40, -2.70), (.45, .37, -2.63)], converter=[(.21, .37, -2.63), (.23, .42, -2.70), (.21, .41, -3.03), (.21, .52, -3.17)], input=[(.28, .53, -3.17), (.27, .32, -3.19), (.32, .17, -3.17), (.47, .18, -3.08), (.58, .25, -3.09)])


def build(D):
    raw = open(need("scene/wind_system.glb"), "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]; N = J["nodes"]; X = J["scenes"][0]["extras"]; again = "Adapt interactive/src/scene_data.py"
    top = {N[c]["name"]: c for i in J["scenes"][0]["nodes"] if N[i]["name"] == "Energy system" for c in N[i]["children"]}
    if set(KEEP) - set(top): fail(f"scene/wind_system.glb has no group {sorted(set(KEEP) - set(top))}. {again}")
    A = {k: (x, z, -y) for k, (x, y, z) in json.loads(X["anchors"]).items()}; mast = (X["mast"][0], X["mast"][2], -X["mast"][1]); turn = math.radians(WIND - X["wind_from_deg"]); c, s = math.cos(turn), math.sin(turn)
    place = lambda p: [FOOT[0] + (p[0] - mast[0]) * c + (p[2] - mast[2]) * s, p[1], FOOT[1] - (p[0] - mast[0]) * s + (p[2] - mast[2]) * c]          # from the scene to this view: turned about the mast and moved
    out = dict(asset=J["asset"], nodes=[], meshes=[], materials=J["materials"], accessors=[], bufferViews=[], scene=0); blob = bytearray(); mesh, acc, made = {}, {}, {}
    def accessor(i):
        if i not in acc:
            a = dict(J["accessors"][i]); v = J["bufferViews"][a["bufferView"]]; size = a["count"] * {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]] * {5126: 4, 5125: 4, 5123: 2}[a["componentType"]]
            at = v.get("byteOffset", 0) + a.pop("byteOffset", 0); blob.extend(b"\0" * (-len(blob) % 4)); out["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=size)); blob.extend(B[at:at + size])
            a["bufferView"] = len(out["bufferViews"]) - 1; out["accessors"].append(a); acc[i] = len(out["accessors"]) - 1
        return acc[i]
    def node(i):
        q = N[i]; o = {k: q[k] for k in ("name", "translation", "rotation", "scale", "extras") if k in q}
        if "mesh" in q:
            if q["mesh"] not in mesh:
                out["meshes"].append(dict(primitives=[dict(attributes={k: accessor(p["attributes"][k]) for k in ("POSITION", "NORMAL")}, indices=accessor(p["indices"]), material=p["material"]) for p in J["meshes"][q["mesh"]]["primitives"]])); mesh[q["mesh"]] = len(out["meshes"]) - 1
            o["mesh"] = mesh[q["mesh"]]
        k = [node(x) for x in q.get("children", []) if not DROP.match(N[x]["name"])]
        if k: o["children"] = k
        out["nodes"].append(o); return len(out["nodes"]) - 1
    for k in KEEP:
        for i in N[top[k]]["children"]:
            q = N[i]["name"]
            if DROP.match(q): continue
            g = next((t for r, t in GROUP if re.match(r, q)), "Mast" if k == "Wind generator" else k) if k in ("Battery", "Cables", "Wind connection", "Wind generator") else k; made.setdefault(g, []).append(node(i))
    lost = {t for _r, t in GROUP} - set(made)
    if lost: fail(f"scene/wind_system.glb has no parts for {sorted(lost)}. {again}")
    kids = []
    for g, L in made.items():
        o = dict(name=g, children=L)
        if g in AWAY: p = place((0, 0, 0)); o |= dict(translation=p, rotation=[0, math.sin(turn / 2), 0, math.cos(turn / 2)])
        out["nodes"].append(o); kids.append(len(out["nodes"]) - 1)
    out["nodes"].append(dict(name="Energy system", children=kids)); names = {q["name"]: q for q in out["nodes"]}
    for q in ("battery_light_bar", "lamp_shade", "meter_display", "floor_slab", "wind_box", "wind_box_lamp", "guy_collar", "mast_tube_lower"):
        if q not in names: fail(f"scene/wind_system.glb has no object {q}. {again}")
    for a, w, r in (("buffer", INSIDE["line"][-1], .25), ("converter", INSIDE["converter"][-1], .12)):
        if math.dist(A[a], w) > r: fail(f"the {a} stands in another place of scene/wind_system.glb now: {A[a]}. {again}")
    v1 = os.path.join(V1, "12-Interactive-HTML", "src", "cache", "flow_paths.json"); a1 = os.path.join(V1, "08-Blender", "anker_system.glb")
    if not os.path.exists(v1) or not os.path.exists(a1): fail("version 1 has no flow_paths.json or no anker_system.glb. Build the page of version 1 once")
    R = json.load(open(v1, encoding="utf-8"))["data"]; h = json.loads(json.loads(re.search(rb'"anchors":("(?:[^"\\]|\\.)*")', open(a1, "rb").read()).group(1)))
    if set(PATHS) - set(R): fail("flow_paths.json of version 1 has no route for " + ", ".join(sorted(set(PATHS) - set(R))))
    for k in ("battery", "meter", "house_socket", "refrigerator"):          # the routes of version 1 are only right when the house is the same
        if math.dist(A[k], (h[k][0], h[k][2], -h[k][1])) > .02: fail(f"{k} stands in another place than in version 1, so the arrows would miss it. {again}")
    T = D["P"]["tower"]; tube = re.search(r"([\d.]+) x ([\d.]+)", T["tube"]); hub = T["hub_height"] / 1000; eyes = [place(q["translation"]) for k, q in sorted(names.items()) if k.startswith("guy_eye_")]
    if len(eyes) != T["guys"]: fail(f"{len(eyes)} ropes in the scene, {T['guys']} in design_params.json")
    box, heat, lamp = place(A["box"]), place(A["heater"]), h["refrigerator_top"]; gland = place(names["wind_box_gland_0.1"]["translation"]) if "wind_box_gland_0.1" in names else [box[0], box[1] - .27, box[2]]
    anchors = dict(mast=[FOOT[0], 4.6, FOOT[1]], box=[box[0], box[1] + .18, box[2]], dump=[heat[0], heat[1] + .12, heat[2]], buffer=list(A["buffer"]), converter=[A["converter"][0], A["converter"][1] + .1, A["converter"][2]], modules=list(A["modules"]), meter=list(A["meter"]), house_socket=list(A["house_socket"]), battery_top=[A["battery"][0], h["battery_top"][2], A["battery"][2]], refrigerator_top=[lamp[0], lamp[2], -lamp[1]])
    out["scenes"] = [dict(nodes=[len(out["nodes"]) - 1])]; out["buffers"] = [dict(byteLength=len(blob))]; j = json.dumps(out, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); blob.extend(b"\0" * (-len(blob) % 4))
    glb = struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)
    return dict(paths={k: R[k] for k in PATHS}, inside=INSIDE, anchors=anchors, foot=FOOT, wind=WIND, hub=hub, guy=T["guy_height"] / 1000, eyes=eyes, gland=gland, box=box, heater=heat, tube=float(tube.group(1)) / 1000, away=round(math.hypot(mast[0], mast[2] + 3))), glb


if __name__ == "__main__":
    import collect, gzip
    c, b = build(collect.project()); print(len(b), "bytes, packed", len(gzip.compress(b, 9)), {k: v for k, v in c.items() if k != "paths"})
