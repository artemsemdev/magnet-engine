"""CAD verification: exported print files, wall thickness, interference with both nozzle sets, swept clearances, polarity, tool access, end-plate stiffness.
Writes cad_verification.json.  Evidence: [CALC] on the CAD model.  Nothing here is a physical test."""
import os, sys, json, time, math, zipfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cadlib import *
import parts_tools
SETS = {"hydro": {}, "hydro_9p2": {"pelton_bucket_wide": "pelton_bucket", "nozzle_insert_10p5": "nozzle_insert_9p2"}}    # the machine as drawn, and with the exchange set for less water
BED = 256.0; PR3 = os.path.join(ROOT, "09-3D-Printing")
THIN_OK = {"cage_lower": "0.6 mm lip over the magnets (design file)", "cage_upper": "0.6 mm lip over the magnets (design file)", "stator_carrier": "0.6 mm pocket floor (design file); 1.25 mm wall between wire channel and tie rods", "nozzle_body": "thread tips",
           "nozzle_insert_4p6": "thread tips", "nozzle_insert_6p5": "thread tips", "nozzle_insert_7p9": "thread tips", "nozzle_insert_9p2": "thread tips", "nozzle_insert_10p5": "thread tips", "pelton_bucket": "splitter ridge 0.8 mm; cup wall 1.6 mm", "pelton_bucket_wide": "splitter ridge 0.8 mm; cup wall 1.6 mm"}
OVERLAP_OK = [({"oring_12x2"}, "O-ring drawn compressed")]
CONTACT = {("bearing", "ring_shim"), ("bearing", "wave_washer"), ("bearing", "shaft"), ("bearing", "bearing_cap_lower")}

def tri(shape, tol, ang=.2):
    import trimesh
    v, f = shape.tessellate(tol, ang); m = trimesh.Trimesh([p.toTuple() for p in v], f, process=True); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); return m
def walls(m, n=3000):
    """Ray from every sample point into the material; only hits on a nearly parallel opposite wall count."""
    import trimesh, numba as nb
    @nb.njit(parallel=True, fastmath=True)
    def cast(O, D, A, E1, E2, N):
        t = np.full(len(O), 1e9); c = np.zeros(len(O))
        for i in nb.prange(len(O)):
            for j in range(len(A)):
                dn = D[i, 0] * N[j, 0] + D[i, 1] * N[j, 1] + D[i, 2] * N[j, 2]
                if dn < 1e-6: continue
                px = D[i, 1] * E2[j, 2] - D[i, 2] * E2[j, 1]; py = D[i, 2] * E2[j, 0] - D[i, 0] * E2[j, 2]; pz = D[i, 0] * E2[j, 1] - D[i, 1] * E2[j, 0]
                det = E1[j, 0] * px + E1[j, 1] * py + E1[j, 2] * pz
                if abs(det) < 1e-12: continue
                sx, sy, sz = O[i, 0] - A[j, 0], O[i, 1] - A[j, 1], O[i, 2] - A[j, 2]; u = (sx * px + sy * py + sz * pz) / det
                if u < 0 or u > 1: continue
                qx = sy * E1[j, 2] - sz * E1[j, 1]; qy = sz * E1[j, 0] - sx * E1[j, 2]; qz = sx * E1[j, 1] - sy * E1[j, 0]; v = (D[i, 0] * qx + D[i, 1] * qy + D[i, 2] * qz) / det
                if v < 0 or u + v > 1: continue
                h = (E2[j, 0] * qx + E2[j, 1] * qy + E2[j, 2] * qz) / det
                if 1e-4 < h < t[i]: t[i] = h; c[i] = dn
        return t, c
    np.random.seed(1); P0, fi = trimesh.sample.sample_surface(m, n, seed=1); T3 = m.triangles; nn = m.face_normals
    t, c = cast(P0 - nn[fi] * 1e-3, -nn[fi].astype(float).copy(), T3[:, 0].copy(), (T3[:, 1] - T3[:, 0]).copy(), (T3[:, 2] - T3[:, 0]).copy(), nn.astype(float).copy()); ok = (c > .85) & (t < 1e8)
    if ok.sum() < 20: return dict(samples=int(ok.sum()))
    q, tt = P0[ok], t[ok]; k = int(np.argmin(tt)); return dict(samples=int(ok.sum()), min_mm=round(float(tt.min()), 2), p1_mm=round(float(np.percentile(tt, 1)), 2), p5_mm=round(float(np.percentile(tt, 5)), 2), share_below_1p2=round(float((tt < 1.19).mean()), 4), thinnest_at=[round(float(x), 1) for x in q[k]])
