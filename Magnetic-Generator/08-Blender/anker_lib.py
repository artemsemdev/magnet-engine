"""Helpers for the scene "generator and solar modules charge a battery, the battery supplies the house": materials, solids, cables, display modes, cameras.
1 Blender unit = 1 m. x points east, y north, z up. The materials and the camera of the generator model (mg40_lib) are reused."""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix
import mg40_lib as K
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = json.load(open(HERE + "/data/anker_scene.json")); DIM, NUM = DATA["dimensions"], DATA["numbers"]
FLOW = {"sun": "#f0a21c", "water": "#2f86dc", "house": "#2fa35a", "mains": "#7d5bb8"}                       # colors of the energy flow, also used by compose_anker.py
MATS = {  # name: color, metallic, roughness
    "Module frame": ("#1b1d20", .7, .4), "Module back": ("#d8dcde", 0, .5), "Galvanized steel": ("#a9afb3", 1, .45), "Device white": ("#e4e6e7", 0, .4), "Circuit board": ("#1c5b3c", 0, .45), "Label light": ("#f2f4f5", 0, .7), "Stream": ("#3d6f80", 0, .08),
    "Battery gray": ("#484a4d", .10, .45), "Battery trim": ("#1f2225", 0, .5), "Plug black": ("#0f1012", 0, .45), "Cable plus": ("#b3261e", 0, .45), "Cable minus": ("#1f4f96", 0, .45), "Conduit": ("#26292c", 0, .55), "House cable": ("#1a1b1d", 0, .5),
    "Mark sun": (FLOW["sun"], 0, .45), "Mark water": (FLOW["water"], 0, .45), "Plaster": ("#e3e1da", 0, .92), "Cut face": ("#5a5f64", 0, .85), "Roof": ("#4a4442", 0, .8), "Roof inside": ("#e9e6df", 0, .9), "Floor tiles": ("#a8a39a", 0, .55), "Window frame": ("#eef0f0", 0, .4), "Trunking": ("#f1f2f1", 0, .5),
    "Appliance": ("#d5d9dc", .35, .32), "Appliance trim": ("#6f7579", .8, .3), "Cabinet metal": ("#dfe2e2", .1, .45), "Device gray": ("#b9bdbf", 0, .45), "Oak": ("#a8814f", 0, .5), "Pole wood": ("#7a5f42", 0, .8), "Plywood": ("#9c8463", 0, .75), "Stone": ("#84837d", 0, .92), "Slab concrete": ("#a7a69f", 0, .9), "Water pipe black": ("#1b1d1f", 0, .4), "Valve red": ("#c23a2b", 0, .4),
    "Capacitor sleeve": ("#1d2430", 0, .4), "Capacitor stripe": ("#c9ced2", 0, .5), "Capacitor top": ("#c3c7ca", 1, .35), "Diode body": ("#17181a", 0, .4), "Diode band": ("#d9dcde", 0, .4), "Tinned wire": ("#cfd3d5", 1, .28), "Bus bar": ("#c0733f", 1, .3), "Resistor body": ("#5d8fb0", 0, .45), "Fuse red": ("#d8322a", 0, .25), "Gland gray": ("#8b9195", 0, .45), "Box gray": ("#c4c9ca", 0, .5), "Break mark": ("#f4f6f7", 0, .6), "Break edge": ("#22282d", 0, .7), "Grass": ("#8b9668", 0, .8),
    "Drive housing": ("#3a4a5c", 0, .45), "Clear dome": ("#d8e6ea", 0, .15), "Gold housing": ("#c8962e", .9, .32), "Terminal green": ("#2f8f4e", 0, .45), "Trimmer blue": ("#2d62b8", 0, .4), "Control cable": ("#7a7f86", 0, .5), "Display dark": ("#2c3a33", 0, .25), "Copper clad": ("#a9714b", 1, .4)}
