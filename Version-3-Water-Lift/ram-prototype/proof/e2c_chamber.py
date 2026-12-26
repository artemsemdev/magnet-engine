"""Experiment 2c: the whole valve chamber in 3D, with the sloping drive pipe and four open valves (OpenFOAM, simpleFoam, half model).   [SIM]
Questions: how much pressure do chamber and valves take together, and does the jet from the pipe push the front and the rear discs with different force?
    python e2c_chamber.py DIR [cores]      needs Docker and the image opencfd/openfoam-default:2512; about 10 min. Writes e2c_chamber.json"""
import glob, json, math, os, re, subprocess, sys
import gmsh, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H)
from e2_valve import put, HEAD
RC, DEEP, PIPE, SLOPE, PITCH, HOLE, DISC, GAP, T, LID, ZP, LP, BEVEL = 118.8, 350., 48.4, 22., 66., 31.5, 40., 15., 22., 15., -250., 350., 30.      # mm, z = 0 at the lower face of the lid. ZP: height of the pipe axis where it meets the wall of the chamber. BEVEL: at the bottom
LOSS = {r["name"]: r["loss_simulated"] for r in json.load(open(H + "/e2_valve.json"))["results"]}.get("N80_x15", 5.28)      # one valve alone
Q, G = 12e-3, 9.81                                                                          # m³/s through all four valves
def build(path, fine=1.):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); o = gmsh.model.occ; c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    ch = o.fuse([(3, o.addCylinder(0, 0, -DEEP + BEVEL, 0, 0, DEEP - BEVEL, RC))], [(3, o.addCone(0, 0, -DEEP, 0, 0, BEVEL, RC - BEVEL, RC))])[0][0][1]; L = LP + 40; tip = (-RC + 40 * c, 0, ZP - 40 * s); pipe = o.addCylinder(tip[0] - L * c, 0, tip[2] + L * s, L * c, 0, -L * s, PIPE); up = o.addCylinder(0, 0, LID, 0, 0, 260, 230); add = [(3, pipe), (3, up)]; cut = []
    for a in (45, 135): x, y = PITCH * math.cos(math.radians(a)), PITCH * math.sin(math.radians(a)); add.append((3, o.addCylinder(x, y, -.01, 0, 0, LID + .02, HOLE))); cut.append((3, o.addCylinder(x, y, -GAP - T, 0, 0, T, DISC)))
    cut.append((3, o.addBox(-900, -500, -500, 1800, 500, 1200))); v, _ = o.fuse([(3, ch)], add); v, _ = o.cut(v, cut); o.synchronize(); assert len(v) == 1, v; tag = {k: [] for k in ("inlet", "outlet", "sym", "front", "rear", "wall")}; discs = []
    for _, f in gmsh.model.getEntities(2):
        b = gmsh.model.getBoundingBox(2, f); m = o.getCenterOfMass(2, f); n = "wall"
        if b[4] < 1e-3: n = "sym"
        elif abs(b[2] - (LID + 260)) < .1 or b[3] - b[0] > 400 and b[5] - b[2] > 200: n = "outlet"
        elif -GAP - T - .1 < b[2] and b[5] < -GAP + .1 and b[3] - b[0] < 85: n = "rear" if m[0] > 0 else "front"; discs.append(f)      # the pipe comes from -x: front disc = next to the pipe
        elif b[0] < tip[0] - L * c - 1e-3 + 1. and b[3] < tip[0] - L * c + 2 * PIPE * s + 1.: n = "inlet"
        tag[n].append(f)
    print({k: len(v_) for k, v_ in tag.items()}); [gmsh.model.addPhysicalGroup(2, f, name=n) for n, f in tag.items()]; gmsh.model.addPhysicalGroup(3, [v[0][1]], name="water")
    F = gmsh.model.mesh.field; edges = [abs(c_) for _, c_ in gmsh.model.getEntities(1) if (lambda b: -GAP - T - 1 < b[2] and b[5] < LID + 1 and b[3] - b[0] < 80)(gmsh.model.getBoundingBox(1, c_))]
    def near(kind, ids, a, b, d0, d1): f = F.add("Distance"); F.setNumbers(f, kind, ids); F.setNumber(f, "Sampling", 100); g = F.add("Threshold"); F.setNumber(g, "InField", f); [F.setNumber(g, k, v_) for k, v_ in dict(SizeMin=a * fine, SizeMax=b * fine, DistMin=d0, DistMax=d1).items()]; return g
    m = F.add("Min"); F.setNumbers(m, "FieldsList", [near("CurvesList", edges, 1.7, 13., 4., 90.), near("SurfacesList", discs, 2.4, 13., 14., 100.)]); F.setAsBackgroundMesh(m)
    for k, v_ in {"Mesh.MeshSizeExtendFromBoundary": 0, "Mesh.MeshSizeFromPoints": 0, "Mesh.Algorithm3D": 10, "Mesh.OptimizeNetgen": 0, "Mesh.MshFileVersion": 2.2, "General.NumThreads": 3}.items(): gmsh.option.setNumber(k, v_)
    gmsh.model.mesh.generate(3); n = len(gmsh.model.mesh.getElementsByType(4)[0]); gmsh.write(path); gmsh.finalize(); return n