def check_part(i):
    import trimesh, manifold3d as mf
    p = REG[i]; s = p.fn(); m = tri(s, p.tol); g = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))); d = dict(id=i, brep_valid=bool(s.isValid()), solids=len(s.Solids()), manifold=str(g.status()).split(".")[-1], volume=s.Volume(), v=np.asarray(m.vertices), f=np.asarray(m.faces))
    if p.prnt:
        q = trimesh.load(os.path.join(PR3, "STL", i + ".stl")); h = mf.Manifold(mf.Mesh(np.asarray(q.vertices, np.float32), np.asarray(q.faces, np.uint32))); e = q.extents
        ov = 0.0
        if h.status() == mf.Error.NoError: ov = abs(h.volume() - (h + mf.Manifold()).volume())
        with zipfile.ZipFile(os.path.join(PR3, "3MF", i + ".3mf")) as z: x = z.read([n for n in z.namelist() if n.endswith(".model")][0])[:2000].decode("utf8", "ignore")
        w = walls(q); req = {"cage_lower": .59, "cage_upper": .59, "stator_carrier": .59}.get(i, 0 if i.startswith("nozzle") else .8); thin = w.get("p1_mm", 9) < req or w.get("min_mm", 9) < (.25 if i.startswith(("cage", "magnet_template", "coil_former")) else 0 if i.startswith("nozzle") else .5)
        d["print"] = dict(watertight=bool(q.is_watertight), winding_ok=bool(q.is_winding_consistent), manifold=str(h.status()).split(".")[-1], bodies=int(q.body_count), volume_mm3=round(float(q.volume), 1), volume_error_pct=round(100 * (float(q.volume) / s.Volume() - 1), 3), self_overlap_mm3=round(ov, 3),
                          size_mm=[round(float(x), 2) for x in e], fits_bed=bool(max(e) <= BED), on_bed=bool(abs(q.bounds[0][2]) < 1e-3), bed_contact_mm2=round(float(q.area_faces[(q.face_normals[:, 2] < -.999) & (q.triangles_center[:, 2] < .01)].sum()), 0), unit_3mf="millimeter" if 'unit="millimeter"' in x else "UNKNOWN",
                          scale_ok=bool(np.abs(np.sort(e) - np.sort(m.extents)).max() < .003 * max(e)), wall=w, thin_walls_intended=THIN_OK.get(i), triangles=len(q.faces), overhang_mm2=dict(steeper_than_45deg=round(float(q.area_faces[(q.face_normals[:, 2] < -.72) & (q.triangles_center[:, 2] > .3)].sum())), horizontal=round(float(q.area_faces[(q.face_normals[:, 2] < -.98) & (q.triangles_center[:, 2] > .3)].sum()))))
        P_ = d["print"]; P_["pass"] = bool(P_["watertight"] and P_["winding_ok"] and P_["manifold"] == "No error" and P_["bodies"] == 1 and P_["volume_mm3"] > 0 and abs(P_["volume_error_pct"]) < 1 and P_["fits_bed"] and P_["on_bed"] and P_["scale_ok"] and P_["unit_3mf"] == "millimeter" and P_["bed_contact_mm2"] > 10 and not thin); P_["wall_limit_p1_mm"] = req
    return d
def M4(loc): t = loc.wrapped.Transformation(); return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]])
def man_of(v, f, tr):
    import manifold3d as mf
    w = v @ tr[:3, :3].T + tr[:3, 3]; return mf.Manifold(mf.Mesh(np.asarray(w, np.float32), np.asarray(f, np.uint32)))