sock = K.sockets
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def new(name, col="#888888", met=0., rough=.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m); c = K.srgb(col); K.sockets(b, "Base Color").default_value = c; K.sockets(b, "Metallic").default_value = met; K.sockets(b, "Roughness").default_value = rough; m.diffuse_color = c; m.use_fake_user = True; return m
def math_(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, q in enumerate((a, b, c)):
        if q is None: continue
        if isinstance(q, (int, float)): n.inputs[i].default_value = q
        else: nt.links.new(q, n.inputs[i])
    return n.outputs[0]
def mix(nt, f, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; v = next(q for q in n.inputs if q.type == "VALUE"); cs = [q for q in n.inputs if q.type == "RGBA"]; nt.links.new(f, v) if not isinstance(f, (int, float)) else setattr(v, "default_value", f)
    for s, q in zip(cs, (a, b)): nt.links.new(q, s) if hasattr(q, "node") else setattr(s, "default_value", q)
    return next(o for o in n.outputs if o.type == "RGBA")
def attr(nt, name, kind="OBJECT"): a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = kind; return a.outputs["Fac"]
def noise(nt, scale, detail=6, coord="Object", stretch=None):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; tc = nt.nodes.new("ShaderNodeTexCoord"); src = tc.outputs[coord]
    if stretch: mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow map"; mp.inputs["Scale"].default_value = stretch; nt.links.new(src, mp.inputs["Vector"]); src = mp.outputs["Vector"]
    nt.links.new(src, n.inputs["Vector"]); return next(o for o in n.outputs if o.type == "VALUE")
def bump(nt, b, h, strength, dist=.01): n = nt.nodes.new("ShaderNodeBump"); n.inputs["Strength"].default_value = strength; n.inputs["Distance"].default_value = dist; nt.links.new(h, n.inputs["Height"]); nt.links.new(n.outputs["Normal"], sock(b, "Normal"))
def make_materials():
    K.make_materials()
    for n, v in MATS.items(): new(n, *v)
    # solar cells: 18 x 6 half cells drawn in the shader, in the coordinates of the pane
    m = new("Solar cells", "#0b1526", 0, .12); nt = m.node_tree; b = bsdf(m); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); X, Y_ = sp.outputs["X"], sp.outputs["Y"]
    gx = math_(nt, "LESS_THAN", math_(nt, "PINGPONG", X, .0475), .0016); gy = math_(nt, "LESS_THAN", math_(nt, "PINGPONG", Y_, .0925), .0016); mid = math_(nt, "LESS_THAN", math_(nt, "ABSOLUTE", X), .007); g = math_(nt, "MAXIMUM", math_(nt, "MAXIMUM", gx, gy), mid)
    nt.links.new(mix(nt, g, K.srgb("#0c1a33"), K.srgb("#55606c")), K.sockets(b, "Base Color")); K.sockets(b, "Coat Weight").default_value = .6; K.sockets(b, "Coat Roughness").default_value = .04
    m = new("Gravel", "#8b8a84", 0, .95); nt = m.node_tree; b = bsdf(m); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 60.; no.inputs["Detail"].default_value = 8; tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(mix(nt, next(o for o in no.outputs if o.type == "VALUE"), K.srgb("#8b8a84"), K.srgb("#a9a8a2")), K.sockets(b, "Base Color"))
    lk = lambda nt, a, b: nt.links.new(a, b)
    for n, c in FLOW.items(): m = new("Flow " + n, c, 0, .4); b = bsdf(m); sock(b, "Emission Color").default_value = K.srgb(c); sock(b, "Emission Strength").default_value = .55; m = new("Flow line " + n, c, 0, .5); b = bsdf(m); sock(b, "Emission Color").default_value = K.srgb(c); sock(b, "Emission Strength").default_value = .25
    for n, c, e in (("Light bar", "#a9d8ff", 1.5), ("Status light", "#46d27a", 4.), ("Lamp shade", "#ffe2b0", 3.2), ("Meter display", "#b9dfc2", 1.2)):      # object property "glow" switches the light, 0..1
        m = new(n, "#d9dcdc" if n != "Lamp shade" else "#efe5d3", 0, .5); nt = m.node_tree; b = bsdf(m); sock(b, "Emission Color").default_value = K.srgb(c); lk(nt, math_(nt, "MULTIPLY", attr(nt, "glow"), e), sock(b, "Emission Strength"))
    for n, a, r in (("Window glass", .10, .02), ("Clear cover", .045, .03)): m = new(n, "#d6e4ea", 0, r); sock(bsdf(m), "Alpha").default_value = a; m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    m = new("Cable earth", "#8fae1b", 0, .45); nt = m.node_tree; b = bsdf(m); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); lk(nt, tc.outputs["UV"], sp.inputs[0]); lk(nt, mix(nt, math_(nt, "GREATER_THAN", math_(nt, "PINGPONG", sp.outputs["Y"], .25), .125), K.srgb("#d9c21a"), K.srgb("#2c8a3c")), sock(b, "Base Color"))
    m = new("Conduit", *MATS["Conduit"]); nt = m.node_tree; b = bsdf(m); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); lk(nt, tc.outputs["UV"], sp.inputs[0]); bump(nt, b, math_(nt, "PINGPONG", sp.outputs["X"], .004), 1., .6)                 # corrugated tube, ring every 8 mm
    # ground: two scales of green, fine bump; plaster, concrete and stone with a little structure
    m = new("Meadow", "#5f7a3f", 0, .95); nt = m.node_tree; b = bsdf(m); big, fine = noise(nt, .9, 5), noise(nt, 38., 8); g = mix(nt, big, K.srgb("#73825a"), K.srgb("#969f76")); lk(nt, mix(nt, math_(nt, "MULTIPLY", fine, .55), g, K.srgb("#616b48")), sock(b, "Base Color")); bump(nt, b, fine, .6, .03)
    for n, c, d, s, h in (("Stone", "#6d6c66", "#a19f97", 9., .05), ("Slab concrete", "#9b9a94", "#b4b3ac", 14., .004), ("Plaster", "#dcdad2", "#e8e6df", 40., .002), ("Floor tiles", "#9f9a91", "#b0aba2", 6., .001)): m = bpy.data.materials[n]; nt = m.node_tree; b = bsdf(m); f = noise(nt, s, 8); lk(nt, mix(nt, f, K.srgb(c), K.srgb(d)), sock(b, "Base Color")); bump(nt, b, f, .5, h)
    for n, c, d in (("Oak", "#94703f", "#b98f5b"), ("Pole wood", "#66503a", "#8a6d4e"), ("Plywood", "#8f7857", "#a8906c")): m = bpy.data.materials[n]; nt = m.node_tree; b = bsdf(m); f = noise(nt, 6., 6, "Object", (1.2, 9., 9.)); lk(nt, mix(nt, f, K.srgb(c), K.srgb(d)), sock(b, "Base Color"))
    # stream: dark clear water, ripples along the flow, white where the vertex attribute "foam" is high
    m = new("Stream water", "#2c5a66", 0, .06); nt = m.node_tree; b = bsdf(m); rip = noise(nt, 5., 4, "UV", (1., 2.2, 1.)); fo = noise(nt, 11., 6, "UV", (.22, 2.4, 1.)); f = math_(nt, "MULTIPLY", attr(nt, "foam", "GEOMETRY"), math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", fo, 3.2), 1.05)); c = nt.nodes.new("ShaderNodeClamp"); lk(nt, math_(nt, "MULTIPLY", f, .85), c.inputs[0]); f = c.outputs[0]
    lk(nt, mix(nt, f, K.srgb("#33474a"), K.srgb("#e6eef0")), sock(b, "Base Color")); lk(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", f, .5), .06), sock(b, "Roughness")); bump(nt, b, rip, .5, .05)
    # gravel: single stones of about 2 cm with dark gaps
    m = new("Gravel", "#a5a29a", 0, .95); nt = m.node_tree; b = bsdf(m); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 42.; tc = nt.nodes.new("ShaderNodeTexCoord"); lk(nt, tc.outputs["Object"], vo.inputs["Vector"]); sp = nt.nodes.new("ShaderNodeSeparateColor"); lk(nt, vo.outputs["Color"], sp.inputs[0]); g = mix(nt, sp.outputs[0], K.srgb("#8d8a83"), K.srgb("#c3bfb5")); lk(nt, mix(nt, math_(nt, "MULTIPLY", vo.outputs["Distance"], 1.1), g, K.srgb("#4a4843")), sock(b, "Base Color")); bump(nt, b, math_(nt, "SUBTRACT", 1., vo.outputs["Distance"]), .7, .012)
    m = new("Falling water", "#cfe6ee", 0, .1); nt = m.node_tree; b = bsdf(m); f = noise(nt, 9., 4, "UV", (.5, 6., 1.)); lk(nt, math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", f, .36), 1.8), sock(b, "Alpha")); m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    for m in bpy.data.materials: m.use_fake_user = False

# ---------------------------------------------------------------- solids. Every object gets its real size in the mesh, scale stays 1.
root = None; GROUP = {}; COLL = {}; PARTS = []; MESH = {}
GROUPS = ["Site", "Solar", "House", "Battery", "Loads", "Cables", "Generator", "Connection box", "Stream", "Energy flow"]
def setup():
    """One collection and one empty per group; the empties become the named groups of the GLB file."""
    global root
    S = bpy.context.scene; root = bpy.data.objects.new("Energy system", None); S.collection.objects.link(root)
    for n in GROUPS + ["Studio"]:
        COLL[n] = bpy.data.collections.new(n); S.collection.children.link(COLL[n])
        if n != "Studio": e = GROUP[n] = bpy.data.objects.new(n, None); e.empty_display_size = .2; COLL[n].objects.link(e); e.parent = root
def link(o, g, part=None, note=None, **props):
    COLL[g].objects.link(o)
    if not o.parent: o.parent = GROUP.get(g)
    if part: o["part"] = part
    if note: o["note"] = note
    for k, v in props.items(): o[k] = v
    PARTS.append(o); return o
def finish(bm, name, mat, smooth=.6):
    m = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(m); bm.free()
    for q in (mat if isinstance(mat, (list, tuple)) else [mat]): m.materials.append(bpy.data.materials[q])
    if smooth: m.shade_smooth(); m.set_sharp_from_angle(angle=smooth)
    return m
def box(name, size, loc, mat, g, r=.002, rot=None, parent=None, part=None, note=None, seg=2, **props):
    key = ("box", tuple(round(s, 5) for s in size), r, mat, seg)
    if key not in MESH:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if r > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, min(size) * .45), segments=seg, affect="EDGES", profile=.5)
        MESH[key] = finish(bm, name, mat, .6 if r > 0 else 0)
    o = bpy.data.objects.new(name, MESH[key]); o.location = loc
    if rot: o.rotation_euler = rot
    if parent: o.parent = parent
    return link(o, g, part, note, **props)
def lathe(name, prof, loc, mat, g, rot=None, seg=32, parent=None, part=None, note=None, **props):
    """Solid of revolution about z; prof = [(radius, z), ...] from bottom to top, closed at both ends."""
    key = ("lathe", tuple(prof), mat, seg)
    if key not in MESH:
        bm = bmesh.new(); rings = []
        for rad, z in prof: rings.append([bm.verts.new((rad * math.cos(2 * math.pi * k / seg), rad * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
        for a, b in zip(rings, rings[1:]): [bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for k in range(seg)]
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); MESH[key] = finish(bm, name, mat, .7)
    o = bpy.data.objects.new(name, MESH[key]); o.location = loc
    if rot: o.rotation_euler = rot
    if parent: o.parent = parent
    return link(o, g, part, note, **props)
def cyl(name, rad, h, loc, mat, g, axis="z", c=0., **k):
    """Cylinder centred at loc along an axis, optional chamfer c."""
    p = [(rad, -h / 2), (rad, h / 2)] if not c else [(rad - c, -h / 2), (rad, -h / 2 + c), (rad, h / 2 - c), (rad - c, h / 2)]
    return lathe(name, p, loc, mat, g, rot={"z": None, "x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}[axis], **k)
def prism(name, outline, x0, x1, mat, g, **k):
    """Outline in the y-z plane, extruded along x."""
    bm = bmesh.new(); a = [bm.verts.new((x0, y, z)) for y, z in outline]; b = [bm.verts.new((x1, y, z)) for y, z in outline]; n = len(a); bm.faces.new(a[::-1]); bm.faces.new(b); [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(bpy.data.objects.new(name, finish(bm, name, mat, 0)), g, **k)
def beam(name, p, q, w, mat, g, h=None, r=.003, **k):
    p, q = Vector(p), Vector(q); d = q - p; o = box(name, (w, h or w, round(d.length, 4)), (p + q) / 2, mat, g, r=r, **k); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def text(name, s, loc, size, mat, g, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .0002; o = bpy.data.objects.new(name, cu); COLL["Studio"].objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); m.materials.clear(); m.materials.append(bpy.data.materials[mat]); o = bpy.data.objects.new(name, m); o.location = loc; o.rotation_euler = rot; return link(o, g, "label")

# ---------------------------------------------------------------- cables and pipes as swept meshes with uv = (length in m, 0..1 around)
def rounded(pts, corner=.04, n=7):
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]):
        u, v = a - b, d - b; q = min(corner, u.length * .48, v.length * .48); u.normalize(); v.normalize(); s, e = b + u * q, b + v * q; out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in [i / (n - 1) for i in range(n)]]
    return out + [P[-1]]
def smooth(pts, step=.02):
    """Soft cable through the points (Catmull-Rom, centripetal)."""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        t0 = 0.; t1 = t0 + max((b - a).length, 1e-6) ** .5; t2 = t1 + max((c - b).length, 1e-6) ** .5; t3 = t2 + max((d - c).length, 1e-6) ** .5; n = max(2, int((c - b).length / step))
        for i in range(n):
            t = t1 + (t2 - t1) * i / n; A1 = a * ((t1 - t) / (t1 - t0)) + b * ((t - t0) / (t1 - t0)); A2 = b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1)); A3 = c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2)); B1 = A1 * ((t2 - t) / (t2 - t0)) + A2 * ((t - t0) / (t2 - t0)); B2 = A2 * ((t3 - t) / (t3 - t1)) + A3 * ((t - t1) / (t3 - t1)); out.append(B1 * ((t2 - t) / (t2 - t1)) + B2 * ((t - t1) / (t2 - t1)))
    return out + [P[-2]]
