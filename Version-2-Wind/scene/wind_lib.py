"""Shared helpers for the pictures of version 2: the wind generator from the CAD with joints that turn, its colors, the dark stage, the weather outside.
1 Blender unit = 1 m. Machine: x into the wind, z up, origin where the height of the rotor axis meets the yaw axis. Materials and camera of version 1 are reused."""
import bpy, bmesh, json, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, noise as N3
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(HERE); V1 = os.path.join(os.path.dirname(V2), "Magnetic-Generator"); sys.path.insert(0, V1 + "/08-Blender")
import mg40_lib as K, anker_lib as A
P = json.load(open(V2 + "/design_params.json")); MAN = json.load(open(V2 + "/cad/parts_manifest.json")); MOTION = MAN["motion"]
HUB = P["tower"]["hub_height"] / 1e3; GUY_Z = P["tower"]["guy_height"] / 1e3; GUY_R = P["tower"]["anchor_radius"] / 1e3; MAST_R = .0761 / 2; FOLD = abs(MOTION["tail"]["end_deg"])
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x))); mix = lambda p, q, x: p + (q - p) * x; clamp = lambda x, a=0., b=1.: max(a, min(b, x))

# ---------------------------------------------------------------- colors
ORANGE = "#f2560d"
MATS = {  # name: color, metallic, roughness
    "Blade gray": ("#c3c8cb", 0, .42), "Blade orange": (ORANGE, 0, .42), "Cover dark": ("#2b2f33", 0, .5), "Carrier gray": ("#5b6268", 0, .55), "Holder gray": ("#8f979c", 0, .5), "Frame steel": ("#a9b0b5", 1, .42), "Disc steel": ("#b9bec2", 1, .34), "Bolt steel": ("#c4c8cb", 1, .28), "Cast hub": ("#5d6165", 1, .5),
    "Tube aluminum": ("#d5d9dc", 1, .34), "Vane white": ("#dfe2e3", .05, .38), "Carbon": ("#15171a", .1, .32), "Glass fiber": ("#dfe6cf", 0, .5), "Rubber black": ("#141414", 0, .75), "Bush yellow": ("#d9d28a", 0, .5), "Bush white": ("#ececea", 0, .45), "Magnet plated": ("#d2d0c8", 1, .3), "Rope steel": ("#8d9499", 1, .4), "Mast steel": ("#9aa1a6", 1, .45)}
LOOK = {"blade_segment_5": "Blade orange", "blade_segment": "Blade gray", "generator_cover": "Cover dark", "hub_dome": "Cover dark", "yaw_hood": "Cover dark", "vane_saddle": "Cover dark", "angle_cap": "Cover dark", "boom_cap": "Cover dark", "cable_": "Cover dark", "cable_tie": "Bolt steel", "mast_ring": "Cover dark", "magnet_holder": "Holder gray", "stator_carrier": "Carrier gray", "spar_ring": "Holder gray", "jack_plate": "Holder gray",
        "stator_resin": "Resin clear", "coil": "Copper coil", "magnet": "Magnet poles", "rotor_disc": "Disc steel", "stator_plate": "Disc steel", "wheel_hub": "Cast hub", "stub_axle": "Frame steel", "frame": "Frame steel", "mast_tube": "Mast steel", "tail_vane": "Vane white", "tail_boom": "Tube aluminum", "vane_angle": "Tube aluminum", "spar_": "Carbon", "blade_pin": "Glass fiber", "rubber_buffer": "Rubber black", "generator_cable": "Rubber black", "yaw_bush": "Bush yellow", "yaw_washer": "Bush white", "hinge_bush": "Bush white"}
