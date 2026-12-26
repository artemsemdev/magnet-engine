"""Experiment 2: flow through one waste valve of the ram module, solved with OpenFOAM (simpleFoam, k-omega SST, slice of 5 degrees around the rod).   [SIM]
The ram model uses two assumptions about the valve: the pressure loss (handbook) and the closing force = pressure in the chamber x area of the disc. Both are checked here.
    python e2_valve.py DIR            writes the cases into DIR, solves them in Docker (image opencfd/openfoam-default:2512) and writes e2_valve.json
Lid: z = 0 to 8 mm. The disc hangs x mm below it. Water comes from below, goes around the disc, through the gap and up through the hole into open water."""
import concurrent.futures as cf, json, math, os, re, subprocess, sys
import gmsh, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
ROD, HOLE, DISC, T_DISC, LID, Q, RHO, G, ANG = 4., 31.5, 37.5, 6., 8., 3e-3, 1000., 9.81, math.radians(2.5)      # radii and heights in mm, flow of one valve in m³/s
OLD, NEW = (4., 37.5, 6., 8.), (6., 40., 22., 15.)                                               # rod, disc, thickness of the disc, lid. NEW: disc 80 x 12 with 10 mm of rubber, tube of 12 mm, lid of 15 mm
HEAD = "FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {};\n    object {};\n}}\n"

def mesh(x, RC, fine=1., edge=0., up=170., top=260., wide=170., hub=0., new=0):
    """Plane mesh (r, z). edge: radius of the rounded lower edge of the hole. hub: distance from the lid to the guide hub with its knob, which stand in the jet (0 = left out). new = 1: the valve we build, see NEW."""
    ROD, DISC, T_DISC, LID = NEW if new else OLD
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("v"); o = gmsh.model.occ; P = lambda r, z: o.addPoint(r, z, 0); L = o.addLine
    a = [P(ROD, -up), P(RC, -up), P(RC, 0)]; b = [P(HOLE, LID), P(wide, LID), P(wide, top), P(ROD, top)]; tag = {}
    def add(name, c): tag.setdefault(name, []).append(c); return c
    c = [add("inlet", L(a[0], a[1])), add("wall", L(a[1], a[2]))]
    if edge: e1, e2, m = P(HOLE + edge, 0), P(HOLE, edge), P(HOLE + edge, edge); c += [add("wall", L(a[2], e1)), add("wall", o.addCircleArc(e1, m, e2)), add("wall", L(e2, b[0]))]
    else: e = P(HOLE, 0); c += [add("wall", L(a[2], e)), add("wall", L(e, b[0]))]
    c += [add("wall", L(b[0], b[1])), add("outlet", L(b[1], b[2])), add("outlet", L(b[2], b[3]))]
    d = [P(ROD, -x), P(DISC, -x), P(DISC, -x - T_DISC), P(ROD, -x - T_DISC)]
    ax = [b[3]] + ([P(r, LID + hub + z) for r, z in ((ROD, 57), (18, 57), (18, 31), (17, 25), (17, 9), (9, 0), (ROD, 0))] if hub else []) + [d[0]]
    c += [add("rod", L(p, q)) for p, q in zip(ax, ax[1:])]
    c += [ add("disc", L(d[0], d[1])), add("disc", L(d[1], d[2])), add("disc", L(d[2], d[3])), add("rod", L(d[3], a[0]))]
    s = o.addPlaneSurface([o.addCurveLoop(c)]); o.synchronize(); F = gmsh.model.mesh.field; near = min(.5, x / 14) * fine
    f1 = F.add("Distance"); F.setNumbers(f1, "CurvesList", tag["disc"][:2] + tag["wall"][1:-1]); F.setNumber(f1, "Sampling", 400); f2 = F.add("Threshold"); F.setNumber(f2, "InField", f1)
    for k, v in dict(SizeMin=near, SizeMax=5. * fine, DistMin=max(.6 * x, 4.), DistMax=90.).items(): F.setNumber(f2, k, v)
    F.setAsBackgroundMesh(f2)
    for k, v in {"Mesh.MeshSizeExtendFromBoundary": 0, "Mesh.MeshSizeFromPoints": 0, "Mesh.Algorithm": 8, "Mesh.RecombineAll": 1, "Mesh.Smoothing": 8, "Mesh.RandomSeed": 1}.items(): gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(2); nt, xyz, _ = gmsh.model.mesh.getNodes(); xyz = dict(zip(map(int, nt), np.asarray(xyz).reshape(-1, 3)[:, :2])); idx, cells, side = {}, [], {}
    for et, _, en in zip(*gmsh.model.mesh.getElements(2, s)):
        k = {2: 3, 3: 4}[et]; cells += [[idx.setdefault(int(t), len(idx)) for t in q] for q in np.asarray(en).reshape(-1, k)]
    for name, cs in tag.items():
        for q in cs:
            for i, j in np.asarray(gmsh.model.mesh.getElements(1, q)[2][0]).reshape(-1, 2): side[frozenset((idx[int(i)], idx[int(j)]))] = name
    gmsh.finalize(); X = np.array([xyz[t] for t in idx]); ar = lambda q: sum(X[i][0] * X[j][1] - X[j][0] * X[i][1] for i, j in zip(q, q[1:] + q[:1]))
    return X, [q if ar(q) > 0 else q[::-1] for q in cells], side