def sweep(name, pts, rad, mat, g, seg=10, **k):
    P = [pts[0]]
    for p in pts[1:]: (p - P[-1]).length > 1e-5 and P.append(p)
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; u = T[0].orthogonal().normalized(); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); rings = []; s = 0.; S = []
    for i, (p, t) in enumerate(zip(P, T)):
        u = (u - t * u.dot(t)).normalized(); v = t.cross(u); s += (p - P[i - 1]).length if i else 0.; S.append(s); rings.append([bm.verts.new(p + rad * (math.cos(2 * math.pi * j / seg) * u + math.sin(2 * math.pi * j / seg) * v)) for j in range(seg)])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(seg):
            f = bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
            for l, q in zip(f.loops, ((S[i], j), (S[i], j + 1), (S[i + 1], j + 1), (S[i + 1], j))): l[uv].uv = (q[0], q[1] / seg)
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); o = bpy.data.objects.new(name, finish(bm, name, mat, 1.)); link(o, g, k.pop("part", "cable"), k.pop("note", "route shown for illustration"), **k); o["length_m"] = round(s, 2); return o
def run(name, pts, rad, mat, g, corner=.06, **k): return sweep(name, rounded(pts, corner), rad, mat, g, **k)
def wire(name, pts, rad, mat, g, step=.02, **k): return sweep(name, smooth(pts, step), rad, mat, g, **k)