def look(part): hit = [k for k in LOOK if part.startswith(k)]; return LOOK[max(hit, key=len)] if hit else "Bolt steel" if any(part.startswith(q) for q in ("bolt", "nut", "washer", "screw", "locknut", "hub_stud", "stator_stud", "u_bolt", "root_stud", "lift_rod")) else "Frame steel"
def nodes(m): return m.node_tree, A.bsdf(m), K.sockets
def make_materials():
    for n, v in MATS.items(): A.new(n, *v)
    m = A.new("Resin clear", "#e6dcb4", 0, .12); K.sockets(A.bsdf(m), "Alpha").default_value = .10; m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    # magnets: north red, south blue, split in the middle of the 10 mm; object property mz = +1: north looks at the coils
    m = A.new("Magnet poles", "#d1352b", 0, .32); nt, b, S = nodes(m); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); up = A.math_(nt, "GREATER_THAN", A.math_(nt, "MULTIPLY", A.math_(nt, "SUBTRACT", sp.outputs["Z"], .005), A.attr(nt, "mz")), 0.); nt.links.new(A.mix(nt, up, K.srgb("#1f55bd"), K.srgb("#d92d22")), S(b, "Base Color"))
    # copper that lights up with the current: object property cur (-1..1), run (position of the dashes), vertex attribute s (0..1 along the turn)
    m = A.new("Copper coil", "#b4622f", .85, .34); nt, b, S = nodes(m); cur = A.attr(nt, "cur"); ph = A.math_(nt, "SUBTRACT", A.math_(nt, "MULTIPLY", A.attr(nt, "s", "GEOMETRY"), 6.), A.attr(nt, "run")); d = A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", A.math_(nt, "COSINE", A.math_(nt, "MULTIPLY", ph, 2 * math.pi)), .5), .5); d = A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", A.math_(nt, "POWER", d, 3.), .9), .28)
    nt.links.new(A.mix(nt, A.math_(nt, "GREATER_THAN", cur, 0.), K.srgb("#2f8cff"), K.srgb("#ff7a1a")), S(b, "Emission Color")); nt.links.new(A.math_(nt, "MULTIPLY", A.math_(nt, "MULTIPLY", A.math_(nt, "ABSOLUTE", cur), d), 2.6), S(b, "Emission Strength"))
    # printed blades: a hint of the layers; carbon tube: fine weave
    for n in ("Blade gray", "Blade orange", "Cover dark"):
        m = bpy.data.materials[n]; nt, b, S = nodes(m); f = A.noise(nt, 220., 3); A.bump(nt, b, f, .06, .0004)
    m = bpy.data.materials["Carbon"]; nt, b, S = nodes(m); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); a = A.math_(nt, "ARCTAN2", sp.outputs["X"], sp.outputs["Y"]); q = lambda s: A.math_(nt, "SINE", A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", sp.outputs["Z"], 900.), A.math_(nt, "MULTIPLY", a, 12. * s))); w = A.math_(nt, "GREATER_THAN", A.math_(nt, "MULTIPLY", q(1), q(-1)), 0.); nt.links.new(A.mix(nt, w, K.srgb("#101215"), K.srgb("#2c3035")), S(b, "Base Color")); K.sockets(b, "Coat Weight").default_value = .5

# ---------------------------------------------------------------- coil with visible turns, drawn from the outline of the CAD coil
def coil_mesh():
    """Rings of round wire on the surface of the coil body. The body: core with straight legs, winding of 22.9 mm around it."""
    G = P["generator"]; w, h = G["coil_leg_width"], G["stator_thickness"] - 2 * G["stator_skin"]; ri, ro = G["stator_active_inner_radius"] + w, G["stator_active_outer_radius"] - w; half = lambda r: max(.4, (r * math.tan(math.radians(15)) - w - G["coil_gap"] / 2 / math.cos(math.radians(15)) + w * (1 - 1 / math.cos(math.radians(15)))))
    core = [(ri, -half(ri)), (ro, -half(ro)), (ro, half(ro)), (ri, half(ri))]; n = len(core); step = 1.47; r = .70; nr = round((w - 2 * r) / step) + 1; nz = round((h - 2 * r) / step) + 1; bm = bmesh.new(); at = bm.verts.layers.float.new("s")
    def path(d):
        out = []
        for i in range(n):
            a, b, c = Vector(core[i - 1]), Vector(core[i]), Vector(core[(i + 1) % n]); u, v = (b - a).normalized(), (c - b).normalized(); t0, t1 = math.atan2(-u.x, u.y), math.atan2(-v.x, v.y); t1 += 2 * math.pi if t1 < t0 else 0.; out += [b + d * Vector((math.cos(t), math.sin(t))) for t in np.linspace(t0, t1, 7)]
        dense = []
        for p, q in zip(out, out[1:] + out[:1]): k = max(1, int((q - p).length / 12)); dense += [p.lerp(q, j / k) for j in range(k)]
        return dense
    for i in range(nr):
        for j in range(nz):
            if 0 < i < nr - 1 and 0 < j < nz - 1: continue
            d, z = r + (w - 2 * r) * i / (nr - 1), r + (h - 2 * r) * j / (nz - 1); C = path(d); m = len(C); L = np.cumsum([0.] + [(C[(k + 1) % m] - C[k]).length for k in range(m)]); rings = []
            for k in range(m):
                t = (C[(k + 1) % m] - C[k - 1]).normalized(); o = Vector((t.y, -t.x)); ring = []
                for q in range(6): f = q * math.pi / 3; v = bm.verts.new(((C[k].x + o.x * r * math.cos(f)) / 1e3, (C[k].y + o.y * r * math.cos(f)) / 1e3, (z + r * math.sin(f)) / 1e3)); v[at] = L[k] / L[-1]; ring.append(v)
                rings.append(ring)
            for k in range(m): a, b = rings[k], rings[(k + 1) % m]; [bm.faces.new((a[q], a[(q + 1) % 6], b[(q + 1) % 6], b[q])) for q in range(6)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return A.finish(bm, "coil_turns", "Copper coil", 3.)

# ---------------------------------------------------------------- the machine
def matrix(t): M = Matrix(t); M.translation *= .001; return M
def axis_frame(point, axis, along):
    """Frame at a point (mm) with its x or z axis along the given direction."""
    d = Vector(axis).normalized(); q = d.to_track_quat("X", "Z") if along == "x" else d.to_track_quat("Z", "Y"); return Matrix.Translation(Vector(point) / 1e3) @ q.to_matrix().to_4x4()
class Machine:
    """Reads cad/wind_generator.glb. Joints: head turns about z, rotor about its own x, tail about its own z. Parts keep their name, linked parts share one mesh."""
    def __init__(s, coll=None, turns=False, keep=lambda part: True, name="wind_generator"):
        make_materials(); s.coll = coll or bpy.context.scene.collection; old = set(bpy.data.objects); old_m = set(bpy.data.materials); old_me = set(bpy.data.meshes); bpy.ops.import_scene.gltf(filepath=V2 + "/cad/wind_generator.glb"); new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update()
        src = {}
        for o in new: src[o.name.rsplit(".", 1)[0] if o.name[-4:-3] == "." and o.name[-3:].isdigit() else o.name] = o; o.name = "import " + o.name
        E = s.joint = {}
        def empty(n, parent, M): e = bpy.data.objects.new(n, None); e.empty_display_size = .1; s.coll.objects.link(e); e.parent = parent; e.matrix_local = M; E[n] = e; return e
        root = s.root = empty(name, None, Matrix()); I4 = Matrix(); mast = empty("mast", root, I4); head = empty("head", root, I4); R_, T_ = axis_frame(MOTION["rotor"]["point"], MOTION["rotor"]["axis"], "x"), axis_frame(MOTION["tail"]["point"], MOTION["tail"]["axis"], "z"); empty("rotor", empty("rotor_axis", head, R_), I4); empty("tail", empty("tail_hinge", head, T_), I4)
        rest = {"mast": I4, "head": I4, "rotor": R_, "tail": T_}; s.parts = []; s.of = {}; s.rest = rest
        for d in MAN["parts"]:
            if not d["instances"] or not keep(d["id"]): continue
            first = d["instances"][0]
            if first["name"] not in src: print("NOT IN THE GLB", d["id"]); continue
            o = src[first["name"]]; me = o.data.copy(); me.name = d["id"]; me.transform(matrix(first["transform"]).inverted() @ o.matrix_world)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bm.to_mesh(me); bm.free()
            if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
            for u in list(me.uv_layers): me.uv_layers.remove(u)
            me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32)); me.materials.clear(); me.materials.append(bpy.data.materials[look(d["id"])])
            if d["id"] == "coil" and turns: bpy.data.meshes.remove(me); me = coil_mesh()
            for x in d["instances"]:
                q = bpy.data.objects.new(x["name"], me); s.coll.objects.link(q); q.parent = E[x["group"]]; q.matrix_local = rest[x["group"]].inverted() @ matrix(x["transform"]); q["part"] = d["id"]; q["group"] = x["group"]; q["category"] = d["category"]; s.parts.append(q); s.of.setdefault(d["id"], []).append(q)
                if d["id"] == "magnet": q["mz"] = 1. if int(x["name"][-2:]) % 2 else -1.
                if d["id"] == "coil": q["cur"] = 0.; q["run"] = 0.; q["phase"] = x["name"][-1]
        [bpy.data.objects.remove(o) for o in new]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if m not in old_me and m.users == 0]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials) if m not in old_m and m.users == 0]
        bpy.context.view_layer.update(); at = {x["name"]: matrix(x["transform"]).translation for d in MAN["parts"] for x in d["instances"]}; s.error_mm = max((q.matrix_world.translation - at[x]).length * 1e3 for q in s.parts for x in [q.name.split(".")[0]]); assert s.error_mm < .05, s.error_mm
    def pose(s, yaw=0., spin=0., fold=0.):
        """yaw: degrees, counterclockwise from above, 0 = rotor axis along x of the root. spin: degrees in working direction, clockwise seen from the wind. fold: 0 (working) to 112 (storm)."""
        for n, a, v in (("head", 2, yaw), ("rotor", 0, -spin), ("tail", 2, -fold)): s.joint[n].rotation_euler[a] = math.radians(v)
    def key(s, frame):
        for n in ("head", "rotor", "tail"): s.joint[n].keyframe_insert("rotation_euler", frame=frame)
    def show(s, test): [A.show(o, bool(test(o))) for o in s.parts]
