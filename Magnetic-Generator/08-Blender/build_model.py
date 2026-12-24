"""Build the MG-40 engineering model.  Run: Blender -b -P build_model.py      Output: MG-40.blend, MG-40.glb, model_check.json"""
import bpy, bmesh, json, math, os, sys, time; sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import mg40_lib as K
D = json.load(open(HERE + "/data/scene.json")); MZ = np.load(HERE + "/data/meshes.npz"); SZ = np.load(HERE + "/data/section.npz"); WZ = np.load(HERE + "/data/winding.npz"); t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.name = "MG-40"; u = S.unit_settings; u.system = "METRIC"; u.scale_length = .001; u.length_unit = "MILLIMETERS"; K.make_materials()
def coll(n, parent=None): c = bpy.data.collections.new(n); (parent or S.collection).children.link(c); return c
ROOTC = coll("MG-40 generator"); C = {n: coll(t, ROOTC) for n, t in dict(rotor="Rotor", stator="Stator", core="Housing and bearings", hydro="Water drive", electronics="Cover").items()}
X = {n: coll(n) for n in ("Section", "Leads", "Cable", "Connection box", "Field", "Water", "Printed parts catalog", "Studio")}
def empty(n, c, parent=None, size=30): o = bpy.data.objects.new(n, None); o.empty_display_size = size; c.objects.link(o); o.parent = parent; return o
root = empty("MG-40", ROOTC, size=60); root["explode"] = 0.; root.id_properties_ui("explode").update(min=0., max=1.5, description="0 = assembled, 1 = exploded"); root["evidence"] = "CAD model, nothing has been built or tested"
FR = {"rotor": empty("Rotor axis", C["rotor"], root, 50), "stator": empty("Stator frame", C["stator"], root), "core": empty("Housing frame", C["core"], root), "hydro": empty("Water drive frame", C["hydro"], root), "electronics": empty("Cover frame", C["electronics"], root)}

def mesh(name, v, f, smooth=32):
    m = bpy.data.meshes.new(name); m.from_pydata(v.tolist(), [], f.tolist()); m.update()
    if smooth: m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(smooth))
    return m
def mat_for(i):
    k, m = i["part"], i["material"]
    if k in ("coil",): return "Copper wire"
    if m == "ASA": return "ASA blue, rotating" if i["rotating"] else "ASA graphite" if k in ("stator_carrier", "electronics_cap", "electronics_lid") else "ASA light gray"
    if k in ("shaft",): return "Steel, ground"
    return {"PETG": "PETG gray", "steel": "Steel, zinc plated", "cast iron": "Cast iron", "stainless A2": "Stainless A2", "bearing steel": "Bearing steel", "brass": "Brass", "aluminum": "Aluminum", "NdFeB": "NdFeB, nickel plated", "polycarbonate": "Polycarbonate", "NBR rubber": "NBR rubber", "copper": "Copper wire"}[m]
