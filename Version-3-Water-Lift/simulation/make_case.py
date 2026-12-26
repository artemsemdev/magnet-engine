"""Writes an OpenFOAM case (solver interFoam: water and air, turning wheel) for the cross-flow wheels of the test rig.
    python make_case.py A 495 --flow 3.667 --out DIR [--fine 1.0] [--turns 5] [--cores 6] [--open 0.5] [--rough 0.2]
The outline of nozzle, housing and blades comes from ../test-rig/cad/rig_parts.py, so the simulated wheel is the printed one.
The case is a slice of 1 mm: water that spreads or leaks sideways is not in it. All results are carried over to the full width."""
import argparse, math, os, sys
import gmsh, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, "../test-rig/cad"))
import rig_parts as P
DZ = 1.0; SHAFT = P.D_SH / 2

# ------------------------------------------------------------ outline. Lists of pieces: (kind, points, patch); kind line, spline or arc (around the shaft)
def outline_a():
    g = P.A; R = g["R1"] + g["gap"]; tr = [t for t in P.TRACE if t[0] <= 100]; xo, yo = 28.35, -100.; c = math.degrees(math.acos(xo / R))
    up = [P.st(s, u) for s, _, u in tr[::-1]]; low = [P.st(s, l) for s, l, _ in tr]; roof = [up[-1], P.st(25, 51.3), P.st(18, 51.12), P.st(9, 51.02), P.pol(R, 120)]; lip = P.st(31, math.sqrt(R * R - 31 ** 2)); la = math.degrees(math.atan2(lip[1], lip[0]))
    return R, [("spline", up, "walls"), ("spline", roof, "walls"), ("arc", (R, 120, 180 + c), "walls"), ("line", [P.pol(R, 180 + c), (-xo, yo)], "walls"), ("line", [(-xo, yo), (xo, yo)], "outlet"), ("line", [(xo, yo), P.pol(R, -c)], "walls"),
               ("arc", (R, -c, la), "walls"), ("line", [lip, low[0]], "walls"), ("spline", low, "walls"), ("line", [low[-1], up[0]], "inlet")]
def outline_b():
    """Nozzle B. The wheel is open below: air and water leave through a wide box around it."""
    g = P.B; R = g["R1"] + g["gap"]; sp = P.SPIRAL; up = P.UPPER; low = P.LOWER; X = P.X_IN; end = sp[-1]; lip = (4, math.sqrt(R * R - 16)); la = math.degrees(math.atan2(lip[1], lip[0]))
    c, k = P.OUTER_B[-3], P.OUTER_B[-4]; lb = math.degrees(math.atan2(c[1], c[0])); box = [(-90., 0.), (-90., -110.), (90., -110.), (90., k[1])]          # c, k: corners of the solid part under the nozzle, c touches the wheel gap
    return R, [("line", [(X, P.Y0), (X, P.Y1)], "inlet"), ("spline", up[::-1], "walls"), ("spline", [up[0]] + sp[1:], "walls"), ("line", [end, box[0]], "walls"), ("line", [box[0], box[1]], "outlet"), ("line", [box[1], box[2]], "outlet"), ("line", [box[2], box[3]], "outlet"),
               ("line", [box[3], k], "walls"), ("line", [k, P.pol(R, lb)], "walls"), ("arc", (R, lb, la), "walls"), ("line", [lip, low[0]], "walls"), ("spline", low, "walls")]