def insts(cfg="hydro"): return [(SETS[cfg].get(i, i), x, M4(x["loc"])) for i, p in REG.items() for x in p.inst]
def interference(a):
    """Boolean volume of every pair with overlapping boxes; then the whole rotating group against the static group at 12 angles."""
    cfg, G = a; import manifold3d as mf
    L_ = insts(cfg); g = [man_of(*G[i], t) for i, _, t in L_]; b = np.array([m.bounding_box() for m in g]); hits, n = [], 0
    for a_ in range(len(g)):
        for c in np.nonzero(np.all((b[a_, :3] < b[a_ + 1:, 3:]) & (b[a_, 3:] > b[a_ + 1:, :3]), axis=1))[0] + a_ + 1:
            n += 1; v = (g[a_] ^ g[c]).volume()
            if v > .02: hits.append((L_[a_][0], L_[c][0], L_[a_][1]["name"], L_[c][1]["name"], v, max(2 * q.volume() / q.surface_area() for q in (g[a_] ^ g[c]).decompose() if q.surface_area() > 0)))
    grp = {}
    for p, q, x, y, v, dp in hits:
        k = tuple(sorted((p, q))); e = grp.setdefault(k, dict(parts=list(k), pairs=0, max_volume_mm3=0, max_mean_depth_mm=0, example=[x, y])); e["pairs"] += 1; e["max_volume_mm3"] = max(e["max_volume_mm3"], round(v, 3)); e["max_mean_depth_mm"] = max(e["max_mean_depth_mm"], round(dp, 4))
    for k, e in grp.items(): e["intended"] = next((t for s, t in OVERLAP_OK if s <= set(k)), None); e["result"] = "intended" if e["intended"] else ("line-to-line contact, mean depth below the 0.02 mm mesh tolerance" if e["max_mean_depth_mm"] < .02 else "FAIL")
    seal = {"oring_12x2"}; rot_ = mf.Manifold.batch_boolean([m for m, (i, x, _) in zip(g, L_) if x["rotating"] and i not in seal], mf.OpType.Add); sta = mf.Manifold.batch_boolean([m for m, (i, x, _) in zip(g, L_) if not x["rotating"] and i != "bearing"], mf.OpType.Add)
    sp = {f"{q:g}": round((rot_.rotate((0, 0, q)) ^ sta).volume(), 3) for q in (0, 3.1, 7, 11.3, 15, 19.2, 23.5, 30, 37, 45, 52, 57)}
    return cfg, dict(instances=len(g), pairs_tested=n, overlaps=sorted(grp.values(), key=lambda e: -e["max_volume_mm3"]), rotation_check=dict(angles_deg_vs_overlap_mm3=sp, result="pass" if max(sp.values()) < .5 else "FAIL"))
def swept(a):
    """Smallest distance between rotating and static parts over a full turn: both are projected to (r, z)."""
    cfg, G = a; import trimesh; from scipy.spatial import cKDTree
    pts = {}
    for i, x, t in insts(cfg):
        if i == "bearing": continue
        m = trimesh.Trimesh(*G[i], process=False); v, _ = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, .9 if max(m.extents) < 60 else 1.6, max_iter=14); w = v @ t[:3, :3].T + t[:3, 3]; q = np.c_[np.hypot(w[:, 0], w[:, 1]), w[:, 2]]
        key = (x["rotating"], i); q = np.unique(np.round(q, 2), axis=0); pts.setdefault(key, []).append(q)
    R_ = {k[1]: np.unique(np.vstack(v), axis=0) for k, v in pts.items() if k[0]}; S_ = {k[1]: cKDTree(np.unique(np.vstack(v), axis=0)) for k, v in pts.items() if not k[0]}; out = []
    for i, q in R_.items():
        for j, t in S_.items():
            d, k = t.query(q, distance_upper_bound=12)
            if np.isfinite(d).any(): n = int(np.argmin(d)); out.append(dict(rotating=i, static=j, clearance_mm=round(float(d[n]), 2), at_r_z=[float(q[n][0]), float(q[n][1])]))
    return cfg, sorted(out, key=lambda e: e["clearance_mm"])
def dist(a, b):
    A, B_ = [REG[i].fn().moved(next(x["loc"] for x in REG[i].inst if x["name"] == n)) for i, n in (a, b)]; return round(A.distance(B_), 3)