def linear(*obs):
    """Straight lines between the keys, so that motion blur sees an even speed."""
    for o in obs:
        for d in (o, o.data):
            ad = getattr(d, "animation_data", None)
            if not ad or not ad.action: continue
            for l in ad.action.layers:
                for st in l.strips:
                    for b in st.channelbags: [setattr(k, "interpolation", "LINEAR") for f in b.fcurves for k in f.keyframe_points]

# ---------------------------------------------------------------- dark stage
class Stage:
    def __init__(s, back=(.0105, .0150, .0215, 1.), glow=(.021, .034, .050, 1.)):
        """Dark background with a soft light behind the machine; the metal sees softboxes that the camera does not see."""
        S = bpy.context.scene; W = bpy.data.worlds.new("Stage"); S.world = W; W.use_nodes = True; nt = W.node_tree; N, L = nt.nodes, nt.links; out = next((n for n in N if n.type == "OUTPUT_WORLD"), None) or N.new("ShaderNodeOutputWorld"); bg = next((n for n in N if n.type == "BACKGROUND"), None) or N.new("ShaderNodeBackground")
        tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Window"], sp.inputs[0]); M = lambda op, a, b=None: A.math_(nt, op, a, b); s.cx = N.new("ShaderNodeValue"); s.cx.outputs[0].default_value = .5; dx = M("MULTIPLY", M("SUBTRACT", sp.outputs["X"], s.cx.outputs[0]), 1.5); dy = M("SUBTRACT", sp.outputs["Y"], .5); r = M("SQRT", M("ADD", M("MULTIPLY", dx, dx), M("MULTIPLY", dy, dy)))
        s.halo = N.new("ShaderNodeValue"); s.halo.outputs[0].default_value = 1.; f = M("MULTIPLY", M("POWER", M("MAXIMUM", M("SUBTRACT", 1., M("MULTIPLY", r, 1.25)), 0.), 2.), s.halo.outputs[0]); L.new(A.mix(nt, f, back, glow), bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.
        b2 = N.new("ShaderNodeBackground"); s.env = b2; sv = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sv.inputs[0]); ramp = N.new("ShaderNodeValToRGB"); L.new(M("MULTIPLY", M("ADD", sv.outputs["Z"], 1.), .5), ramp.inputs["Fac"]); e = ramp.color_ramp.elements; e[0].position, e[0].color = .30, (.012, .018, .026, 1); e[1].position, e[1].color = .95, (.62, .70, .80, 1); q = e.new(.62); q.color = (.10, .13, .17, 1); L.new(ramp.outputs["Color"], b2.inputs["Color"])
        lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(b2.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
        s.lights = {}
        for n, col in (("key", (1., .93, .84)), ("fill", (.80, .90, 1.)), ("rim", (.55, .76, 1.)), ("rim2", (1., .62, .36))):
            l = bpy.data.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.color = col; l.use_shadow = True; o = bpy.data.objects.new(n, l); S.collection.objects.link(o); s.lights[n] = o
        c = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); c.data.clip_start = .02; c.data.clip_end = 200; S.collection.objects.link(c); S.camera = c
    def place(s, target, scale=1., az=0.):
        """Lights around a target. scale: distance in units of the standard set for a 2.4 m rotor; az turns the set."""
        t = Vector(target)
        for n, (a, e, d, sx, sy) in dict(key=(-38, 42, 3.6, 1.8, 1.8), fill=(48, 8, 4.0, 2.6, 2.6), rim=(158, 38, 3.4, 2.4, .9), rim2=(-142, 12, 3.4, .7, 2.6)).items(): o = s.lights[n]; q = math.radians(a + az), math.radians(e); p = t + d * scale * Vector((math.cos(q[1]) * math.cos(q[0]), math.cos(q[1]) * math.sin(q[0]), math.sin(q[1]))); o.location = p; o.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); o.data.size, o.data.size_y = sx * scale, sy * scale
        s.scale = scale
    def light(s, key=1., fill=1., rim=1., env=1.):
        for n, v in dict(key=260 * key, fill=60 * fill, rim=330 * rim, rim2=150 * rim).items(): s.lights[n].data.energy = v * s.scale ** 2
        s.env.inputs["Strength"].default_value = .55 * env; s.halo.outputs[0].default_value = env