# ------------------------------------------------------------ mesh in the plane
def mesh(which, fine, solid=False):
    """Returns points, cells (3 or 4 corners, counterclockwise), zone of every cell (0 housing, 1 wheel) and the patch of every border edge.
    solid: also cells inside the blades (zone 2) and a mesh line along the edge of the discs, for the model with the sides of the wheel."""
    g = dict(A=P.A, B=P.B)[which]; R, pieces = dict(A=outline_a, B=outline_b)[which](); R1 = g["R1"]; RI = R1 + g["gap"] / 2; h_gap, h_blade, h_far = max(g["gap"] / 6, .11) * fine, .32 * fine, .9 * fine
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("w"); o = gmsh.model.occ; tag = {}
    key = lambda p: (round(p[0], 4), round(p[1], 4)); pts = {}
    def pt(p):
        if key(p) not in pts: pts[key(p)] = o.addPoint(p[0], p[1], 0)
        return pts[key(p)]
    curves = []; ctr = o.addPoint(0, 0, 0)
    for kind, q, patch in pieces:
        if kind == "arc":
            r, a, b = q; n = max(1, math.ceil((b - a) / 100)); e = []
            for i in range(n): e.append(o.addCircleArc(pt(P.pol(r, a + (b - a) * i / n)), ctr, pt(P.pol(r, a + (b - a) * (i + 1) / n))))
        elif kind == "spline": e = [o.addSpline([pt(p) for p in q])]
        else: e = [o.addLine(pt(q[0]), pt(q[1]))]
        curves += e; tag.setdefault(patch, []).extend(e)
    ring_s = o.addCircle(0, 0, 0, RI); stator = o.addPlaneSurface([o.addCurveLoop(curves), o.addCurveLoop([ring_s])])
    disc = o.addDisk(0, 0, 0, RI, RI); cutters = [(2, o.addDisk(0, 0, 0, SHAFT, SHAFT))]; rim = o.addDisk(0, 0, 0, R1, R1); outline = P.blade_pts(g, 30); bl = []
    for k in range(g["N"]):
        c, s = math.cos(2 * math.pi * k / g["N"]), math.sin(2 * math.pi * k / g["N"]); q = [o.addPoint(x * c - y * s, x * s + y * c, 0) for x, y in outline]; n = len(q); m = (n - 3) // 2          # two smooth sides, round inner end, straight outer end
        bl.append((2, o.addPlaneSurface([o.addCurveLoop([o.addSpline(q[:m]), o.addSpline(q[m - 1:m + 4]), o.addSpline(q[m + 3:]), o.addLine(q[-1], q[0])])])))
    bl, _ = o.intersect(bl, [(2, rim)]); full = []
    if solid:
        o.remove([(2, disc)]); inner = o.cut([(2, o.addDisk(0, 0, 0, R1, R1))], cutters)[0]; edge_ring = o.cut([(2, o.addDisk(0, 0, 0, RI, RI))], [(2, o.addDisk(0, 0, 0, R1, R1))])[0]
        _, parts = o.fragment(inner + edge_ring, bl); full = [t for p in parts[2:] for t in p]; rotor = [t for t in {*parts[0], *parts[1]} if t not in full]
    else: rotor, _ = o.cut([(2, disc)], bl + cutters); assert len(rotor) == 1, rotor
    o.synchronize(); rc = [abs(t) for _, t in gmsh.model.getBoundary(rotor, oriented=False)]; blades, ring_r = [], []
    for c in rc:
        x0, y0, _, x1, y1, _ = gmsh.model.getBoundingBox(1, c); (ring_r if x1 - x0 > 2 * RI - .1 else blades).append(c)
    F = gmsh.model.mesh.field; fs = []
    def near(cs, h, d0, h1, d1, n=400):
        a = F.add("Distance"); F.setNumbers(a, "CurvesList", cs); F.setNumber(a, "Sampling", n); b = F.add("Threshold"); F.setNumber(b, "InField", a); [F.setNumber(b, k, v) for k, v in dict(SizeMin=h, SizeMax=h1, DistMin=d0, DistMax=d1).items()]; fs.append(b)
    near([ring_s], h_gap, .55 * g["gap"], h_far, 9., 3000); near(blades, h_blade, 1.2, h_far, 9.); near(tag["walls"], h_blade * 1.2, .8, h_far, 10.)
    m = F.add("Min"); F.setNumbers(m, "FieldsList", fs); F.setAsBackgroundMesh(m)
    for k, v in {"Mesh.MeshSizeExtendFromBoundary": 0, "Mesh.MeshSizeFromPoints": 0, "Mesh.MeshSizeFromCurvature": 0, "Mesh.Algorithm": 8, "Mesh.RecombineAll": 1, "Mesh.RecombinationAlgorithm": 1, "Mesh.Smoothing": 8, "Mesh.RandomSeed": 1}.items(): gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(2); nt, xyz, _ = gmsh.model.mesh.getNodes(); xyz = dict(zip(map(int, nt), np.asarray(xyz).reshape(-1, 3)[:, :2])); idx, cells, zone = {}, [], []
    for z, s in [(0, stator)] + [(1, t) for _, t in rotor] + [(2, t) for _, t in full]:
        for et, _, en in zip(*gmsh.model.mesh.getElements(2, s)):
            k = {2: 3, 3: 4}[et]
            for c in np.asarray(en).reshape(-1, k): cells.append([idx.setdefault(int(t), len(idx)) for t in c]); zone.append(z)
    edge = {}
    for name, cs in {**tag, "rotor": blades, "AMI_stator": [ring_s], "AMI_rotor": ring_r}.items():
        for c in cs:
            _, _, en = gmsh.model.mesh.getElements(1, c)
            for a, b in np.asarray(en[0]).reshape(-1, 2): edge[frozenset((idx[int(a)], idx[int(b)]))] = name
    gmsh.finalize(); X = np.array([xyz[t] for t in idx]); area = lambda c: sum(X[a][0] * X[b][1] - X[b][0] * X[a][1] for a, b in zip(c, c[1:] + c[:1])) / 2
    return X, [c if area(c) > 0 else c[::-1] for c in cells], zone, edge