# ---------------------------------------------------------------- energy flow: arrows that follow a hidden curve, so that they move with the frame number
def arrow_mesh(kind, size):
    key = ("arrow", kind, size)
    if key not in MESH:
        bm = bmesh.new(); L, rs, rh, h = size, size * .13, size * .30, size * .46; pr = [(rs * .96, -L / 2), (rs, -L / 2 + .02 * L), (rs, L / 2 - h), (rh, L / 2 - h), (rh, L / 2 - h + .02 * L), (rh * .03, L / 2)]; seg = 20; rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), z, r * math.sin(2 * math.pi * k / seg))) for k in range(seg)] for r, z in pr]      # points along +y
        for a, b in zip(rings, rings[1:]): [bm.faces.new((a[k], b[k], b[(k + 1) % seg], a[(k + 1) % seg])) for k in range(seg)]
        bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); MESH[key] = finish(bm, f"arrow {kind} {size}", "Flow " + kind, .7)
    return MESH[key]
def flow(name, kind, pts, size=.24, pitch=.40, speed=.55, corner=.15, tag="", line=0.):
    """Arrows of one length every `pitch` m along the path; speed in m/s at 30 frames a second. line: radius of the line under the arrows, 0 = none."""
    P = rounded(pts, corner, 9); L = sum((b - a).length for a, b in zip(P, P[1:])); n = max(1, round(L / pitch)); cu = bpy.data.curves.new("path " + name, "CURVE"); cu.dimensions = "3D"; cu.use_path = True; sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1)
    for q, p in zip(sp.points, P): q.co = (*p, 1)
    c = bpy.data.objects.new("path " + name, cu); COLL["Energy flow"].objects.link(c); c.parent = GROUP["Energy flow"]; c.hide_render = True; me = arrow_mesh(kind, size); ed = max(size * .7 / L, .02)
    for i in range(n):
        o = bpy.data.objects.new(f"flow_{name}_{i + 1:02d}", me); link(o, "Energy flow", "flow", flow=name, kind=kind, tag=tag or kind); q = o.constraints.new("FOLLOW_PATH"); q.target = c; q.use_curve_follow = True; q.use_fixed_location = True; q.forward_axis = "FORWARD_Y"; q.up_axis = "UP_Z"; f = "fmod(%.5f+frame*%.6f,1)" % ((i + .5) / n, speed / 30 / L)
        q.driver_add("offset_factor").driver.expression = f
        for a in range(3): o.driver_add("scale", a).driver.expression = "min(1,min(%s,1-%s)/%.4f+0.02)" % (f, f, ed)
        o.visible_shadow = False
    if line: o = sweep("flowline_" + name, P, line, "Flow line " + kind, "Energy flow", 10, part="flow_line", note="", path=name, kind=kind, tag=tag or kind); o.visible_shadow = False
    return c