def put(path, cls, body): os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(HEAD.format(cls, os.path.basename(path)) + body + "\n")
def case(d, X, cells, side, its):
    n = len(X); ed = {}
    for c, q in enumerate(cells):
        for a, b in zip(q, q[1:] + q[:1]): ed.setdefault(frozenset((a, b)), []).append((c, a, b))
    inner, outer = [], {p: [] for p in ("inlet", "outlet", "wall", "rod", "disc")}
    for k, v in ed.items():                                                                      # layer 0 lies at -2.5 degrees, layer 1 at +2.5 degrees. (r, z, turn) is left-handed: faces are written the other way round
        if len(v) == 2: (c, a, b), (e, _, _) = sorted(v); inner.append((c, e, (a, a + n, b + n, b)))
        else: c, a, b = v[0]; outer[side[k]].append((c, None, (a, a + n, b + n, b)))
    inner.sort(key=lambda f: f[:2]); faces = inner[:]; bd = []
    for p, fs in outer.items(): bd.append(f"{p}\n{{\n    type {'patch' if p in ('inlet', 'outlet') else 'wall'};\n    nFaces {len(fs)};\n    startFace {len(faces)};\n}}"); faces += sorted(fs, key=lambda f: f[0])
    for p, fs in (("back", [(c, None, tuple(q)) for c, q in enumerate(cells)]), ("front", [(c, None, tuple(i + n for i in q[::-1])) for c, q in enumerate(cells)])): bd.append(f"{p}\n{{\n    type wedge;\n    nFaces {len(fs)};\n    startFace {len(faces)};\n}}"); faces += fs
    m = d + "/constant/polyMesh/"; J = "\n".join
    put(m + "points", "vectorField", f"{2 * n}\n(\n" + J(f"({r / 1e3 * math.cos(s * ANG):.10g} {r / 1e3 * math.sin(s * ANG):.10g} {z / 1e3:.10g})" for s in (-1, 1) for r, z in X) + "\n)")
    put(m + "faces", "faceList", f"{len(faces)}\n(\n" + J(f"{len(f[2])}({' '.join(map(str, f[2]))})" for f in faces) + "\n)")
    put(m + "owner", "labelList", f"{len(faces)}\n(\n" + J(str(f[0]) for f in faces) + "\n)"); put(m + "neighbour", "labelList", f"{len(inner)}\n(\n" + J(str(f[1]) for f in inner) + "\n)")
    put(m + "boundary", "polyBoundaryMesh", f"{len(bd)}\n(\n" + J(bd) + "\n)")
    q = Q * 2 * ANG / (2 * math.pi); k, om = 1e-3, 40.; W = "wedge"
    def field(name, dim, inside, bc): put(f"{d}/0/{name}", "volVectorField" if name == "U" else "volScalarField", f"dimensions {dim};\ninternalField uniform {inside};\nboundaryField\n{{\n" + J(f"{p} {{ {v}; }}" for p, v in {**bc, "back": "type wedge", "front": "type wedge"}.items()) + "\n}")
    wall = lambda v: {p: v for p in ("wall", "rod", "disc")}
    field("U", "[0 1 -1 0 0 0 0]", "(0 0 0)", dict(inlet=f"type flowRateInletVelocity; volumetricFlowRate constant {q:.8g}; value uniform (0 0 0)", outlet="type pressureInletOutletVelocity; value uniform (0 0 0)", **wall("type noSlip")))
    field("p", "[0 2 -2 0 0 0 0]", "0", dict(inlet="type zeroGradient", outlet="type totalPressure; p0 uniform 0; value uniform 0", **wall("type zeroGradient")))
    field("k", "[0 2 -2 0 0 0 0]", k, dict(inlet=f"type fixedValue; value uniform {k}", outlet=f"type inletOutlet; inletValue uniform {k}; value uniform {k}", **wall(f"type kqRWallFunction; value uniform {k}")))
    field("omega", "[0 0 -1 0 0 0 0]", om, dict(inlet=f"type fixedValue; value uniform {om}", outlet=f"type inletOutlet; inletValue uniform {om}; value uniform {om}", **wall(f"type omegaWallFunction; value uniform {om}")))
    field("nut", "[0 2 -1 0 0 0 0]", "0", dict(inlet="type calculated; value uniform 0", outlet="type calculated; value uniform 0", **wall("type nutkWallFunction; value uniform 0")))
    put(d + "/constant/transportProperties", "dictionary", "transportModel Newtonian;\nnu 1.0e-6;"); put(d + "/constant/turbulenceProperties", "dictionary", "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }")
    put(d + "/system/controlDict", "dictionary", f"""application simpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {its}; deltaT 1; writeControl timeStep; writeInterval {its}; writeFormat ascii; writePrecision 8; runTimeModifiable no;
functions
{{
    force {{ type forces; libs (forces); patches (disc); rho rhoInf; rhoInf 1000; CofR (0 0 0); writeControl timeStep; writeInterval 5; log no; }}
    chamber {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation areaAverage; fields (p); writeFields no; writeControl timeStep; writeInterval 5; log no; }}
}}""")
    put(d + "/system/fvSchemes", "dictionary", "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }\ndivSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss limitedLinear 1; div(phi,omega) bounded Gauss limitedLinear 1; div((nuEff*dev2(T(grad(U))))) Gauss linear; }\nlaplacianSchemes { default Gauss linear limited corrected 0.5; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default limited corrected 0.5; }\nwallDist { method meshWave; }")
    put(d + "/system/fvSolution", "dictionary", "solvers\n{\n    p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol 0.05; }\n    \"(U|k|omega)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; }\n}\nSIMPLE { nNonOrthogonalCorrectors 1; consistent yes; }\nrelaxationFactors { equations { U 0.8; k 0.7; omega 0.7; } }")

