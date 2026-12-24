"""Shots for the film of version 2.
Blender -b -P shots.py -- <shot> <out dir> <width> <samples> <first> <last> <step>       shots: spiral hero print generator end (dark stage), field storm winter (outside, needs wind_system.blend from build_scene.py)
Every picture is a function of its frame number, so any part can be rendered alone. Illustration, not a test. Speeds are slowed down for the eye."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, bmesh, math, time
import numpy as np
from mathutils import Vector, Matrix
import wind_lib as W
from wind_lib import K, A, ease, mix, clamp
a = sys.argv[sys.argv.index("--") + 1:]; shot, out, width, samples, first, last, step = a[0], os.path.abspath(a[1]), *map(int, a[2:7])
LENGTH = dict(spiral=60, hero=150, print=150, generator=130, end=240, field=145, storm=300, winter=150); OUTSIDE = shot in ("field", "storm", "winter"); n = LENGTH[shot]; blur, bsteps, keyed = 0., 4, []
u = lambda f, p, q: clamp((f - p) / (q - p))
if OUTSIDE: bpy.ops.wm.open_mainfile(filepath=W.HERE + "/wind_system.blend")
else: bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; O = bpy.data.objects

# ================================================================ dark stage
if shot == "spiral":                                                                        # own generic shape: three sheets, each rolled around the shaft like a snail shell and pulled out to a cone
    W.make_materials(); st = W.Stage(); hub = O.new("spiral", None); S.collection.objects.link(hub); R0, LX, NU, NV = 1.0, 1.05, 96, 14
    m = A.new("Sheet", "#d8dcdf", .92, .30); nt, b, k = W.nodes(m); lw = A.noise(nt, 3., 4, "Object", (1., 60., 60.)); nt.links.new(A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", lw, .16), .20), k(b, "Roughness")); A.new("Edge", W.ORANGE, 0, .4)
    def sheet(q, v):
        """q: 0 at the nose .. 1 at the rim, v: 0 inner edge .. 1 outer edge of the strip"""
        th = -math.radians(400) * q ** .92; r = R0 * (.035 + .965 * q ** 1.15); x = LX * (.55 - 1.02 * q ** 1.05); w = .10 + .62 * q ** .8; t = v - .5; return Vector((x - w * t * .92, 0, 0)) + (r - .30 * w * (v - .1) * (.25 + q)) * Vector((0, math.sin(th), math.cos(th)))
    for i in range(3):
        bm = bmesh.new(); V = [[bm.verts.new(sheet((j + .5) / (NU + .5), v / (NV - 1))) for v in range(NV)] for j in range(NU)]; [bm.faces.new((V[j][v], V[j + 1][v], V[j + 1][v + 1], V[j][v + 1])) for j in range(NU - 1) for v in range(NV - 1)]; me = A.finish(bm, f"sheet_{i + 1}", ["Sheet", "Edge"], 3.); o = O.new(me.name, me); S.collection.objects.link(o); o.parent = hub; o.rotation_euler[0] = i * 2 * math.pi / 3; d = o.modifiers.new("thick", "SOLIDIFY"); d.thickness = .012; d.material_offset_rim = 1; d.offset = 0
    A.COLL["Stage"] = S.collection; e = A.cyl("shaft", .028, 1.75, (-.22, 0, 0), "Bolt steel", "Stage", "x", c=.01); e.parent = hub; e = A.lathe("nose", [(.05, 0), (.055, .03), (.045, .09), (.012, .13)], (.56, 0, 0), "Edge", "Stage", rot=(0, math.pi / 2, 0)); e.parent = hub; A.cyl("support", .045, 3., (-1.02, 0, -1.5), "Mast steel", "Stage"); A.cyl("bearing", .085, .20, (-.98, 0, 0), "Cover dark", "Stage", "x", c=.02)
    def state(f): hub.rotation_euler[0] = -math.radians(120) * (f - 1) / n; st.place((0, 0, 0), .9, 0); st.light(.9, .8, 1.15); W.cam(((-.22, 0, 0), -40, 8, 6.1, 50), ((-.22, 0, 0), -40, 8, 6.1, 50), 0, (-.06, 0))

elif shot in ("hero", "end"):
    m = W.Machine(turns=True); st = W.Stage(); st.place((0, .1, 0))
    def state(f):
        x = (f - 1) / (n - 1)
        if shot == "hero": m.pose(0, 14 + 118 * x, 0); e = ease(u(f, 6, 66)); st.light(e, .9 * e, 1.15 * ease(u(f, 1, 34)), .08 + .92 * e); st.place((0, .1, 0), 1., mix(-34, 0, ease(x))); W.cam(((-.30, .12, .06), -84, 3, 5.2, 40), ((-.08, .14, .05), -31, 8, 5.25, 40), ease((x - .02) / .90), (-.075, 0))
        else: m.pose(0, 1.35 * f, 0); st.light(1., .9, 1.1); st.place((0, .1, 0), 1., -14 * x); W.cam(((-.12, .15, 0), -31, 8, 7.0, 45), ((-.12, .15, 0), -13, 5, 7.0, 45), x, (0, .036))

elif shot == "generator":
    GEN = ("rotor_disc", "magnet", "coil", "stator_carrier", "wheel_hub", "disc_sleeve", "jack_plate", "nut_m8_jack", "screw_m4x16", "locknut_m4", "stator_sleeve"); m = W.Machine(turns=True, keep=lambda p: any(p.startswith(q) for q in GEN) and "tool" not in p and "former" not in p); st = W.Stage(); ax = m.joint["rotor_axis"]; bpy.context.view_layer.update(); C = ax.matrix_world @ Vector((.160, 0, 0)); AXD = (ax.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    front = lambda o: "front" in o.name or o["part"] in ("jack_plate", "nut_m8_jack"); base = {o.name: o.matrix_local.copy() for o in m.parts}
    group = lambda o: "coil" if o["group"] == "head" else ("magnet_front" if o["part"] == "magnet" else "steel_front") if front(o) else "rear"
    G = {o.name: group(o) for o in m.parts}; inv = {k: j.matrix_world.to_3x3().inverted() for k, j in m.joint.items()}
    def state(f):
        x = (f - 1) / (n - 1); p = ease(u(f, 5, 44)); far = ease(u(f, 8, 52)); shift = dict(rear=-.24 * p, coil=0., magnet_front=.24 * p, steel_front=.24 * p + 1.9 * far ** 1.7); spin = .55 * f + 1.75 * max(0, f - 40) * ease(u(f, 40, 60)); m.pose(0, spin, 0); lit = ease(u(f, 52, 66))
        for o in m.parts: M = base[o.name].copy(); M.translation += inv[o["group"]] @ (AXD * shift[G[o.name]]); o.matrix_local = M; G[o.name] == "steel_front" and A.show(o, f < 54)
        for o in m.of["coil"]: i = math.sin(math.radians(8 * spin) + "ABC".index(o["phase"]) * 2 * math.pi / 3) * lit; o["cur"] = i; o["run"] = f * .05; o.update_tag()
        k = 1 - .62 * lit; st.place(C, .42); st.light(1.05 * k, .9 * k, 1.05 * k, 1 - .45 * lit); W.cam((tuple(C), -26, 10, 1.42, 50), (tuple(C), -47, 17, 1.50, 50), ease(x))

elif shot == "print":
    m = W.Machine(keep=lambda p: p.startswith(("blade_segment", "spar_", "root_stud", "anchor_block", "blade_pin"))); st = W.Stage(); A.COLL["Stage"] = S.collection
    for o in list(m.parts):
        if not (o.name.startswith("blade_1_")): O.remove(o)
    B = {o.name: o for o in O if o.get("part") and o.name.startswith("blade_1_")}
    for nme, col in (("Printed gray", "#c3c8cb"), ("Printed orange", W.ORANGE)):            # layers of the print, drawn 8 times thicker than 0.2 mm
        q = A.new(nme, col, 0, .45); nt, b, k = W.nodes(q); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); A.bump(nt, b, A.math_(nt, "PINGPONG", sp.outputs["Z"], .0009), .9, 1.)
    q = A.new("Infill", "#e9edf0", 0, .6); nt, b, k = W.nodes(q); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); s_ = lambda i, o_: A.math_(nt, "SINE", A.math_(nt, "ADD", A.math_(nt, "MULTIPLY", sp.outputs[i], 620.), A.math_(nt, "MULTIPLY", A.math_(nt, "SINE", A.math_(nt, "MULTIPLY", sp.outputs[o_], 620.)), 1.2))); g_ = A.math_(nt, "GREATER_THAN", A.math_(nt, "ABSOLUTE", A.math_(nt, "ADD", s_("X", "Y"), s_("Y", "X"))), .42); nt.links.new(A.mix(nt, g_, K.srgb("#eef2f4"), K.srgb("#59626a")), k(b, "Base Color"))
    seg = [B[f"blade_1_segment_{i}"] for i in range(1, 6)]; [o.data.materials.__setitem__(0, bpy.data.materials["Printed orange" if i == 4 else "Printed gray"]) for i, o in enumerate(seg)]
    # blade frame (z = radius) -> stage: the span runs to the right, the wind side looks at the camera
    X0 = .34; Z1 = .34; ROT = Matrix.Rotation(math.radians(-20), 4, "X") @ Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_4x4(); base = {}; bpy.context.view_layer.update(); F0 = B["blade_1_segment_1"].matrix_world.inverted()
    for o in B.values(): L = F0 @ o.matrix_world; o.parent = None; base[o.name] = Matrix.Translation((X0, 0, Z1)) @ ROT @ L; o.matrix_world = base[o.name]
    # printer: bed, frame, moving beam with the print head
    BX, H1 = -.20, .205; A.new("Bed", "#2a2722", .2, .55); A.box("bed", (.27, .27, .012), (BX, 0, -.006), "Bed", "Stage", r=.004)
    A.new("Printer dark", "#1d2125", .3, .42); A.new("Printer orange", W.ORANGE, 0, .4); A.new("Hot", "#ff7a2a", 0, .4); A.new("Brass", "#c9a24a", 1, .28); q = A.bsdf(bpy.data.materials["Hot"]); K.sockets(q, "Emission Color").default_value = K.srgb("#ff6a1a"); K.sockets(q, "Emission Strength").default_value = 9.
    A.box("printer_base", (.40, .40, .055), (BX, 0, -.045), "Printer dark", "Stage", r=.010, seg=3)
    for s in (-1, 1): A.box(f"column_{s}", (.030, .030, .42), (BX + s * .185, .11, .175), "Printer dark", "Stage", r=.004)
    A.box("top_beam", (.40, .030, .030), (BX, .11, .385), "Printer dark", "Stage", r=.004); beam = A.box("beam", (.37, .022, .026), (BX, .085, .05), "Frame steel", "Stage", r=.004); head = O.new("print_head", None); S.collection.objects.link(head)
    for nme, sz, lo, mt in (("head_body", (.052, .060, .062), (0, .010, .062), "Printer dark"), ("head_front", (.040, .006, .040), (0, -.022, .062), "Printer orange"), ("head_block", (.022, .020, .014), (0, 0, .022), "Bolt steel")): A.box(nme, sz, lo, mt, "Stage", r=.004, parent=head)
    e = A.lathe("nozzle", [(.0012, 0), (.0055, .008), (.0055, .015)], (0, 0, .0005), "Brass", "Stage"); e.parent = head; e = A.cyl("hot_tip", .0022, .003, (0, 0, .001), "Hot", "Stage"); e.parent = head
    src = seg[0].data; zz = [v.co.z for v in src.vertices]; ZL = min(zz); cx = sum(v.co.x for v in src.vertices) / len(zz); cy = sum(v.co.y for v in src.vertices) / len(zz); BEDM = Matrix.Translation((BX, 0, 0)) @ Matrix.Rotation(math.radians(-78), 4, "Z") @ Matrix.Translation((-cx, -cy, -ZL)); grow = O.new("growing", src.copy()); S.collection.objects.link(grow); grow.matrix_world = BEDM; grow.data.materials.append(bpy.data.materials["Infill"])
    PR = [o for o in O if o.type == "MESH" and (o.name.startswith(("bed", "printer", "column", "top_beam", "beam", "head_", "nozzle", "hot_")))]
    def cut(h):
        """The segment up to the height h: cut through the mesh, the cut face shows the inner structure."""
        bm = bmesh.new(); bm.from_mesh(src); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 0, ZL + h), plane_no=(0, 0, 1), clear_outer=True); E = [e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; pts = [BEDM @ v.co for e in E for v in e.verts]; q = bmesh.ops.triangle_fill(bm, edges=E, use_beauty=True, normal=(0, 0, 1))
        for x in q["geom"]:
            if isinstance(x, bmesh.types.BMFace): x.material_index = 1; x.smooth = False
        bm.to_mesh(grow.data); bm.free(); grow.data.set_sharp_from_angle(angle=math.radians(32)); return pts
    def state(f):
        T_ = 46; h = H1 * clamp(f / T_, .02, .9995); done = f > T_; A.show(grow, not done); A.show(seg[0], done)
        if not done: pts = cut(h); P = max(pts, key=lambda p: math.cos(math.atan2(p.y, p.x - BX) - f * 2.05)) if pts else Vector((BX, 0, h)); head.location = (P.x, P.y, h)
        else: q = ease(u(f, T_, T_ + 12)); head.location = BX + .10 * q, mix(0, .06, q), H1 + .10 * q
        beam.location = (BX, head.location.y + .052, head.location.z + .066)
        [A.show(o, f < 80) for o in PR]; q = ease(u(f, T_ + 3, T_ + 21)); _, Q0, _ = BEDM.decompose(); L1, Q1, _ = (Matrix.Translation((.80, 0, 0)) @ base[seg[0].name]).decompose(); mid = Vector((0, 0, ZL + H1 / 2)); c0, c1 = BEDM @ mid, Matrix.LocRotScale(L1, Q1, None) @ mid; c = c0.lerp(c1, q) + Vector((0, -.10, .20)) * math.sin(math.pi * q); Q = Q0.slerp(Q1, q); s = ease(u(f, T_ + 19, T_ + 34)); seg[0].matrix_world = Matrix.Translation((-.80 * s, 0, 0)) @ Matrix.LocRotScale(c - Q @ mid, Q, None)
        for i in range(1, 5): t0 = T_ + 21 + 13 * i; q = ease(u(f, t0 - 12, t0 + 6)); seg[i].matrix_world = Matrix.Translation(((1 - q) * 1.45, 0, 0)) @ base[seg[i].name]; A.show(seg[i], q > 0)
        for o in B.values(): "_pin_" in o.name and A.show(o, False)
        x = ease(u(f, 40, 74)); st.place(mix_v((BX, 0, .10), (.92, 0, .33), x), mix(.34, .62, x), mix(-78, -112, x)); st.light(mix(1., 1.15, x), mix(.9, 1., x), mix(1.1, 1.5, x)); [setattr(q.inputs["Strength"], "default_value", mix(.9, .10, x)) for k_ in ("Printed gray", "Printed orange") for q in bpy.data.materials[k_].node_tree.nodes if q.type == "BUMP"]; drift = u(f, 74, 150); W.cam(((BX + .015, 0, .125), -68 - .12 * f, 17, 1.02, 45), ((.98, 0, .33), -112 + 40 * ease(drift), 13, 2.05 - .12 * drift, 45), x)
    mix_v = lambda p, q, x: tuple(mix(i, j, x) for i, j in zip(p, q))
else:
    import outside; state, keyed, blur, bsteps = outside.setup(shot, n)

# ================================================================ render
W.eevee(width, samples, blur, bsteps); os.makedirs(out, exist_ok=True)
if blur:                                                                                    # motion blur needs the motion between the frames
    for f in range(first - 1, last + 2): state(f); [o.keyframe_insert(p, frame=f) for o, p in keyed]
    W.linear(*[o for o, p in keyed])
t0 = time.time()
for f in range(first, last + 1, step): S.frame_set(f); state(f); bpy.context.view_layer.update(); W.render(f"{out}/f_{f:04d}.jpg"); print("FRAME", shot, f, "%.1f s" % (time.time() - t0), flush=True)