def case(d, its, cores):
    A = math.pi * (PIPE / 1e3) ** 2 / 2; U = Q / 2 / A; c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE)); k = 1.5 * (.05 * U) ** 2; om = math.sqrt(k) / (.548 * .007); J = "\n".join; wall = lambda v: {p: v for p in ("wall", "front", "rear")}
    def field(n, dim, v, bc): put(f"{d}/0/{n}", "volVectorField" if n == "U" else "volScalarField", f"dimensions {dim};\ninternalField uniform {v};\nboundaryField\n{{\n" + J(f"{p} {{ {t}; }}" for p, t in {**bc, "sym": "type symmetryPlane"}.items()) + "\n}")
    field("U", "[0 1 -1 0 0 0 0]", "(0 0 0)", dict(inlet=f"type fixedValue; value uniform ({U * c:.6g} 0 {-U * s:.6g})", outlet="type pressureInletOutletVelocity; value uniform (0 0 0)", **wall("type noSlip"))); field("p", "[0 2 -2 0 0 0 0]", 0, dict(inlet="type zeroGradient", outlet="type totalPressure; p0 uniform 0; value uniform 0", **wall("type zeroGradient")))
    field("k", "[0 2 -2 0 0 0 0]", f"{k:.4g}", dict(inlet=f"type fixedValue; value uniform {k:.4g}", outlet=f"type inletOutlet; inletValue uniform {k:.4g}; value uniform {k:.4g}", **wall(f"type kqRWallFunction; value uniform {k:.4g}"))); field("omega", "[0 0 -1 0 0 0 0]", f"{om:.4g}", dict(inlet=f"type fixedValue; value uniform {om:.4g}", outlet=f"type inletOutlet; inletValue uniform {om:.4g}; value uniform {om:.4g}", **wall(f"type omegaWallFunction; value uniform {om:.4g}")))
    field("nut", "[0 2 -1 0 0 0 0]", 0, dict(inlet="type calculated; value uniform 0", outlet="type calculated; value uniform 0", **wall("type nutkWallFunction; value uniform 0")))
    put(d + "/constant/transportProperties", "dictionary", "transportModel Newtonian;\nnu 1.0e-6;"); put(d + "/constant/turbulenceProperties", "dictionary", "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }")
    fo = lambda n: f"force_{n} {{ type forces; libs (forces); patches ({n}); rho rhoInf; rhoInf 1000; CofR (0 0 0); writeControl timeStep; writeInterval 5; log no; }}"
    put(d + "/system/controlDict", "dictionary", f"application simpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime {its}; deltaT 1; writeControl timeStep; writeInterval {its}; writeFormat binary; writePrecision 8;\nfunctions\n{{\n{fo('front')}\n{fo('rear')}\npipe {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation areaAverage; fields (p); writeFields no; writeControl timeStep; writeInterval 5; log no; }}\n}}")
    put(d + "/system/fvSchemes", "dictionary", "ddtSchemes { default steadyState; }\ngradSchemes { default cellLimited Gauss linear 1; }\ndivSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }\nlaplacianSchemes { default Gauss linear limited corrected 0.33; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default limited corrected 0.33; }\nwallDist { method meshWave; }")
    put(d + "/system/fvSolution", "dictionary", "solvers\n{\n p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-7; relTol 0.05; }\n \"(U|k|omega)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }\n}\nSIMPLE { nNonOrthogonalCorrectors 1; consistent yes; }\nrelaxationFactors { equations { U 0.7; k 0.6; omega 0.6; } fields { p 0.6; } }")
    put(d + "/system/decomposeParDict", "dictionary", f"numberOfSubdomains {cores};\nmethod scotch;")
    open(d + "/run.sh", "w").write(f"source /usr/lib/openfoam/openfoam2512/etc/bashrc >/dev/null 2>&1; cd /case; gmshToFoam ram.msh > log.mesh && transformPoints -scale 0.001 >> log.mesh\nfoamDictionary -entry entry0/sym/type -set symmetryPlane constant/polyMesh/boundary >> log.mesh; for p in wall front rear; do foamDictionary -entry entry0/$p/type -set wall constant/polyMesh/boundary >> log.mesh; done\ncheckMesh > log.check; decomposePar -force > log.dec && mpirun --allow-run-as-root -np {cores} simpleFoam -parallel > log 2>&1; reconstructPar -latestTime > log.rec; tail -3 log\n")
