"""3D parts of the wind generator for the viewer: meshes and positions from cad/parts_manifest.json.
Rotor parts and coils are given in the frame of the shaft (z = shaft axis, into the wind), all others in the CAD frame (z up). Units mm."""
import math, os
import numpy as np
from collect import fail, need, path


def encode(V, F, blob, crease=32.0):
    """Split at sharp edges, 16 bit positions, 8 bit normals. Returns where the mesh lies in the blob."""
    V = np.asarray(V, float); F = np.asarray(F, np.int64); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(b - a, c - a); area = np.linalg.norm(n, axis=1); ok = area > 1e-9; F, n, area = F[ok], n[ok], area[ok]
    if not len(F): fail("empty mesh")
    fn = n / area[:, None]; cv = F.ravel(); cf = np.repeat(np.arange(len(F)), 3); o = np.argsort(cv, kind="stable"); sv = cv[o]
    start = np.r_[0, np.flatnonzero(np.diff(sv)) + 1]; cnt = np.diff(np.r_[start, len(sv)]); N = np.zeros((len(cv), 3)); cosc = math.cos(math.radians(crease))
    for k in np.unique(cnt):                                            # corners grouped by the number of faces around the point
        s = start[cnt == k]; idx = o[s[:, None] + np.arange(k)]; f = cf[idx]; step = max(1, 400000 // (k * k))
        for lo in range(0, len(s), step):
            q = slice(lo, lo + step); u = fn[f[q]]; m = np.einsum("vic,vjc->vij", u, u) > cosc
            N[idx[q]] = np.einsum("vij,vjc->vic", m, u * area[f[q]][..., None])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); lo, hi = V[F].reshape(-1, 3).min(0), V[F].reshape(-1, 3).max(0); sc = np.maximum((hi - lo) / 65535, 1e-9)
    p = np.round((V[cv] - lo) / sc).astype(np.uint16); q = np.round(N * 127).astype(np.int8); key = np.concatenate([p.astype(np.int64), q.astype(np.int64)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); I = inv.ravel().astype(np.uint16 if len(first) < 65536 else np.uint32)
    def put(x):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(x.tobytes()); return off
    return dict(p=put(p[first]), n=put(q[first]), i=put(I), nv=len(first), ni=len(I), wide=I.dtype == np.uint32, lo=[round(float(x), 4) for x in lo], sc=[float(f"{x:.8g}") for x in sc])


def coil_path(P):
    """Middle line of the copper of one coil, in the frame of the coil (x = radial)."""
    import manifold3d as m3, trimesh
    t = trimesh.load_mesh(path("cad/meshes/coil.stl"), process=True); z = float(t.bounds[:, 2].mean())
    loops = sorted((d[:, :2] for d in t.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete), key=lambda d: np.ptp(d[:, 0]))
    hole = m3.CrossSection([loops[0][:-1] if np.cross(np.r_[loops[0][1] - loops[0][0], 0], np.r_[loops[0][2] - loops[0][1], 0])[2] > 0 else loops[0][:-1][::-1]])
    return np.array(hole.offset(P["generator"]["coil_leg_width"] / 2, m3.JoinType.Round, 2.0, 48).to_polygons()[0]), t.bounds


# what a part belongs to in the views of the page
KIND = [("blade", r"blade_segment"), ("spar", r"spar_|root_stud|blade_socket|anchor_block|blade_pin"), ("hubplate", r"blade_plate|plate_sleeve"), ("magnet", r"magnet$"), ("coil", r"coil$"), ("disc", r"rotor_disc|disc_sleeve"), ("holder", r"magnet_holder|jack_plate"),
        ("stator", r"stator_(carrier|resin|sleeve)"), ("cover", r"generator_cover|hub_dome|yaw_hood"), ("hub", r"wheel_hub|stub_axle|hub_stud"), ("mount", r"stator_(plate|tube|stud)")]


def build(D):
    import re, trimesh
    man, P = D["man"], D["P"]; mo = man["motion"]; blob = bytearray(); parts = []
    a = np.array(mo["rotor"]["axis"], float); a /= np.linalg.norm(a); X = np.array([-a[2], 0, a[0]]); S = np.eye(4); S[:3, 0], S[:3, 1], S[:3, 2], S[:3, 3] = X, np.cross(a, X), a, mo["rotor"]["point"]; inv = np.linalg.inv(S)
    for p in man["parts"]:
        if not p["instances"]: continue
        t = trimesh.load_mesh(need("cad/" + p["mesh"], "cad/build_cad.py"), process=True); mesh = encode(t.vertices, t.faces, blob); groups = {}
        kind = next((k for k, r in KIND if re.match(r, p["id"])), "fastener" if p["category"] == "fastener" else "other")
        for i in p["instances"]: groups.setdefault("shaft" if kind == "coil" else i["group"], []).append(i)
        for g, L in groups.items():
            if g not in ("rotor", "shaft", "head", "tail", "mast"): fail(f"cad/parts_manifest.json: unknown group {g} of {p['id']}")
            q = dict(id=p["id"], group=g, kind=kind, name=p["name"], material=p["material"], purpose=p["purpose"], size=" x ".join(f"{x:.0f}" if x >= 10 else f"{x:g}" for x in p["size_mm"]) + " mm", mass_g=p["mass_g"], qty=len(L), printed=p["category"] == "printed", mesh=mesh, inst=[])
            for i in L:
                m, e = np.array(i["transform"], float), np.array(i["explode"], float)
                if g in ("rotor", "shaft"): m, e = inv @ m, inv[:3, :3] @ e
                o = dict(m=[round(float(x), 5) for x in m.T.ravel()], ex=[round(float(x), 1) for x in e])
                if kind == "magnet": o["pole"] = 1 if i["polarity"] == "N" else -1       # the pole that looks at the coils; the local z axis of every magnet points there
                if kind == "coil": o["phase"] = i["phase"]
                if "blade" in i: o["blade"] = i["blade"]
                q["inst"].append(o)
            parts.append(q)
    line, bounds = coil_path(P); poles = P["generator"]["magnets_total"] // 2
    mag = next(p for p in parts if p["kind"] == "magnet"); up = {int(np.sign(o["m"][10])) for o in mag["inst"]}
    if up != {1, -1}: fail("the magnets of the two discs do not look at each other in cad/parts_manifest.json")
    tail = mo["tail"]
    return dict(parts=parts, blob=bytes(blob), shaft=[round(float(x), 6) for x in S.T.ravel()], tail=dict(point=tail["point"], axis=tail["axis"], end=tail["end_deg"]), poles=poles, sense=-1, coil_path=[[round(float(x), 2) for x in q] for q in line],
                coil_z=[round(float(x), 3) for x in bounds[:, 2]], steps=max(i["step"] for p in man["parts"] for i in p["instances"]))


if __name__ == "__main__":
    import collect, gzip
    g = build(collect.project()); print(len(g["parts"]), "entries,", len(g["blob"]), "bytes, packed", len(gzip.compress(g["blob"], 9))); print({p["id"]: (p["group"], p["kind"]) for p in g["parts"]})