TOOLS = [("locknut_m5", "nut_rotor", (0, 0, 1), 11.5, 60, "deep 8 mm socket (18 mm bore for the bolt end) from above, upper end plate not yet fitted"), ("locknut_m5", "nut_core_top", (0, 0, 1), 11.5, 60, "deep 8 mm socket (18 mm bore for the bolt end)"), ("locknut_m5", "nut_core_bottom", (0, 0, -1), 11.5, 60, "deep 8 mm socket (18 mm bore for the bolt end), held while the top nut is turned"),
         ("screw_m3x16", "screw_cap", None, 5.4, 60, "2.5 mm hex key"), ("screw_m4x16", "screw_nozzle", None, 7, 60, "3 mm hex key from outside"), ("screw_m5x16", "screw_foot", None, 8.5, 45, "4 mm hex key"),
         ("screw_m3x8", "screw_window", None, 5.5, 60, "2.5 mm hex key"), ("screw_m4_button", "screw_lid", None, 7.6, 60, "2.5 mm hex key"), ("taper_bush", "bush_runner", (0, 0, -1), 5, 40, "3 mm hex key into both grub screws"), ("taper_bush", "bush_rotor", (0, 0, 1), 5, 60, "3 mm hex key through the open top before step 6")]
def access(G):
    """Straight tool corridor above every fastener against all parts that are already fitted at its assembly step."""
    import manifold3d as mf; res = []
    for pid, pre, d, dia, ln, note in TOOLS:
        for i, x, t in insts():
            if i != pid or not x["name"].startswith(pre): continue
            hd = {"screw_m3x16": 3, "screw_m4x16": 4, "screw_m5x16": 5, "screw_m3x8": 3, "screw_m4_button": 2.2, "locknut_m5": 5, "taper_bush": HUB["bush_length"]}[pid]; ax = np.array(d if d else -t[:3, 2], float); st = t[:3, 3]
            cs = [st + ax * (hd + .3)] if pid != "taper_bush" else [(t @ np.array([*pol(R["access_hole_pcd"] / 2, a), hd + .3, 1]))[:3] for a in (0, 180)]
            for c0 in cs:
                z = ax / np.linalg.norm(ax); u = np.cross(z, [1, 0, 0] if abs(z[0]) < .8 else [0, 1, 0]); u /= np.linalg.norm(u); T4 = np.eye(4); T4[:3, 0], T4[:3, 1], T4[:3, 2], T4[:3, 3] = u, np.cross(z, u), z, c0
                tool = mf.Manifold.cylinder(ln, dia / 2, dia / 2, 24)
                if pid == "locknut_m5": tool -= mf.Manifold.cylinder(18, 2.8, 2.8, 24)
                cyl_ = tool.transform(T4[:3, :].astype(np.float32)); bb = cyl_.bounding_box(); bl = []
                for j, y, t2 in insts():
                    if y["step"] > x["step"] or y is x or (y["step"] == x["step"] and (j in LATE.get(pre, ()) or REG[j].cat in ("fastener",))): continue
                    g = man_of(*G[j], t2); b = g.bounding_box()
                    if all(bb[k] < b[k + 3] and bb[k + 3] > b[k] for k in range(3)):
                        v = (g ^ cyl_).volume()
                        if v > 1: bl.append(f"{y['name']} ({v:.0f} mm3)")
                if bl: res.append(dict(fastener=x["name"], tool=note, blocked_by=sorted(set(bl))))
        if not any(r["fastener"].startswith(pre) for r in res): res.append(dict(fastener=pre + "*", tool=note, result="free"))
    return res
