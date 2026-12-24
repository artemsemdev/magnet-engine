"""3D scene of version 2: a wind generator on its mast in the open field and four solar modules charge a battery that supplies a house.
Blender -b ../../Magnetic-Generator/08-Blender/anker_system.blend -P build_scene.py      Output: wind_system.blend, wind_system.glb, scene_check.json.   1 Blender unit = 1 m, x east, y north, z up.
House, battery, modules and helpers come from version 1, the wind generator from cad/wind_generator.glb. Sizes: design_params.json. Places of house, mast and cables are an example, not an installation plan."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, bmesh, json, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise as N3
import wind_lib as W
from wind_lib import A, K, HUB, GUY_R, GUY_Z, MAST_R
from anker_lib import box, cyl, lathe, beam, run, wire, link
t0 = time.time(); random.seed(7); S = bpy.context.scene; S.name = "Wind system"; O = bpy.data.objects; C = bpy.data.collections
MX, MY = W.MX, W.MY; WIND = -115.                                                             # mast: place, about 21 m from the house; WIND: direction the wind comes from, degrees from east, counterclockwise
FZ = .12

# ================================================================ take the water version out
for g in ("Stream", "Generator", "Connection box", "Energy flow"): [O.remove(o) for o in list(C[g].all_objects)]; C.remove(C[g])
GONE = ("generator_cable", "sensor_cable", "box_output", "supply_cable", "supply_plug", "supply_24V", "valve_cable", "earth_wire_site", "conduit_mouth_generator", "conduit_generator", "arrester_box", "arrester_gland_earth", "earth_wire_arrester", "generator_line", "buffer_", "house_lamp", "grass_detail", "Ground", "Box light")
for o in list(O):
    if o.name.startswith(GONE): O.remove(o)
for c in list(C):
    if c.name not in A.GROUPS + ["Studio"]: C.remove(c)
A.COLL.update({c.name: c for c in C}); A.GROUP.update({n: O[n] for n in A.GROUPS if n in O}); A.root = O["Energy system"]
for n in ("Wind generator", "Wind connection"): c = A.COLL[n] = C.new(n); S.collection.children.link(c); e = A.GROUP[n] = O.new(n, None); c.objects.link(e); e.parent = A.root
W.make_materials(); [A.new(n, *v) for n, v in A.MATS.items() if n not in bpy.data.materials]; [A.new(n, c_, m_, r_) for n, (c_, m_, r_, x_) in K.MATS.items() if n not in bpy.data.materials]

# ================================================================ ground: flat field, low hills far away
ground = W.ground
far = [2, 5, 9, 15, 24, 36, 52, 72, 98, 130, 170, 220, 280, 350, 430, 530, 660, 820, 1050, 1400]; xs = [-24 - q for q in far[::-1]] + list(np.arange(-24, 14, 1.)) + [14 + q for q in far]; ys = [-24 - q for q in far[::-1]] + list(np.arange(-24, 34, 1.)) + [34 + q for q in far]
v = [(x, y, ground(x, y)) for y in ys for x in xs]; nx = len(xs); f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new("Ground"); me.from_pydata(v, [], f); W.field_material(); me.materials.append(bpy.data.materials["Field"]); me.shade_smooth(); link(O.new("Ground", me), "Site", "ground")
W.trees(A.COLL["Site"], ground)

# ================================================================ mast: tube, foot with hinge, collar, 4 ropes with turnbuckles and concrete blocks
g0 = ground(MX, MY); WG = "Wind generator"; at = lambda r, a, z: Vector((MX + r * math.cos(math.radians(a)), MY + r * math.sin(math.radians(a)), z))
base = O.new("mast_place", None); A.COLL[WG].objects.link(base); base.parent = A.GROUP[WG]; base.location = (MX, MY, g0 + HUB); base.rotation_euler[2] = math.radians(WIND); bpy.context.view_layer.update()
m = W.Machine(coll=A.COLL[WG]); m.root.parent = base; m.pose(13, 15, 0)
lathe("mast_tube_lower", [(MAST_R, 0), (MAST_R, HUB - 1.33 - .16)], (MX, MY, g0 + .16), "Mast steel", WG, part="mast_tube", note="steel tube 76.1 x 3.6")
box("mast_foundation", (.60, .60, .30), (MX, MY, g0 - .06), "Slab concrete", WG, r=.012, part="foundation"); box("mast_base_plate", (.30, .30, .012), (MX, MY, g0 + .096), "Galvanized steel", WG, r=.003, part="mast_foot")
for s in (-1, 1): box(f"mast_hinge_plate_{s}", (.18, .010, .17), (MX, MY + s * .052, g0 + .185), "Galvanized steel", WG, r=.003, part="mast_foot")
cyl("mast_hinge_bolt", .010, .15, (MX, MY, g0 + .22), "Bolt steel", WG, "y", part="mast_foot", note="the mast turns down around this bolt"); lathe("guy_collar", [(MAST_R + .001, 0), (.058, 0), (.058, .05), (MAST_R + .001, .05)][1:3], (MX, MY, g0 + GUY_Z - .03), "Galvanized steel", WG, part="guy_collar")
for k in range(4):
    az = 22 + 90 * k; b = at(GUY_R, az, 0); gz = ground(b.x, b.y); top = at(.062, az, g0 + GUY_Z); foot = Vector((b.x, b.y, gz + .16)); d = (top - foot).normalized(); q = foot + d * .52
    o = box(f"guy_block_{k + 1}", (.70, .70, .60), (b.x, b.y, gz - .235), "Slab concrete", WG, r=.02, rot=(0, 0, math.radians(az)), part="guy_block", note="concrete 0.7 x 0.7 x 0.6 m, almost all of it in the ground"); cyl(f"guy_eye_{k + 1}", .012, .16, (b.x, b.y, gz + .10), "Bolt steel", WG, part="guy_block")
    beam(f"guy_turnbuckle_{k + 1}", foot + d * .10, foot + d * .42, .034, "Galvanized steel", WG, r=.008, part="turnbuckle"); wire(f"guy_rope_{k + 1}", [foot + d * .02, q, top], .0065, "Rope steel", WG, 1., seg=6, part="guy_rope", note="steel rope 8 mm, drawn 13 mm thick")

# ================================================================ connection box and heater on a post at the mast foot
CN = "Wind connection"; a = WIND + 28; P0 = at(.95, a, 0); gz = ground(P0.x, P0.y); R3 = Matrix.Rotation(math.radians(a + 90), 4, "Z"); PL = lambda x, y, z: Matrix.Translation((P0.x, P0.y, gz)) @ R3 @ Vector((x, y, z)); rz = math.radians(a + 90)      # local x right, -y out of the box
def bx(n, sz, l, mt, r=.003, **k): return box(n, sz, PL(*l), mt, CN, r=r, rot=(0, 0, rz), **k)
for s in (-1, 1): bx(f"box_post_{s}", (.05, .05, 1.95), (s * .19, .03, .80), "Galvanized steel", part="box_post")
bx("wind_box", (.40, .20, .50), (0, -.10, 1.22), "Cabinet metal", .006, part="wind_box", note="rectifier, controller, brake relay, fuses; steel cabinet"); bx("wind_box_door", (.37, .008, .47), (0, -.205, 1.22), "Device white", .004, part="wind_box"); bx("wind_box_lock", (.016, .010, .040), (.15, -.212, 1.22), "Battery trim", .003, part="wind_box"); bx("wind_box_lamp", (.022, .014, .022), (-.13, -.212, 1.40), "Status light", .004, part="status_light")["glow"] = 1.
bx("wind_box_roof", (.56, .40, .012), (0, -.07, 1.78), "Galvanized steel", .002, part="box_post"); [bx(f"heater_fin_{i}", (.006, .10, .11), (-.15 + .02 * i, -.05, 1.62), "Gold housing", .001, part="heater", note="dump load: resistors that take the energy when the batteries are full") for i in range(16)]; bx("heater_core", (.33, .045, .05), (0, -.05, 1.62), "Gold housing", .004, part="heater")
for s in (-.10, 0, .10): o = cyl(f"wind_box_gland_{s}", .014, .03, PL(s, -.10, .955), "Gland gray", CN)
run("mast_cable", [PL(0, -.10, .95), PL(0, -.10, .10), PL(0, .25, .04), Vector((MX, MY, 0)) + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * .13 + Vector((0, 0, g0 + .13)), at(.045, a, g0 + .36)], .0085, "Rubber black", CN, part="cable", note="4 x 4 mm2 with sensor wires, comes down inside the mast"); wire("earth_wire_mast", [PL(-.10, -.10, .95), PL(-.12, -.08, .4), PL(-.30, .0, .03)], .003, "Cable earth", CN); cyl("earth_rod", .010, .30, PL(-.30, 0, .05), "Galvanized steel", CN, part="earth_rod")
way = [(P0.x + .1, P0.y - .6), (-7.6, 16), (-6.4, 9.), (-5.9, 5.4), (-1.2, 4.05), (-.52, 3.6), (-.42, 2.93)]; w_ = [PL(.10, -.10, .95), PL(.10, -.10, .12)] + [Vector((x, y, ground(x, y) + .022)) for x, y in way]; long = [w_[0], w_[1]]
for p, q in zip(w_[1:], w_[2:]): n = max(1, int((q - p).length / 1.)); long += [Vector((*(p.lerp(q, i / n)).xy, 0)) for i in range(1, n + 1)]
long = [q if i < 2 else Vector((q.x, q.y, ground(q.x, q.y) + .022)) for i, q in enumerate(long)]; run("wind_conduit", long + [Vector((-.36, 2.93, .20)), Vector((-.10, 2.93, .20))], .020, "Conduit", CN, .18, part="conduit", note="2 x 10 mm2 from the box to the house, 25 m; better in the ground")

# ================================================================ in the house: buffer battery and converter beside the Anker
BB = Vector((.33, 2.60, FZ + .112)); box("buffer_battery", (.33, .172, .215), BB, "Battery trim", "Battery", r=.010, seg=3, part="buffer_battery", note="LiFePO4 25.6 V, about 50 Ah, with battery management"); box("buffer_battery_lid", (.332, .174, .040), BB + Vector((0, 0, .095)), "Drive housing", "Battery", r=.008, seg=3, part="buffer_battery"); box("buffer_battery_label", (.20, .002, .080), BB + Vector((0, -.0865, -.020)), "Label light", "Battery", r=0, part="buffer_battery"); box("buffer_battery_band", (.20, .0024, .014), BB + Vector((0, -.0867, .008)), "Blade orange", "Battery", r=0, part="buffer_battery")
TP, TM = BB + Vector((-.12, .03, .122)), BB + Vector((.12, .03, .122)); [cyl(f"buffer_terminal_{n}", .010, .016, t, mt, "Battery", part="buffer_battery") for n, t, mt in (("plus", TP, "Fuse red"), ("minus", TM, "Battery trim"))]
gl = {n: O[f"arrester_gland_{n}"].matrix_world.translation.copy() for n in ("in_plus", "in_minus", "out_plus", "out_minus")}; zb = max(q.z for q in gl.values()) + .008; xc = sum(q.x for q in gl.values()) / 4; box("converter", (.20, .062, .125), (xc, 3.2 - .034, zb + .062), "Aluminum", "Battery", r=.004, part="converter", note="isolated 24 V to 24 V converter, 12 A")
[box(f"converter_fin_{i}", (.003, .016, .115), (xc - .09 + .012 * i, 3.2 - .072, zb + .062), "Aluminum", "Battery", r=.0008, part="converter") for i in range(16)]; [box(f"converter_flange_{s}", (.24, .004, .018), (xc, 3.2 - .004, zb + .062 + s * .066), "Galvanized steel", "Battery", r=.001, part="converter") for s in (-1, 1)]
for n, t, y in (("plus", TP, 2.945), ("minus", TM, 2.915)):
    mt = "Cable plus" if n == "plus" else "Cable minus"; wire(f"wind_line_{n}", [(-.02, y, .20), (.05, y - .02, .20), (.12, 2.78, .20), (t.x - .02, t.y + .06, t.z + .05), (t.x, t.y, t.z + .012)], .0045, mt, "Cables", part="cable"); g_ = gl["in_" + n]; wire(f"converter_line_{n}", [(t.x, t.y, t.z + .010), (t.x + .02, t.y + .06, t.z + .06), (g_.x, 3.06, .42), (g_.x, g_.y, g_.z - .05), (g_.x, g_.y, g_.z - .01)], .0034, mt, "Cables", part="cable")
for o in list(O):
    if o.name in ("generator_cable_label",): O.remove(o)

# ================================================================ sky, light, camera, label positions
W.Sky(); A.lights(60., 0.); [A.glow(n, 1.) for n in ("meter_display", "smart_meter_light", "battery_light_bar")]; W.sun(38, -36, 1.); S.camera.data.clip_end = 3000.; S.camera.data.clip_start = .05
bpy.context.view_layer.update(); hub = O["hub_dome"].matrix_world.translation; J = m.joint
ANCHOR = {"generator": O["generator_cover_1"].matrix_world.translation + Vector((0, 0, .05)), "rotor": hub, "tail": O["tail_vane"].matrix_world @ (sum((Vector(c) for c in O["tail_vane"].bound_box), Vector()) / 8), "mast": (MX, MY, g0 + 5.2), "guy_rope": at(2.4, 22 + 270, g0 + GUY_Z * .52), "guy_block": at(GUY_R, 22 + 270, .05), "box": PL(0, -.21, 1.25), "heater": PL(0, -.1, 1.62), "cable": (-6.4, 9., .05), "battery": (.86, 2.865, .475), "battery_front": (.86, 2.865, .39), "buffer": BB + Vector((0, -.087, .0)), "converter": (xc, 3.12, zb + .06), "modules": (-3.35, -.05, .67), "house": (2.1, 1.9, 3.5857), "house_socket": (3.31, 3.2, 1.1), "meter": (1.55, 3., 2.07), "refrigerator": (3.71, 2.55, 1.42)}
S["anchors"] = json.dumps({k: [round(float(q), 4) for q in v] for k, v in ANCHOR.items()}); S["mast"] = [MX, MY, g0]; S["wind_from_deg"] = WIND
[bpy.data.texts.remove(t) for t in list(bpy.data.texts)]; bpy.data.texts.new("read me").write(__doc__ + "\nJoints: head turns about z, rotor about its own x (negative = working direction), tail about its own z (0 to -112 degrees).")
W.field_view("system"); W.eevee(1920, 48); bpy.data.orphans_purge(do_recursive=True) if hasattr(bpy.data, "orphans_purge") else None
for sp in [sp for w in bpy.data.workspaces for q in w.screens for r_ in q.areas for sp in r_.spaces if sp.type == "FILE_BROWSER" and sp.params]: sp.params.directory = b"/" * 600; sp.params.directory = b"//"       # no folder of this computer in the file
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=W.HERE + "/wind_system.blend", compress=True, relative_remap=False)

# ================================================================ GLB for the web page: flat colors, light meshes, no grass, no sky
FLAT = ("Base Color", "Normal", "Roughness", "Emission Strength", "Alpha", "Metallic")
for q in bpy.data.materials:                                                                 # colors that a texture makes in the scene become one plain color
    if not q.node_tree: continue
    b = next((x for x in q.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None); u_ = next((x for x in q.node_tree.nodes if x.type == "OUTPUT_MATERIAL"), None)
    if not b or not u_: continue
    [q.node_tree.links.remove(l) for l in list(q.node_tree.links) if l.to_node == b and l.to_socket.name in FLAT]; q.node_tree.links.new(b.outputs[0], u_.inputs["Surface"])
    if q.name == "Magnet poles": K.sockets(b, "Base Color").default_value = K.srgb("#c9c7c0")
    if q.name == "Copper coil": K.sockets(b, "Emission Strength").default_value = 0.
SMALL = ("bolt", "nut", "washer", "screw", "locknut", "hub_stud", "stator_stud", "u_bolt", "root_stud", "lift_rod"); light = {}
def lighter(me, limit):
    """Fewer triangles for a mesh, only in memory; the .blend is already saved."""
    n = sum(len(f.vertices) - 2 for f in me.polygons)
    if n <= limit: return
    o = bpy.data.objects.new("tmp", me); S.collection.objects.link(o); o.modifiers.new("light", "DECIMATE").ratio = limit / n; bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); new.name = me.name + "_light"; new.validate(); bpy.data.objects.remove(o); me.user_remap(new); light[me.name] = [n, sum(len(f.vertices) - 2 for f in new.polygons)]
for me in {o.data for o in m.parts}: lighter(me, 260 if me.name.startswith(SMALL) else 6000)
for me in {o.data for o in O if o.get("part") == "tree"}: lighter(me, 500)
bpy.context.view_layer.update()
for o in bpy.data.objects: o.select_set(o.type in ("MESH", "EMPTY") and o.name not in A.COLL["Studio"].objects)
G = W.HERE + "/wind_system.glb"; bpy.ops.export_scene.gltf(filepath=G, export_format="GLB", use_selection=True, export_extras=True, export_apply=True, export_animations=False, export_yup=True, export_texcoords=False, export_attributes=False)

# ================================================================ check: read the GLB again
raw = open(G, "rb").read(); J = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")]); N = J["nodes"]; name = {q["name"]: i for i, q in enumerate(N)}; up = {c: i for i, q in enumerate(N) for c in q.get("children", [])}; chain = lambda n: [n] + (chain(N[up[name[n]]]["name"]) if name[n] in up else [])
JOINTS = ("wind_generator", "mast", "head", "rotor_axis", "rotor", "tail_hinge", "tail"); tri = sum(J["accessors"][p["indices"]]["count"] // 3 * sum(q.get("mesh") == i for q in N) for i, me in enumerate(J["meshes"]) for p in me["primitives"])
chk = dict(result="", parts=len(m.parts), largest_place_error_mm=round(m.error_mm, 4), joints={n: " < ".join(chain(n)[1:4]) if n in name else "MISSING" for n in JOINTS}, anchors=sorted(ANCHOR), hub_height_m=round(m.root.matrix_world.translation.z - g0, 3), distance_mast_house_m=round(math.hypot(MX - 0, MY - 3.2), 1),
    scale_not_1=[o.name for o in bpy.data.objects if o.type == "MESH" and o.get("part") != "tree" and any(abs(s - 1) > 1e-4 for s in o.scale)], missing_material=[o.name for o in bpy.data.objects if o.type == "MESH" and (not o.data.materials or not all(o.data.materials))], glb_nodes=len(N), glb_triangles=tri, glb_MB=round(len(raw) / 1e6, 2), blend_MB=round(os.path.getsize(W.HERE + "/wind_system.blend") / 1e6, 1), private_path_in_glb=any(x in raw for x in (b"/Users/", b"/home/", b"\\Users\\")))
bad = chk["scale_not_1"] or chk["missing_material"] or chk["private_path_in_glb"] or any(n not in name for n in JOINTS) or "anchors" not in J["scenes"][0].get("extras", {}) or chk["glb_MB"] >= 10 or chain("rotor")[1:3] != ["rotor_axis", "head"] or chain("tail")[1:3] != ["tail_hinge", "head"]
chk["result"] = "fail" if bad else "pass"; json.dump(chk, open(W.HERE + "/scene_check.json", "w"), indent=1); print("CHECK", json.dumps(chk)); print("LIGHTER", len(light), "meshes"); print("BUILD %.0f s" % (time.time() - t0))
