"""Checks the CAD of the wind generator and writes cad_verification.json (about one minute). Run build_cad.py first.
Checked: closed meshes and one solid per part, print files (size, bed, unit, walls), collisions of all parts, air gap, rotor turning against stator, frame and mast with bent blades,
tail over its whole way, yaw over a full turn, poles of the magnets, direction of the blades, total height, masses.   Evidence: [CALC] on the model, not a test."""
import time, zipfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
from windlib import *
import parts_all as A
PRT = os.path.join(ROOT, "print"); THREAD = {("bolt_m8x16", "buffer_bar"): "M8 thread in the bar", ("bolt_m5x16", "blade_plate"): "M5 thread in the blade plate", ("bolt_m5x16", "frame"): "M5 thread in the frame", ("bolt_m5x60", "frame"): "M5 thread in the frame"}
SQUEEZE = {("cable_grip_base", "generator_cable"): "cable is clamped", ("cable_grip_cap", "generator_cable"): "cable is clamped", ("cable_foot", "generator_cable"): "cable is clamped"}
THIN = {"stator_carrier": .55, "stator_carrier_cable": .55, "magnet_holder": .8, "spar_ring_inner": .4, "spar_ring_outer": .4}          # smallest wall that is meant to be there; all others 0.9

def tri(s, tol, ang=.15):
    import trimesh
    v, f = s.tessellate(tol, ang); m = trimesh.Trimesh([p.toTuple() for p in v], f, process=True); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); return m
def solid(v, f):
    import manifold3d as mf
    try: return mf.Manifold(mf.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
    except Exception: return mf.Manifold()
def M4(loc): t = loc.wrapped.Transformation(); return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]])
def move(v, t): return np.asarray(v) @ t[:3, :3].T + t[:3, 3]
def walls(m, n=1500):
    """Wall thickness: a ray from every sample point into the material, only hits on a nearly parallel wall count."""
    import trimesh, numba as nb
    @nb.njit(fastmath=True)
    def cast(O, D, A, E1, E2, N):
        t = np.full(len(O), 1e9); c = np.zeros(len(O))
        for i in range(len(O)):
            for j in range(len(A)):
                dn = D[i, 0] * N[j, 0] + D[i, 1] * N[j, 1] + D[i, 2] * N[j, 2]
                if dn < 1e-6: continue
                px = D[i, 1] * E2[j, 2] - D[i, 2] * E2[j, 1]; py = D[i, 2] * E2[j, 0] - D[i, 0] * E2[j, 2]; pz = D[i, 0] * E2[j, 1] - D[i, 1] * E2[j, 0]; det = E1[j, 0] * px + E1[j, 1] * py + E1[j, 2] * pz
                if abs(det) < 1e-12: continue
                sx, sy, sz = O[i, 0] - A[j, 0], O[i, 1] - A[j, 1], O[i, 2] - A[j, 2]; u = (sx * px + sy * py + sz * pz) / det
                if u < 0 or u > 1: continue
                qx = sy * E1[j, 2] - sz * E1[j, 1]; qy = sz * E1[j, 0] - sx * E1[j, 2]; qz = sx * E1[j, 1] - sy * E1[j, 0]; v = (D[i, 0] * qx + D[i, 1] * qy + D[i, 2] * qz) / det
                if v < 0 or u + v > 1: continue
                h = (E2[j, 0] * qx + E2[j, 1] * qy + E2[j, 2] * qz) / det
                if 1e-4 < h < t[i]: t[i] = h; c[i] = dn
        return t, c
    P0, fi = trimesh.sample.sample_surface(m, n, seed=1); T3 = m.triangles; nn = m.face_normals; t, c = cast(P0 - nn[fi] * 1e-3, -nn[fi].astype(float).copy(), T3[:, 0].copy(), (T3[:, 1] - T3[:, 0]).copy(), (T3[:, 2] - T3[:, 0]).copy(), nn.astype(float).copy()); ok = (c > .85) & (t < 1e8)
    return None if ok.sum() < 20 else dict(min_mm=round(float(t[ok].min()), 2), percent_1_mm=round(float(np.percentile(t[ok], 1)), 2), thinnest_at=[round(float(x), 1) for x in P0[ok][int(np.argmin(t[ok]))]])