ME = {}
for k in {i["part"] for i in D["instances"]}: ME[k] = mesh(k, MZ[k + "|v"], MZ[k + "|f"])
w = mesh("coil", WZ["v"], WZ["f"], 0); w.shade_smooth(); sv = WZ["s"]; co = np.zeros(len(w.loops), np.int32); w.loops.foreach_get("vertex_index", co); val = sv[co].reshape(-1, 4); val[(val.max(1) - val.min(1)) > .5] = np.where(val[(val.max(1) - val.min(1)) > .5] < .5, 1., val[(val.max(1) - val.min(1)) > .5]); a = w.attributes.new("s", "FLOAT", "CORNER"); a.data.foreach_set("value", val.ravel().astype(np.float32)); ME["coil"] = w
cutnames = {r["name"] for r in D["section"]}; root_drv = []
for i in D["instances"]:
    m = ME[i["part"]]
    if not m.materials: m.materials.append(None)
    mod = i["module"]; o = bpy.data.objects.new(i["name"], m); C[mod].objects.link(o); M = Matrix(i["matrix"])
    o.parent = FR["rotor"] if i["rotating"] else FR[mod]; o.matrix_basis = M; o.material_slots[0].link = "OBJECT"; mn = mat_for(i); o.material_slots[0].material = bpy.data.materials[mn]
    for q, v in dict(mg40="part", part=i["part"], title=i["title"], category=i["category"], material=i["material"], purpose=i["purpose"], mass_g=i["mass_g"], module=mod, rotating=bool(i["rotating"]), step=i["step"], material_slot=mn, explode=i["explode"]).items():
        if v is not None: o[q] = v
    for q in ("polarity", "phase"):
        if i[q]: o[q] = i[q]
    if i["part"] == "coil": o["cur"] = 0.; o["run"] = 0.
    if i["part"] == "magnet": o["mz"] = float((1 if (i["polarity"] == "N") == (M.translation.z < 0) else -1) * (1 if M.col[2].z > 0 else -1))          # +1: north end at the local +z side
    if i["name"] in cutnames: o["in_section"] = True
    p = M.translation; o["cut_zone"] = bool(p.x > 3 and p.y < -3 or (p.x >= -1e-3 and p.y <= 1e-3 and p.xy.length > 5))
    for ax, e in enumerate(i["explode"]):
        if abs(e) < 1e-6: continue
        d = o.driver_add("delta_location", ax).driver; d.type = "SCRIPTED"; vr = d.variables.new(); vr.name = "e"; vr.type = "SINGLE_PROP"; vr.targets[0].id = root; vr.targets[0].data_path = '["explode"]'; d.expression = "e*%.4f" % e
# ---------------------------------------------------------------- section copies with closed cut faces
CAP = lambda i: "Cut face, copper" if i["part"] == "coil" else "Cut face, magnet" if i["category"] == "magnet" else "Cut face, plastic" if i["category"] in ("printed", "cover") else "Cut face, metal"
byname = {i["name"]: i for i in D["instances"]}
for r in D["section"]:
    if r["gone"]: continue
    i = byname[r["name"]]; n = r["name"]; v, f, c = SZ[n + "|v"], SZ[n + "|f"], SZ[n + "|c"]; m = mesh("section " + n, v, f); m.materials.append(bpy.data.materials[mat_for(i)]); m.materials.append(bpy.data.materials[CAP(i)]); m.polygons.foreach_set("material_index", c.astype(np.int32)); sm = np.ones(len(f), bool); sm[c] = False; m.polygons.foreach_set("use_smooth", sm)
    o = bpy.data.objects.new("section " + n, m); X["Section"].objects.link(o); o.parent = root
# ---------------------------------------------------------------- catalog of printed parts, each once, in print orientation (mesh frame = print frame)
pr = {}
for i in D["instances"]:
    if i["category"] == "printed": pr.setdefault(i["part"], [i, 0])[1] += 1
items = sorted(pr.items(), key=lambda q: -np.prod(np.ptp(MZ[q[0] + "|v"][:, :2], axis=0))); x = y = rowh = 0.; rows = [[]]; WMAX = 1330
for k, (i, n) in items:
    v = MZ[k + "|v"]; lo, sz = v.min(0), np.ptp(v, axis=0)
    if x + sz[0] > WMAX: y -= rowh + 28; x = rowh = 0.; rows.append([])
    o = bpy.data.objects.new("print " + k, ME[k]); X["Printed parts catalog"].objects.link(o); o.location = (x - lo[0], y - lo[1] - sz[1], -167.5 - lo[2]); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = bpy.data.materials[mat_for(i)]; o["qty"] = n; o["title"] = i["title"]; rows[-1].append((o, x + sz[0], sz[1])); x += sz[0] + 28; rowh = max(rowh, sz[1])
H_ = -y + rowh
for row in rows:
    for o, _, _ in row: o.location.x -= row[-1][1] / 2; o.location.y += H_ / 2