def cam(p, q, x, shift=(0, 0)):
    """Camera between two views (target, azimuth, elevation, distance, lens); the distance changes evenly for the eye."""
    K.aim(bpy.context.scene.camera, tuple(mix(u, v, x) for u, v in zip(p[0], q[0])), mix(p[1], q[1], x), mix(p[2], q[2], x), math.exp(mix(math.log(p[3]), math.log(q[3]), x)), mix(p[4], q[4], x), 0, shift)
def eevee(width, samples, blur=0., steps=4):
    S = bpy.context.scene; R = S.render; R.engine = "BLENDER_EEVEE"; e = S.eevee; e.taa_render_samples = samples; e.use_raytracing = True; e.use_shadows = True; e.shadow_step_count = 6; R.resolution_x, R.resolution_y, R.resolution_percentage = width, width * 9 // 16, 100; R.image_settings.file_format = "JPEG"; R.image_settings.quality = 94; R.use_stamp = False; R.use_stamp_filename = False; R.use_persistent_data = True; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; R.fps = 30
    R.use_motion_blur = blur > 0; R.motion_blur_shutter = max(blur, .01); e.motion_blur_steps = steps
def render(path):
    R = bpy.context.scene.render; R.filepath = path; bpy.ops.render.render(write_still=True)

# ================================================================ outside: ground, sky, weather
MX, MY = -9., 22.                                                                            # place of the mast, about 21 m from the house
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
def ground(x, y):
    """Height of the ground: flat at house and mast, soft waves in the field, low hills far away."""
    d = math.hypot(x, y); return -.012 * sm(6, 12, d) + .16 * N3.noise(Vector((x * .055, y * .055, 7.))) * sm(8, 26, math.hypot(x + .6, y - 1.6)) * sm(1.5, 6., math.hypot(x - MX, y - MY)) + sm(110, 480, d) * 15 * max(0., .32 + N3.noise(Vector((x * .0024, y * .0024, 3.))))