def handbook(x): return 1.55 + .155 * (2 * HOLE / x) ** 2                                     # Idelchik, used in ram_model.py: loss as a multiple of the speed head in the hole
def solve(job):
    name, x, RC, kw, its = job; d = os.path.join(OUT, name)
    r = subprocess.run(["docker", "run", "--rm", "--cpus", "1", "-v", f"{d}:/case", "-w", "/case", "opencfd/openfoam-default:2512", "bash", "-c", "source /usr/lib/openfoam/openfoam2512/etc/bashrc >/dev/null 2>&1; cd /case; simpleFoam > log 2>&1; tail -2 log"], capture_output=True, text=True)
    num = lambda f: np.array([[float(v) for v in re.sub("[()]", " ", l).split()] for l in open(f) if not l.startswith("#")]); import glob
    fo = num(glob.glob(d + "/postProcessing/force/0/force.dat")[0]); ch = num(glob.glob(d + "/postProcessing/chamber/0/surfaceFieldValue.dat")[0]); half = len(ch) // 2
    turn = 2 * math.pi / (2 * ANG); F = fo[half:, 3] * turn; dp = ch[half:, 1] * RHO; vh = Q / (math.pi * (HOLE / 1e3) ** 2); vc = Q / (math.pi * (RC / 1e3) ** 2); kz = (dp + .5 * RHO * vc ** 2) / (.5 * RHO * vh ** 2)
    Av = math.pi * ((NEW if kw.get("new") else OLD)[1] / 1e3) ** 2
    return dict(name=name, opening_mm=x, chamber_radius_mm=RC, **kw, chamber_pressure_m=round(float(dp.mean() / RHO / G), 4), swing_pct=round(float(100 * dp.std() / dp.mean()), 1), loss_simulated=round(float(kz.mean()), 2), loss_handbook=round(handbook(x), 2), closing_force_n=round(float(F.mean()), 2), force_share=round(float(F.mean() / (dp.mean() * Av)), 3), end=r.stdout.strip()[-60:])
if __name__ == "__main__":
    OUT = os.path.abspath(sys.argv[1]); only = sys.argv[2:]; jobs = []
    for name, x, RC, kw, its in [("x25", 25., 47., {}, 1500), ("x25_fine", 25., 47., dict(fine=.7), 2000), ("x15", 15., 47., {}, 1500), ("x8", 8., 47., {}, 1500), ("x4", 4., 47., {}, 1500), ("x2", 2., 47., {}, 1500), ("x25_wide", 25., 59., {}, 1500), ("x25_round", 25., 47., dict(edge=5.), 1500), ("x15_round", 15., 47., dict(edge=5.), 1500),
                                  ("R65_x20", 20., 65., {}, 1000), ("R65_x15", 15., 65., {}, 1000), ("R65_x11", 11., 65., {}, 1000), ("R65_x8", 8., 65., {}, 1000), ("R65_x5", 5., 65., {}, 1000), ("R65_x15_round", 15., 65., dict(edge=5.), 1000), ("R65_x15_hub40", 15., 65., dict(hub=40.), 1000), ("R65_x15_hub25", 15., 65., dict(hub=25.), 1000)] + [(f"N80_x{x:g}", x, 59.4, dict(new=1), 1000) for x in (2., 4., 6., 8., 11., 15., 20.)]:      # 59.4: a quarter of the area of the chamber for every valve
        if only and name not in only: continue
        X, c, s = mesh(x, RC, **kw); case(os.path.join(OUT, name), X, c, s, its); jobs.append((name, x, RC, kw, its)); print(name, len(c), "cells", flush=True)
    with cf.ThreadPoolExecutor(7) as ex: res = list(ex.map(solve, jobs))
    for r in res: print(r)
    p = H + "/e2_valve.json"; old = json.load(open(p))["results"] if os.path.exists(p) else []; new = {r["name"]: r for r in old + res}      # a run of only some cases replaces only these
    json.dump(dict(evidence="[SIM]", flow_of_one_valve_l_s=1e3 * Q, results=list(new.values())), open(p, "w"), indent=1)
