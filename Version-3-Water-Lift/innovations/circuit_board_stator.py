"""Circuit boards in place of wound coils, and a generator that needs no belt.   [CALC] and [SIM], nothing was built
Field: magnets as exact bodies, steel discs as mirror images (same method as afpm_core.py), Halbach rows without steel. Coils: every turn is followed along its path.
Rectifier, bearings, air drag and heat: functions of system_sim.py (version 1), so that both stators are judged by the same model."""
import json, math, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import numpy as np, magpylib as magpy
H = os.path.dirname(os.path.abspath(__file__)); G = H + "/../../Magnetic-Generator"; sys.dont_write_bytecode = True
sys.path[:0] = [H + "/../calculations", G + "/05-Simulations", G + "/03-Engineering", G + "/04-Calculations"]
import system_sim as S
RHO, ALF = 1.724e-8, .00393; W = lambda rpm: float(rpm) * math.pi / 30
WORST = 1.32 / 1.28 * 1.021 * float(S.BR_T(-10.)); FREE, VMAX, TMAX = 2.0, 57., 65.                 # strongest magnets, small gap, -10 C; free-running speed / working speed; limits as in low_drop.py
KE = lambda rpm: VMAX / (math.sqrt(3) * WORST * W(FREE * rpm))                                     # largest voltage constant (phase peak, V s/rad) that stays below 57 V without load