def value(nt, name, v=0.): n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name; n.outputs[0].default_value = v; return n.outputs[0]
def rgb(nt, name, c="#ffffff"): n = nt.nodes.new("ShaderNodeRGB"); n.name = n.label = name; n.outputs[0].default_value = K.srgb(c); return n.outputs[0]
def haze(m, dist):
    """Far things get the color of the air."""
    nt = m.node_tree; b = A.bsdf(m); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); c = nt.nodes.new("ShaderNodeCameraData"); f = A.math_(nt, "SUBTRACT", 1., A.math_(nt, "EXPONENT", A.math_(nt, "MULTIPLY", A.math_(nt, "MAXIMUM", A.math_(nt, "SUBTRACT", c.outputs["View Distance"], 30.), 0.), -1. / dist))); e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(rgb(nt, "haze", "#c3d3df"), e.inputs[0]); x = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(f, x.inputs[0]); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs["Surface"])
def field_material():
    m = A.new("Field", "#6f8450", 0, .95); nt, b, S = nodes(m); big, mid, fine = A.noise(nt, .16, 4), A.noise(nt, 1.3, 5), A.noise(nt, 30., 6); g = A.mix(nt, mid, K.srgb("#66793f"), K.srgb("#8d9c5c")); g = A.mix(nt, A.math_(nt, "MULTIPLY", big, .8), g, K.srgb("#7f8a4c")); g = A.mix(nt, A.math_(nt, "MULTIPLY", fine, .6), g, K.srgb("#4e5c32"))
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = .0085; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], sp.inputs[0]); far = nt.nodes.new("ShaderNodeVectorMath"); far.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], far.inputs[0]); k = A.math_(nt, "MULTIPLY", A.math_(nt, "GREATER_THAN", next(o for o in far.outputs if o.name == "Value"), 78.), .75)
    crop = A.mix(nt, A.math_(nt, "GREATER_THAN", sp.outputs[0], .55), K.srgb("#6d8245"), K.srgb("#a59c61")); crop = A.mix(nt, A.math_(nt, "GREATER_THAN", sp.outputs[1], .72), crop, K.srgb("#7d6a4d")); g = A.mix(nt, k, g, crop); snow = value(nt, "snow", 0.); sn = A.mix(nt, mid, K.srgb("#e3e9ef"), K.srgb("#f3f6f8")); nt.links.new(A.mix(nt, snow, g, sn), S(b, "Base Color"))
    h = A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", fine, A.math_(nt, "SUBTRACT", 1., A.math_(nt, "MULTIPLY", snow, .92))), A.math_(nt, "MULTIPLY", mid, A.math_(nt, "MULTIPLY", snow, 1.6))); A.bump(nt, b, h, .6, .05); haze(m, 900.); return m
