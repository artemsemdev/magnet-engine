"""Prepare everything Blender needs from the CAD and the simulations (run with the project .venv, not with Blender).

Output in 08-Blender/data: meshes.npz (welded part meshes), section.npz (real quarter cut with closed faces), scene.json (instances, field, time series).
No geometry is invented here: parts come from 07-CAD, field values from 04-Calculations/afpm_core.py, time series from 05-Simulations."""
import json, os, sys, math, time; sys.dont_write_bytecode = True
import numpy as np, trimesh, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, "data"); os.makedirs(OUT, exist_ok=True)
for d in ("04-Calculations", "05-Simulations", "07-CAD"): sys.path.insert(0, os.path.join(ROOT, d))
MAN = json.load(open(os.path.join(ROOT, "07-CAD/parts_manifest.json"))); PAR = json.load(open(os.path.join(ROOT, "03-Engineering/design_params.json")))
WIND = PAR["stator"]["winding_variants"][PAR["stator"]["main_winding"]]; J = lambda f: json.load(open(os.path.join(ROOT, "05-Simulations", f)))
NOCUT = {"shaft"}                                                         # drawn whole in sections, as usual in engineering drawings; fasteners too

def load(pid):
    m = trimesh.load(os.path.join(ROOT, "07-CAD/meshes", pid + ".stl"), process=True); m.merge_vertices(); return m

def winding():
    """The turns of one coil inside the CAD envelope of the coil, 6 columns x 4 rows. Each turn is drawn as one round bundle of its strands."""
    import cadquery as cq
    from parts_core import coil_shape
    C = PAR["derived"]["coil"]; lw, h, turns = C["leg_width"], C["axial_height"], WIND["turns"]; nc, nr = 6, 4; assert nc * nr == turns, "change the layout of the coil"
    r = min(lw / nc, h / nr) / 2 * .96; V, F, S = [], [], []; n0 = 0; nk = 96; ns = 8
    places = [(c, q) for c in range(nc) for q in range(nr)][:turns]
    for c, q in places:
        w = coil_shape(lw * (c + .5) / nc).val(); w = w if isinstance(w, cq.Wire) else w.wires().vals()[0]; p = np.array([w.positionAt(u).toTuple()[:2] for u in np.linspace(0, 1, nk, endpoint=False)])
        a = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if a > 0 else p[::-1]
        t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.stack([t[:, 1], -t[:, 0]], 1); z = h * (q + .5) / nr; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = s / (s[-1] + np.linalg.norm(p[0] - p[-1]))
        for j in range(ns):
            b = 2 * math.pi * j / ns; V.append(np.c_[p + nrm * r * math.cos(b), np.full(nk, z + r * math.sin(b))]); S.append(s)
        i = np.arange(nk)
        for j in range(ns):
            j2 = (j + 1) % ns; i2 = (i + 1) % nk; F.append(np.stack([n0 + j * nk + i, n0 + j * nk + i2, n0 + j2 * nk + i2, n0 + j2 * nk + i], 1))
        n0 += nk * ns
    return np.concatenate(V), np.concatenate(F), np.concatenate(S)

def section(meshes, inst):
    """Remove the quarter x > 0, y < 0 from every part that crosses it. Cut faces are closed and marked."""
    out = {}; rows = []; tool = m3.Manifold.cube([400, 400, 800]).translate([0, -400, -400]); bad = []
    for k in inst:
        if k["part"] in NOCUT or k["category"] == "fastener": continue
        m = meshes[k["part"]]; T = np.array(k["matrix"]); v = m.vertices @ T[:3, :3].T + T[:3, 3]
        if v[:, 0].max() <= 1e-6 or v[:, 1].min() >= -1e-6: continue
        b = m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=m.faces.astype(np.uint32)))
        if b.is_empty() or b.status() != m3.Error.NoError: bad.append(k["name"]); continue
        c = (b - tool).to_mesh(); vv = np.array(c.vert_properties)[:, :3]; f = np.array(c.tri_verts)
        if len(f) == 0: rows.append(dict(name=k["name"], gone=True)); continue
        tri = vv[f]; on = lambda ax: np.all(np.abs(tri[:, :, ax]) < 2e-3, axis=1); q = on(0) & (tri[:, :, 1].mean(1) < 0) | on(1) & (tri[:, :, 0].mean(1) > 0)
        out[k["name"] + "|v"], out[k["name"] + "|f"], out[k["name"] + "|c"] = vv, f, q; rows.append(dict(name=k["name"], gone=False, cap_faces=int(q.sum())))
    return out, rows, bad