def read(d):
    num = lambda f: np.array([[float(v) for v in re.sub("[()]", " ", l).split()] for l in open(glob.glob(d + f)[0]) if l[0] != "#"]); P, a, b = num("/postProcessing/pipe/0/*.dat"), num("/postProcessing/force_front/0/force.dat"), num("/postProcessing/force_rear/0/force.dat"); n = min(map(len, (P, a, b))); k = n * 2 // 3
    V = Q / (math.pi * (PIPE / 1e3) ** 2); head = float(P[k:n, 1].mean()) / G; f = lambda q: (round(float(q[k:n, 3].mean()), 2), round(float(q[k:n, 3].std()), 2)); vh = Q / 4 / (math.pi * (HOLE / 1e3) ** 2); static = head / (V * V / 2 / G)      # pressure at the end of the pipe in speed heads of the pipe; the speed head itself is already counted at the inlet of the ram model
    valve = LOSS * vh ** 2 / V ** 2
    return dict(iterations=int(P[n - 1, 0]), pressure_in_the_pipe_m=round(head, 3), scatter_m=round(float(P[k:n, 1].std()) / G, 3), pressure_in_speed_heads_of_the_pipe=round(static, 2), of_it_valves_from_e2=round(valve, 2), left_for_box_and_bend_k0=round(static - valve, 2), force_front_disc_n=f(a), force_rear_disc_n=f(b), share_of_pressure=round((f(a)[0] + f(b)[0]) / 2 / (head * 9810 * math.pi * (DISC / 1e3) ** 2), 3))
if __name__ == "__main__":
    if "read" in sys.argv: r = json.load(open(H + "/e2c_chamber.json")); r = dict(evidence="[SIM]", cells=r["cells"], flow_l_s=1e3 * Q, opening_mm=GAP, **read(os.path.abspath(sys.argv[1]))); print(r); json.dump(r, open(H + "/e2c_chamber.json", "w"), indent=1); sys.exit()
    d = os.path.abspath(sys.argv[1]); cores = int(sys.argv[2]) if len(sys.argv) > 2 else 3; its = 600; os.makedirs(d, exist_ok=True); n = build(d + "/ram.msh"); print(n, "cells", flush=True); case(d, its, cores)
    if "mesh" in sys.argv: sys.exit()
    subprocess.run(["docker", "run", "--rm", "--cpus", str(cores), "-v", f"{d}:/case", "opencfd/openfoam-default:2512", "bash", "/case/run.sh"], check=True); r = dict(evidence="[SIM]", cells=n, flow_l_s=1e3 * Q, opening_mm=GAP, **read(d)); print(r); json.dump(r, open(H + "/e2c_chamber.json", "w"), indent=1)