def trees(coll, height=ground, seed=5):
    """Hedges and small woods, 110 m and more away: open land."""
    r = random.Random(seed); m = A.new("Leaves", "#4a6136", 0, .9); nt, b, S = nodes(m); f = A.noise(nt, 1.1, 5); geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sp.inputs[0]); up = A.math_(nt, "MULTIPLY", A.math_(nt, "MAXIMUM", A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", sp.outputs["Z"], 1.4), A.math_(nt, "SUBTRACT", f, .55)), 0.), value(nt, "snow", 0.)); cl = nt.nodes.new("ShaderNodeClamp"); nt.links.new(up, cl.inputs[0]); nt.links.new(A.mix(nt, cl.outputs[0], A.mix(nt, f, K.srgb("#2f4425"), K.srgb("#5f7640")), K.srgb("#edf1f4")), S(b, "Base Color")); A.bump(nt, b, A.noise(nt, 3., 6), .9, .5); haze(m, 520.); M = []
    for k in range(6):
        bm = bmesh.new()
        if k < 3:                                                                            # spruce: skirts of branches
            for i in range(7): z = 1.2 + i * 1.75; rad = (3.0 - i * .40) * r.uniform(.9, 1.1); q = bmesh.ops.create_cone(bm, segments=14, radius1=rad, radius2=rad * .18, depth=2.9, cap_ends=True); [setattr(v, "co", v.co + Vector((0, 0, z + 1.2)) + .35 * N3.noise_vector(v.co * 1.3 + Vector((k * 9, i, 0)))) for v in q["verts"]]
        else:                                                                                # broad tree: several round crowns
            for i in range(9): c = Vector((r.gauss(0, 1.7), r.gauss(0, 1.7), 5.5 + r.uniform(-1.6, 2.8))); rad = r.uniform(1.6, 2.5); q = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=rad); [setattr(v, "co", v.co * (1 + .34 * N3.noise(v.co * .9 + c) + .16 * N3.noise(v.co * 2.6 + c)) + c) for v in q["verts"]]
            q = bmesh.ops.create_cone(bm, segments=8, radius1=.32, radius2=.2, depth=5, cap_ends=True); [setattr(v, "co", v.co + Vector((0, 0, 2.3))) for v in q["verts"]]
        M.append(A.finish(bm, f"tree_{k + 1}", "Leaves", .8 if k < 3 else 3.))
    for c in range(26):
        t = r.uniform(0, 2 * math.pi); d = r.uniform(130, 420); line = r.uniform(0, math.pi); big = r.random() < .35
        for q in range(r.randrange(7, 22)):
            s = r.uniform(-1, 1) * (30 if big else 45); x, y = d * math.cos(t) + s * math.cos(line) + r.gauss(0, 12 if big else 1.5), d * math.sin(t) + s * math.sin(line) + r.gauss(0, 12 if big else 1.5)
            if math.hypot(x, y) < 112: continue
            o = bpy.data.objects.new("tree", M[r.randrange(3) + (0 if big or c % 5 == 0 else 3)]); coll.objects.link(o); o.location = (x, y, height(x, y) - .2); o.rotation_euler[2] = r.uniform(0, 6.28); z = r.uniform(.65, 1.15); o.scale = (z, z, z * r.uniform(.9, 1.15)); o["part"] = "tree"; A.GROUP.get("Site") and setattr(o, "parent", A.GROUP["Site"])
SKY = {  # colors of zenith, horizon, bright and dark side of the clouds, share of clouds, strength, air color for far things
    "day": ("#2c6cc4", "#a6cdf0", "#ffffff", "#b9c8d8", .66, 1.25, "#a9c4dc"), "storm": ("#2c3540", "#7d8a92", "#7b8791", "#38414b", 1.0, .62, "#56626c"), "winter": ("#02245e", "#8fb4d6", "#dfe6ee", "#7d94b2", .36, .78, "#7f9fbe")}
def Sky():
    W = bpy.data.worlds.new("Weather"); bpy.context.scene.world = W; W.use_nodes = True; nt = W.node_tree; N, L = nt.nodes, nt.links; bg = next((n for n in N if n.type == "BACKGROUND"), None) or N.new("ShaderNodeBackground"); out = next((n for n in N if n.type == "OUTPUT_WORLD"), None) or N.new("ShaderNodeOutputWorld"); L.new(bg.outputs[0], out.inputs[0]); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); M = lambda op, a, b=None, c=None: A.math_(nt, op, a, b, c)
    z = M("MAXIMUM", sp.outputs["Z"], 0.); sky = A.mix(nt, M("POWER", z, .55), rgb(nt, "horizon"), rgb(nt, "zenith")); q = M("ADD", z, .10); ox, oy = value(nt, "cloud_x"), value(nt, "cloud_y")
    def cloud(dx, dy):
        cv = N.new("ShaderNodeCombineXYZ"); L.new(M("ADD", M("DIVIDE", sp.outputs["X"], q), M("ADD", ox, dx)), cv.inputs[0]); L.new(M("ADD", M("DIVIDE", sp.outputs["Y"], q), M("ADD", oy, dy)), cv.inputs[1]); L.new(value(nt, "cloud_z"), cv.inputs[2]); no = N.new("ShaderNodeTexNoise"); no.name = "cloud noise"; no.inputs["Scale"].default_value = .42; no.inputs["Detail"].default_value = 9.; no.inputs["Roughness"].default_value = .52; L.new(cv.outputs[0], no.inputs["Vector"]); return next(o for o in no.outputs if o.type == "VALUE")
    n0, n1 = cloud(0., 0.), cloud(.22, -.26); th = M("SUBTRACT", .80, M("MULTIPLY", value(nt, "cover", .5), .52)); f = N.new("ShaderNodeMapRange"); f.interpolation_type = "SMOOTHSTEP"; L.new(n0, f.inputs["Value"]); L.new(th, f.inputs["From Min"]); L.new(M("ADD", th, .17), f.inputs["From Max"]); fade = M("MINIMUM", M("MULTIPLY", z, 14.), 1.); s = N.new("ShaderNodeMapRange"); L.new(M("SUBTRACT", n0, n1), s.inputs["Value"]); s.name = "cloud shade"; s.inputs["From Min"].default_value = -.10; s.inputs["From Max"].default_value = .12
    cl = A.mix(nt, s.outputs[0], rgb(nt, "cloud_dark"), rgb(nt, "cloud_light")); col = A.mix(nt, M("MULTIPLY", f.outputs[0], fade), sky, cl); L.new(col, bg.inputs["Color"]); L.new(value(nt, "strength", 1.), bg.inputs["Strength"]); weather("day"); return W