# ---------------------------------------------------------------- field: Bz map and arrows, turn with the rotor
F = D["field"]; r, th, Bz = np.array(F["r"]), np.array(F["th"]), np.array(F["Bz"]); nt = len(th) * 8; TH = np.concatenate([th + q * math.pi / 4 for q in range(8)]); BB = np.tile(Bz, (1, 8)); R2, T2 = np.meshgrid(r, TH, indexing="ij"); v = np.stack([R2 * np.cos(T2), R2 * np.sin(T2), 0 * R2], -1).reshape(-1, 3); a, b = np.meshgrid(np.arange(len(r) - 1), np.arange(nt), indexing="ij"); b2 = (b + 1) % nt; f = np.stack([a * nt + b, (a + 1) * nt + b, (a + 1) * nt + b2, a * nt + b2], -1).reshape(-1, 4)
m = mesh("Bz map", v, f, 0); m.materials.append(bpy.data.materials["Field Bz"]); q = np.clip(BB / .5, -1, 1).ravel(); N, SS, W = (np.array(K.srgb(h)[:3]) for h in ("#d1352b", "#2458b8", "#f2f2f2")); col = np.where(q[:, None] > 0, W + (N - W) * np.abs(q)[:, None], W + (SS - W) * np.abs(q)[:, None]); at = m.color_attributes.new("Bz_color", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[col, .15 + .75 * np.abs(q)].astype(np.float32).ravel())
o = bpy.data.objects.new("Bz in the mid plane", m); X["Field"].objects.link(o); o.parent = FR["rotor"]; o["kind"] = "map"; o["evidence"] = "[CALC] 04-Calculations/afpm_core.py"
def arrow(name, L=22, rs=1.5, rh=4.2, h=8):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=rs, radius2=rs, depth=L - h, matrix=Matrix.Translation((0, 0, -h / 2))); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=rh, radius2=0, depth=h, matrix=Matrix.Translation((0, 0, L / 2 - h / 2))); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); m.shade_smooth(); m.set_sharp_from_angle(angle=.6); return m
A = {}
for s, n in ((1, "Arrow up"), (-1, "Arrow down")): A[s] = arrow("field " + n.lower(), 13.5, 1.1, 3., 5); A[s].materials.append(bpy.data.materials[n])
for k in range(16):
    s = 1 if k % 2 == 0 else -1
    for j, (dr, da) in enumerate(((0, 0), (7.5, 0), (-7.5, 0), (0, 5.5), (0, -5.5))):
        g = math.radians(22.5 * k + da); o = bpy.data.objects.new(f"field_{k + 1:02d}_{j + 1}", A[s]); X["Field"].objects.link(o); o.parent = FR["rotor"]; o.location = ((78 + dr) * math.cos(g), (78 + dr) * math.sin(g), 0); o.rotation_euler.x = 0 if s > 0 else math.pi; o["kind"] = "arrow"
# ---------------------------------------------------------------- water jets, from the nozzle tip to the bucket
def curve(name, pts, rad, matname, c, bez=False, res=8):
    if "cable" in name:                                            # smooth path that never goes below the floor
        q = [2 * Vector(pts[0]) - Vector(pts[1])] + [Vector(x) for x in pts] + [2 * Vector(pts[-1]) - Vector(pts[-2])]; out = []
        for a, b, c_, d in zip(q, q[1:], q[2:], q[3:]):
            T = [0.]; [T.append(T[-1] + max((v - u).length, 1e-6) ** .5) for u, v in ((a, b), (b, c_), (c_, d))]
            for k in range(24):
                t = T[1] + (T[2] - T[1]) * k / 24; L = lambda u, v, i, j: u * ((T[j] - t) / (T[j] - T[i])) + v * ((t - T[i]) / (T[j] - T[i])); A1, A2, A3 = L(a, b, 0, 1), L(b, c_, 1, 2), L(c_, d, 2, 3); out.append(L(L(A1, A2, 0, 2), L(A2, A3, 1, 3), 1, 2))
        out.append(Vector(pts[-1])); fl = -167.5 + rad + .3; even = [out[0]]; rest = 5.                       # points every 5 mm, then rounded off, the ends stay in the glands
        for a, b in zip(out, out[1:]):
            l = (b - a).length; t = rest
            while t <= l: even.append(a.lerp(b, t / l)); t += 5.
            rest = t - l
        even[-1] = out[-1]; pts = [Vector((v.x, v.y, max(v.z, fl))) for v in even]; bez = False
        for _ in range(60): pts = pts[:5] + [(lambda v: Vector((v.x, v.y, max(v.z, fl))))((a + 2 * b + c_) / 4) for a, b, c_ in zip(pts[4:], pts[5:-5], pts[6:-4])] + pts[-5:]
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.use_fill_caps = True; sp = cu.splines.new("BEZIER" if bez else "POLY")
    if bez:
        sp.bezier_points.add(len(pts) - 1)
        for q, p in zip(sp.bezier_points, pts): q.co = p; q.handle_left_type = q.handle_right_type = "AUTO"
    else:
        sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts): q.co = (*p, 1)
    cu.materials.append(bpy.data.materials[matname]); o = bpy.data.objects.new(name, cu); c.objects.link(o); o.parent = root; return o