def check_part(i):
    import trimesh
    p = REG[i]; s = p.fn(); m = tri(s, p.tol, p.ang); g = solid(m.vertices, m.faces); d = dict(id=i, valid=bool(s.isValid()), solids=len(s.Solids()), closed=bool(m.is_watertight), mesh_volume_cm3=round(g.volume() / 1000, 3)); d["ok"] = d["valid"] and d["solids"] == 1 and d["closed"] and g.volume() > 0
    if p.prnt:
        q = trimesh.load(os.path.join(PRT, "stl", i + ".stl")); e = q.extents
        with zipfile.ZipFile(os.path.join(PRT, "3mf", i + ".3mf")) as z: x = z.read("3D/3dmodel.model")[:300].decode()
        n, c = q.face_normals[:, 2], q.triangles_center[:, 2]; w = walls(q); lim = THIN.get(i, .9)
        r = dict(closed=bool(q.is_watertight), bodies=int(q.body_count), size_mm=[round(float(v), 1) for v in e], fits_bed=bool(max(e) <= BED), on_bed=bool(abs(q.bounds[0][2]) < 1e-3), bed_contact_mm2=round(float(q.area_faces[(n < -.999) & (c < .01)].sum())), unit_millimeter='unit="millimeter"' in x, wall=w, wall_limit_mm=lim, flat_undersides_mm2=round(float(q.area_faces[(n < -.98) & (c > .3)].sum())), undersides_steeper_than_45_mm2=round(float(q.area_faces[(n < -.75) & (n > -.98) & (c > .3)].sum())), same_size_as_model=bool(np.abs(np.sort(e) - np.sort(tri(s.moved(p.print_loc) if p.print_loc else s, p.tol, p.ang).extents)).max() < .1))
        r["ok"] = r["closed"] and r["bodies"] == 1 and r["fits_bed"] and r["on_bed"] and r["bed_contact_mm2"] > 60 and r["unit_millimeter"] and r["same_size_as_model"] and (w is None or w["percent_1_mm"] >= lim - .02); d["print"] = r
    return d, np.asarray(m.vertices), np.asarray(m.faces)
def pairs(a):
    """Overlap of the pairs of one block of the list."""
    G, inst, job = a; g = {}; out = []
    def get(k):
        if k not in g: i, t = inst[k][0], inst[k][2]; g[k] = solid(move(G[i][0], t), G[i][1])
        return g[k]
    for a_, b_ in job:
        q = get(a_) ^ get(b_); v = q.volume()
        if v > .02: out.append((a_, b_, v, 2 * v / max(q.surface_area(), 1e-9)))
    return out
def meridian(v, f, t, step=4.0):
    """Points on the surface of a part after the transform t, never farther apart than step: the longest edge of every triangle is halved until it is short enough."""
    w = move(v, t); q = w[np.asarray(f)]; out = [w]
    while len(q):
        e = np.linalg.norm(q - np.roll(q, -1, axis=1), axis=2); k = e.argmax(1); m = e[np.arange(len(q)), k] > step; q, k = q[m], k[m]; n = np.arange(len(q)); a, b, c = q[n, k], q[n, (k + 1) % 3], q[n, (k + 2) % 3]; h = (a + b) / 2; out.append(h); q = np.concatenate([np.stack([a, h, c], 1), np.stack([h, b, c], 1)])
    return np.vstack(out)
