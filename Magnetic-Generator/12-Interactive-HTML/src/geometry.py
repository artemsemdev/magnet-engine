"""3D parts of the magnet generator for the viewer: meshes and placement from 07-CAD/parts_manifest.json.
Shown: the core and the water drive.
Output: dict(parts, blob, ...). Units mm, z = shaft axis, z = 0 at the stator mid plane."""
import json, math, os, re
import numpy as np
from collect import path, need, fail

# ---------------------------------------------------------------- mesh encoding: split at sharp edges, quantize
def encode(V, F, blob, crease=32.0):
    V = np.asarray(V, float); F = np.asarray(F, np.int64); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a); area = np.linalg.norm(n, axis=1); ok = area > 1e-9; F, n, area = F[ok], n[ok], area[ok]
    if not len(F): fail("empty mesh")
    fn = n / area[:, None]; cv = F.ravel(); cf = np.repeat(np.arange(len(F)), 3); o = np.argsort(cv, kind="stable"); sv = cv[o]; start = np.r_[0, np.flatnonzero(np.diff(sv)) + 1]; cnt = np.diff(np.r_[start, len(sv)])
    N = np.zeros((len(cv), 3)); cosc = math.cos(math.radians(crease))
    for k in np.unique(cnt):                                                     # vertices grouped by the number of touching faces
        s = start[cnt == k]; idx = o[s[:, None] + np.arange(k)]; f = cf[idx]     # (vertex, k) corner ids and faces
        for lo in range(0, len(s), max(1, 400000 // (k * k))):
            q = slice(lo, lo + max(1, 400000 // (k * k))); u = fn[f[q]]; m = np.einsum("vic,vjc->vij", u, u) > cosc; N[idx[q]] = np.einsum("vij,vjc->vic", m, u * area[f[q]][..., None])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); lo, hi = V[F].reshape(-1, 3).min(0), V[F].reshape(-1, 3).max(0); sc = np.maximum((hi - lo) / 65535, 1e-9)
    p = np.round((V[cv] - lo) / sc).astype(np.uint16); q = np.round(N * 127).astype(np.int8); key = np.concatenate([p.astype(np.int64), q.astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    I = inv.astype(np.uint16 if len(first) < 65536 else np.uint32)
    def put(x):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(x.tobytes()); return off
    return dict(p=put(p[first]), n=put(q[first]), i=put(I), nv=int(len(first)), ni=int(len(I)), wide=bool(I.dtype == np.uint32), lo=[round(float(x), 4) for x in lo], sc=[float(f"{x:.8g}") for x in sc], tris=int(len(F)))

def coil_shape(P):
    """Hole polygon and leg width of one coil, from the frozen parameters. Returns (outer, inner, mid line) as point lists in the coil frame (radial = x)."""
    import manifold3d as m3
    s, m, d = P["stator"], P["magnets"], P["derived"]["coil"]; r0, r1 = m["center_radius"] - s["coil_hole_radial"] / 2, m["center_radius"] + s["coil_hole_radial"] / 2; w0, w1 = d["hole_width_inner_end"], d["hole_width_outer_end"]
    hole = m3.CrossSection([[(r0, -w0 / 2), (r1, -w1 / 2), (r1, w1 / 2), (r0, w0 / 2)]]); lg = d["leg_width"]
    off = lambda x: hole.offset(x, m3.JoinType.Round, 2.0, 48)
    return hole, off(lg), np.array(off(lg / 2).to_polygons()[0]), lg

# ---------------------------------------------------------------- CAD manifest
Z2Y = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])          # z-up to the y-up frame of the viewer
NOT_SHOWN = ("electronics",)      # the connection box is in the view of the system
def kind(p, mod, rot):
    """Display category from the manifest category, module and id."""
    c, i = p["category"], p["id"]
    if c in ("magnet", "coil"): return c
    if i == "shaft": return "shaft"
    if re.match(r"(bearing(_sleeve)?|wave_washer)$", i): return "bearing"
    if mod == "stator": return "stator"
    if mod == "rotor": return "fastener" if c == "fastener" else "rotor"
    if mod == "core": return "shaft" if rot else "housing"
    if re.search(r"casing|window|foot", i): return "housing"
    return ("fastener" if rot else "housing") if c == "fastener" else "drive"
def build(P):
    import trimesh
    man = json.load(open(need("07-CAD/parts_manifest.json"))); blob = bytearray(); parts = []; W = P["stator"]["winding_variants"]["anker60"]; w = P["derived"]["windings"]["anker60"]
    if man["meta"]["revision"] != P["meta"]["revision"]: fail(f"CAD revision {man['meta']['revision']} does not match design revision {P['meta']['revision']}")
    for p in man["parts"]:
        inst = [i for i in p["instances"] if i.get("config", p["config"]) in ("core", "hydro") and i.get("parent", p["module"]) not in NOT_SHOWN]
        if not inst: continue
        f = path("07-CAD/" + p["mesh"])
        if not os.path.exists(f): fail(f"mesh {p['mesh']} of part {p['id']} is missing")
        t = trimesh.load_mesh(f, process=True); mesh = encode(t.vertices, t.faces, blob); groups = {}
        for i in inst: groups.setdefault((i.get("parent", p["module"]), bool(i["rotating"])), []).append(i)
        for (mod, rot), g in groups.items():
            k = kind(p, mod, rot); q = dict(id=p["id"] if len(groups) == 1 else f"{p['id']}--{mod}" + ("-r" if rot else ""), base=p["id"], name=p["name"], category=k, drive=mod == "hydro", spin=rot, material=p["material"], purpose=p["purpose"], size=" x ".join(f"{x:g}" for x in p["bbox_mm"]) + " mm", mass_g=p["mass_g"], qty=len(g), mesh=mesh, printed=bool(p.get("print")), inst=[])
            for i in g:
                o = dict(m=[round(float(x), 5) for x in np.array(i["transform"], float).T.ravel()], ex=[round(float(x), 2) for x in i["explode"]])
                if k == "magnet": o["pole"] = 1 if i["magnetization"] == "+z" else -1
                if k == "coil": o["phase"] = i["phase"]
                q["inst"].append(o)
            m = P["magnets"]
            if k == "magnet": q["specs"] = {"Grade": m["grade"], "Highest temperature": f"{m['max_temp_C']} °C", "Article": m["article"]}; q["size"] = f"D {m['diameter']:g} x {m['thickness']:g} mm"
            if k == "coil": q["name"] = "Stator coil"; q["specs"] = {"Winding": f"{W['turns']} turns of {W['strands']} strands", "Bare wire": f"{P['stator']['wire_d_bare']} mm", "Wire for all coils": f"{w['wire_total_with_leads_m']:g} m, {w['mass_copper_kg']:g} kg of copper", "Connection": P["stator"]["connection"]}
            parts.append(q)
    n = lambda c: sum(p["qty"] for p in parts if p["category"] == c)
    if n("magnet") != P["magnets"]["count_total"] or n("coil") != P["stator"]["coils"]: fail("the CAD manifest does not contain the magnet and coil count of design_params.json")
    D = np.array(man["configs"]["hydro"]["display_transform"], float); co = next(p for p in parts if p["category"] == "coil"); hole, outer, mid, lg = coil_shape(P); z = co["mesh"]; H = z["sc"][2] * 65535
    return dict(parts=parts, blob=bytes(blob), m=[round(float(x), 6) for x in (Z2Y @ D).T.ravel()], cut={k: [round(float(x), 6) for x in v] for k, v in dict(x=D[0, :3], z=np.array([0, 0, 1.])).items()}, coil_path=[[round(float(x), 3) for x in p] for p in mid], coil_top=H / 2, coil_mid=z["lo"][2] + H / 2, sense=-1)       # sense -1: the jets turn the shaft clockwise seen from above
if __name__ == "__main__":
    g = build(json.load(open(path("03-Engineering/design_params.json")))); print(len(g["parts"]), "parts", sum(p["mesh"]["tris"] * p["qty"] for p in g["parts"]), "triangles drawn", len(g["blob"]), "bytes"); print([(p["id"], p["category"], p["qty"], p["drive"]) for p in g["parts"]])