for i in D["instances"]:
    if not i["name"].startswith("nozzle_insert_"): continue
    M = Matrix(i["matrix"]); vv = MZ[i["part"] + "|v"]; tip = float(vv[:, 2].max()); p0 = M @ Vector((0, 0, tip - 1)); d = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); L = -(p0.xy.dot(d.xy)) + 8                # up to just behind the point nearest to the shaft
    dj = float(i["part"].split("_")[-1].replace("p", ".")); o = curve("jet_" + i["name"][-1], [p0, p0 + d * L], dj / 2, "Water", X["Water"]); o["note"] = "%.1f mm jet; the water is the energy source" % dj
# ---------------------------------------------------------------- coil leads, generator cable and connection box (illustration, not CAD parts; the glands sit in the two holes of the cover)
LP = json.load(open(os.path.join(os.path.dirname(HERE), "07-CAD/cad_local_params.json"))); cd = math.radians(120 + LP["stator"]["conduit_offset_deg"]["value"]); zcov = next(i["matrix"][2][3] for i in D["instances"] if i["part"] == "electronics_cap"); zg = zcov + LP["electronics"]["gland_z"]["value"]; pol = lambda r, a, z: Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)); FL_ = -167.5
def rbox(name, size, loc, rad, matname, c, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); rad and bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rad, segments=3, affect="EDGES", profile=.5); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); rad and m.shade_smooth(); m.materials.append(bpy.data.materials[matname]); o = bpy.data.objects.new(name, m); c.objects.link(o); o.parent = parent or root; o.location = loc; return o
def rod(name, p, q, rad, matname, c, seg=32):
    p, q = Vector(p), Vector(q); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad, depth=(q - p).length); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1], offset=min(rad, (q - p).length) * .12, segments=2, affect="EDGES"); m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); m.shade_smooth(); m.set_sharp_from_angle(angle=.7); m.materials.append(bpy.data.materials[matname]); o = bpy.data.objects.new(name, m); c.objects.link(o); o.parent = root; o.location = (p + q) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (q - p).to_track_quat("Z", "Y"); return o
x0, y0 = 113 * math.cos(cd), 113 * math.sin(cd)
for j, ph in enumerate("ABC"):
    k = (j - 1) * 2.4; e = pol(110, 76, zg) + Vector((k, 0, k * .4)); curve("lead_" + ph, [(x0 + k, y0, 4), (x0 + k, y0, zcov + 6), pol(98, 118 - j, zg - 14), pol(92, 98 - j, zg - 2) + Vector((0, 0, k)), pol(96, 83, zg) + Vector((k, 0, k * .5)), e], 1.1, f"Phase {ph} wire", X["Leads"], True, 4)["note"] = "routing shown for illustration"