LATE = {"bush_runner": ("foot",), "nut_core_top": ("bearing_cap_upper",), "bush_rotor": ()}
def plate_stiffness():
    """Center deflection of the lower end plate: circular plate, clamped at the tie rods, ribs smeared over the circumference; elastic modulus of printed ASA, creep modulus E/3 (materials study, 40 C)."""
    E = 2379 * .7; nu = .35; t = HO["plate_thickness"]; h = 12.5; n = L("end_plate.ribs"); w = L("end_plate.rib_w"); a = RT; b = HO["boss_od"] / 2; F = 3.5 * 9.81 + 30; rows = []; N = 4000; r = np.linspace(b, a, N)
    f = np.clip(n * w / (2 * math.pi * r), 0, 1) * (r < 102); hr = np.where(r < 84, h, np.clip(h - (r - 84) / 18 * 10.5, 2, h)); A1, A2 = t, f * hr; yb = (A1 * t / 2 + A2 * (t + hr / 2)) / (A1 + A2); I_ = t ** 3 / 12 + A1 * (yb - t / 2) ** 2 + f * hr ** 3 / 12 + A2 * (t + hr / 2 - yb) ** 2
    for case, kE in (("short term, 23 C", 1), ("1 year creep, 40 C", 3)):
        Dr = E / kE * I_ / (1 - nu ** 2)                                  # slope equation with shear force F / (2 pi r), slope zero at boss and rim
        def slope(M0):
            ph = np.zeros(N); dph = np.zeros(N); dph[0] = M0; dr = r[1] - r[0]
            for k in range(N - 1): dph[k + 1] = dph[k] + dr * (F / (2 * math.pi * r[k] * Dr[k]) - dph[k] / r[k] + ph[k] / r[k] ** 2); ph[k + 1] = ph[k] + dr * dph[k]
            return ph
        p0, p1 = slope(0), slope(1e-4); c = -p0[-1] / (p1[-1] - p0[-1]); ph = p0 + c * (p1 - p0); rows.append(dict(case=case, load_N=round(F, 1), deflection_mm=round(float(abs(np.trapezoid(ph, r))), 3)))
    return dict(method="ring-stiffened plate, smeared ribs, no shear deformation and no boss tilt", running_clearance_mm=round(Z_LIP - Z_ST, 2), cases=rows, note="The rotor sinks by this amount toward the lower side; correct it once with shims.")