# ---------------------------------------------------------------- field
def field(rt, P, images=3):
    """B in T at points P (mm), z from the middle of the gap. rt: poles, rm, shape, size (radial, tangential), h, Br, gap, iron, halbach."""
    p, h, g = rt["poles"], rt["h"], rt["gap"]; near = min(p // 2, 7); B = np.zeros_like(P); tau = 2 * math.pi / p
    lay = [(k * (g + 2 * h) - (h + g / 2), 2 * h, 1) for k in range(1 - images, images + 1)] if rt["iron"] else [(-(g + h) / 2, h, 1), ((g + h) / 2, h, -1)]
    def add(shape, size, pol, a, z, hh):
        c, s = math.cos(a), math.sin(a); L = np.c_[P[:, 0] * c + P[:, 1] * s - rt["rm"], -P[:, 0] * s + P[:, 1] * c, P[:, 2] - z] * 1e-3
        body = magpy.magnet.Cylinder(polarization=pol, dimension=np.array([size[0], hh]) * 1e-3) if shape == "disc" else magpy.magnet.Cuboid(polarization=pol, dimension=np.array([size[0], size[1], hh]) * 1e-3)
        b = body.getB(L); B[:, 0] += b[:, 0] * c - b[:, 1] * s; B[:, 1] += b[:, 0] * s + b[:, 1] * c; B[:, 2] += b[:, 2]
    for k in range(-near, near + (p > 2 * near)):
        sg = rt["Br"] * (-1) ** (k % 2)
        for z, hh, up in lay:
            add(rt["shape"], rt["size"], (0, 0, sg), k * tau, z, hh)
            if rt.get("halbach"): add("block", rt["size"], (0, -sg * up, 0), (k + .5) * tau, z, hh)
    return B
def layers(rt, r, zs, zmax, nq=6):
    """Harmonics 1, 3, 5 of Bz and of the tangential B on every copper layer. Three heights are calculated, the others follow from an even or odd polynomial."""
    p = rt["poles"] // 2; th = (np.arange(nq) + .5) * (math.pi / 2 / p) / nq; zn = np.array([.02, .6, 1.]) * max(zmax, .3); A, T, Z = np.meshgrid(r, th, zn, indexing="ij")
    B = field(rt, np.stack([A * np.cos(T), A * np.sin(T), Z], -1).reshape(-1, 3)); bz, bt = B[:, 2].reshape(A.shape), (-B[:, 0] * np.sin(T).ravel() + B[:, 1] * np.cos(T).ravel()).reshape(A.shape); ns = (1, 3, 5); zs = np.asarray(zs)
    hz = np.array([2 / nq * np.einsum("rtz,t->zr", bz, np.cos(n * p * th)) for n in ns]); ht = np.array([2 / nq * np.einsum("rtz,t->zr", bt, np.sin(n * p * th)) for n in ns])
    E = lambda x: np.stack([x ** 0, x ** 2, x ** 4], 1); O = lambda x: np.stack([x, x ** 3, x ** 5], 1)
    return ns, np.einsum("lz,nzr->nlr", E(zs) @ np.linalg.inv(E(zn)), hz), np.einsum("lz,nzr->nlr", O(zs) @ np.linalg.inv(O(zn)), ht)

# ---------------------------------------------------------------- coils
U = np.linspace(0, 1, 24)
def turns(p2, nc, F, r, Ri, Ro, w, s, edge):
    """One coil, turns laid from the outside inward at constant distance to the neighbor coil. Running sums over the turns:
    flux (Wb, all layers together), length of one layer (m), path integrals of Bz squared and of tangential B squared (T2 m, all layers)."""
    ns, Bz, Bt = F; p, al = p2 // 2, math.pi / nc; k = np.arange(200); d, r1, r2 = edge + w / 2 + k * (w + s), Ri + w / 2 + k * (w + s), Ro - w / 2 - k * (w + s)
    ok = (r2 - r1 > 1) & (d < r1 * math.sin(al)); m = len(k) if ok.all() else int(np.argmin(ok))
    if m == 0: return None
    d, r1, r2 = d[:m], r1[:m], r2[:m]; q = r1[:, None] + (r2 - r1)[:, None] * U; half = al - np.arcsin(d[:, None] / q); side = np.sqrt(r2 ** 2 - d ** 2) - np.sqrt(r1 ** 2 - d ** 2); a1, a2 = 2 * r1 * half[:, 0], 2 * r2 * half[:, -1]
    lam = np.trapezoid(np.interp(q, r, Bz[0].sum(0)) * 2 / p * np.sin(p * half) * q, q, axis=1) * 1e-6
    def path(X): f = sum(n * n * (X[i] ** 2).sum(0) for i, n in enumerate(ns)); return (2 * side * np.interp(q, r, f).mean(1) + a1 * np.interp(r1, r, f) + a2 * np.interp(r2, r, f)) * 1e-3
    return np.cumsum(lam), np.cumsum(2 * side + a1 + a2) * 1e-3, np.cumsum(path(Bz)), np.cumsum(path(Bt))
def etch(w, t, real=True): return (w - t / 3, .87 * t) if real else (w, t)                                                          # real cross section of an etched track: sloping sides and thinner copper, ESTIMATE, see check()
def stack(N, L, th, t, glue=.1):
    tot = N * (th + glue); return tot, np.concatenate([np.linspace(-th / 2 + t / 2, th / 2 - t / 2, L) - tot / 2 + (b + .5) * (th + glue) for b in range(N)])
def eddy(we_, w, t, copper_m2, bz2, bt2, rho=RHO * 1.16): return we_ ** 2 * copper_m2 * ((w * 1e-3) ** 2 * bz2 + (t * 1e-3) ** 2 * bt2) / (24 * rho)      # W; flat conductor in a changing field
def board_stator(rt, clear, N, L, th, t, rpm, links=1.05, overs=(4, 8, 12), ws=(.35, .5, .7, 1., 1.5, 2.5, 4.), dc=100., real=True):
    """Best track width, turns and coil shape for N boards of L layers, brought to the largest allowed voltage by joining tracks in parallel. links: extra resistance of vias and joints, ESTIMATE."""
    tot, zs = stack(N, L, th, t); p2 = rt["poles"]; h2 = rt["size"][0] / 2; r = np.linspace(rt["rm"] - h2 - 13, rt["rm"] + h2 + 13, 34); rt = dict(rt, gap=tot + 2 * clear); F = layers(rt, r, zs, tot / 2); ke, s = KE(rpm), .3 if t > .12 else .2; best = None
    for one in (False, True):                                                                      # False: 3 coils for 4 poles, all phases on every board; True: one phase per board, one coil per pole, boards turned against each other
        if (one and N % 3) or (not one and p2 % 4): continue
        nc, cph, div = (p2, p2, 3) if one else (p2 * 3 // 4, p2 // 4, 1)
        for ov in overs:
            for w in ws:
                (we, te), o = etch(w, t, real), turns(p2, nc, F, r, rt["rm"] - h2 - ov, rt["rm"] + h2 + ov, w, s, .25)
                if o is None: continue
                for f in (.5, .65, .8, .9, 1.):
                    n = max(1, round(f * len(o[0]))); lam, ln, bz2, bt2 = (x[n - 1] for x in o); k1 = p2 / 2 * cph * lam / div; k = ke / k1; R20 = cph * N * L / div * ln * RHO / (we * te * 1e-6) * links * k * k
                    m = dict(ke=ke, R20=R20, pe=eddy(p2 / 2 * W(rpm), we, te, nc * we * te * 1e-6, bz2, bt2), gap=rt["gap"], coil_h=tot, Ri=rt["rm"] - h2 - ov, Ro=rt["rm"] + h2 + ov, mlt=ln / n * 1e3, cph=cph, track=w, turns_layer=n, one_phase_boards=one, parallel=1 / k,
                             cu_kg=nc * ln * we * te * 1e-6 * 8960 * N * L, b1=float(np.interp(rt["rm"], r, F[1][0].mean(0))), solid=.5 * tot * 1e-3 / 2 / .35)      # heat path through glass-epoxy, 0.35 W/mK
                    c = quick(rt, m, rpm, dc)[0]
                    if best is None or c < best[0]: best = (c, m)
    return best and best[1]
FILL = .43 * (.5 / .57) ** 2                                                                       # copper share of the winding window as wound in version 1: 24 turns x 10 wires
def wound_stator(rt, clear, coil_h, rpm, overs=(4, 8, 12), dc=100.):
    """Hand-wound coils of 0.5 mm wire, 3 coils for 4 poles. The coil is cut into slices of 0.5 mm."""
    p2, h2, st = rt["poles"], rt["size"][0] / 2, .5; nc, cph = p2 * 3 // 4, p2 // 4; rt = dict(rt, gap=coil_h + 1.2 + 2 * clear); r = np.linspace(rt["rm"] - h2 - 13, rt["rm"] + h2 + 13, 34); F = layers(rt, r, coil_h * np.array([-.375, -.125, .125, .375]), coil_h / 2); ke, best = KE(rpm), None
    for ov in overs:
        o = turns(p2, nc, F, r, rt["rm"] - h2 - ov, rt["rm"] + h2 + ov, st, 0., .5)
        if o is None: continue
        for n in range(6, len(o[0]) - 1, 2):
            leg = n * st
            if (rt["rm"] - h2 - ov + leg) * math.sin(math.pi / nc) - .5 - leg < 2.2 or 2 * (h2 + ov) - 2 * leg < 18: break      # a hole as large as in the coils of version 1, or nobody can wind it
            mlt = o[1][n - 1] / n - (8 - 2 * math.pi) * leg / 2 * 1e-3; a = leg * coil_h * FILL * 1e-6; k = ke / (p2 / 2 * cph * o[0][n - 1] / 4 / n * .988); vol = nc * mlt * a           # rounded corners; 0.988 and 1.17: see check(), version 1
            pe = (p2 / 2 * W(rpm)) ** 2 * (.5e-3) ** 2 / (32 * RHO * 1.08) * vol * (o[2][n - 1] + o[3][n - 1]) / 4 / o[1][n - 1] * 1.17
            m = dict(ke=ke, R20=cph * mlt * RHO / a * k * k, pe=pe, gap=rt["gap"], coil_h=coil_h, Ri=rt["rm"] - h2 - ov, Ro=rt["rm"] + h2 + ov, mlt=mlt * 1e3, cph=cph, turns=k, leg=leg, cu_kg=vol * 8960, b1=float(np.interp(rt["rm"], r, F[1][0].mean(0))), solid=.0006 / .25 + .5 * coil_h / 2e3 / .6)
            c = quick(rt, m, rpm, dc)[0]
            if best is None or c < best[0]: best = (c, m)
    return best and best[1]

# ---------------------------------------------------------------- the whole generator, with the functions of version 1
PE, PW, TH, LS0 = S.p_eddy, S.p_wind, S.thermal, S.LS
def disc_mm(rt): return 2 * (rt["rm"] + rt["size"][0] / 2) + 19                                    # version 1: 200 mm for magnets of 25 mm on a radius of 78 mm
def heat(rt, m, rpm):
    d = disc_mm(rt) / 2e3; h = max(.333 * math.sqrt(W(max(rpm, 30)) / 1.6e-5) * .027, 6.); A = 2 * math.pi * ((m["Ro"] / 1e3) ** 2 - (m["Ri"] / 1e3) ** 2); return (m["solid"] + 1 / h) / A, 1 / h / (2 * math.pi * d ** 2), 1 / 8 / (S.A_ho * (d / .1) ** 2)
def drag(rt, rpm): return float(S.TB(rpm)) * W(rpm) + float(PW(rpm)) * (disc_mm(rt) / 200) ** 4.6
def quick(rt, m, rpm, dc, Ta=35.):
    """Copper + eddy loss, coil temperature, diode loss: fast estimate, for the search only."""
    v = 1.654 * m["ke"] * float(S.BR_T(45)) * W(rpm) * .98 - 1.7; i = dc / v; r = heat(rt, m, rpm); T = 60.
    for _ in range(4): pc = 3 * (.84 * i) ** 2 * m["R20"] * (1 + ALF * (min(T, 150) - 20)); T = Ta + (pc + m["pe"] + drag(rt, rpm)) * r[2] + (pc + m["pe"]) * (r[0] + r[1])
    return pc + m["pe"], T, 1.7 * i
def full(rt, m, rpm, dc=None, shaft=None, Ta=35.):
    """Steady state with the rectifier map, losses and heat path of system_sim.py. Give either the DC power or the shaft power."""
    k = m["ke"] / S.KE; n_ratio = k / (m["b1"] / .5525 * m["mlt"] / 107.1 * m["cph"] / 4 * rt["poles"] / 16); L = LS0 * n_ratio ** 2 * m["mlt"] / 107.1 * m["cph"] / 4             # inductance: turns squared times coil size, ESTIMATE
    h = heat(rt, m, rpm); S.VAR.update(k=k, r=m["R20"] / S.R20); S.LS, S.pp = L / k ** 2, rt["poles"] // 2; S.p_eddy = lambda n: m["pe"] * (np.asarray(n) / rpm) ** 2; S.p_wind = lambda n: PW(n) * (disc_mm(rt) / 200) ** 4.6
    S.thermal = lambda pc, pe, po, n, Ta=25., k=1.: (lambda air: (air + (pc + pe) * (h[0] + h[1] * .5), air + (pc + pe) * h[1] * .5, air))(Ta + (pc + pe + po) * h[2])
    try:
        if dc: return S.steady(rpm, dc, Ta)
        lo, hi, out = 1., shaft, None
        for _ in range(16):
            x = (lo + hi) / 2; o = S.steady(rpm, x, Ta)
            if o["reachable"] and o["p_shaft"] <= shaft: lo, out = x, o
            else: hi = x
        return out or dict(reachable=False, p_dc=0.)
    finally: S.VAR.update(k=1., r=1.); S.LS, S.pp = LS0, 8; S.p_eddy, S.p_wind, S.thermal = PE, PW, TH
PRESENT = dict(poles=16, rm=78., shape="disc", size=(25., 25.), h=7., Br=1.28, iron=True)
def present(rpm=865, k=1.):
    """Stator of version 1; k: other number of turns in the same window."""
    v = S.P["derived"]["windings"]["anker60"]; return dict(ke=v["ke_phase_peak_Vs_per_rad"] * k, R20=v["phase_resistance_20C_ohm"] * k * k, pe=float(PE(rpm)), gap=15., coil_h=9.8, Ri=53., Ro=103., mlt=107.1, cph=4, b1=.5525, solid=.0006 / .25 + .5 * .0049 / .6, cu_kg=.543)
# ---------------------------------------------------------------- forces
def pull(rt):
    """Pull between the two magnet discs in N, from the field in the middle of the gap."""
    h2, p = rt["size"][0] / 2, rt["poles"] // 2; r = np.linspace(rt["rm"] - h2 - 25, rt["rm"] + h2 + 25, 50); th = (np.arange(12) + .5) * math.pi / 2 / p / 12; A, T = np.meshgrid(r, th, indexing="ij")
    b = field(rt, np.stack([A * np.cos(T), A * np.sin(T), 0 * A], -1).reshape(-1, 3))[:, 2].reshape(A.shape); return float(np.trapezoid((b ** 2).mean(1) * 2 * math.pi * r, r) * 1e-6 / (8e-7 * math.pi))
def sag(rt, F, t, hub=30., E=2.1e11, nu=.3):
    """Bend of the steel disc at its rim in mm: ring plate held at the hub, pull spread along the circle of the magnets."""
    a, b, c = disc_mm(rt) / 2e3, hub / 1e3, rt["rm"] / 1e3; D = E * (t / 1e3) ** 3 / 12 / (1 - nu * nu); r = np.linspace(b, a, 4000); I = lambda y: np.r_[0, np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(r))]
    q = I(np.where(r < c, F / (2 * math.pi * r), 0.)) / D; u, v = I(r * q) / r, (r * r - b * b) / 2 / r; mom = lambda f: np.gradient(f, r)[-1] + nu * f[-1] / r[-1]; return abs(float(I(u - mom(u) / mom(v) * v)[-1])) * 1e3

# ---------------------------------------------------------------- checks against measurements and against version 1
def check():
    out = []; add = lambda what, model, ref, kind: out.append(dict(what=what, model=round(float(model), 3), reference=ref, kind=kind, deviation_pct=round(100 * (float(model) / ref - 1), 1)))
    o = full(PRESENT, present(), 865, dc=100., Ta=25.); add("version 1: shaft power for 100 W, W", o["p_shaft"], 117.434, "own model of version 1"); add("version 1: coil, C", o["T_coil"], 46.6, "own model of version 1")
    loss = sum(o[k] for k in ("p_copper", "p_diode", "p_eddy", "p_bearing", "p_windage")); add("energy balance: output and losses against input, W", o["p_dc"] + loss, round(o["p_shaft"], 3), "must be 0 %")
    add("version 1: pull between the discs, N", pull(dict(PRESENT, gap=15.)), 446, "own model of version 1")
    r = np.linspace(45, 111, 60); st = 14.55 / 24; F = layers(PRESENT | dict(gap=15.), r, 9.8 * np.array([-.375, -.125, .125, .375]), 4.9); x = turns(16, 12, F, r, 53.45, 102.55, st, 0., .5); add("version 1: voltage constant, coil followed turn by turn, V s/rad (0.988 corrects it)", 8 * 4 * x[0][23] / 4, present()["ke"], "own model of version 1")
    # University of Kentucky motor, 36 poles, 310 mm, 3 boards of 2 mm with 9 active layers of 3 oz copper, 0.22 mm tracks, 18 turns, 9 coils in series per layer, 36 paths in parallel
    z = np.array([c + y for c in (-2, 0, 2) for y in np.linspace(-.95, .95, 10)[:9]]); r = np.linspace(98, 157, 40); rt = dict(poles=36, rm=128., shape="block", size=(48., .8 * 2 * math.pi * 128 / 36), h=5., Br=1.415, gap=8.6, iron=True); F = layers(rt, r, z, 2.95)
    w, gap = .22, .28; T = lambda f: tuple(y[17] for y in turns(36, 36, f, r, 101., 155., w, gap, .1)); lam, ln, bz2, bt2 = T(F); per = [T((F[0], F[1][:, k:k + 9], F[2][:, k:k + 9]))[0] / 9 for k in (0, 9, 18)]; emf = [18 * 162 / 18 * p * W(1000) / math.sqrt(2) for p in per]
    add("Kentucky motor: voltage at 1,000 rpm, V", np.mean(emf), 77.1, "MEASURED by others"); add("Kentucky motor: resistance as designed, ohm", 162 * ln / 18 * RHO * 1.02 / (.22 * .105e-6) / 36, .57, "MEASURED by others")
    ed = lambda a, b: eddy(18 * W(2100), a, b, 36 * a * b * 1e-6, bz2, bt2, RHO * 1.08); add("Kentucky motor: eddy loss, tracks as designed, W", ed(.22, .105), 22.6, "MEASURED by others")
    a, b = etch(.22, .105); add("Kentucky motor: resistance, tracks as etched, ohm (fitted afterwards)", 162 * ln / 18 * RHO * 1.02 / (a * b * 1e-6) / 36, .57, "MEASURED by others"); add("Kentucky motor: eddy loss, tracks as etched, W (fitted afterwards)", ed(a, b), 22.6, "MEASURED by others")
    # Memorial University wind generator, 100 poles, 300 mm, one board of 4 layers, 72 rpm: designed with a gap of 0.7 mm, built with 3.3 mm because the board was not flat
    r = np.linspace(112, 163, 40)
    for g, ref, txt in ((3.3, 5.6, "MEASURED by others"), (.7, 12., "their own design value")):
        rt = dict(poles=100, rm=137.4, shape="block", size=(25.4, 6.35), h=6.35, Br=1.3, gap=1.6 + 2 * g, iron=True); F = layers(rt, r, np.linspace(-.7, .7, 4), .8); lam = turns(100, 100, F, r, 118.5, 156.5, .406, .25, .1)[0][3] / 4; add(f"Memorial University generator: voltage at 72 rpm, gap {g} mm, V", 50 * 100 * lam * W(72) / math.sqrt(2), ref, txt)
    return out

def kentucky_as_our_generator(rpm=212, friction_per_rpm=30.4 / 2100, dc_v=21.):
    """The measured motor turned by our wheel: its measured losses scaled with torque and speed. Friction in step with speed: ESTIMATE."""
    T = WHEEL_W / float(W(rpm)); cu, pe, fr_ = 129.5 * (T / 19.) ** 2, 22.6 * (rpm / 2100) ** 2, friction_per_rpm * rpm; return dict(rpm=rpm, torque_nm=round(T, 2), copper_w=round(cu, 1), eddy_w=round(pe, 2), friction_w=round(fr_, 1), dc_w=round((WHEEL_W - cu - pe - fr_) / (1 + 1.7 / dc_v), 1), boards="3 x 10 layers, 105 um, 310 mm", boards_eur=round((1678.77 * USD + SHIP) * VAT))

# ---------------------------------------------------------------- prices, EUR
USD, VAT, SHIP = 1 / 1.0704, 1.19, 35.                                                             # rate as in economics.py; freight ESTIMATE
# Open price calculator of a board maker, 2026-12-24, whole order in USD: (layers, pieces, copper in oz) -> price at 230 mm and 340 mm square
QUOTE = {(4, 5, 2): (442.14, None), (4, 5, 3): (421.46, None), (4, 5, 4): (547.27, 892.63), (4, 10, 4): (718.54, 1174.36), (6, 5, 4): (795.77, 1284.56), (6, 10, 4): (1072.97, 1737.37), (10, 5, 4): (1323.17, None)}
def boards_eur(L, n, mm, oz=4):
    a, b = QUOTE[L, 5 if n <= 5 else 10, oz]; return ((a + ((b - a) * (mm ** 2 - 230 ** 2) / (340 ** 2 - 230 ** 2) if b else 0)) * USD + SHIP) * VAT
MAG = {"disc 25x7 N42": ("disc", (25., 25.), 7., 1.28, 1.65), "disc 30x10 N42": ("disc", (30., 30.), 10., 1.28, 4.13), "30x30x10 N52": ("block", (30., 30.), 10., 1.43, 3.59), "2 bars 30x10x10 N45": ("block", (30., 20.), 10., 1.32, 2.64), "40x20x10 N52": ("block", (40., 20.), 10., 1.43, 6.00)}      # shop prices, parts list and maqna.de
HAL = {"bars 30x10x10 N45": ((30., 10.), 10., 1.32, 1.32), "bars 40x10x10 N45": ((40., 10.), 10., 1.32, 2.37)}
WIRE, RESIN, HOUSE_MM = 51.17, 31.07, .6                                                           # EUR/kg and EUR per stator, parts list of version 1; EUR per mm of larger housing, shaft and hub, ESTIMATE
def disc_eur(d, t): return 5 + 1.3 * 288 * (d / 1000) ** 2 * t / 8                                 # cut steel, 288 EUR per m2 of 8 mm sheet (search result only), cutting ESTIMATE
REF_PARTS = 32 * 1.65 + 2 * disc_eur(200, 4) + .543 * 1.2 * WIRE + RESIN
def extra_eur(rt, m, b=None):
    """Generator parts minus the same parts of version 1."""
    d = disc_mm(rt); e = rt["eur"] + max(0, d - 200) * HOUSE_MM - REF_PARTS
    return e + (boards_eur(b[1], b[0], 2 * m["Ro"] + 20) + 6 if b else m["cu_kg"] * 1.2 * WIRE + RESIN * (m["Ro"] ** 2 - m["Ri"] ** 2) * m["coil_h"] / ((103 ** 2 - 53 ** 2) * 9.8))
MACHINE, UPKEEP, BELT, COUPLING, BELT_SPARE, PRICE = 2205., 40., 80., 20., 8., .33                 # reference machine as in economics.py; coupling and 8 EUR a year for new belts ESTIMATE

# ---------------------------------------------------------------- case 2: every speed needs its own generator
WHEEL_W = 117.43 / .95                                                                             # shaft power of the water wheel that gives 100 W through the belt
SPEEDS = (180, 212, 264, 308, 350, 500, 600, 865); STACKS = ((3, 4, 1.6), (5, 4, 1.6), (6, 4, 1.6), (3, 6, 2.4))
def rotors(hal):
    out = []
    if hal:
        for name, (sz, h, Br, eur) in HAL.items():
            for ri in (55, 70, 85, 100, 115, 130, 145): p = int(2 * math.pi * ri / (2 * (sz[1] + .3)) / 4) * 4; rm = ri + sz[0] / 2; out.append(dict(name=name, poles=p, rm=rm, shape="block", size=sz, h=h, Br=Br, iron=False, halbach=True, eur=4 * p * eur + 4 * disc_eur(2 * rm + sz[0] + 19, 8) + 30, mag_eur=4 * p * eur, steel=8, mag_kg=4 * p * sz[0] * sz[1] * h * 7.5e-6))      # aluminum plates and glue cost like steel plus 30 EUR, ESTIMATE
        return out
    for name, (sh, sz, h, Br, eur) in MAG.items():
        for p in (16, 20, 24, 28, 32, 36):
            for f in (1., 1.12):
                rm = max((p * (sz[1] + 3) / 2 / math.pi + (sz[0] / 2 if sh == "block" else 0)) * f, 65.5 + sz[0] / 2); d = 2 * rm + sz[0] + 19
                if d > 400: continue
                t = next(t for t in (4, 5, 6, 8, 10, 12, 15) if t >= Br * 2 * h / (2 * h + 12) * sz[1] * sz[0] / (sz[0] + 6) / 2 / 1.5)      # thick enough for about 1.5 T, see steel_check
                out.append(dict(name=name, poles=p, rm=round(rm, 1), shape=sh, size=sz, h=h, Br=Br, iron=True, eur=2 * p * eur + 2 * disc_eur(d, t), mag_eur=2 * p * eur, steel=t, mag_kg=2 * p * sz[0] * sz[1] * h * (math.pi / 4 if sh == "disc" else 1) * 7.5e-6))
    return out
def power(rt, m, rpm, shaft):
    """DC power at a given shaft power, fast estimate for the search, air 25 C; coil temperature at 35 C air."""
    p = shaft * .8
    for _ in range(12): l, T, di = quick(rt, m, rpm, max(p, 5.), 25.); p = .5 * p + .5 * (shaft - drag(rt, rpm) - l - di)
    return (p, quick(rt, m, rpm, p)[1]) if p > 5 else (0., 999.)
def report(rt, m, b, rpm, shaft=WHEEL_W):
    a, h = full(rt, m, rpm, shaft=shaft, Ta=25.), full(rt, m, rpm, shaft=shaft, Ta=35.); g = dict(rt, gap=m["gap"]); F = pull(g); th = lambda x: round(x, 1)
    return dict(rpm=rpm, dc_w=th(a["p_dc"]), generator_eff=round(a["p_dc"] / shaft, 3), volts=th(a["v_dc"]), coil_35c=round(h["T_coil"]), copper_w=th(a["p_copper"]), eddy_w=th(a["p_eddy"]), diode_w=th(a["p_diode"]), magnets=rt["name"], poles=rt["poles"], magnet_kg=round(rt["mag_kg"], 2), magnet_eur=round(rt["mag_eur"]), disc_mm=round(disc_mm(rt)), plate_mm=rt["steel"], gap_mm=round(m["gap"], 1), b1_t=round(m["b1"], 2),
                copper_kg=round(m["cu_kg"], 2), stator_mm=round(2 * m["Ro"]), winding=None if b else dict(coils=rt["poles"] * 3 // 4, turns=round(m["turns"]), wires_of_05_mm=round(m["leg"] * m["coil_h"] * FILL / m["turns"] / (math.pi / 16)), leg_mm=m["leg"], stator_body_mm=round(m["coil_h"] + 1.2, 1)), boards=b and f"{b[0]} x {b[1]} layers", track_mm=m.get("track"), ohm_20c=round(m["R20"], 3), pull_n=round(F), sag_mm=round(sag(rt, F, rt["steel"]) * (1 if rt["iron"] else 3), 2), extra_eur=round(extra_eur(rt, m, b)))
def search(kind):
    """Cheapest generator at every speed that gives at least 100 W from the same water and stays below 65 C in 35 C air; also the one with the best price per yearly kWh. The fast estimate reads about 1 W too high, hence 101.2."""
    global layers; plain, cache = layers, {}; res = {}
    def layers(rt, r, zs, zmax, nq=6):
        k = tuple(rt[x] for x in ("poles", "rm", "size", "h", "Br", "gap", "iron")) + (len(zs),)
        if k not in cache: cache[k] = plain(rt, r, zs, zmax, nq)
        return cache[k]
    R = rotors("Halbach" in kind); board, hope = kind.startswith("board"), "hopeful" in kind; clear, links = (1., 1.) if hope else (1.6, 1.1)
    for rpm in SPEEDS:
        if (board or "Halbach" in kind) and rpm in (180, 264, 308) or hope and rpm in (350, 600, 865): continue
        ok = []
        for rt in R:
            for b in (STACKS if board else (9.8, 13., 17.)):
                m = board_stator(rt, clear, *b, .14, rpm, links=links, overs=(8, 12), real=not hope) if board else wound_stator(rt, 2., b, rpm, overs=(8, 12)); p, T = power(rt, m, rpm, WHEEL_W) if m else (0, 999)
                if T <= 65 and p >= 101.2: ok.append((extra_eur(rt, m, b if board else None), p, rt, m, b if board else None))
        if ok:
            c = min(ok, key=lambda x: x[0]); v = min(ok, key=lambda x: (MACHINE - BELT + COUPLING + x[0]) / (506 + 4.45 * (x[1] - 100))); res[rpm] = dict(cheapest=report(*c[2:], rpm), best_value=report(*v[2:], rpm)); res[rpm]["_parts"] = (v[2], v[3])
            if board: res[rpm]["extra_eur_if_the_boards_were_free"] = round(min(x[0] - boards_eur(x[4][1], x[4][0], 2 * x[3]["Ro"] + 20) for x in ok))
    layers = plain; return kind, res

# ---------------------------------------------------------------- money and the main program
def money(x, kwh):
    cost = MACHINE - BELT + COUPLING + x["extra_eur"]; k = kwh(x["dc_w"]); left = k * PRICE - (UPKEEP - BELT_SPARE); return dict(x, machine_eur=round(cost), kwh_a=round(k), eur_per_yearly_kwh=round(cost / k, 2), payback_y=round(cost / left, 1))
def steel_check():
    """Real steel in place of ideal mirrors: 3-D field with a magnetizing curve, script em_fem3d.py of version 1. Runs only with the word steel on the command line, about 10 s."""
    from dataclasses import replace; from em_fem3d import solve_fem, probe_Bz; from afpm_core import Geom; out = []
    for p, rm, sz, h, Br, t in ((20, 120., (30., 30.), 10., 1.43, 8.), (20, 98.8, (30., 20.), 10., 1.32, 5.)):
        s = solve_fem(replace(Geom(), poles=p, r_mean=rm, shape="block", mag_r=sz[0], mag_t=sz[1], mag_h=h, Br=Br, stator_h=11., clear=2., iron_h=t), rm / 2, rm + sz[0] / 2 + 9.5, lc=2.5); r = np.linspace(rm - sz[0] / 2 - 8, rm + sz[0] / 2 + 8, 15); th = (np.arange(8) + .5) * s["a"] / 8; A, T = np.meshgrid(r, th, indexing="ij"); P = np.stack([A * np.cos(T), A * np.sin(T), 0 * A + .01], -1).reshape(-1, 3)
        f = lambda b: float((b.reshape(A.shape) @ np.cos(p / 2 * th) * r).sum()); out.append(dict(magnet_mm=[*sz, h], poles=p, steel_mm=t, flux_against_mirror_model_pct=round(100 * (f(probe_Bz(s, P)) / f(field(dict(poles=p, rm=rm, shape="block", size=sz, h=h, Br=Br, gap=15., iron=True), P)[:, 2]) - 1), 1), steel_t_p95=round(s["Bfe_p95"], 2), steel_t_max=round(s["Bfe_max"], 2)))
    return out
def chart(C2, worth):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    BLUE, ORANGE, INK, MUT = "#257de0", "#f47230", "#1b1f24", "#5a6270"; plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
    f = plt.figure(figsize=(10, 5.9), dpi=130); a = f.add_axes([.085, .11, .70, .70]); f.text(.03, .945, "A generator without a belt: wound coils cost far less than circuit boards", fontsize=16, weight="bold"); f.text(.03, .892, "Extra cost of the cheapest generator that gives about 100 W from the same water, against today's generator. Calculated, not built", fontsize=11.5, color=MUT)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color("#b8bec6"); a.grid(axis="y", color="#e4e7eb", lw=1); a.set_axisbelow(True); a.tick_params(length=0)
    for kind, col, ls, txt in (("board Halbach", ORANGE, (0, (4, 2)), "boards, Halbach discs"), ("board", ORANGE, "-", "boards, steel discs"), ("wound Halbach", BLUE, (0, (4, 2)), "wound coils, Halbach discs"), ("wound", BLUE, "-", "wound coils, steel discs")):
        x = [n for n in C2[kind] if n < 865]; y = [C2[kind][n]["cheapest"]["extra_eur"] for n in x]; a.plot(x, y, color=col, ls=ls, lw=2.2, marker="o", ms=7, mec="white", mew=1.5); a.annotate(txt, (x[-1], y[-1]), (12, 0), textcoords="offset points", va="center", fontsize=11.5, annotation_clip=False)
    a.axhline(worth, color=INK, lw=1.4, ls=(0, (1, 2))); a.text(172, worth + 12, "saved by leaving out the belt", fontsize=11, va="bottom", color=INK)
    a.set(xlim=(170, 610), ylim=(0, None), xlabel="speed of the water wheel and the generator, rpm", ylabel="EUR"); f.savefig(H + "/circuit_board_stator.png"); plt.close(f)

if __name__ == "__main__":
    import time; from concurrent.futures import ProcessPoolExecutor; import low_drop as D; from house_gain import gain; t0 = time.time(); os.chdir(H); path = H + "/circuit_board_stator.json"
    old = json.load(open(path)) if os.path.exists(path) else {}; steel = steel_check() if "steel" in sys.argv else old.get("steel_check")
    grid = (0, 40, 70, 85, 95, 100, 105, 110, 115); g = [0.] + [gain(w) for w in grid[1:]]; kwh = lambda w: float(np.interp(w, grid, g)); print("house, 100 W:", round(kwh(100)), "kWh a year, slope at 100 W:", round((kwh(105) - kwh(95)) / 10, 2), "kWh per W")
    rows = check(); print("\nchecks"); [print("  ", r) for r in rows]
    uk = kentucky_as_our_generator(); print("\nKentucky motor on our wheel, belt-free:", uk)
    # case 1: same discs, 865 rpm, same shaft power
    SH = 117.43; base = full(PRESENT, present(), 865, shaft=SH, Ta=25.); one = [dict(stator="wound, version 1", dc_w=round(base["p_dc"], 1), coil_35c=round(full(PRESENT, present(), 865, shaft=SH)["T_coil"]), copper_kg=.54, volts=round(base["v_dc"], 1), water_l_s=18.9, boards_eur=None)]
    def case1(m, name, eur, **k): a, h = full(PRESENT, m, 865, shaft=SH, Ta=25.), full(PRESENT, m, 865, shaft=SH); s = full(PRESENT, m, 865, dc=100., Ta=25.)["p_shaft"]; return dict(stator=name, dc_w=round(a["p_dc"], 1), volts=round(a["v_dc"], 1), coil_35c=round(h["T_coil"]), copper_kg=round(m["cu_kg"], 2), copper_w=round(a["p_copper"], 1), eddy_w=round(a["p_eddy"], 1), gap_mm=round(m["gap"], 1), b1_t=round(m["b1"], 2), track_mm=m.get("track"), water_l_s=round(18.9 * s / 117.43, 1), boards_eur=eur and round(eur), **k)
    m = wound_stator(PRESENT, 2., 9.8, 865); one.append(case1(m, "wound, best coil shape and full 57 V", None)); hope = {}
    for case, clear, links, real in (("cautious", 1.6, 1.1, True), ("hopeful", 1.0, 1.0, False)):
        for N, L, th, oz in ((1, 4, 1.6, 4), (3, 4, 1.6, 2), (3, 4, 1.6, 3), (3, 4, 1.6, 4), (5, 4, 1.6, 4), (3, 6, 2.4, 4), (3, 10, 3.2, 4)): m = board_stator(PRESENT, clear, N, L, th, .035 * oz, 865, links=links, real=real); one.append(case1(m, f"{N} x {L} layers, {35 * oz} um", boards_eur(L, N, 230, oz), case=case)); hope[case, N, L, oz] = m
    v = 1.654 * present()["ke"] * float(S.BR_T(30)) * W(865) * .98 - 1.7; perfect = (SH - drag(PRESENT, 865)) / (1 + 1.7 / v); worth_perfect = (kwh(perfect) - kwh(100)) * 4.4; print("\ncase 1, same magnets, 865 rpm"); [print("  ", x) for x in one]; print(f"   a stator without any loss: {perfect:.1f} W, worth {worth_perfect:.0f} EUR at 4.4 EUR per yearly kWh")
    tiny = full(PRESENT, dict(present(), R20=present()["R20"] * .1, pe=0.), 865, shaft=SH, Ta=25.); print("   limiting case, a tenth of the resistance and no eddy loss:", round(tiny["p_dc"], 1), "W")
    m5 = hope["cautious", 5, 4, 4]; lo, hi = .05, 1.
    for _ in range(12): x = (lo + hi) / 2; lo, hi = (x, hi) if full(PRESENT, dict(m5, R20=m5["R20"] * x), 865, shaft=SH, Ta=25.).get("p_dc", 0) >= base["p_dc"] else (lo, x)
    # case 2
    turned = []                                                                                    # discs of version 1, only the winding is new
    for n in SPEEDS:
        m = wound_stator(PRESENT, 2., 9.8, n); lo2, hi2 = 5., 130.
        for _ in range(12): x = (lo2 + hi2) / 2; s = full(PRESENT, m, n, dc=x); lo2, hi2 = (x, hi2) if s.get("reachable") and s["T_coil"] <= 65 else (lo2, x)
        turned.append(dict(rpm=n, most_dc_w_at_65c=round(lo2)))
    with ProcessPoolExecutor(2) as pool: C2 = dict(pool.map(search, ("board", "board hopeful", "wound", "board Halbach", "wound Halbach")))
    parts = {k: {n: x.pop("_parts") for n, x in r.items()} for k, r in C2.items()}; saved = BELT - COUPLING; print("\ndiscs of version 1 with a new winding, no belt:", turned)
    for k, r in C2.items():
        for n in r: r[n] = {a: money(b, kwh) if isinstance(b, dict) else b for a, b in r[n].items()}; [print(k, n, a, b) for a, b in r[n].items()]
    # what the single unknowns do to the wound generator without belt at 212 rpm
    rt, m = parts["wound"][212]; sens = {}; p = lambda q, mm=m, s=WHEEL_W: round(power(q, mm, 212, s)[0], 1); ref = p(rt)
    for txt, r_, e_, sh in (("as calculated", 1, 1, 1), ("15 % less copper in the coils", 1 / .85, 1, 1), ("30 % less copper in the coils", 1 / .7, 1, 1), ("field 5 % weaker", 1, .95, 1), ("eddy loss twice as high", 1, 1, 1)): mm = dict(m, R20=m["R20"] * r_, ke=m["ke"] * e_, pe=m["pe"] * (2 if "eddy" in txt else 1)); sens[txt] = dict(dc_w=p(rt, mm), coil_35c=round(power(rt, mm, 212, WHEEL_W)[1]))
    belts = {f"belt {b} %": round(100 * b / 95, 1) for b in (90, 93, 95, 97, 98)}; print("\nsensitivity, wound, 212 rpm", sens, "\nbelt machine from the same water:", belts)
    pay = lambda cost, k, up: round(cost / (k * PRICE - up), 1); reference = dict(dc_w=100, machine_eur=MACHINE, kwh_a=round(kwh(100)), eur_per_yearly_kwh=round(MACHINE / kwh(100), 2), payback_y=pay(MACHINE, kwh(100), UPKEEP)); flip = {}
    for n, r in C2["wound"].items(): need = MACHINE / (r["best_value"]["machine_eur"] / kwh(r["best_value"]["dc_w"])); flip[n] = round(95 * float(np.interp(need, g, grid)) / 100, 1)      # belt efficiency at which both machines cost the same per yearly kWh
    x = C2["wound"][212]["best_value"]; bad = report(rt, dict(m, R20=m["R20"] / .85, ke=m["ke"] * .95), None, 212); cases = dict(cautious=dict(assumes="15 % less copper, field 5 % weaker, extra parts 25 % dearer, against a belt of 97 %", dc_w=bad["dc_w"], coil_35c=bad["coil_35c"], eur_per_yearly_kwh=round((x["machine_eur"] + .25 * x["extra_eur"]) / kwh(bad["dc_w"]), 2), belt_machine_dc_w=round(100 * 97 / 95, 1), belt_machine_eur_per_yearly_kwh=round(MACHINE / kwh(100 * 97 / 95), 2)),
        hopeful=dict(assumes="as calculated, against a belt of 93 %", dc_w=x["dc_w"], coil_35c=x["coil_35c"], eur_per_yearly_kwh=x["eur_per_yearly_kwh"], belt_machine_dc_w=round(100 * 93 / 95, 1), belt_machine_eur_per_yearly_kwh=round(MACHINE / kwh(100 * 93 / 95), 2))); print("reference", reference, "\nbelt efficiency at which both cost the same:", flip, "\n2 m, wound, no belt:", cases)
    drops = []
    for drop, n in ((1.5, 180), (2., 212), (3., 264), (4., 308)):
        net = D.net_head(drop, .2); q = WHEEL_W / D.ETA_WHEEL["measured"] / (9810 * net) * 1000; x = C2["wound"][n]["best_value"]; drops.append(dict(drop_m=drop, rpm=n, water_l_s=round(q, 1), belt_dc_w=100, direct_dc_w=x["dc_w"], water_for_100w=round(q * 100 / x["dc_w"], 1), extra_eur=x["extra_eur"], eur_per_yearly_kwh=x["eur_per_yearly_kwh"]))
    wheels = []
    for n in (350, 500, 600):
        d = .2
        for _ in range(30): d = 60 / (math.pi * n) * D.RIM * math.sqrt(2 * 9.81 * D.net_head(2., d))
        net = D.net_head(2., d); q = WHEEL_W / D.ETA_WHEEL["measured"] / (9810 * net); wheels.append(dict(rpm=n, wheel_mm=round(d * 1000), width_mm=round(D.width(q, net, d) * 1000), nozzle_gap_mm=round(D.JET * d * 1000, 1), water_l_s=round(q * 1000, 1)))
    print("\nwound, no belt, by drop"); [print("  ", x) for x in drops]; print("wheel that turns faster at 2 m"); [print("  ", x) for x in wheels]; print("\nsteel check", steel); worst = max(x["dc_w"] for r in C2.values() for y in r.values() for x in y.values() if isinstance(x, dict)); assert worst < WHEEL_W, "more out than in"
    json.dump(dict(evidence="[CALC] and [SIM], nothing was built", checks=rows, case_1_same_magnets_865_rpm=one, stator_without_loss=dict(dc_w=round(perfect, 1), worth_eur=round(worth_perfect), tenth_of_resistance_dc_w=round(tiny["p_dc"], 1)), five_boards_need_this_share_of_their_resistance_to_equal_wire=round(lo, 2), case_2_version_1_discs_new_winding=turned, reference=reference, case_2_no_belt=C2, wound_212_rpm_cases=cases, belt_efficiency_of_equal_price_pct=flip, saved_without_belt_eur=saved, sensitivity_wound_212=sens, belt_machine_dc_w=belts, by_drop_wound_no_belt=drops, faster_wheels_at_2_m=wheels, house_kwh_per_year={w: round(k, 1) for w, k in zip(grid, g)}, kentucky_motor_on_our_wheel=uk, steel_check=steel), open(path, "w"), indent=1)
    chart(C2, saved); print(round(time.time() - t0), "s")