def gland(n, ang, r):                                              # nut inside, body and cap outside the wall of the cover (outside radius 120)
    for q, a, b, f, m_ in (("nut", 111.5, 116.5, 1.28, "Gland gray"), ("body", 119.5, 126, 1.35, "Gland gray"), ("cap", 126, 137, 1.12, "Gland gray")): rod(f"gland_{n}_{q}", pol(a, ang, zg), pol(b, ang, zg), r * f, m_, X["Cable"], 6 if q != "cap" else 32)["note"] = "cable gland, bought part"
gland("generator", 76, 10.); gland("sensors", 104, 6.)
BX, BY, BW, BH_, BD = 395., 165., *(json.load(open(HERE + "/data/anker_scene.json"))["dimensions"]["box_mm"]); t_ = 3.; BD = 82.; cbx = X["Connection box"]; bz = FL_ + BD / 2; xl = BX - BH_ / 2                                      # the box lies on its back beside the machine without its lid; its long side with the glands faces the machine
def part(n, size, at, r, m_, note=None): o = rbox(n, size, (BX + at[0], BY + at[1], FL_ + at[2]), r, m_, cbx); o["note"] = note or "connection box, simplified; details: 10-Renders/14_connection_box.png"; return o
part("box_floor", (BH_, BW, t_), (0, 0, t_ / 2), 0, "Box gray"); [part(f"box_side_{'lr'[a > 0]}", (t_, BW, BD - t_), (a * (BH_ - t_) / 2, 0, (BD + t_) / 2), 0, "Box gray") for a in (-1, 1)]; [part(f"box_end_{'lr'[a > 0]}", (BH_ - 2 * t_, t_, BD - t_), (0, a * (BW - t_) / 2, (BD + t_) / 2), 0, "Box gray") for a in (-1, 1)]
part("box_plate", (166, 190, 4), (2, 92, t_ + 10), .8, "Aluminum", "metal plate, cools the bridge"); part("box_bridge", (30, 30, 10), (-38, 92, t_ + 17), 1.5, "Electronics case", "three-phase bridge: makes direct current from the three phases"); rod("box_bridge_screw", (BX - 38, BY + 92, FL_ + t_ + 22), (BX - 38, BY + 92, FL_ + t_ + 25), 4, "Steel, zinc plated", cbx)
part("box_capacitor_board", (150, 74, 2), (2, -58, t_ + 14), .3, "Electronics"); [rod(f"box_capacitor_{i + 1}", (BX + (-38, 6)[i // 2], BY - 58 + (-17, 17)[i % 2], FL_ + t_ + 15), (BX + (-38, 6)[i // 2], BY - 58 + (-17, 17)[i % 2], FL_ + t_ + 50), 9, "Electronics case", cbx) for i in range(4)]
part("box_resistor", (48, 65, 26), (42, 130, t_ + 25), 3, "Brass", "trip resistor"); rod("box_isolator_rail", (BX - 10, BY - 192, FL_ + t_ + 12), (BX - 10, BY - 104, FL_ + t_ + 12), 6, "Steel, zinc plated", cbx); part("box_isolator", (82, 54, 62), (-8, -140, t_ + 43), 2, "ASA light gray", "fuse and isolator"); part("box_isolator_lever", (16, 36, 10), (-8, -146, t_ + 77), 2, "Electronics case")
gp = Vector((xl, BY + 92, FL_ + 46)); outs = [Vector((xl, BY + y, FL_ + 46)) for y in (-152, -128)]
for n, p, r in (("in", gp, 10.), ("plus", outs[0], 7.), ("minus", outs[1], 7.)): rod(f"box_gland_{n}", p + Vector((-14, 0, 0)), p + Vector((-.5, 0, 0)), r * 1.3, "Gland gray", cbx, 6); rod(f"box_gland_{n}_nut", p + Vector((t_, 0, 0)), p + Vector((t_ + 6, 0, 0)), r * 1.3, "Gland gray", cbx, 6)
for j, ph in enumerate("ABC"): k = (j - 1) * 9.5; curve("box_wire_" + ph, [gp + Vector((2, k * .25, 0)), gp + Vector((16, k * .5, -2)), Vector((BX - 62, BY + 92 + k, FL_ + t_ + 34)), Vector((BX - 50, BY + 92 + k, FL_ + t_ + 22))], 1.5, f"Phase {ph} wire", cbx, True, 4)["note"] = "phase " + ph
for n, y, z, dx in (("plus", 101, 23, 0), ("minus", 83, 23, 0)):
    s_ = 1 if n == "plus" else -1; curve(f"box_wire_{n}", [Vector((BX - 25, BY + y, FL_ + t_ + z)), Vector((BX - 12, BY + y - 12, FL_ + t_ + 34)), Vector((BX + 26 + 6 * s_, BY + 20, FL_ + t_ + 30)), Vector((BX + 30 + 16 * s_, BY - 30, FL_ + t_ + 17))], 1.7, "Wire " + n, cbx, True, 4); curve(f"box_wire_{n}_2", [Vector((BX + 35 + 11 * s_, BY - 84, FL_ + t_ + 17)), Vector((BX + 49 + 10 * s_, BY - 118 - 13 * s_, FL_ + t_ + 42)), Vector((BX + 46 + 6 * s_, BY - 136 - 13 * s_, FL_ + t_ + 52)), Vector((BX + 31, BY - 140 - 13 * s_, FL_ + t_ + 52))], 1.7, "Wire " + n, cbx, True, 4)
    o_ = outs[s_ < 0]; w_ = 7 - 7 * s_; curve(f"cable_{n}", [o_ + Vector((3, 0, 0)), o_ + Vector((-22, 0, 0)), o_ + Vector((-46 - w_, -8, -22)), Vector((o_.x - 62 - w_, o_.y - 60, FL_ + 4.5)), Vector((o_.x - 50 - w_, o_.y - 240, FL_ + 4.5)), Vector((o_.x - 10 - w_, o_.y - 560, FL_ + 4.5)), Vector((o_.x + 60 - w_, o_.y - 1400, FL_ + 4.5))], 4., "Wire " + n, cbx, True, 5)["note"] = "to the battery"
[curve(f"box_wire_out_{n}", [Vector((BX - 48, BY - 140 + d, FL_ + t_ + 55)), Vector((BX - 66, BY - 140 + d * 1.1, FL_ + t_ + 58)), outs[d > 0] + Vector((2, 0, 0))], 1.7, "Wire " + n, cbx, True, 4) for n, d in (("plus", -12), ("minus", 12))]
g0 = pol(134, 76, zg); u_ = pol(1, 76, 0); curve("generator_cable", [pol(112, 76, zg), g0, g0 + u_ * 26 + Vector((0, 0, -6)), g0 + u_ * 62 + Vector((6, 0, -70)), g0 + u_ * 78 + Vector((26, 4, -170)), Vector((108, 268, FL_ + 6.5)), Vector((180, 286, FL_ + 6.5)), gp + Vector((-62, 10, -24)), gp + Vector((-18, 0, 0)), gp + Vector((3, 0, 0))], 5.5, "Cable", cbx, True)["note"] = "three phases, to the connection box"
s0 = pol(133, 104, zg); v_ = pol(1, 104, 0); curve("sensor_cable", [pol(112, 104, zg), s0, s0 + v_ * 22 + Vector((0, 0, -5)), s0 + v_ * 52 + Vector((-2, 0, -70)), s0 + v_ * 62 + Vector((10, 0, -175)), Vector((20, 282, FL_ + 3.5)), Vector((120, 300, FL_ + 3.5)), Vector((190, 302, FL_ + 3.5)), Vector((xl - 40, BY + 128, FL_ + 30)), Vector((xl + 4, BY + 122, FL_ + 46))], 2.6, "Cable", cbx, True)["note"] = "two temperature sensors in the winding, to the controller"; rod("box_gland_sensors_nut", (xl + t_, BY + 122, FL_ + 46), (xl + t_ + 5, BY + 122, FL_ + 46), 8, "Gland gray", cbx, 6); rod("box_gland_sensors", (xl - 11, BY + 122, FL_ + 46), (xl - .5, BY + 122, FL_ + 46), 8, "Gland gray", cbx, 6)
for k in (0, 1): curve(f"box_wire_sensor_{k + 1}", [Vector((xl + 6, BY + 121 + 2 * k, FL_ + 46)), Vector((xl + 18 + 3 * k, BY + 120, FL_ + 40)), Vector((xl + 9 + 4 * k, BY + 106, FL_ + 22)), Vector((xl + 7 + 4 * k, BY + 60, FL_ + 7)), Vector((xl + 7 + 4 * k, BY - 100, FL_ + 6)), Vector((xl + 7 + 4 * k, BY - 188, FL_ + 6))], 1.1, "Cable", cbx, True, 4)["note"] = "from the coil sensors to the controller, which is not drawn here"
far = [Vector((230, 330, FL_ + 6.5)), Vector((520, 620, FL_ + 6.5)), Vector((1500, 1300, FL_ + 6.5)), Vector((3200, 1900, FL_ + 6.5))]                  # the same cables for the views without the box: they leave the picture
curve("generator_cable_run", [pol(112, 76, zg), g0, g0 + u_ * 26 + Vector((0, 0, -6)), g0 + u_ * 62 + Vector((6, 0, -70)), g0 + u_ * 78 + Vector((26, 4, -170)), Vector((108, 268, FL_ + 6.5))] + far, 5.5, "Cable", X["Cable"], True)["note"] = "three phases, to the connection box"
curve("sensor_cable_run", [pol(112, 104, zg), s0, s0 + v_ * 22 + Vector((0, 0, -5)), s0 + v_ * 52 + Vector((-2, 0, -70)), s0 + v_ * 62 + Vector((10, 0, -175)), Vector((20, 282, FL_ + 3.5))] + [p + Vector((-14, 20, -3)) for p in far], 2.6, "Cable", X["Cable"], True)["note"] = "two temperature sensors in the winding, to the controller"
# ---------------------------------------------------------------- studio
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30000); m = bpy.data.meshes.new("Floor"); bm.to_mesh(m); bm.free(); m.materials.append(bpy.data.materials["Floor"]); fl = bpy.data.objects.new("Floor", m); fl.location.z = -167.5; X["Studio"].objects.link(fl)
for n, loc, size, e in (("Key light", (-800, -1200, 1400), 600, .85), ("Fill light", (1300, -700, 700), 900, .22), ("Rim light", (300, 1300, 1000), 600, .8)):
    l = bpy.data.lights.new(n, "AREA"); l.size = size; l.energy = e * 3.2e7; o = bpy.data.objects.new(n, l); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector((0, 0, -40)) - Vector(loc)).to_track_quat("-Z", "Y"); X["Studio"].objects.link(o)
W = bpy.data.worlds.new("Studio"); W.use_nodes = True; nt = W.node_tree; bg = next(q for q in nt.nodes if q.type == "BACKGROUND"); bg.inputs["Strength"].default_value = .75; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1
nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bg.inputs["Color"]); e = rp.color_ramp.elements; e[0].position, e[0].color = .40, (.16, .18, .20, 1); e[1].position, e[1].color = .52, (.40, .44, .48, 1)
for ps, c in ((.62, (.52, .57, .62, 1)), (.72, (1.25, 1.28, 1.3, 1)), (.80, (.45, .5, .55, 1)), (1., (.9, .95, 1., 1))): q = e.new(ps); q.color = c
lp = nt.nodes.new("ShaderNodeLightPath"); b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs["Color"].default_value = (.30, .34, .375, 1); b2.inputs["Strength"].default_value = 1.; mx = nt.nodes.new("ShaderNodeMixShader"); ot = next(q for q in nt.nodes if q.type == "OUTPUT_WORLD"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ot.inputs["Surface"])
S.world = W
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); cam.data.clip_start = 10; cam.data.clip_end = 60000; X["Studio"].objects.link(cam); S.camera = cam; K.aim(cam, *K.VIEWS["assembled"])
S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y = 1920, 1200; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
# ---------------------------------------------------------------- the display-mode panel travels inside the .blend
lib = bpy.data.texts.new("mg40_display_modes.py"); lib.write(open(HERE + "/mg40_lib.py").read() + '''
class MG40_OT_mode(bpy.types.Operator):
    bl_idname = "mg40.mode"; bl_label = "Display mode"; mode: bpy.props.StringProperty()
    def execute(self, ctx): set_mode(self.mode); aim(ctx.scene.camera, *VIEWS[self.mode]); return {"FINISHED"}
class MG40_PT_modes(bpy.types.Panel):
    bl_label = "MG-40 display modes"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "MG-40"
    def draw(self, ctx):
        for m in MODES: self.layout.operator("mg40.mode", text=m.replace("_", " ").capitalize()).mode = m
        self.layout.prop(bpy.data.objects["MG-40"], '["explode"]', slider=True)
def register(): bpy.utils.register_class(MG40_OT_mode); bpy.utils.register_class(MG40_PT_modes)
if __name__ in ("__main__", "mg40_display_modes.py", "mg40_display_modes"): register()
'''); lib.use_module = True
K.set_mode("assembled"); bpy.context.view_layer.update()
# ---------------------------------------------------------------- checks
chk = dict(objects=len(bpy.data.objects), part_objects=len(K.parts()), unique_part_meshes=len(ME), missing_material=[o.name for o in K.parts() if not o.material_slots[0].material], unapplied_scale=[o.name for o in K.parts() if (o.matrix_world.to_scale() - Vector((1, 1, 1))).length > 1e-4], open_or_nonmanifold={}, inverted_normals=[], loose_vertices=[])
for k, m in ME.items():
    bm = bmesh.new(); bm.from_mesh(m); bad = sum(not e.is_manifold for e in bm.edges); vol = bm.calc_volume(signed=True); lo = sum(not v.link_faces for v in bm.verts); bm.free()
    if bad: chk["open_or_nonmanifold"][k] = bad
    if vol <= 0: chk["inverted_normals"].append(k)
    if lo: chk["loose_vertices"].append(k)