def weather(kind, light=1., cover=None):
    c = SKY[kind]; N = bpy.context.scene.world.node_tree.nodes
    for n, v in zip(("zenith", "horizon", "cloud_light", "cloud_dark"), c): N[n].outputs[0].default_value = K.srgb(v)
    N["cloud shade"].inputs["From Min"].default_value, N["cloud shade"].inputs["From Max"].default_value = (-.22, .26) if kind == "storm" else (-.10, .12); N["cover"].outputs[0].default_value = c[4] if cover is None else cover; N["strength"].outputs[0].default_value = c[5] * light
    for m in bpy.data.materials:
        if m.node_tree and "haze" in m.node_tree.nodes: h = K.srgb(c[6]); m.node_tree.nodes["haze"].outputs[0].default_value = tuple(q * light * c[5] for q in h[:3]) + (1,)
def clouds(x, y, z=0.): N = bpy.context.scene.world.node_tree.nodes; N["cloud_x"].outputs[0].default_value, N["cloud_y"].outputs[0].default_value, N["cloud_z"].outputs[0].default_value = x, y, z
def snowy(v):
    for m in bpy.data.materials:
        if m.node_tree and "snow" in m.node_tree.nodes: m.node_tree.nodes["snow"].outputs[0].default_value = v
def sun(elevation, azimuth, strength=1., color=(1., .96, .90), soft=.6):
    """azimuth in degrees from south, west positive"""
    L = bpy.data.objects["Sun"]; e, a = math.radians(elevation), math.radians(azimuth); d = Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); L.rotation_mode = "QUATERNION"; L.rotation_quaternion = d.to_track_quat("Z", "Y"); L.data.energy = 4.2 * strength; L.data.color = color; L.data.angle = math.radians(soft)