def field():
    """Bz in the stator mid plane in the rotor frame, and field lines around one pole pair. [CALC]"""
    import afpm_core as A, inspect
    src = inspect.getsource(A.Geom); g = None
    import em_sim as E
    for n in ("G", "g", "GEOM"): g = g or getattr(E, n, None)
    assert isinstance(g, A.Geom), "geometry object not found in em_sim"
    zm = g.mag_h + g.gap_mm / 2; r = np.linspace(46, 112, 34); th = np.linspace(0, 2 * math.pi / 8, 48, endpoint=False); R, TH = np.meshgrid(r, th, indexing="ij")
    B = A.b_field(g, np.stack([R * np.cos(TH), R * np.sin(TH), np.full_like(R, zm)], -1).reshape(-1, 3))[:, 2].reshape(R.shape)
    # sign: magnet 1 of the lower rotor has N toward the stator (+z), so Bz > 0 at angle 0
    B = B * np.sign(B[17, 0]); return dict(r=r.tolist(), th=th.tolist(), Bz=B.round(5).tolist(), peak=float(np.abs(B).max())), g

def series():
    """Start and loss of the load with the functions of system_sim.py, currents with em_sim.py. Working point: 100 W, stream_map.json. [SIM]"""
    import system_sim as Y, em_sim as E
    SM, SS, EM = J("stream_map.json"), J("system_sim.json"), J("em_sim.json"); op = SM["operating"][-1]; b = SS["load_table"][-1]; dy = SS["dynamics"]; assert op["dc_w"] == round(b["p_dc"]) == 100
    Y.use_winding(PAR["stator"]["main_winding"]); w0 = float(Y.W(op["rpm"])); wf = float(Y.W(PAR["hydro"]["runaway_rpm"] * math.sqrt(SM["net_head_m"] / PAR["hydro"]["net_head_m"]))); water = lambda t, x: b["p_shaft"] / w0 * (1 - x / wf) / (1 - w0 / wf); hold = Y.torque_of(lambda v: 1e3 if v > b["v_dc"] else 0.)       # same model as dynamics() there
    t, r = Y.sim(4, water, lambda t, x: hold(x), dt=.005); start = dict(t=t.tolist(), rpm=r.tolist(), to_95pct_s=float(t[np.argmax(r > .95 * dy["start"]["working_rpm"])]))
    OFF, ON, END = 4., 13., 20.; on = lambda t: not OFF <= t < ON; wk = float(Y.W(dy["start"]["working_rpm"])); t, r = Y.sim(END, water, lambda t, x: hold(x) if on(t) else 0., w0=wk); v = [min(float(Y.v_oc(q, 25.)), b["v_dc"]) if on(u) else float(Y.v_oc(q, 25.)) for u, q in zip(t, r)]
    load = dict(t=t.tolist(), rpm=r.tolist(), v_dc=v, off_s=OFF, on_s=ON, end_s=END, rpm_1s=float(r[np.searchsorted(t, OFF + 1)]), rpm_5s=float(r[np.searchsorted(t, OFF + 5)]))
    for n, a, c in (("start, s to 95 %", start["to_95pct_s"], dy["start"]["seconds_to_95pct_of_working_speed"]), ("rpm 1 s after loss of load", load["rpm_1s"], dy["load_lost_water_on"]["rpm_after_1s"]), ("rpm 5 s after loss of load", load["rpm_5s"], dy["load_lost_water_on"]["rpm_after_5s"])): print(f"{n}: {a:.2f}, system_sim.json {c:.2f}"); assert abs(a - c) < .02 * c, n
    q = EM["rect_100W"]; L = EM["inductance"]["L_sync_phase_uH"] * 1e-6 * (WIND["turns"] / EM["inductance_is_for_turns"]) ** 2; th, em, i, idc, td = E.rectifier(q["rpm"], q["V_bus"], L, E.m.R(60), revs=1.0, steps=1200); n1 = len(th) // 8; k = slice(-n1, None, 2); rms = float(np.sqrt((i[n1:] ** 2).mean(0)).mean()); print(f"phase current: {rms:.2f} A rms, em_sim.json {q['I_phase_rms']:.2f}"); assert abs(rms - q["I_phase_rms"]) < .02 * rms
    waves = dict(E=em[k].round(5).tolist(), I=i[k].round(5).tolist(), T=td[k].round(5).tolist(), th=(np.arange(0, n1, 2) * 2 * np.pi / n1).round(6).tolist())                                       # last of the 8 electrical periods in one turn: steady state; th: ELECTRICAL angle = 8 x rotor angle
    point = dict(rpm=op["rpm"], volts=op["volts"], amps=op["amps"], dc_w=op["dc_w"], shaft_w=op["shaft_w"], torque_Nm=op["shaft_w"] / w0, water_l_s=op["water_l_s"], static_drop_m=SM["static_drop_m"], turns=WIND["turns"], strands=WIND["strands"], input_max_V=PAR["limits"]["main_winding_input_absolute_max_V"])
    return dict(start=start, load=load, point=point), waves