pts = np.concatenate([MZ[i["part"] + "|v"] @ np.array(i["matrix"])[:3, :3].T + np.array(i["matrix"])[:3, 3] for i in D["instances"]]); chk["generator_envelope_mm"] = np.ptp(pts, axis=0).round(1).tolist(); env = json.load(open(os.path.join(os.path.dirname(HERE), "07-CAD/cad_verification.json")))["envelope_mm"]["hydro"]; chk["envelope_as_in_CAD"] = bool(np.abs(np.array(env) - chk["generator_envelope_mm"]).max() < .2); chk["magnets_N_S_toward_stator"] = [sum(o.get("polarity") == q for o in K.parts()) for q in "NS"]
chk["result"] = "pass" if chk["envelope_as_in_CAD"] and not (chk["missing_material"] or chk["unapplied_scale"] or chk["open_or_nonmanifold"] or chk["inverted_normals"] or chk["loose_vertices"]) else "fail"; json.dump(chk, open(HERE + "/model_check.json", "w"), indent=1); print("CHECK", json.dumps(chk))
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=HERE + "/MG-40.blend", compress=True)
# ---------------------------------------------------------------- GLB: assembled machine with hierarchy and properties
bpy.ops.object.select_all(action="DESELECT") if bpy.context.object else None
for o in list(ROOTC.all_objects) + [q for q in X["Cable"].objects if not q.name.endswith("_run")] + list(X["Connection box"].objects): o.hide_viewport = False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=HERE + "/MG-40.glb", export_format="GLB", use_selection=True, export_extras=True, export_apply=False, export_animations=False, export_yup=True)
print("BUILD %.0f s, blend %.1f MB, glb %.1f MB" % (time.time() - t0, os.path.getsize(HERE + "/MG-40.blend") / 1e6, os.path.getsize(HERE + "/MG-40.glb") / 1e6))