# ------------------------------------------------------------ mesh as OpenFOAM files, one cell thick
HEAD = "FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {};\n    object {};\n}}\n"
def write(path, cls, body):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write(HEAD.format(cls, os.path.basename(path)) + body + "\n")
PATCHES = [("inlet", "patch"), ("outlet", "patch"), ("walls", "wall"), ("rotor", "wall"), ("AMI_rotor", "cyclicAMI"), ("AMI_stator", "cyclicAMI")]
def write_mesh(d, X, cells, zone, edge):
    n = len(X); side = {}
    for c, q in enumerate(cells):
        for a, b in zip(q, q[1:] + q[:1]): side.setdefault(frozenset((a, b)), []).append((c, a, b))
    inner, outer = [], {p: [] for p, _ in PATCHES}
    for k, v in side.items():
        if len(v) == 2: (c, a, b), (e, _, _) = sorted(v); inner.append((c, e, (a, b, b + n, a + n)))
        else: c, a, b = v[0]; outer[edge[k]].append((c, None, (a, b, b + n, a + n)))
    inner.sort(key=lambda f: f[:2]); faces = inner[:]; b = []
    for p, t in PATCHES:
        extra = f"\n        neighbourPatch {'AMI_stator' if p == 'AMI_rotor' else 'AMI_rotor'};\n        transform noOrdering;\n        lowWeightCorrection 0.2;" if t == "cyclicAMI" else ""
        b.append(f"    {p}\n    {{\n        type {t};{extra}\n        nFaces {len(outer[p])};\n        startFace {len(faces)};\n    }}"); faces += sorted(outer[p], key=lambda f: f[0])
    flat = [(c, None, tuple(q[::-1])) for c, q in enumerate(cells)] + [(c, None, tuple(i + n for i in q)) for c, q in enumerate(cells)]; b.append(f"    frontAndBack\n    {{\n        type empty;\n        nFaces {len(flat)};\n        startFace {len(faces)};\n    }}"); faces += flat; m = os.path.join(d, "constant/polyMesh/")
    write(m + "points", "vectorField", f"{2 * n}\n(\n" + "\n".join(f"({x / 1000:.9g} {y / 1000:.9g} {z / 1000:g})" for z in (0, DZ) for x, y in X) + "\n)"); write(m + "faces", "faceList", f"{len(faces)}\n(\n" + "\n".join(f"{len(f[2])}({' '.join(map(str, f[2]))})" for f in faces) + "\n)")
    write(m + "owner", "labelList", f"{len(faces)}\n(\n" + "\n".join(str(f[0]) for f in faces) + "\n)"); write(m + "neighbour", "labelList", f"{len(inner)}\n(\n" + "\n".join(str(f[1]) for f in inner) + "\n)"); write(m + "boundary", "polyBoundaryMesh", f"{len(b)}\n(\n" + "\n".join(b) + "\n)")
    r = [i for i, z in enumerate(zone) if z]; write(m + "cellZones", "regIOobject", f"1\n(\nrotor\n{{\n    type cellZone;\n    cellLabels List<label>\n{len(r)}\n(\n" + "\n".join(map(str, r)) + "\n);\n}\n)")
    return {p: len(outer[p]) for p, _ in PATCHES}