# ---------------------------------------------------------------- display modes, cameras, light
CB = (-6.15, .42, .86)                                                                                     # connection box: center x, face of the board, center z
MODES = ["system", "battery", "box", "flow", "generator", "backup"]
FILES = {"system": "12_anker_system", "battery": "13_anker_battery", "battery_right": "13_anker_battery_right", "box": "14_connection_box", "flow": "15_energy_flow", "generator": "16_generator_at_stream", "backup": "17_night_or_power_cut"}
VIEWS = {  # target, azimuth, elevation, distance, lens
    "system": ((-2.40, .9, .35), -110, 14, 14.4, 38), "battery": ((.56, 3.0, .34), -128, 30, 1.95, 46), "battery_right": ((1.14, 3.05, .32), -60, 14, 1.35, 45), "box": ((CB[0] + .05, CB[1] - .05, CB[2] - .004), -93, 6, 1.12, 64), "flow": ((-2.40, .9, .10), -110, 18, 14.0, 38), "generator": ((-6.86, .62, .64), -110, 15, 3.6, 38), "backup": ((1.80, 2.6, .98), -100, 7, 4.5, 40)}
SUN = {"system": (43, -22, 1.), "battery": (43, -22, .9), "battery_right": (43, -22, .9), "box": (43, -22, .8), "flow": (43, -22, 1.), "generator": (43, -22, 1.), "backup": (-9, 60, 0.)}
def ob(n): return bpy.data.objects[n]
def group(g): return [o for o in bpy.data.collections[g].all_objects if o.type != "EMPTY"]
def show(o, v): o.hide_render = not v; o.hide_viewport = not v
def glow(n, v): o = ob(n); o["glow"] = float(v); o.update_tag()
def make_world():
    W = bpy.data.worlds.new("Sky"); W.use_nodes = True; nt = W.node_tree; bg = next(q for q in nt.nodes if q.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    def ramp(cols):
        r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sp.outputs["Z"], r.inputs["Fac"]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., (*K.srgb(cols[0])[:3], 1); e[1].position, e[1].color = 1., (*K.srgb(cols[2])[:3], 1); q = e.new(.18); q.color = (*K.srgb(cols[1])[:3], 1); return r.outputs["Color"]
    v = nt.nodes.new("ShaderNodeValue"); v.name = v.label = "day"; v.outputs[0].default_value = 1.; nt.links.new(mix(nt, v.outputs[0], ramp(("#4a5d78", "#34445c", "#1e2a3d")), ramp(("#dfe6ea", "#b7cbdb", "#6f9cc4"))), bg.inputs["Color"]); s = nt.nodes.new("ShaderNodeValue"); s.name = s.label = "strength"; s.outputs[0].default_value = .8; nt.links.new(s.outputs[0], bg.inputs["Strength"]); return W
def daylight(elevation, azimuth, sun=1., frame=None):
    """Sun position in degrees (azimuth from south, west positive); sun: 0..1 direct light as a share of a clear winter day."""
    W = bpy.context.scene.world.node_tree.nodes; L = bpy.data.objects["Sun"]; day = max(0., min(1., (elevation + 6) / 14)); e = math.radians(max(elevation, 2.)); a = math.radians(azimuth); d = Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); L.rotation_mode = "QUATERNION"; L.rotation_quaternion = d.to_track_quat("Z", "Y")
    L.data.energy = (4.2 * sun + .0) * max(0., min(1., (elevation + 1) / 5)); W["day"].outputs[0].default_value = day; W["strength"].outputs[0].default_value = 1.5 - (.80 - .22 * sun) * day
    if frame is not None:
        L.keyframe_insert("rotation_quaternion", frame=frame); L.data.keyframe_insert("energy", frame=frame); [W[n].outputs[0].keyframe_insert("default_value", frame=frame) for n in ("day", "strength")]
