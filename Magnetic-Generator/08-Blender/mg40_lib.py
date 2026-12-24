"""Shared Blender helpers for the MG-40 model: materials, display modes, cameras. 1 Blender unit = 1 mm."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion

# ---------------------------------------------------------------- materials: name -> (base color linear, metallic, roughness, extra)
def srgb(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.,)
MATS = {
    "ASA light gray": ("#b4b9bd", 0, .5, {}), "ASA graphite": ("#2b2e31", 0, .55, {}), "ASA blue, rotating": ("#1f6f8b", 0, .5, {}), "PETG gray": ("#7d8488", 0, .35, {}),
    "Steel, zinc plated": ("#b4b8bb", 1, .32, {}), "Steel, ground": ("#d0d3d5", 1, .16, {}), "Cast iron": ("#6d6f71", 1, .55, {}), "Stainless A2": ("#c6c8ca", 1, .24, {}), "Bearing steel": ("#cfd2d4", 1, .12, {}),
    "Brass": ("#c9a24a", 1, .28, {}), "Aluminum": ("#d9dbdd", 1, .38, {}), "NdFeB, nickel plated": ("#d2d0c8", 1, .32, {}), "Copper wire": ("#c0632f", 1, .30, {}),
    "Phase A wire": ("#e39a1b", .6, .35, {}), "Phase B wire": ("#1b9e8f", .6, .35, {}), "Phase C wire": ("#8457c4", .6, .35, {}),
    "Polycarbonate": ("#eef6f8", 0, .05, dict(glass=1.0, alpha=.16)), "NBR rubber": ("#161616", 0, .8, {}), "Electronics": ("#1c5b3c", 0, .45, {}), "Electronics case": ("#22262b", 0, .4, {}),
    "Magnet north": ("#d1352b", 0, .35, {}), "Magnet south": ("#2458b8", 0, .35, {}), "Cut face, plastic": ("#e9c46a", 0, .75, {}), "Cut face, metal": ("#8f979d", .3, .55, {}), "Cut face, copper": ("#c8521c", .3, .5, {}), "Cut face, magnet": ("#9a3b8f", .1, .5, {}),
    "Ghost": ("#9fb4c0", 0, .2, dict(alpha=.025)), "Clear housing": ("#cfe0e8", 0, .08, dict(alpha=.05)), "Water": ("#6fc3e8", 0, .05, dict(alpha=.55, emit=.15)), "Cable": ("#111214", 0, .6, {}), "Gland gray": ("#5a6066", 0, .5, {}), "Box gray": ("#c3c7c9", 0, .5, {}), "Wire plus": ("#b3261e", 0, .45, {}), "Wire minus": ("#1f55a8", 0, .45, {}),
    "Floor": ("#aeb6bc", 0, .75, {}), "Arrow up": ("#d1352b", 0, .4, dict(emit=.35)), "Arrow down": ("#2458b8", 0, .4, dict(emit=.35)),
}
def sockets(n, name): return next(s for s in n.inputs if s.name == name)
def make_materials():
    for name, (col, met, rough, x) in MATS.items():
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = srgb(col)
        sockets(b, "Base Color").default_value = c; sockets(b, "Metallic").default_value = met; sockets(b, "Roughness").default_value = rough; m.diffuse_color = c; m.metallic = met; m.roughness = rough
        if "alpha" in x:
            nt = m.node_tree; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35; mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = x["alpha"]; mr.inputs["To Max"].default_value = min(1, x["alpha"] * 3 + .06)
            nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], sockets(b, "Alpha")); m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True; m.diffuse_color = c[:3] + (.25,)
        if "emit" in x: sockets(b, "Emission Color").default_value = c; sockets(b, "Emission Strength").default_value = x["emit"]
    coil_live(); field_material(); magnet_two_tone()
    for m in bpy.data.materials: m.use_fake_user = True          # modes swap materials, keep the unused ones in the file
def coil_live():
    """Copper wire that lights up with the current. Object properties: cur (-1..1), run (dash position)."""
    m = bpy.data.materials.get("Copper wire, live current") or bpy.data.materials.new("Copper wire, live current"); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    sockets(b, "Base Color").default_value = srgb("#8a4a26"); sockets(b, "Metallic").default_value = .8; sockets(b, "Roughness").default_value = .35
    def at(name, kind): a = N.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = kind; return a.outputs["Fac"]
    def math_(op, a, v=None, **k):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, q in enumerate((a, v)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: Lk.new(q, n.inputs[i])
        return n.outputs[0]
    cur = at("cur", "OBJECT"); ph = math_("SUBTRACT", math_("MULTIPLY", at("s", "GEOMETRY"), 7), at("run", "OBJECT")); dash = math_("ADD", math_("MULTIPLY", math_("COSINE", math_("MULTIPLY", ph, 2 * math.pi)), .5), .5); dash = math_("ADD", math_("MULTIPLY", math_("POWER", dash, 3), .9), .25)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; cs = [q for q in mix.inputs if q.type == "RGBA"]; cs[0].default_value = srgb("#2f8cff"); cs[1].default_value = srgb("#ff7a1a"); Lk.new(math_("GREATER_THAN", cur, 0.), next(q for q in mix.inputs if q.type == "VALUE")); Lk.new(next(o for o in mix.outputs if o.type == "RGBA"), sockets(b, "Emission Color"))
    Lk.new(math_("MULTIPLY", math_("MULTIPLY", math_("ABSOLUTE", cur), dash), 2.4), sockets(b, "Emission Strength"))
def magnet_two_tone():
    """Red half = north end, blue half = south end along the real magnetization (object property mz, in the frame of the magnet)."""
    m = bpy.data.materials.get("Magnet poles") or bpy.data.materials.new("Magnet poles"); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); sockets(b, "Roughness").default_value = .35
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0]); a = N.new("ShaderNodeAttribute"); a.attribute_name = "mz"; a.attribute_type = "OBJECT"
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; Lk.new(sep.outputs["Z"], sub.inputs[0]); sub.inputs[1].default_value = 3.5; mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; Lk.new(sub.outputs[0], mul.inputs[0]); Lk.new(a.outputs["Fac"], mul.inputs[1]); gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; Lk.new(mul.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; cs = [q for q in mix.inputs if q.type == "RGBA"]; cs[0].default_value = srgb("#2458b8"); cs[1].default_value = srgb("#d1352b"); Lk.new(gt.outputs[0], next(q for q in mix.inputs if q.type == "VALUE")); Lk.new(next(o for o in mix.outputs if o.type == "RGBA"), sockets(b, "Base Color"))
def field_material():
    m = bpy.data.materials.get("Field Bz") or bpy.data.materials.new("Field Bz"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Bz_color"; nt.links.new(a.outputs["Color"], sockets(b, "Emission Color")); nt.links.new(a.outputs["Color"], sockets(b, "Base Color")); nt.links.new(a.outputs["Alpha"], sockets(b, "Alpha"))
    sockets(b, "Emission Strength").default_value = .7; sockets(b, "Roughness").default_value = 1; m.surface_render_method = "BLENDED"

# ---------------------------------------------------------------- display modes
MODES = ["assembled", "no_housing", "transparent", "section", "exploded", "rotor", "stator", "magnets", "electrical", "printed", "water"]
HOUSING = {"end_plate_lower", "end_plate_upper", "window_ring", "window_panel", "bearing_cap_upper", "bearing_cap_lower", "electronics_cap", "electronics_lid", "hydro_casing", "inspection_window", "tie_rod", "foot"}
def parts(): return [o for o in bpy.data.objects if o.get("mg40") == "part"]
def show(o, v): o.hide_render = not v; o.hide_viewport = not v
def mat(o, name=None): o.material_slots[0].material = bpy.data.materials[name or o["material_slot"]]
def group(name): c = bpy.data.collections[name]; return list(c.all_objects)
def set_mode(mode, explode=None):
    assert mode in MODES, mode; root = bpy.data.objects["MG-40"]; root["explode"] = float(explode if explode is not None else 1. if mode == "exploded" else 0.); root.update_tag()
    for g in ("Section", "Field", "Water", "Cable", "Connection box", "Leads", "Printed parts catalog"): [show(o, False) for o in group(g)]
    for o in parts():
        k, c = o["part"], o["category"]; mat(o); v = True
        if mode == "no_housing": v = k not in HOUSING and not (c == "fastener" and o["module"] in ("core", "hydro", "electronics") and not o["rotating"])
        elif mode == "transparent": mat(o, "Clear housing") if k in HOUSING and c in ("printed", "cover") else None
        elif mode == "section": v = not o.get("in_section") and not (c == "fastener" and o["cut_zone"])
        elif mode == "rotor": v = o["rotating"]
        elif mode == "stator": v = o["module"] == "stator"; mat(o, "Phase %s wire" % o["phase"]) if k == "coil" else None
        elif mode == "magnets": v = o["rotating"] and o["module"] != "hydro" and k not in ("screw_m3_csk", "nut_m3") and not k.startswith("cage") and o.name != "disc_upper"
        elif mode == "electrical": v = c != "fastener"; mat(o, "Phase %s wire" % o["phase"] if k == "coil" else "Ghost")
        elif mode == "printed": v = False
        elif mode == "water": v = k != "inspection_window" and not (c == "fastener" and o["module"] == "hydro" and not o["rotating"]); mat(o, "Clear housing") if k in ("hydro_casing", "foot") else None
        if mode == "magnets" and k == "magnet": mat(o, "Magnet poles")
        show(o, v)
    if mode == "section": [show(o, True) for o in group("Section")]
    if mode == "magnets": [show(o, o.get("kind") == "arrow") for o in group("Field")]
    if mode == "printed": [show(o, True) for o in group("Printed parts catalog")]
    if mode == "water": [show(o, True) for o in group("Water")]
    if mode == "stator": [show(o, True) for o in group("Leads")]
    if mode in ("assembled", "transparent", "electrical", "water"): [show(o, True) for o in group("Cable")]
    if mode == "electrical": [show(o, not o.name.endswith("_run")) for o in group("Leads") + group("Connection box") + group("Cable")]
    if mode == "transparent": [show(o, True) for o in group("Leads")]
def aim(cam, target, az, el, dist, lens=70, roll=0, shift=(0, 0)):
    a, e = math.radians(az), math.radians(el); t = Vector(target); p = t + dist * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll)); cam.data.lens = lens; cam.data.shift_x, cam.data.shift_y = shift
VIEWS = {  # target, azimuth, elevation, distance, lens, roll
    "assembled": ((0, 0, -40), -62, 20, 1500, 85, 0), "no_housing": ((0, 0, -30), -55, 16, 1250, 85, 0), "transparent": ((20, 10, -40), -55, 18, 1500, 85, 0), "section": ((0, 0, -40), -45, 16, 1420, 85, 0), "exploded": ((0, 0, -89), -52, 12, 2740, 85, 90),
    "rotor": ((0, 0, -44), -55, 24, 1080, 85, 0), "stator": ((0, 0, 8), -60, 46, 1050, 85, 0), "magnets": ((0, 0, -10), -58, 24, 900, 85, 0), "electrical": ((185, 52, -72), -56, 38, 2260, 85, 0), "printed": ((-8, 0, -165), -90, 56, 3420, 85, 0), "water": ((0, 0, -40), -58, 10, 1400, 85, 0)}