def eye(pos, azimuth, pitch, lens, shift=(0, 0)):
    """Camera at a place, looking in a direction (degrees)."""
    c = bpy.context.scene.camera; a, e = math.radians(azimuth), math.radians(pitch); d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); c.rotation_mode = "QUATERNION"; c.location = pos; c.rotation_quaternion = d.to_track_quat("-Z", "Y"); c.data.lens = lens; c.data.shift_x, c.data.shift_y = shift
VIEWS = {"system": ((-3., -22., 2.3), 88.2, 2.5, 60), "machine": ((-7.6, 11.5, 1.5), 97.5, 27, 38)}
def field_view(name): eye(*VIEWS[name])
def grass(n, area, seed=3, h=(.07, .17), free=lambda x, y: True, blades=7):
    """One mesh of bent blades; the material moves the tips (node "time")."""
    r = np.random.default_rng(seed); x0, x1, y0, y1 = area; X = r.uniform(x0, x1, n); Y = r.uniform(y0, y1, n); keep = np.array([free(a, b) and N3.noise(Vector((a * .5, b * .5, 4.))) > -.42 for a, b in zip(X, Y)]); X, Y = X[keep], Y[keep]; n = len(X); Z = np.array([ground(a, b) for a, b in zip(X, Y)]) - .01
    T = np.repeat(np.arange(n), blades); k = len(T); H = np.repeat(r.uniform(*h, n), blades) * r.uniform(.55, 1.15, k); an = r.uniform(0, 2 * np.pi, k); b = r.uniform(.12, .6, k) * H; w = r.uniform(.0030, .0060, k); ro = r.uniform(0, .05, k); dx, dy = np.cos(an), np.sin(an); px, py, pz = X[T] + ro * dx, Y[T] + ro * dy, Z[T]; V = np.zeros((k, 5, 3)); G = np.zeros((k, 5))
    for i, (t, s, q) in enumerate(((0, 1, 1.), (0, -1, 1.), (.55, 1, .8), (.55, -1, .8), (1., 0, 0.))): V[:, i, 0] = px + dx * b * t * t - dy * w * s * q; V[:, i, 1] = py + dy * b * t * t + dx * w * s * q; V[:, i, 2] = pz + H * t * (1 - .15 * t); G[:, i] = H * t ** 1.6
    o_ = np.arange(k)[:, None] * 5; F = np.concatenate([o_ + [0, 1, 3], o_ + [0, 3, 2], o_ + [2, 3, 4]], 1).reshape(-1, 3); me = bpy.data.meshes.new("grass_field"); me.vertices.add(k * 5); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F)) * 3); me.update(calc_edges=True)
    at = me.attributes.new("bend", "FLOAT", "POINT"); at.data.foreach_set("value", G.ravel().astype(np.float32)); at = me.attributes.new("tone", "FLOAT", "POINT"); at.data.foreach_set("value", np.repeat(r.uniform(0, 1, n)[T] * .7 + r.uniform(0, .3, k), 5).astype(np.float32))
    m = A.new("Grass blades", "#7f9450", 0, .7); nt, bs, S = nodes(m); nt.links.new(A.mix(nt, A.attr(nt, "tone", "GEOMETRY"), K.srgb("#5d7237"), K.srgb("#a5ad68")), S(bs, "Base Color")); S(bs, "Transmission Weight").default_value = 0.; tm = value(nt, "time"); power = value(nt, "power", .35); tc = nt.nodes.new("ShaderNodeNewGeometry"); no = nt.nodes.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = .55; no.inputs["Detail"].default_value = 3.; nt.links.new(tc.outputs["Position"], no.inputs["Vector"]); nt.links.new(tm, no.inputs["W"]); g = A.math_(nt, "MULTIPLY", A.math_(nt, "MULTIPLY", A.math_(nt, "SUBTRACT", next(o for o in no.outputs if o.type == "VALUE"), .30), 3.2), A.math_(nt, "MULTIPLY", A.attr(nt, "bend", "GEOMETRY"), power)); cv = nt.nodes.new("ShaderNodeCombineXYZ"); a_ = math.radians(65); nt.links.new(A.math_(nt, "MULTIPLY", g, math.cos(a_)), cv.inputs[0]); nt.links.new(A.math_(nt, "MULTIPLY", g, math.sin(a_)), cv.inputs[1]); nt.links.new(A.math_(nt, "MULTIPLY", g, -.25), cv.inputs[2]); nt.links.new(cv.outputs[0], next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL").inputs["Displacement"]); m.displacement_method = "DISPLACEMENT"; me.materials.append(m); o = bpy.data.objects.new("grass_field", me); bpy.data.collections["Site"].objects.link(o); return m.node_tree.nodes