# ------------------------------------------------------------ physics and solver
def write_case(d, a, inlet_h, sides=("frontAndBack", "empty")):
    q = a.flow / 1000 / a.width * DZ / 1000 * 1000; u = q / (inlet_h / 1000 * DZ / 1000); k = 1.5 * (.05 * u) ** 2; om = math.sqrt(k) / (.548 * .07 * inlet_h / 1000); omega = a.rpm * math.pi / 30; T = a.turns * 60 / a.rpm
    ami = "\n    \"AMI.*\"\n    {\n        type cyclicAMI;\n        value $internalField;\n    }\n    " + f"{sides[0]}\n    {{\n        type {sides[1]};\n    }}\n}}"
    def field(name, dim, inside, patches, cls="volScalarField"): write(f"{d}/0/{name}", cls, f"dimensions {dim};\ninternalField uniform {inside};\nboundaryField\n{{\n" + "\n".join(f"    {p}\n    {{\n        " + "\n        ".join(x + ";" for x in v.split("; ")) + "\n    }" for p, v in patches.items()) + ami)
    field("U", "[0 1 -1 0 0 0 0]", "(0 0 0)", dict(inlet=f"type flowRateInletVelocity; volumetricFlowRate constant {q:.8g}; value uniform (0 0 0)", outlet="type pressureInletOutletVelocity; value uniform (0 0 0)", walls="type noSlip", rotor="type movingWallVelocity; value uniform (0 0 0)"), "volVectorField")
    field("p_rgh", "[1 -1 -2 0 0 0 0]", "0", dict(inlet="type fixedFluxPressure; value uniform 0", outlet="type totalPressure; p0 uniform 0; value uniform 0", walls="type fixedFluxPressure; value uniform 0", rotor="type fixedFluxPressure; value uniform 0"))
    field("alpha.water", "[0 0 0 0 0 0 0]", "0", dict(inlet="type fixedValue; value uniform 1", outlet="type inletOutlet; inletValue uniform 0; value uniform 0", walls="type zeroGradient", rotor="type zeroGradient"))
    field("k", "[0 2 -2 0 0 0 0]", f"{k:.5g}", dict(inlet=f"type fixedValue; value uniform {k:.5g}", outlet=f"type inletOutlet; inletValue uniform {k:.5g}; value uniform {k:.5g}", walls=f"type kqRWallFunction; value uniform {k:.5g}", rotor=f"type kqRWallFunction; value uniform {k:.5g}"))
    field("omega", "[0 0 -1 0 0 0 0]", f"{om:.5g}", dict(inlet=f"type fixedValue; value uniform {om:.5g}", outlet=f"type inletOutlet; inletValue uniform {om:.5g}; value uniform {om:.5g}", walls=f"type omegaWallFunction; value uniform {om:.5g}", rotor=f"type omegaWallFunction; value uniform {om:.5g}"))
    ks = getattr(a, "rough", 0.); nut = f"type nutkRoughWallFunction; Ks uniform {ks / 1000:g}; Cs uniform 0.5; value uniform 0" if ks else "type nutkWallFunction; value uniform 0"
    field("nut", "[0 2 -1 0 0 0 0]", "0", dict(inlet="type calculated; value uniform 0", outlet="type calculated; value uniform 0", walls=nut, rotor=nut))
    c = d + "/constant/"; write(c + "g", "uniformDimensionedVectorField", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 -9.81 0);")
    write(c + "transportProperties", "dictionary", "phases (water air);\nwater\n{\n    transportModel Newtonian;\n    nu 1.0e-6;\n    rho 998;\n}\nair\n{\n    transportModel Newtonian;\n    nu 1.5e-5;\n    rho 1.2;\n}\nsigma 0.072;")
    write(c + "turbulenceProperties", "dictionary", "simulationType RAS;\nRAS\n{\n    RASModel kOmegaSST;\n    turbulence on;\n    printCoeffs off;\n}")
    write(c + "dynamicMeshDict", "dictionary", f"dynamicFvMesh dynamicMotionSolverFvMesh;\nmotionSolverLibs (fvMotionSolvers);\nmotionSolver solidBody;\ncellZone rotor;\nsolidBodyMotionFunction rotatingMotion;\norigin (0 0 0);\naxis (0 0 1);\nomega {omega:.8g};")
    s = d + "/system/"; write(s + "controlDict", "dictionary", f"""application interFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {T:.6g};
deltaT 1e-6;
writeControl adjustable;
writeInterval {60 / a.rpm / 2:.8g};
purgeWrite 3;
writeFormat binary;
writePrecision 8;
timePrecision 8;
runTimeModifiable yes;
adjustTimeStep yes;
maxCo {a.co};
maxAlphaCo 2;
maxDeltaT 1e-3;
functions
{{
    torque
    {{
        type forces;
        libs (forces);
        patches (rotor);
        rho rho;
        CofR (0 0 0);
        writeControl timeStep;
        writeInterval 5;
        log no;
    }}
    inlet
    {{
        type surfaceFieldValue;
        libs (fieldFunctionObjects);
        regionType patch;
        name inlet;
        operation areaAverage;
        fields (p U);
        writeFields no;
        writeControl timeStep;
        writeInterval 20;
        log no;
    }}
    water
    {{
        type volFieldValue;
        libs (fieldFunctionObjects);
        regionType all;
        operation volIntegrate;
        fields (alpha.water);
        writeFields no;
        writeControl timeStep;
        writeInterval 20;
        log no;
    }}
}}""")
    write(s + "fvSchemes", "dictionary", """ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes
{
    div(rhoPhi,U) Gauss linearUpwind grad(U);
    div(phi,alpha) Gauss vanLeer;
    div(phirb,alpha) Gauss linear;
    div(phi,k) Gauss limitedLinear 1;
    div(phi,omega) Gauss limitedLinear 1;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }""")
    write(s + "fvSolution", "dictionary", """solvers
{
    "alpha.water.*"
    {
        nAlphaCorr 2;
        nAlphaSubCycles 3;
        cAlpha 1;
        MULESCorr yes;
        nLimiterIter 5;
        solver smoothSolver;
        smoother symGaussSeidel;
        tolerance 1e-8;
        relTol 0;
    }
    "pcorr.*" { solver GAMG; smoother DIC; tolerance 1e-4; relTol 0.1; }
    p_rgh { solver GAMG; smoother DIC; tolerance 1e-6; relTol 0.05; }
    p_rghFinal { $p_rgh; tolerance 1e-6; relTol 0.01; }
    "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-6; relTol 0.1; }
    "(U|k|omega)Final" { $U; relTol 0; }
}
PIMPLE
{
    momentumPredictor no;
    nOuterCorrectors 1;
    nCorrectors 3;
    nNonOrthogonalCorrectors 0;
    correctPhi yes;
    checkMeshCourantNo no;
}
relaxationFactors { equations { ".*" 1; } }""")
    write(s + "decomposeParDict", "dictionary", f"numberOfSubdomains {a.cores};\nmethod scotch;"); lip = P.st(33, 46.) if a.wheel == "A" else (10., 62.); e = P.st(130, 46) if a.wheel == "A" else (80., 62.)
    write(s + "setFieldsDict", "dictionary", f"defaultFieldValues ( volScalarFieldValue alpha.water 0 );\nregions\n(\n    cylinderToCell\n    {{\n        p1 ({lip[0] / 1000:.6g} {lip[1] / 1000:.6g} 0.0005);\n        p2 ({e[0] / 1000:.6g} {e[1] / 1000:.6g} 0.0005);\n        radius 0.03;\n        fieldValues ( volScalarFieldValue alpha.water 1 );\n    }}\n);")
    open(d + "/run.sh", "w").write(f"""#!/bin/bash
# inside the container: check the mesh, split it, run
source /usr/lib/openfoam/openfoam2512/etc/bashrc; cd /case; export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1; set -e
renumberMesh -overwrite > log.renumber 2>&1; checkMesh > log.check 2>&1 || true; setFields > log.setFields 2>&1; decomposePar -force > log.decompose 2>&1; mpirun -np {a.cores} --oversubscribe --bind-to none interFoam -parallel > log.interFoam 2>&1
""")
    return dict(omega=omega, end=T, inlet_speed=u)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("wheel", choices="AB"); ap.add_argument("rpm", type=float); ap.add_argument("--flow", type=float, required=True, help="L/s through the full width"); ap.add_argument("--out", required=True); ap.add_argument("--fine", type=float, default=1., help="cell size, 1 = normal, 2 = twice as large"); ap.add_argument("--turns", type=float, default=5.); ap.add_argument("--cores", type=int, default=6); ap.add_argument("--co", type=float, default=3., help="largest Courant number in the air; at the water surface 2 with three sub-steps"); ap.add_argument("--open", type=float, default=0., help="wheel A: nozzle opening larger by this, mm"); ap.add_argument("--rough", type=float, default=0., help="roughness of all walls, mm"); a = ap.parse_args(); a.width = {"A": P.A, "B": P.B}[a.wheel]["W"]
    P.TRACE = [(s, lo - a.open * max(0., min(1., (90 - s) / 59)), up) for s, lo, up in P.TRACE]
    X, cells, zone, edge = mesh(a.wheel, a.fine); os.makedirs(a.out, exist_ok=True); n = write_mesh(a.out, X, cells, zone, edge); h = 31. if a.wheel == "A" else P.Y1 - P.Y0
    import json; info = dict(vars(a), cells=len(cells), quads=sum(len(c) == 4 for c in cells), faces=n, **write_case(a.out, a, h)); json.dump(info, open(a.out + "/case.json", "w"), indent=1); print(json.dumps(info))