def lights(room, lamp): ob("Room light").data.energy = room; ob("Lamp light").data.energy = lamp; glow("lamp_shade", 1. if lamp > 0 else 0.)
def set_mode(mode):
    """Shows what belongs to a picture and switches lamps, displays and the lid of the connection box."""
    base = "battery" if mode == "battery_right" else mode; assert base in MODES, mode; night = base == "backup"
    for o in group("Energy flow"): o.type != "CURVE" and show(o, base == "flow")
    [show(o, base != "box") for o in PARTS_BY("lid") + PARTS_BY("lid_screw")]; ob("Box light").data.energy = 9. if base == "box" else 0.
    lights(3. if night else 95. if base == "battery" else 60., 6.5 if night else 0.); [glow(o.name, 1.) for o in PARTS_BY("status_light")]; [glow(n, 0. if night else 1.) for n in ("meter_display", "smart_meter_light")]; glow("battery_light_bar", 1.)
    show(ob("grass_detail"), base in ("generator", "system", "flow", "box"))
def PARTS_BY(p): return [o for o in bpy.data.objects if o.get("part") == p]
def camera(mode): K.aim(bpy.context.scene.camera, *VIEWS[mode]); daylight(*SUN[mode])
def gpu(samples):
    """Cycles on the graphics chip; many transparent layers are needed for the clear covers and the falling water."""
    S = bpy.context.scene; S.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; S.cycles.device = "GPU"; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 24; S.cycles.max_bounces = 8; S.cycles.sample_clamp_indirect = 6.