def thin(q, c=5):
    """Rounds the points to a grid of 1/c mm and drops double ones."""
    k = np.round(np.asarray(q) * c).astype(np.int64) + 100000; u = np.unique(k[:, 0] * 1000000 + k[:, 1]); return np.c_[u // 1000000 - 100000, u % 1000000 - 100000] / c
def thin3(q, c):
    """One point per cube of c mm (the first one, not moved)."""
    k = np.floor(q / c).astype(np.int64) + 4000; _, n = np.unique(k[:, 0] * 10000 ** 2 + k[:, 1] * 10000 + k[:, 2], return_index=True); return q[n]
def rz_points(a):
    """Thinned (radius, position) points of one part; tip > 0 bends the blade parts downwind."""
    v, f, t, step, tip, r1 = a; q = RT(meridian(v, f, t, step)); q[:, 1] -= tip * np.clip((q[:, 0] - 60) / (r1 - 60), 0, None) ** 2; return thin(q)
def nearest(a, b, cap=400.0):
    from scipy.spatial import cKDTree
    d, k = cKDTree(b).query(a, distance_upper_bound=cap); n = int(np.argmin(d)); return float(d[n]), a[n], (b[k[n]] if np.isfinite(d[n]) else None)
RT = lambda w: np.c_[np.hypot(w[:, 0], w[:, 1]), w[:, 2]]

def main():
    t0 = time.time(); ctx = get_context("spawn"); rep = dict(evidence="[CALC] checks on the CAD model; nothing has been built or tested"); fails = []
    inst = [(i, x, M4(x["loc"])) for i, p in REG.items() for x in p.inst]
    with ProcessPoolExecutor(8, mp_context=ctx) as ex:
        res = list(ex.map(check_part, list(REG))); parts = {d["id"]: d for d, _, _ in res}; G = {d["id"]: (v, f) for d, v, f in res}; print(f"parts checked {time.time() - t0:.0f} s", flush=True)
        for i, d in parts.items():
            if not d["ok"]: fails.append(f"{i}: not one closed solid")
            if "print" in d and not d["print"]["ok"]: fails.append(f"{i}: print file {[k for k, v in d['print'].items() if v is False]} wall {d['print']['wall']}")
        # ---------------------------------------------------- collisions of all parts in the drawn position
        box_ = np.array([np.r_[w.min(0), w.max(0)] for w in (move(G[i][0], t) for i, _, t in inst)]); todo = [(a, int(b)) for a in range(len(inst)) for b in np.nonzero(np.all((box_[a, :3] < box_[a + 1:, 3:]) & (box_[a, 3:] > box_[a + 1:, :3]), axis=1))[0] + a + 1]
        hits = [h for r in ex.map(pairs, [(G, inst, todo[k::16]) for k in range(16)]) for h in r]
    grp = {}
    for a, b, v, dep in hits: k = tuple(sorted((inst[a][0], inst[b][0]))); e = grp.setdefault(k, dict(parts=list(k), pairs=0, volume_mm3=0.0, depth_mm=0.0, example=[inst[a][1]["name"], inst[b][1]["name"]])); e["pairs"] += 1; e["volume_mm3"] = max(e["volume_mm3"], round(v, 2)); e["depth_mm"] = max(e["depth_mm"], round(dep, 3))
    for k, e in grp.items():
        e["result"] = THREAD.get(k) or THREAD.get(k[::-1]) or SQUEEZE.get(k) or SQUEEZE.get(k[::-1]) or ("touching surfaces, below the mesh tolerance" if e["depth_mm"] < .06 else "COLLISION")
        if e["result"] == "COLLISION": fails.append(f"collision {e['parts']} {e['volume_mm3']} mm3, {e['depth_mm']} mm, {e['example']}")
    rep["collisions"] = dict(parts_in_assembly=len(inst), pairs_tested=len(todo), overlaps=sorted(grp.values(), key=lambda e: -e["volume_mm3"])); print(f"collisions {time.time() - t0:.0f} s", flush=True)
    # -------------------------------------------------------- rotor against everything that does not turn: both as (radius, position on the axis)
    inv = np.linalg.inv(M4(A.ONAX(0))); grpof = lambda s: [(i, x, t) for i, x, t in inst if x["group"] in s]; TIP = S("deflection.tip"); R1 = RO["diameter"] / 2; X0 = S("layout.rotor_plane_x")
    OKC = {("wheel_hub", "stub_axle"): "bearing of the hub"}; from scipy.spatial import cKDTree
    rot = [(i, x, t) for i, x, t in grpof(("rotor",)) if not (i.startswith(("bolt", "nut", "washer")) and x["name"].startswith(("blade_2", "blade_3")))]; fixp = grpof(("head", "mast")); rows = []
    with ProcessPoolExecutor(8, mp_context=ctx) as ex:
        size = lambda i: 5.0 if i.startswith("blade_segment") else 2.0; a1 = list(ex.map(rz_points, [(*G[i], inv @ t, size(i), 0.0, R1) for i, x, t in rot], chunksize=4)); a2 = list(ex.map(rz_points, [(*G[i], inv @ t, size(i), TIP, R1) for i, x, t in rot if x.get("blade")], chunksize=4)); a3 = list(ex.map(rz_points, [(*G[i], inv @ t, 2.0 if x["group"] == "head" else 5.0, 0.0, R1) for i, x, t in fixp], chunksize=4))
    def join(keys, pts):
        o = {}
        for k, q in zip(keys, pts): o.setdefault(k, []).append(q)
        return {k: thin(np.vstack(q)) for k, q in o.items()}
    straight, bent, static = join([i for i, _, _ in rot], a1), join([i for i, x, _ in rot if x.get("blade")], a2), join([i for i, _, _ in fixp], a3)
    names = [k for k in static if k != "stub_axle"]; allp = np.vstack([static[k] for k in names]); lab = np.repeat(np.arange(len(names)), [len(static[k]) for k in names]); tree = cKDTree(allp)
    for i, a in straight.items():
        d, k = tree.query(a, distance_upper_bound=60.0); ok = np.isfinite(d)
        for n in np.unique(lab[k[ok]]) if ok.any() else []: m = np.nonzero(ok)[0][lab[k[ok]] == n]; b = m[np.argmin(d[m])]; rows.append(dict(turning=i, fixed=names[n], clearance_mm=round(float(d[b]), 2), at_radius_and_axis=[round(float(v), 1) for v in a[b]]))
    rows.sort(key=lambda e: e["clearance_mm"]); bad = [e for e in rows if e["clearance_mm"] < 1.4 and (e["turning"], e["fixed"]) not in OKC]; fails += [f"rotor too near: {e}" for e in bad]
    bl = [e for e in rows if e["turning"].startswith("blade_segment")][:4]; rep["rotor_turning"] = dict(method="all turning and all fixed parts as points (radius, position on the axis): valid for every angle of the rotor", smallest=[e for e in rows if (e["turning"], e["fixed"]) not in OKC][:14], blades_smallest=bl)
    if bl and bl[0]["clearance_mm"] < 5: fails.append(f"blade nearer than 5 mm: {bl[0]}")
    # true distance of the bent blades to the mast for every angle of the rotor
    W = thin3(np.vstack([meridian(*G[i], np.eye(4), 8.0) for i in REG if i.startswith("blade_segment")]), 5.0); f0 = np.clip((W[:, 2] - 60) / (R1 - 60), 0, None) ** 2; best = {}
    fixed = {n: cKDTree(np.vstack([thin3(meridian(*G[i], t, 8.0), 4.0) for i, x, t in inst if sel(i, x)])) for n, sel in (("mast", lambda i, x: x["group"] == "mast" and i != "generator_cable"), ("head", lambda i, x: x["group"] == "head"))}
    for load, tip, part_ in (("no wind", 0.0, "blade"), ("full load", TIP, "blade"), ("full load", TIP, "outer half of the blade")):
        w = W.copy(); w[:, 0] -= tip * f0; w = w if part_ == "blade" else w[W[:, 2] > R1 / 2]
        for n, tree in fixed.items():
            b = (9e9, None)
            for ang in range(0, 360, 10): q = move(w, M4(A.BLADE(ang))); d, _ = tree.query(q, distance_upper_bound=700); k = int(np.argmin(d)); b = min(b, (float(d[k]), ang)) if np.isfinite(d[k]) else b
            best[f"{load}, {part_} to {n}"] = dict(clearance_mm=round(b[0], 1), blade_angle_deg=b[1])
    rep["bent_blades"] = dict(tip_deflection_mm=TIP, deflection_source=__import__("windlib")._S["deflection"]["tip"]["source"], limit_to_mast_mm=150, **best)
    if best["full load, outer half of the blade to mast"]["clearance_mm"] < 150: fails.append("blade tip nearer than 150 mm to the mast")
    print(f"rotor {time.time() - t0:.0f} s", flush=True)
    # -------------------------------------------------------- air gap
    ax = lambda i, n: [(lambda w: (w[:, 2].min(), w[:, 2].max()))(move(G[i][0], inv @ t)) for j, x, t in inst if j == i and x["name"].startswith(n)]; rear, front = ax("magnet", "magnet_rear"), ax("magnet", "magnet_front"); st = [q for i in ("stator_carrier", "stator_carrier_cable", "stator_resin") for q in ax(i, "")]; z0, z1 = min(q[0] for q in st), max(q[1] for q in st)
    gap = dict(rear_mm=round(z0 - max(q[1] for q in rear), 3), front_mm=round(min(q[0] for q in front) - z1, 3), wanted_mm=G_["running_gap_each_side"]); rep["air_gap"] = gap
    if max(abs(gap["rear_mm"] - 1.5), abs(gap["front_mm"] - 1.5)) > .02: fails.append(f"air gap {gap}")
    # -------------------------------------------------------- tail over its whole way
    import manifold3d as mf
    union = lambda L_: mf.Manifold.batch_boolean(L_, mf.OpType.Add); hinge = {"hinge_pin", "hinge_pin_washer_a", "hinge_pin_washer_b", "hinge_pin_nut", "rubber_buffer_rest", "rubber_buffer_end"}; h0 = np.linalg.inv(M4(A.HG)); tail = union([solid(move(G[i][0], h0 @ t), G[i][1]) for i, x, t in inst if x["group"] == "tail" and i != "hinge_bush"]); fix = union([solid(move(G[i][0], h0 @ t), G[i][1]) for i, x, t in inst if x["group"] in ("head", "mast") and x["name"] not in hinge])
    env = thin(np.vstack([*bent.values(), *straight.values()]), 1); rt = cKDTree(env); TP = thin3(np.vstack([meridian(*G[i], h0 @ t, 25.0) for i, x, t in inst if x["group"] == "tail"]), 10.0); sweep = []; end = A.PHI1 - A.PHI0; buf = union([solid(move(G[i][0], h0 @ t), G[i][1]) for i, x, t in inst if x["name"].startswith("rubber_buffer")])
    for q in np.linspace(0, end, 29):
        k = tail.rotate((0, 0, float(q))); v = (k ^ fix).volume(); d = k.min_gap(fix, 60.0); a = math.radians(q); R_ = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); w = move(TP @ R_.T, inv @ np.linalg.inv(h0)); dr, _ = rt.query(RT(w)); sweep.append(dict(turn_deg=round(float(-q), 1), overlap_mm3=round(v, 2), clearance_head_mm=round(d, 1), clearance_rotor_mm=round(float(dr.min()), 1), stop_overlap_mm3=round((k ^ buf).volume(), 1)))
    rep["tail_way"] = dict(method="tail turned in 4 degree steps from rest to end; rotor as a body of rotation with straight and bent blades", way_deg=round(-end, 1), smallest_to_head_mm=min(s["clearance_head_mm"] for s in sweep), smallest_to_rotor_mm=min(s["clearance_rotor_mm"] for s in sweep), largest_overlap_mm3=max(s["overlap_mm3"] for s in sweep), steps=sweep)
    st = [round((tail.rotate((0, 0, -float(q))) ^ fix).volume(), 2) for q in S("tail.travel_steel")]; ov = [round((tail.rotate((0, 0, -float(q))) ^ fix).volume(), 2) for q in (S("tail.travel_steel")[0] - 1, S("tail.travel_steel")[1] + 1)]; rep["tail_way"]["steel_stops"] = dict(travel_deg=S("tail.travel_steel"), overlap_at_stop_mm3=st, overlap_one_degree_beyond_mm3=ov, note="no overlap at the stop, overlap one degree beyond: the steel stops hold at the right angle")
    if max(st) > 8 or min(ov) < 5: fails.append(f"steel stops {st} {ov}")
    if rep["tail_way"]["largest_overlap_mm3"] > 1 or rep["tail_way"]["smallest_to_rotor_mm"] < 50: fails.append("tail hits the head or comes near the rotor")
    if max(s["stop_overlap_mm3"] for s in sweep[1:-1]) > 5: fails.append("stop is touched before the end of the way")
    print(f"tail {time.time() - t0:.0f} s", flush=True)
    # -------------------------------------------------------- yaw: head and tail turn about the mast
    y0 = np.linalg.inv(M4(T())); hd = {}; ms = {}
    for i, x, t in inst: (ms if x["group"] == "mast" else hd).setdefault(i, []).append(thin(RT(meridian(*G[i], t, 6.0)), 2)) if x["group"] in ("mast", "head", "tail") and i != "generator_cable" else None
    yr = sorted((dict(head=i, mast=j, clearance_mm=round(nearest(np.vstack(a), np.vstack(b), 40.0)[0], 2)) for i, a in hd.items() for j, b in ms.items()), key=lambda e: e["clearance_mm"]); yr = [e for e in yr if e["clearance_mm"] < 40]; hard = [e for e in yr if e["head"] != "yaw_bush" and e["clearance_mm"] < .8]; rep["yaw_turning"] = dict(method="as (radius, height) about the mast, valid for every angle", smallest=yr[:8]); fails += [f"yaw: {e}" for e in hard]
    # -------------------------------------------------------- poles, direction of the blades, height, masses
    mg = {(x["disc"], tuple(np.round(move([[0, 0, 0]], inv @ t)[0][:2], 1))): x["polarity"] for i, x, t in inst if i == "magnet"}; r_ = [(k, v) for k, v in mg.items() if k[0] == "rear"]; opp = all(mg.get(("front", k[1])) not in (None, v) for k, v in r_)
    ang = sorted((math.atan2(k[1][1], k[1][0]), v) for k, v in r_); alt = all(ang[n][1] != ang[(n + 1) % len(ang)][1] for n in range(len(ang))); rep["poles"] = dict(facing_magnets_opposite=bool(opp), neighbors_alternate=bool(alt)); fails += [] if opp and alt else ["magnet poles"]
    pr = A.B.profile(700.0); b1 = M4(A.BLADE(0)); nose, edge = (move([[*pr[k], 700.0]], b1)[0] for k in (len(pr) // 2, 0)); mid = move([[*(pr[:len(pr) // 2].mean(0)), 700.0]], b1)[0]; ch = move([[*((pr[0] + pr[len(pr) // 2]) / 2), 700.0]], b1)[0]
    rep["blade_direction"] = dict(nose_leads_clockwise=bool(nose[1] > edge[1]), nose_more_upwind_than_tail=bool(nose[0] > edge[0]), curved_side_downwind=bool(mid[0] < ch[0]), note="blade 1 points up; clockwise seen from the wind means toward +y at the top"); fails += [] if all(v for k, v in rep["blade_direction"].items() if k != "note") else ["blade direction"]
    man = {d["id"]: d for d in json.load(open(os.path.join(HERE, "parts_manifest.json")))["parts"]}; mass = lambda d: d["print"]["mass_g"] if "print" in d else d["mass_g"]; gm = {}; cg = np.zeros(4)
    for i, x, t in inst:
        m = mass(man[i]) / 1000; gm[x["group"]] = gm.get(x["group"], 0) + m
        if x["group"] in ("rotor", "head", "tail"): c = move([man[i]["center_of_mass_mm"]], t)[0]; cg += np.r_[c * m, m]
    blade = sum(mass(man[f"blade_segment_{k + 1}"]) for k in range(A.B.NS)); one_ = [(mass(man[i]) / 1000, move([man[i]["center_of_mass_mm"]], inv @ t)[0]) for i, x, t in inst if x.get("blade") == 1]; mb = sum(m for m, _ in one_); rb = sum(m * c[0] for m, c in one_) / mb
    rep["mass_kg"] = dict(**{k: round(v, 2) for k, v in gm.items()}, top_of_mast_total=round(cg[3], 2), center_of_mass_mm=[round(float(v), 1) for v in cg[:3] / cg[3]], printed_shell_of_one_blade_g=round(blade), one_blade_complete_kg=round(mb, 3), blade_center_of_mass_radius_mm=round(float(rb), 1), note="printed parts with the walls and infill of print-settings.csv, bought parts from the model; mast only as drawn; glue, paint and cable below the head not included")
    wa = np.vstack([move(G[i][0], t) for i, x, t in inst if x["group"] != "mast"]); top = R1 * math.cos(math.radians(RO["tilt_deg"])) + X0 * math.sin(math.radians(RO["tilt_deg"])); rep["envelope"] = dict(head_and_rotor_and_tail_mm=[round(float(v), 0) for v in wa.max(0) - wa.min(0)], blade_tip_above_rotor_axis_mm=round(top, 0), total_height_mm=round(TW["hub_height"] + top - X0 * math.sin(math.radians(RO["tilt_deg"])), 0), height_rule="hub height is the height of the rotor center; the rotor axis at the mast is lower by the tilt", rotor_axis_height_at_mast_mm=round(TW["hub_height"] - X0 * math.sin(math.radians(RO["tilt_deg"])), 0), mast_top_mm=round(TW["hub_height"] - X0 * math.sin(math.radians(RO["tilt_deg"])) + S("yaw.mast_top_z"), 0), limit_mm=TW["total_height_max"]); fails += [] if rep["envelope"]["total_height_mm"] < TW["total_height_max"] else ["total height"]
    rep["parts"] = parts; rep = dict(summary=dict(result="pass" if not fails else "see failures", failures=fails, parts=len(parts), printed_parts=sum("print" in d for d in parts.values()), assumed_sizes=len(assumed()), runtime_s=round(time.time() - t0)), **rep)
    json.dump(rep, open(os.path.join(HERE, "cad_verification.json"), "w"), indent=1, default=float); print(json.dumps(rep["summary"], indent=1)); print({k: rep[k] for k in ("air_gap", "bent_blades", "mass_kg", "envelope")}); return rep
G_ = G
if __name__ == "__main__": main()