def main():
    t0 = time.time(); inst = []; meshes = {}
    for p in MAN["parts"]:
        for i in p["instances"]:
            if i["config"] not in ("core", "hydro"): continue
            if p["id"] not in meshes: meshes[p["id"]] = load(p["id"])
            inst.append(dict(name=i["name"], part=p["id"], title=p["name"], category=p["category"], material=p["material"], purpose=p["purpose"], mass_g=p["mass_g"], module=i.get("module", p["module"]) if p["module"] == "multi" or "module" in i else i["parent"], config=i["config"], rotating=i["rotating"], step=i["step"], explode=i["explode"], matrix=i["transform"], polarity=i.get("polarity"), phase=i.get("phase")))
    for i in inst:                                                 # exploded view: the runner stands clear of the casing, feet and their screws stay at the casing
        if i["module"] == "hydro" and i["rotating"]: i["explode"] = [*i["explode"][:2], i["explode"][2] - 235]
        elif i["part"] == "foot": i["explode"] = [*i["explode"][:2], -195]
    wt = {k: bool(m.is_watertight) for k, m in meshes.items()}; print("parts", len(meshes), "instances", len(inst), "not watertight:", [k for k, v in wt.items() if not v])
    np.savez_compressed(os.path.join(OUT, "meshes.npz"), **{f"{k}|v": m.vertices.astype(np.float32) for k, m in meshes.items()}, **{f"{k}|f": m.faces.astype(np.int32) for k, m in meshes.items()})
    v, f, s = winding(); np.savez_compressed(os.path.join(OUT, "winding.npz"), v=v.astype(np.float32), f=f.astype(np.int32), s=s.astype(np.float32)); print("winding quads", len(f), "extent", np.ptp(v, axis=0).round(2))
    out, rows, bad = section(meshes, inst); np.savez_compressed(os.path.join(OUT, "section.npz"), **out); print("section parts", len(rows), "removed whole", sum(r["gone"] for r in rows), "failed", bad)
    fld, g = field(); print("Bz peak in the mid plane %.3f T (design value %.3f T)" % (fld["peak"], PAR["derived"]["B_midgap_peak_T"])); ser, waves = series()
    json.dump(dict(instances=inst, section=rows, field=fld, series=ser, waves=waves, sequence=MAN["assembly_sequence"], watertight=wt), open(os.path.join(OUT, "scene.json"), "w")); print("%.0f s" % (time.time() - t0))
if __name__ == "__main__": main()