def main():
    t0 = time.time(); rep = dict(evidence="[CALC] checks on the CAD model; no part has been made or tested", parameters=dict(design=P["meta"]["revision"], hub=HUB["type"]))
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex:
        parts = {d["id"]: d for d in ex.map(check_part, list(REG))}; G = {i: (d.pop("v"), d.pop("f")) for i, d in parts.items()}; print(f"part checks {time.time() - t0:.0f} s", flush=True)
        jobs = [ex.submit(interference, (c, G)) for c in SETS]; js = [ex.submit(swept, (c, G)) for c in SETS]; ja = ex.submit(access, G)
        pairs = dict(hub_to_sleeve=(("hub_sprocket", "hub_rotor"), ("sleeve", "sleeve_1")), hub_to_stator_rim=(("hub_sprocket", "hub_rotor"), ("stator_carrier", "stator_carrier")), sleeve_to_stator_rim=(("sleeve", "sleeve_1"), ("stator_carrier", "stator_carrier")), hub_to_upper_disc=(("hub_sprocket", "hub_rotor"), ("disc_steel", "disc_upper")),
                     dowel_to_hub_teeth=(("dowel_4x40", "dowel_disc_1"), ("hub_sprocket", "hub_rotor")), dowel_tip_to_upper_plate=(("dowel_4x40", "dowel_disc_1"), ("end_plate_upper", "end_plate_upper")), nut_to_cage=(("locknut_m5", "nut_rotor_1"), ("cage_upper", "cage_upper")), washer_to_cage=(("washer_m5", "gap_shim_1_1"), ("cage_upper", "cage_upper")), sleeve_to_cage=(("sleeve", "sleeve_1"), ("cage_lower", "cage_lower")), nut_to_upper_plate=(("locknut_m5", "nut_rotor_1"), ("end_plate_upper", "end_plate_upper")), bolt_tip_to_upper_plate=(("bolt_m5_hex", "bolt_rotor_1"), ("end_plate_upper", "end_plate_upper")), bolt_head_to_lower_plate=(("bolt_m5_hex", "bolt_rotor_1"), ("end_plate_lower", "end_plate_lower")),
                     hub_screw_to_collar=(("screw_m4_button", "screw_hub_1"), ("collar", "collar_lower")), cage_lower_to_stator=(("cage_lower", "cage_lower"), ("stator_carrier", "stator_carrier")), cage_upper_to_stator=(("cage_upper", "cage_upper"), ("stator_carrier", "stator_carrier")), coil_to_coil=(("coil", "coil_01_A"), ("coil", "coil_02_B")))
        jd = {k: ex.submit(dist, *v) for k, v in pairs.items()}
        rep["interference"] = dict(j.result() for j in jobs); sw = dict(j.result() for j in js); rep["tool_access"] = ja.result(); rep["distances_mm"] = {k: j.result() for k, j in jd.items()}
    rep["swept_clearance"] = {c: dict(method="(r, z) projection, full turn, point spacing up to 1.6 mm; intended contacts of the shaft stack excluded", smallest=v[:22]) for c, v in sw.items()}
    ok = True; mg = {(x["rotor"], x["position"]): x for x in REG["magnet"].inst}; al = max(abs(M4(mg["lower", k]["loc"])[:2, 3] - M4(mg["upper", k]["loc"])[:2, 3]).max() for k in range(NM))
    rep["polarity"] = dict(facing_pairs_opposite=all(mg["lower", k]["polarity"] != mg["upper", k]["polarity"] for k in range(NM)), same_magnetization_direction=all(mg["lower", k]["magnetization"] == mg["upper", k]["magnetization"] for k in range(NM)), alternating=all(mg["lower", k]["polarity"] != mg["lower", (k + 1) % NM]["polarity"] for k in range(NM)), max_axis_offset_mm=round(float(al), 6))
    import manifold3d as mf
    a, b = [mf.Manifold(mf.Mesh(np.asarray(G[i][0], np.float32), np.asarray(G[i][1], np.uint32))) for i in ("cage_lower", "cage_upper")]; b2 = b.rotate((0, 0, M["pole_pitch_deg"])); rep["polarity"]["cages_interchangeable"] = dict(difference_mm3_after_turn_by_one_pole=round((a - b2).volume() + (b2 - a).volume(), 1), note="the rest is the UP/LOW label; either cage fits either disc and always gives opposite facing poles")
    q = np.vstack([(lambda w: np.array([w.min(0), w.max(0)]))(G[i][0] @ t[:3, :3].T + t[:3, 3]) for i, _, t in insts()]); env = [round(float(v), 1) for v in q.max(0) - q.min(0)]
    rep["envelope_mm"] = dict(hydro=env, limit=300, note="z along the shaft, feet included, connection box not included", result={"hydro": "pass" if max(env) <= 300.05 else "FAIL"})
    man = json.load(open(os.path.join(HERE, "parts_manifest.json"))); ms = {d["id"]: d["mass_g"] for d in man["parts"]}
    rep["mass_kg"] = dict(hydro=dict(total=round(sum(ms[i] for i, _, _ in insts()) / 1000, 2), rotating=round(sum(ms[i] for i, x, _ in insts() if x["rotating"]) / 1000, 2)), note="printed parts counted solid; without cable and connection box"); rep["end_plate_stiffness"] = plate_stiffness()
    rep["parts"] = parts; fails = [f"{i}: BREP" for i, d in parts.items() if not d["brep_valid"] or d["solids"] != 1 or d["manifold"] != "No error"] + [f"{i}: print file" for i, d in parts.items() if "print" in d and not d["print"]["pass"]]
    for c, d in rep["interference"].items(): fails += [f"{c}: overlap {e['parts']} {e['max_volume_mm3']} mm3" for e in d["overlaps"] if e["result"] == "FAIL"] + ([f"{c}: rotation overlap"] if d["rotation_check"]["result"] != "pass" else [])
    fails += [f"tool access: {e['fastener']}: {e['blocked_by']}" for e in rep["tool_access"] if "blocked_by" in e] + [f"envelope {c}" for c, v in rep["envelope_mm"]["result"].items() if v != "pass"]
    if not all(rep["polarity"][k] for k in ("facing_pairs_opposite", "same_magnetization_direction", "alternating")): fails.append("polarity")
    rep["summary"] = dict(parts_checked=len(parts), printed_parts=sum("print" in d for d in parts.values()), failures=fails, result="pass" if not fails else "see failures", runtime_s=round(time.time() - t0)); rep = dict(summary=rep.pop("summary"), **rep)
    json.dump(rep, open(os.path.join(HERE, "cad_verification.json"), "w"), indent=1, default=float); print(json.dumps(rep["summary"], indent=1)); return rep
if __name__ == "__main__": main()
