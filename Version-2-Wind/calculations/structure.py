"""Strength and storm safety of the wind generator: loads, blades, hub, frame, furling tail, brake, coil temperature, mast.
Evidence: [CALC] formulas, [SIM] time simulation of yaw, tail and rotor speed, plate and beam models. Nothing has been built or tested.
Run from this folder: ../../Magnetic-Generator/.venv/bin/python -B structure.py     writes structure.json (with furl_curve for wind_power.py) and ../images/furling.png
structure.py 48     same calculation for another design gust in m/s, prints the safety factors and writes nothing
Loads after the simplified load model of IEC 61400-2 and, where a tail is involved, from the simulation. Sources are listed in structure.md."""
import json, math, os, sys, time
import numpy as np, numba as nb
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H)
from wind_rotor import Rotor, RHO, NU
t0 = time.time(); P = json.load(open(H + "/../design_params.json")); GE, DE = P["generator"], P["derived"]; rad, deg, pi = math.radians, math.degrees, math.pi
OUT = dict(evidence="[CALC] and [SIM]; nothing built or tested"); SF = []; G = 9.81; RPM = 30 / pi
def sf(part, case, load, value, limit, unit, want, note=""):
    s = limit / max(value, 1e-9); SF.append(dict(part=part, case=case, load=load, value=round(float(value), 2), limit=round(float(limit), 2), unit=unit, safety=round(float(s), 2), wanted=want, ok=bool(s >= want), note=note)); return s
# ------------------------------------------------------------------ sizes chosen here (mm, kg, N m); the reasons are in structure.md
S = dict(offset=170., rotor_x=223.5, stator_x=161., tilt=4., root_r=160., hub_height=8.5, furl=dict(hinge_x=-251., hinge_y=31., boom=1500., vane=(500., 1000.), weight_moment=71., hinge_deg=11., lowest_deg=42., rest_deg=25., travel_deg=112., steel_stop_deg=117., rubber_Nm_per_rad=9000., damper=0., yaw_friction=5.),
         tubes=[dict(od=30., id=27., r0=98., r1=340., E=90e9, rho=1600.), dict(od=25., id=22., r0=98., r1=545., E=90e9, rho=1600.), dict(od=20., id=17., r0=98., r1=725., E=90e9, rho=1600.), dict(od=15., id=12., r0=325., r1=865., E=90e9, rho=1600.), dict(od=10., id=0., r0=500., r1=1030., E=120e9, rho=1600.)],
         stud=dict(d=16., core=13.5, r0=62., r1=240.), sleeve=dict(a=35., t=2., r0=98., r1=158.), mast=dict(d=76.1, t=3.6, fy=235e6, guy_h=7.15, anchor_r=5.), rope=dict(d=8., A=23.6e-6, mbf=.332 * 64 * 1770., E=95e9))
CF_T, CF_C, TAU_CF = 750e6, 600e6, 50e6                     # roll wrapped carbon tube: tension, compression: the seller states them for 50 and 63 mm tubes, UNVERIFIED for our sizes; shear between the layers ESTIMATE
rot = Rotor(P["rotor"]["diameter"] / 1e3, P["rotor"]["tip_speed_ratio"]); R, A = rot.R, pi * rot.R ** 2; R0 = S["root_r"] / 1e3
# ================================================================== 1  wind class
V50 = float(sys.argv[1]) if len(sys.argv) > 1 else 45.; VREF, VAVE = round(V50 / 1.4 - .05, 0) if V50 == 45 else round(V50 / 1.4, 1), 7.;                                                       # wind zone 4 on the mainland, coast included
VD = 1.4 * VAVE; q50 = .5 * RHO * V50 ** 2
OUT["wind_class"] = dict(standard="IEC 61400-2, special class S: gust of wind zone 4 on the mainland, 45 m/s; the 10 minute mean is the gust / 1.4; stronger than class IV (42 m/s), weaker than class III (52.5 m/s)", V_ref=VREF, V_ave=VAVE, V_design=VD, V_e50=V50, I15=.18, gust_pressure_Pa=round(q50),
                         germany="gust speed that belongs to the pressure of DIN EN 1991-1-4/NA up to 10 m height, m/s", zones={z: round(math.sqrt(2 * p * 1e3 / 1.25), 1) for z, p in (("zone 1 inland", .50), ("zone 2 inland", .65), ("zone 3 inland", .80), ("zone 4 inland", .95), ("zone 4 coast", 1.25), ("North Sea islands", 1.40))})
# ================================================================== 2  blade: mass, stiffness
CADM = [[131., 1.05], [340., 1.05], [400., 1.026], [451., 1.02], [571., .992], [651., .964], [691., .895], [771., .795], [851., .704], [931., .609], [1011., .532], [1091., .462], [1171., .37], [1200., .33]]      # g per mm of the printed shell from the CAD model (ASA, 3 walls, 10 % infill)
rb = np.linspace(R0, 1.2, 105); rm = (rb[1:] + rb[:-1]) / 2; dl = np.diff(rb); x, y = np.array(CADM).T
def ring(o, i): return pi / 4 * (o ** 2 - i ** 2), pi / 64 * (o ** 4 - i ** 4)
def on(t, r): return (r * 1e3 >= t["r0"]) & (r * 1e3 <= t["r1"])
def spar(r):
    EI = np.zeros_like(r); EA = np.zeros_like(r); m = np.zeros_like(r)
    for t in S["tubes"]: a, i = ring(t["od"] / 1e3, t["id"] / 1e3); k = on(t, r); EI += k * t["E"] * i; EA += k * t["E"] * a; m += k * a * t["rho"]
    k = r * 1e3 <= S["stud"]["r1"]; a, i = ring(S["stud"]["core"] / 1e3, 0); return EI + k * 210e9 * i, EA + k * 210e9 * a, m + k * 1.33 + .075 * (r < 1.03)     # 75 g/m glue ESTIMATE
EIs, EAs, ms = spar(rm); msh = np.interp(rm * 1e3, x, y); mb = msh + ms; ch, thk = np.interp(rm, rot.r, rot.c), np.interp(rm, rot.r, rot.c * (.16 - .06 * rot.t)) * np.interp(rm, [.34, .40], [1.1, 1.]); EIsh = 2.0e9 * .9 * ch * 2 * 1.35e-3 * (.36 * thk) ** 2      # printed shell, 2.0 GPa, only for the deflection
CUT = np.array(P["rotor"]["segment_cuts"][1:-1]) / 1e3; SHARE = np.where(np.min(abs(rm[:, None] - CUT), 1) < .04, .4, .8)          # part of the shell stiffness that is counted for the strength: less near the glued joints
m_b = float((mb * dl).sum()); r_cg = float((mb * rm * dl).sum() / m_b); I_b = float((mb * rm ** 2 * dl).sum()); m_root = 2.0 * .060 + 1.33 * .098 + .45 * .067 + .035 ** 2 * .064 * 7850       # sleeve, stud, tubes and anchor block inside the hub
Aproj = float((ch * dl).sum()); RD, TD, RMG = GE["disc_od"] / 2e3, GE["disc_thickness"] / 1e3, GE["magnet_center_radius"] / 1e3; m_disc = 2 * pi * (RD ** 2 - .031 ** 2) * TD * 7850; J_gen = m_disc * (RD ** 2 + .031 ** 2) / 2 + DE["magnets_kg"] * RMG ** 2 + .02; J = 3 * I_b + J_gen
OUT["blade"] = dict(mass_outside_the_hub_kg=round(m_b, 3), center_of_gravity_radius_mm=round(r_cg * 1e3), inertia_kgm2=round(I_b, 3), mass_in_the_hub_kg=round(m_root, 3), side_area_m2=round(Aproj, 3), rotor_inertia_with_generator_kgm2=round(J, 3))
# ================================================================== 3  rotor in yaw
EPS = np.arange(0, 91, 10.); LAM = np.array([.05, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7, 8, 9, 10, 11, 12.])
def yawed(v=9., nt=12, it=80):
    """blade element momentum model with the rotor turned out of the wind: Glauert momentum, skewed wake after Pitt and Peters with its feedback on the yaw moment. Coefficients on EPS x LAM."""
    e = np.radians(EPS)[:, None, None, None]; L = LAM[None, :, None, None]; r = rot.r[None, None, :, None]; th = (np.arange(nt) + .5) * 2 * pi / nt; c_, s_ = np.cos(th), np.sin(th); ch = rot.c[None, None, :, None]; tw = np.radians(rot.tw)[None, None, :, None]; bl = rot.t[None, None, :, None]; dr = rot.dr[None, None, :, None]; use = (rot.r > R0 - .02)[None, None, :, None]
    om = L * v / R; ce, se = np.cos(e), np.sin(e); a = np.full((len(EPS), len(LAM), len(rot.r), 1), .1); ap = np.zeros_like(a); g = np.zeros((len(EPS), len(LAM), 1, 1)); h = g.copy(); wr = (rot.r * rot.dr)[None, None, :, None]; wr = wr / wr.sum(); Q0 = .5 * RHO * v * v * A
    for _ in range(it):
        am = (a * wr).sum((2, 3), keepdims=True); chi = np.clip((.6 * am + 1) * e, 0, 1.5); al = np.clip(a + r / R * (g * c_ + h * s_), -.5, 1.3); un = v * (ce - al); ut = om * r * (1 + ap) - v * se * s_; w2 = un ** 2 + ut ** 2; ph = np.arctan2(un, ut); ang = (np.degrees(ph - tw) + 180) % 360 - 180
        neg, back = ang < -6, abs(ang) > 90; aa = np.where(back, 180 - abs(ang), np.where(neg, abs(ang), ang)); cl, cd = rot.pol(np.broadcast_to(bl, ph.shape), np.sqrt(w2) * ch / NU, aa); big = aa > 30; q = np.radians(aa); cl = np.where(big, 1.1 * np.sin(2 * q), cl); cd = np.where(big, .02 + 1.8 * np.sin(q) ** 2, cd) * rot.rough; cl = np.where(neg, -cl * np.where(aa < 12, .6, .8), cl); cl = np.where(back, -np.sign(ang) * abs(cl), cl)
        cn, ct = cl * np.cos(ph) + cd * np.sin(ph), cl * np.sin(ph) - cd * np.cos(ph); q = .5 * RHO * w2 * ch * use; dN, dT = q * cn, q * ct; sp = np.maximum(abs(np.sin(np.arctan2(v * np.maximum(ce - a, .05), om * r))), .03); F = np.maximum(2 / pi * np.arccos(np.clip(np.exp(-1.5 * (R - r) / (r * sp)), 0, 1)), .1)
        X = np.clip(a / np.maximum(ce, .05), 1e-3, 1.5); wk = np.sqrt((np.where(X < .4, 1 - X, (.889 - .444 * X + 1.556 * X ** 2) / (4 * X)) * ce) ** 2 + se ** 2); mom = lambda f: 3 * (f * dr).sum(2).mean(-1)[..., None, None]; fb = 2 / (1 + np.cos(chi)) / np.maximum((wk * wr).sum((2, 3), keepdims=True), .3)
        g += .1 * (am * np.tan(chi / 2) * 15 * pi / 32 + mom(dN * r * c_) / Q0 / R * fb - g); h += .1 * (mom(dN * r * s_) / Q0 / R * fb - h)
        a += .15 * (np.clip(3 * dN.mean(-1, keepdims=True) / (pi * r * RHO * v * v) / (4 * F * np.maximum(wk, .08)), -.3, 1.) - a); ap += .15 * (np.clip(3 * dT.mean(-1, keepdims=True) / (8 * pi * r * r * RHO * np.maximum(om, .5) * v * np.maximum(wk, .08) * F), -.5, 1.) - ap)
    m = lambda f: mom(f)[..., 0, 0] / Q0; MB = (dN * np.maximum(r - R0, 0) * dr).sum(2); return dict(CT=np.maximum(m(dN), 0), CQ=m(dT * r) / R, CM=m(dN * r * c_) / R, CY=m(dT * s_), CB=MB.max(-1) / Q0 / R)
Y = yawed(); CP = (Y["CQ"] * LAM).max(1); cut = np.cos(np.radians(EPS)); cut = np.minimum(1, np.maximum(cut, 1e-3) ** 2 / np.maximum(CP / CP[0], 1e-3)); cut[8:] = cut[7]        # power in yaw held to cos^2, the middle of published values 1.3 to 2.5
def table(moment=1.):
    """tables over the full circle; 'moment' scales the calculated self-righting yaw moment of the rotor"""
    T = []
    for k, s in (("CT", -1), ("CQ", 0), ("CM", 0), ("CY", 1), ("CB", 0)):
        a = Y[k] * (cut[:, None] if k != "CY" else 1) * (moment if k == "CM" else 1); b = a[:-1][::-1]; T.append(np.vstack([a, s * b if s else np.minimum(b, 0)]))
    return np.array(T)
BASE, LATE, EARLY = table(.25), table(1.), table(0.)          # BASE turns somewhat later than the field tests of 2.4 m machines (see check_against_field_tests), LATE = the tail turns late (worst for the loads), EARLY = turns early
# ================================================================== 4  generator: inductance, charging, brake
def inductance():
    """Neumann integral of the 12 coils between two steel discs (mirror images), synchronous value per phase in henry"""
    lw, hc = GE["coil_leg_width"], GE["stator_thickness"] - 2 * GE["stator_skin"]; d, z = lw * np.array([1, 3, 5]) / 6, hc * np.array([-.25, .25]); n = GE["turns"] / 6; D = GE["magnet_face_to_face"] + 20; gmd = .2235 * (lw / 3 + hc / 2); rc_, hr, ht = GE["magnet_center_radius"], GE["coil_hole_radial"] / 2, GE["coil_hole_tangential"] / 2
    def loop(d, z, k):
        ri, ro, h = rc_ - hr - d, rc_ + hr + d, (ht + d) / rc_; s = np.linspace(0, 1, 15)[:-1]; r = np.r_[ri + (ro - ri) * s, np.full(14, ro), ro - (ro - ri) * s, np.full(14, ri)]; a = np.r_[np.full(14, -h), -h + 2 * h * s, np.full(14, h), h - 2 * h * s] + k * pi / 6; p = np.c_[r * np.cos(a), r * np.sin(a), np.full(len(r), z)]; e = np.roll(p, -1, 0) - p; return p + e / 2, e
    M = np.zeros(12); src = [loop(a, b, 0) for a in d for b in z]
    for k in range(12):
        for a in d:
            for b in z:
                p, e = loop(a, b, k)
                for i in range(-4, 5):
                    p2 = p.copy(); p2[:, 2] = i * D + (b if i % 2 == 0 else -b)
                    for q, f in src: M[k] += n * n * 1e-10 * ((e @ f.T) / np.sqrt(((p2[:, None] - q[None]) ** 2).sum(-1) + gmd ** 2)).sum()
    return 4 * (M[[0, 3, 6, 9]].sum() - M[[1, 4, 7, 10]].sum())
LS = inductance(); KE = DE["ke_phase_peak_Vs_per_rad"]; R20 = DE["phase_resistance_20C_ohm"]; Rf = lambda T: R20 * (1 + .00393 * (T - 20)); RC, RC2 = .0178 * 10 / 4, 2 * .0178 * 25 / 10; VDC = 26.5 + 1.9         # RC: one wire 4 mm2 in the mast, 10 m; RC2: plus and minus 10 mm2 to the house, 25 m; rectifier and brake sit in the box at the mast foot
def gen(T=70.): return np.array([1.654 * KE, VDC, 2 * (Rf(T) + RC) + RC2, 3 * 8 * LS / pi, Rf(T) + RC, 8 * LS, KE])
def charge(om, k): I = np.maximum(0, k[0] * om - k[1]) / (k[2] + k[3] * om); return k[0] * I - k[3] * I * I, I          # torque and battery current
def short(om, k): return 1.5 * k[6] ** 2 * om * k[4] / (k[4] ** 2 + (k[5] * om) ** 2)
KG = gen()
# ================================================================== 5  simulation of yaw, tail and rotor speed
YDAMP = .4 * .75 * RHO * 5.5 * float((rot.c * rot.r ** 3 * rot.dr).sum())          # N m s2: the turning blades resist a yaw motion; 0.4 for the reaction of the inflow, ESTIMATE
I_head = 3.94                                                  # kg m2 about the yaw axis without tail, from the CAD model
@nb.njit
def look(T, k, eps, lam):
    e = abs(eps) % 360.; e = 360. - e if e > 180. else e; i = min(int(e / 10.), 17); f = e / 10. - i; l = min(max(lam, .05), 12.); j = 0
    while j < 16 and LAM[j + 1] < l: j += 1
    g = (l - LAM[j]) / (LAM[j + 1] - LAM[j]); v = (1 - f) * ((1 - g) * T[k, i, j] + g * T[k, i, j + 1]) + f * ((1 - g) * T[k, i + 1, j] + g * T[k, i + 1, j + 1]); return -v if eps < 0 and (k == 2 or k == 3) else v
@nb.njit
def sim(T, p, V, phi, dt, mode, om, kg, every, psi=0., lock=False):
    """head and tail as two linked bodies in plan view, rotor speed, gravity on the inclined hinge, vane partly in the wake. mode 0 no load, 1 charging, 2 shorted. Returns samples and the largest values."""
    e, Lx, xh, yh, l, Sv, AR, W, c, beta, g0, delta, gmax, I1, J, wake, tilt, Ib, gst, krub, chd, fr0 = p; m = W / 9.81 / c; Ic = m * (.45 * l) ** 2; M22 = Ic + m * c * c; Kp = 2 * math.pi * AR / (2 + math.sqrt(AR * AR + 4)); al = psi + delta; pd = 0.; ad = 0.; O = np.zeros((len(V) // every + 1, 12)); X = np.zeros(12); n = 0
    for i in range(len(V)):
        v = V[i]; q = .5 * RHO * v * v; eps = psi - phi[i]; ed = math.degrees(math.atan2(math.sin(eps), math.cos(eps))); lam = om * R / max(v, .5); Th = q * A * look(T, 0, ed, lam); Qa = q * A * R * look(T, 1, ed, lam)
        if mode[i] == 1: I = max(0., kg[0] * om - kg[1]) / (kg[2] + kg[3] * om); Qg = kg[0] * I - kg[3] * I * I
        elif mode[i] == 2: Qg = 1.5 * kg[6] ** 2 * om * kg[4] / (kg[4] ** 2 + (kg[5] * om) ** 2)
        else: Qg = 0.
        Qf = (.4 + .002 * om) * math.tanh(om / .5); om += dt * (Qa - Qg - Qf) / J; cp, sp, ca, sa = math.cos(psi), math.sin(psi), math.cos(al), math.sin(al)
        My = Th * e + q * A * (R * look(T, 2, ed, lam) + Lx * look(T, 3, ed, lam)) + q * .13 * math.cos(eps) * abs(math.cos(eps)) * e - (Qg + Qf) * math.sin(tilt) - YDAMP * om * pd
        hx, hy = cp * xh - sp * yh, sp * xh + cp * yh; ux, uy, dx, dy = -ca, -sa, sa, -ca; rx, ry = hx + l * ux, hy + l * uy; wx, wy = -math.cos(phi[i]), -math.sin(phi[i]); bx, by = rx - (cp * Lx - sp * e), ry - (sp * Lx + cp * e); far = bx * wx + by * wy; side = abs(bx * wy - by * wx)
        kw = 1. if far <= 0 else 1 - .5 * (1 + math.tanh((R * abs(math.cos(eps)) - side) / (.12 * R))) * wake * .5 * (1 - math.sqrt(max(1 - min(look(T, 0, ed, lam), .96), 0.))) * (1 + far / math.sqrt(far * far + R * R))
        Ux, Uy = kw * v * wx - (-pd * hy + ad * l * dx), kw * v * wy - (pd * hx + ad * l * dy); Un, Ut = -Ux * uy + Uy * ux, Ux * ux + Uy * uy; av = math.atan2(abs(Un), abs(Ut)); N = .5 * RHO * (Un * Un + Ut * Ut) * Sv * min(Kp * math.sin(av) * math.cos(av) + math.pi * math.sin(av) ** 2, 1.25) * (1 if Un > 0 else -1); Fx, Fy = -N * uy, N * ux
        gam = delta - (al - psi); gd = pd - ad; stop = 0.
        if gam < 0: stop = -(krub * -gam + 25 * max(-gd, 0.) + 4e4 * max(-gam - (gst - gmax), 0.))
        if gam > gmax: stop = krub * (gam - gmax) + 25 * max(gd, 0.) + 4e4 * max(gam - gst, 0.)
        tau = W * math.sin(beta) * math.sin(gam + g0) + .8 * math.tanh(gd / .02) + chd * gd + stop; fr = fr0 * (1 + Th / 400.) * math.tanh(pd / .01)
        B1 = My - Fx * hy + Fy * hx - tau - fr + m * c * (-hy * ux + hx * uy) * ad * ad; B2 = l * (Fx * dx + Fy * dy) + tau + m * c * (hx * dx + hy * dy) * pd * pd; M11 = I1 + m * (hx * hx + hy * hy); M12 = m * c * (-hy * dx + hx * dy); D = M11 * M22 - M12 * M12
        if not lock: pd += dt * (B1 * M22 - B2 * M12) / D; ad += dt * (M11 * B2 - M12 * B1) / D; psi += pd * dt; al += ad * dt
        mr = look(T, 4, ed, lam) * q * A * R; gy = 2 * Ib * abs(pd) * om; vals = (om, Th, Qg, abs(pd), mr + gy, gy, abs(N), abs(stop), abs(pd) * om, abs(gam), abs(ed), Qa)
        if i * dt > 10:
            for j in range(12): X[j] = max(X[j], vals[j])
        if i % every == 0 and n < len(O): O[n] = (i * dt, v, ed, math.degrees(gam), om, Th, Qa, Qg, pd, N, tau, mr + gy); n += 1
    return O[:n], X
F = S["furl"]
def par(wm=1., **k):
    d = dict(e=S["offset"] / 1e3, Lx=S["rotor_x"] / 1e3, xh=F["hinge_x"] / 1e3, yh=F["hinge_y"] / 1e3, l=F["boom"] / 1e3, S=F["vane"][0] * F["vane"][1] / 1e6, AR=F["vane"][1] / F["vane"][0], W=F["weight_moment"] * wm, c=.88, beta=rad(F["hinge_deg"]), g0=rad(F["lowest_deg"]), delta=rad(F["rest_deg"]), gmax=rad(F["travel_deg"]), I1=I_head, J=J, wake=.8, tilt=rad(S["tilt"]), Ib=I_b, gst=rad(F["steel_stop_deg"]), krub=F["rubber_Nm_per_rad"], chd=F["damper"], fr0=F["yaw_friction"]); d.update(k); return np.array(list(d.values()))
VS = np.array([3., 4, 5, 6, 7, 8, 8.5, 9, 10, 11, 12, 13, 14, 16, 18, 20, 25, 32, 38, 45])
def steady(T, p, mode, vs=VS, dt=2e-3, kg=KG, hold=25.):
    n = int(hold / dt); V = np.repeat(vs, n); s = np.minimum(1, (np.arange(len(V)) % n) * dt); V = V * s + np.r_[np.full(n, vs[0]), V[:-n]] * (1 - s); O, _ = sim(T, p, V, np.zeros(len(V)), dt, np.full(len(V), mode), 10., kg, 10); k = len(O) // len(vs); return np.array([O[(i + 1) * k - 800:(i + 1) * k].mean(0) for i in range(len(vs))])
def turb(vm, sec=300., dt=2e-3, seed=1):
    """wind speed and direction with the turbulence of IEC 61400-2 (Kaimal spectrum, I15 = 0.18), along and across"""
    n = int(sec / dt); f = np.fft.rfftfreq(n, dt)[1:]; s1 = .18 * (15 + 2 * vm) / 3; g = np.random.default_rng(seed); o = []
    for s, L in ((s1, 8.1 * .7 * 8.5), (.8 * s1, 2.7 * .7 * 8.5)): Sf = 4 * s * s * L / vm / (1 + 6 * f * L / vm) ** (5 / 3) / (1 + (f * 2 * 2.4 / vm) ** 2); w = np.fft.irfft(np.r_[0, np.sqrt(Sf / 2 / sec) * np.exp(2j * pi * g.random(len(f)))] * n, n); o.append(w * s / w.std())
    return np.hypot(np.maximum(vm + o[0], .3), o[1]), np.arctan2(o[1], np.maximum(vm + o[0], .3))
cur = {n: {m: steady(T, par(), k) for m, k in (("charging", 1), ("no load", 0))} for n, T in (("expected", BASE), ("tail turns late", LATE), ("tail turns early", EARLY))}
def show(a): return dict(wind_m_s=VS.tolist(), yaw_deg=a[:, 2].round(1).tolist(), rpm=(a[:, 4] * RPM).round().tolist(), thrust_N=a[:, 5].round().tolist(), shaft_torque_Nm=a[:, 7].round(1).tolist(), shaft_power_W=(a[:, 7] * a[:, 4]).round().tolist())
OUT["furling_curves"] = {n: {m: show(a) for m, a in c.items()} for n, c in cur.items()}
# straight rotor for comparison and for the effective wind
def headon(v, load, T=BASE):
    o = np.linspace(1, 13 * v / R, 700); d = np.array([look(T, 1, 0., w * R / v) for w in o]) * .5 * RHO * v * v * A * R - load(o) - .4 - .002 * o; k = np.where((d[:-1] > 0) & (d[1:] <= 0))[0]; return o[k[0]] if len(k) else o[0]
vg = np.arange(3., 12.1, .5); Pg = np.array([(lambda w: charge(w, KG)[0] * w)(headon(v, lambda o: charge(o, KG)[0])) for v in vg])
kp = int(Pg.argmax()); Pmono = np.maximum.accumulate(Pg[:kp + 1])                                   # above this wind a rotor that faces the wind stalls, because the battery holds its speed
def eff(Pw, v): return np.minimum(np.interp(Pw, Pmono, vg[:kp + 1]), v)
VT = np.array([6., 8.5, 10, 12, 14, 17, 20, 25, 32])
turbm = {n: np.array([(lambda O: [(O[2500:, 7] * O[2500:, 4]).mean(), (O[2500:, 4]).mean() * RPM, (O[2500:, 7] ** 2).mean() ** .5])(sim(T, par(), *turb(v, 600., seed=11), 2e-3, np.ones(300000, np.int64), 15., KG, 10)[0]) for v in VT]) for n, T in (("expected", BASE), ("tail turns late", LATE), ("tail turns early", EARLY))}
pw = lambda n: cur[n]["charging"][:, 7] * cur[n]["charging"][:, 4]
ve = eff(pw("expected"), VS); vt = np.interp(VS, VT, eff(turbm["expected"][:, 0], VT)); w = np.clip((VS - 8.5) / 3.5, 0, 1); ve = ve * (1 - w) + w * vt
OUT["furl_curve"] = dict(evidence="[SIM] expected case; steady wind up to 8.5 m/s, above that mean power in turbulent wind (600 s each), held constant above 32 m/s", wind_m_s=[0.] + VS.tolist(), effective_m_s=[0.] + ve.round(2).tolist(), low_m_s=[0.] + eff(pw("tail turns early"), VS).round(2).tolist(), high_m_s=[0.] + eff(pw("tail turns late"), VS).round(2).tolist(), note="effective_m_s = wind that gives the same shaft power to a rotor that faces the wind. low and high: steady wind, tail turns early or late")
OUT["turbulent_mean"] = {n: dict(wind_m_s=VT.tolist(), shaft_power_W=t[:, 0].round().tolist(), rpm=t[:, 1].round().tolist(), torque_rms_Nm=t[:, 2].round(1).tolist()) for n, t in turbm.items()}
gt = par(1., W=55., beta=rad(20), g0=rad(45), delta=rad(20), gmax=rad(100), gst=rad(101), e=.125, l=1.45, S=.45, AR=1.8, xh=-.13, yh=0.)
kt = np.array([1.654 * 1.067, 28.4, 1.61, .0093, 0., 0., 1.067])          # generator of the usual home-built kind: about 0.6 ohm per phase, ESTIMATE; it does not hold the speed as firmly as ours
OUT["check_against_field_tests"] = dict(what="same model with the tail of a tested 2.4 m machine (weight moment 55 N m, hinge 20 degrees, rest 20 degrees; offset 125 mm UNVERIFIED; generator with 0.6 ohm per phase, ESTIMATE), shaft power W at 8, 10, 12, 14 m/s", **{n: np.interp((8, 10, 12, 14), VS, (lambda b: b[:, 7] * b[:, 4])(steady(T, gt, 1, kg=kt))).round().tolist() for n, T in (("yaw moment factor 0.25 (expected)", BASE), ("factor 1 (late)", LATE), ("factor 0 (early)", EARLY))}, measured="385 W at 8 m/s, 490 W at 10 m/s, about 525 W at 12.5 m/s into the battery; with 55 to 65 % efficiency about 600 to 700, 750 to 890, 800 to 950 W at the shaft")
print("sim 1", round(time.time() - t0, 1))
# ================================================================== 6  storms, gusts and faults in the simulation
def ramp(a, b, t1, dt_, total, dt=1e-3): t = np.arange(0, total, dt); s = np.clip((t - t1) / dt_, 0, 1); return a + (b - a) * (1 - np.cos(pi * s)) / 2
def turn(v): return 4 * math.degrees(math.atan(.18 * (15 + 2 * v) / 3 / (v * (1 + .1 * 2.4 / (.7 * 8.5)))))          # extreme direction change of IEC 61400-2, degrees
def one(T, V, phi, mode, om, dt=1e-3, psi=0., kg=KG): return sim(T, par(), np.asarray(V, float), np.asarray(phi, float), dt, np.full(len(V), mode) if np.isscalar(mode) else mode, om, kg, 10, psi)
WIND = {(v, s): turb(v, 300., seed=s) for v in (8.5, 12, 18, 25, VREF) for s in range(1, 7)}                          # six different storms of 5 minutes for every mean wind speed
def storms(T, v, mode, om): r_ = [one(T, *WIND[v, s], mode, om, dt=2e-3) for s in range(1, 7)]; return None, np.max([a[1] for a in r_], 0)
CASES = {}
for n, T in (("expected", BASE), ("tail turns late", LATE)):
    c = {}
    for v in (8.5, 12, 18, 25, VREF):
        for m, k in (("charging", 1), ("no load", 0)): c[f"turbulent wind {v:g} m/s, {m}"] = storms(T, v, k, 15.)
    V = ramp(8.5, 15., 20., 1., 45.); Z = np.zeros(len(V)); lost = np.where(np.arange(len(V)) < 20000, 1, 0)
    c["gust 8.5 to 15 m/s in 1 s, charging"] = one(T, V, Z, 1, 30.); c["gust 8.5 to 15 m/s in 1 s and the load is lost"] = one(T, V, Z, lost, 30.); c["load is lost at 8.5 m/s"] = one(T, Z + 8.5, Z, lost, 30.)
    c[f"storm front 8 to {VREF:g} m/s in 5 s, charging"] = one(T, ramp(8., VREF, 20., 5., 45.), Z, 1, 28.); c[f"storm front 8 to {VREF:g} m/s in 5 s, no load"] = one(T, ramp(8., VREF, 20., 5., 45.), Z, 0, 60.)
    c[f"gust {VREF:g} to {V50:g} m/s in 4 s, no load"] = one(T, ramp(VREF, V50, 25., 4., 45.), Z, 0, 30., psi=1.4)
    for v in (8.5, 15., VREF):
        for s in (1, -1): c[f"wind turns {s * turn(v):+.0f} degrees in 6 s at {v:g} m/s"] = one(T, Z + v, rad(s) * ramp(0., turn(v), 22., 6., 45.), 1, 28., psi=0. if v < 12 else 1.3)
    for v in (12, 18, VREF): c[f"brake closed, turbulent wind {v:g} m/s"] = storms(T, v, 2, 1.)
    for v in (8.5, 12., 15.): c[f"brake closes while running in {v:g} m/s"] = one(T, Z + v, Z, np.where(np.arange(len(V)) < 20000, 1, 2), 30.)
    c["brake closes at full speed without load, 12 m/s"] = one(T, Z + 12, Z, np.where(np.arange(len(V)) < 20000, 0, 2), 60.)
    CASES[n] = {k: x[1] for k, x in c.items()}
KEYS = ("speed_rpm", "thrust_N", "generator_torque_Nm", "yaw_rate_rad_s", "blade_root_moment_Nm", "of_it_gyroscopic_Nm", "vane_force_N", "stop_torque_Nm", "yaw_rate_x_speed")
OUT["simulated_extremes"] = {n: {k: {q: round(float(v * (RPM if q == "speed_rpm" else 1)), 1) for q, v in zip(KEYS, x)} for k, x in c.items()} for n, c in CASES.items()}
ALL = np.array([x for c in CASES.values() for x in c.values()]); XM = ALL.max(0); OM = float(XM[0])
GROUP = lambda k: "storm and lost load together" if "no load" in k and any(w in k for w in ("25 m", f"{VREF:g} m", f"{V50:g} m")) else "lost load" if "load" in k else "brake closed" if "brake" in k else "normal and storm, charging"
def worst(j, g=None): return max((float(x[j]), f"{k} ({n})") for n, c in CASES.items() for k, x in c.items() if g in (None, GROUP(k)))
OUT["largest_values_by_group"] = {g: {q: round(worst(j, g)[0] * (RPM if q == "speed_rpm" else 1), 1) for j, q in enumerate(KEYS)} for g in ("normal and storm, charging", "brake closed", "lost load", "storm and lost load together")}
OUT["largest_values"] = {q: dict(value=round(worst(j)[0] * (RPM if q == "speed_rpm" else 1), 1), case=worst(j)[1]) for j, q in enumerate(KEYS)}
print("sim 2", round(time.time() - t0, 1))
# ================================================================== 7  beam model for blade and mast
def beam(x, EI, m, N, springs=()):
    """stiffness and mass matrix with the effect of the axial force N (pull is positive)"""
    n = len(x); K, M = np.zeros((2 * n, 2 * n)), np.zeros((2 * n, 2 * n))
    for i in range(n - 1):
        L = x[i + 1] - x[i]; k = EI[i] / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]]); g = N[i] / 30 / L * np.array([[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]])
        c = m[i] * L / 420 * np.array([[156, 22 * L, 54, -13 * L], [22 * L, 4 * L * L, 13 * L, -3 * L * L], [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L * L, -22 * L, 4 * L * L]]); s = slice(2 * i, 2 * i + 4); K[s, s] += k + g; M[s, s] += c
    for j, k in springs: K[2 * j, 2 * j] += k
    return K, M
def nodal(x, q):
    F_ = np.zeros(2 * len(x)); L = np.diff(x); F_[0:-2:2] += q * L / 2; F_[2::2] += q * L / 2; F_[1:-2:2] += q * L * L / 12; F_[3::2] -= q * L * L / 12; return F_
from scipy.linalg import eigh
def freqs(K, M, f, n=3): return np.sqrt(np.maximum(eigh(K[np.ix_(f, f)], M[np.ix_(f, f)], eigvals_only=True, subset_by_index=[0, n - 1]), 0)) / 2 / pi
# ================================================================== 8  blade
FB = np.arange(2, 2 * len(rb))
def tension(om): t = mb * rm * dl * om * om; return np.cumsum(t[::-1])[::-1]
def blade(dN, om, Mg=0.):
    """dN load per meter on the stations rm, Mg gyroscopic root moment. Bending moment, axial force, stress in the tubes, tip deflection"""
    k = (mb * rm * (rm - R0) * dl).sum(); q = dN + Mg * mb * rm / k; M = np.array([(q[i:] * (rm[i:] - rm[i]) * dl[i:]).sum() for i in range(len(rm))]); N = tension(om); s = 0; where = 0
    for t in S["tubes"]:
        c = on(t, rm); sg = (M * t["E"] * t["od"] / 2e3 / np.maximum(EIs + SHARE * EIsh, 1e-9) + N * t["E"] / np.maximum(EAs, 1e-9)) * c
        if sg.max() > s: s, where = float(sg.max()), float(rm[sg.argmax()])
    shell = M * thk / 2 / (EIs + EIsh) * 2.0e9 + np.cumsum((msh * rm * dl * om * om)[::-1])[::-1] * (rm > 1.03) / (ch * 2.05 * 1.35e-3)
    K, _ = beam(rb, EIs + EIsh, mb, N); u = np.zeros(2 * len(rb)); u[FB] = np.linalg.solve(K[np.ix_(FB, FB)], nodal(rb, q)[FB]); return dict(root_moment_Nm=round(float(M[0]), 1), root_shear_N=round(float((q * dl).sum()), 1), centrifugal_N=round(float(N[0])), stress_MPa=round(s / 1e6, 1), at_radius_mm=round(where * 1e3), printed_shell_MPa=round(float(shell.max()) / 1e6, 1), tip_deflection_mm=round(float(u[-2]) * 1e3, 1))
def bem(v, om): return np.interp(rm, rot.r, rot.run(v, om)[3])
o85 = headon(8.5, lambda o: charge(o, KG)[0]); o15 = headon(15., lambda o: charge(o, KG)[0]); f15 = headon(15., lambda o: 0 * o); Q85 = float(charge(o85, KG)[0]); lam85 = o85 * R / 8.5
wy = 3 - .01 * (A - 2); cr2 = ch * rm ** 2; shape = lambda M: M * (ch * rm) / (ch * rm * (rm - R0) * dl).sum()
# case C, yaw error: formula UNVERIFIED, not checked against a copy of the standard; cases B and H and the yaw rate are quoted in the report of D. Wood
MC = .125 * RHO * Aproj * 2.0 * R ** 3 * o85 ** 2 * (1 + 4 / 3 / lam85 + 1 / lam85 ** 2)
def simcase(g): k = worst(4, g)[1]; n = "expected" if k.endswith("(expected)") else "tail turns late"; x = CASES[n][k[:-len(n) - 3]]; return blade(shape(x[4] - x[5]), x[0], x[5]), k
B = {"running at 8.5 m/s": blade(bem(8.5, o85), o85), "gust 15 m/s from the front, charging, tail has not moved": blade(bem(15., o15), o15), "15 m/s from the front, no load, full speed, tail blocked (upper bound)": blade(bem(15., f15), f15),
     **{"simulation, " + g: simcase(g)[0] for g in OUT["largest_values_by_group"]}, "IEC case B, yawing at the largest yaw rate": blade(shape(lam85 * Q85 / 3 + m_b * wy ** 2 * S["rotor_x"] / 1e3 * r_cg), o85, 2 * wy * I_b * o85), "IEC case C, yaw error": blade(cr2 * MC / (cr2 * (rm - R0) * dl).sum(), o85), "IEC case H, standing still in the 45 m/s gust": blade(1.5 * q50 * ch, 0.)}
fr = {f"{n:.0f}": [round(float(q), 1) for q in freqs(*beam(rb, EIs + EIsh, mb, tension(n / RPM)), FB)] for n in (0, 150, 250, 300, 400, 700, 1000)}
low = float(cur["tail turns late"]["charging"][:, 4].max() * RPM); ng = np.arange(0, 1001, 5); f1 = np.interp(ng, [float(k) for k in fr], [v[0] for v in fr.values()]); n3 = [int(n) for n, f in zip(ng, f1) if 3 * n / 60 >= f]; n1 = [int(n) for n, f in zip(ng, f1) if n / 60 >= f]
OUT["blade"].update(load_cases=B, frequencies_Hz_by_rpm=fr, highest_steady_charging_speed_rpm=round(low), blade_frequency_equals_3_per_turn_at_rpm=n3[0] if n3 else None, blade_frequency_equals_1_per_turn_at_rpm=n1[0] if n1 else None, IEC_yaw_rate_rad_s=round(wy, 2), torque_at_8_5_m_s_Nm=round(Q85, 1), rpm_at_8_5_m_s=round(o85 * RPM), rpm_at_15_m_s_no_load_from_the_front=round(f15 * RPM))
for k, w in zip(B, (5, 2, 1.5, 2, 2, 2, 1.5, 3.3, 3.3, 3.3)): sf("Blade spar", k, "bending and pull in the carbon tubes", B[k]["stress_MPa"], CF_C / 1e6, "MPa", w, simcase(k[12:])[1] if "simulation" in k else "")
k = max(B, key=lambda k: B[k]["printed_shell_MPa"]); sf("Printed shell", k, "bending and pull across the layers", B[k]["printed_shell_MPa"], 32, "MPa", 1.35, "strength across the layers from the data sheet of the filament")
tipx = S["rotor_x"] * math.cos(rad(4)) + 1200 * math.sin(rad(4)) - S["mast"]["d"] / 2; dmax = max((v["tip_deflection_mm"], k) for k, v in B.items()); OUT["blade"]["tip"] = dict(distance_to_mast_unloaded_mm=round(tipx), largest_deflection_mm=dmax[0], case=dmax[1], distance_left_mm=round(tipx - dmax[0]))
kg_ = np.array([10., 60.]); proof = []
for m_ in kg_: q_ = np.where(abs(rm - .8) < .05, m_ * 9.81 / .1, 0.); proof.append(blade(q_, 0.)["stress_MPa"])
nb_ = B["simulation, normal and storm, charging"]; pk = max(1.1 * nb_["stress_MPa"] * 60 / proof[1], 1.1 * nb_["root_moment_Nm"] / (9.81 * (.8 - R0))); OUT["blade"]["proof_load"] = dict(hang_kg=round(pk), at_radius_mm=800, root_moment_Nm=round(pk * 9.81 * (.8 - R0)), stress_MPa=round(proof[1] * pk / 60), note="1.1 times the largest load in a storm with working brake and load; do it once with every blade before the first start")
# ---- root grip and pull
nd = math.ceil(max(OM, f15) * RPM / 50) * 50; pull = lambda n: float(tension(n / RPM)[0]) + m_root * .11 * (n / RPM) ** 2; Fc = pull(nd); OUT["blade"]["design_speed_rpm"] = nd; OUT["blade"]["centrifugal_force_N"] = {f"{n:.0f}": round(pull(n)) for n in (300, 663, OM * RPM, nd)}
a25, a20 = ring(.03, .027)[0] + ring(.025, .022)[0], ring(.02, .017)[0]; Mr = max(v["root_moment_Nm"] for v in B.values()); Ls = (S["stud"]["r1"] - 98) / 1e3
sf("Blade root, glue between tube and stud M16", f"{nd} rpm", "pull", Fc / (pi * 16 * Ls * 1e3), 11.9, "MPa", 5, "strength at 80 C from the data sheet, on etched aluminum; about 30 MPa at 23 C"); sf("Blade root, stud M16 8.8", f"{nd} rpm", "pull", Fc / 157, 640, "MPa", 5)
sf("Blade root, thread M16 in the anchor block", f"{nd} rpm", "pull", Fc / (pi * 14 * 30 * .6), 235 / 3 ** .5, "MPa", 5); sf("Blade root, 2 bolts M10 8.8 of the anchor block", f"{nd} rpm", "shear", Fc / (4 * 58), .6 * 800, "MPa", 5); sf("Hub plate at the block bolts", f"{nd} rpm", "bearing", Fc / (4 * 10 * 6), 1.5 * 360, "MPa", 5)
Lb = .060; V_ = 1.5 * Mr / Lb; ks = 80e9 * pi / 4 * .0135 ** 2; sf("Blade root, carbon tube in the sleeve", "largest root moment", "shear in the tube wall", 2 * V_ * 5e9 / ((a25 + a20) * 5e9 + ks) / 1e6, TAU_CF / 1e6, "MPa", 1.35, "the steel stud inside takes most of the shear; shear strength is an ESTIMATE")
Fs = float((msh * rm * dl)[rm > .96].sum()) * (nd / RPM) ** 2; sf("Last printed segment, glue to the spar", f"{nd} rpm", "pull", Fs / (pi * 10 * 70), 3.2, "MPa", 3, "segment cut at radius 960; 3.2 MPa is the data sheet value for filled ABS, ASA taken as equal, UNVERIFIED")
sf("Hub plates 6 mm", "largest root moment", "bending and pull", (Mr / .041 + Fc / 2) / (6 * (70 - 22)), 235, "MPa", 2)
# ================================================================== 9  hub, shaft, generator discs, air gap
g_ = {k: (lambda k=k: lambda j: worst(j, k)[0])() for k in OUT["largest_values_by_group"]}; NORM, BRK, LOST, BOTH = g_.values()
m_gen = m_disc + DE["magnets_kg"] + 1.9; m_rot = 3 * (m_b + m_root) + 3.4 + m_gen; Ip = 3 * I_b; bearing_X = .105; arm = S["rotor_x"] / 1e3 - bearing_X
Mw = 9.81 * ((3 * (m_b + m_root) + 3.4) * arm + m_gen * (S["stator_x"] / 1e3 - bearing_X)); dFx = 1.5 * lam85 * Q85 / R
Ms = {"IEC case B, yawing": Ip * wy * o85 + Mw + R / 6 * dFx, "simulation, normal and storm, charging": Ip * NORM(8) + Mw + .1 * R * NORM(1), "simulation, lost load": Ip * LOST(8) + Mw + .1 * R * LOST(1), "simulation, storm and lost load together": Ip * BOTH(8) + Mw + .1 * R * BOTH(1)}
def tilt(M, parts): return sum(M * L / (210e9 * I) for L, I in parts) * RD * 1e3                 # mm at the edge of the disc
I30, I34, I40 = pi / 64 * .03 ** 4, pi / 64 * .034 ** 4, .04 ** 4 / 12; Mn = Ms["simulation, normal and storm, charging"]; Mx = Ms["simulation, storm and lost load together"]
OUT["shaft"] = dict(rotor_mass_kg=round(m_rot, 1), bending_moment_Nm={k: round(v) for k, v in Ms.items()}, compared={"shaft 30 mm with 2 pillow blocks UCP206, 100 mm apart": dict(stress_MPa=round(Mx / (pi / 32 * .03 ** 3) / 1e6), disc_edge_moves_mm=round(tilt(Mn, [(.10, I30), (.1 / 3, I30)]), 2), weight_kg=3.9, discs="need two taper bushes with flanges; hardened shaft cannot be drilled at home; bearings open to rain"),
                    "trailer hub 4 x 100 with stub axle 40 x 40, 750 kg class": dict(stress_MPa=round(Mx / (pi / 32 * .034 ** 3) / 1e6), disc_edge_moves_mm=round(tilt(Mn, [(.045, I34), (.035, I40)]), 2), weight_kg=4.5, discs="flange with 4 threads takes discs and blades directly; sealed bearing; made for cornering loads", journal_diameter_mm="34, UNVERIFIED, measure")}, choice="trailer hub", cornering_moment_of_the_trailer_Nm=round(.4 * 375 * 9.81 * .28), cornering_note="wheel load 375 kg, 0.4 g sideways, tire radius 280 mm; the hub is made for this again and again")
sf("Stub axle, journal 34 mm", "storm and lost load together", "bending", Mx / (pi / 32 * .034 ** 3) / 1e6, 370, "MPa", 2, "steel C45 and 34 mm UNVERIFIED"); sf("Trailer hub bearing", "normal and storm, charging", "bending moment against the cornering moment of the trailer", Mn, .4 * 375 * 9.81 * .28, "N m", 1.35, "no data sheet of the hub found")
nut = Mx / (.05 * 2) + BOTH(1) / 4; sf("4 hub studs M12 x 1.5, 8.8", "storm and lost load together", "pull per stud against the clamping force", nut, 38e3, "N", 3, "tighten to 80 N m, then nothing moves and nothing fatigues")
from skfem import MeshTri, Basis, ElementTriMorley, BilinearForm, LinearForm, condense, solve
from skfem.helpers import dd, ddot, trace, eye
def disc(pads):
    """deflection of a steel disc under the magnet pull, thin plate elements. pads: function that tells which nodes the support holds"""
    nr, nt = 24, 96; rr = np.linspace(.031, RD, nr); tt = np.arange(nt) * 2 * pi / nt; p = np.array([[a * math.cos(b), a * math.sin(b)] for a in rr for b in tt]).T; q = []
    for i in range(nr - 1):
        for j in range(nt): a, b, c, d = i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + j, (i + 1) * nt + (j + 1) % nt; q += [[a, c, d], [a, d, b]]
    ms_ = MeshTri(p, np.array(q).T); V = Basis(ms_, ElementTriMorley()); D = 210e9 * TD ** 3 / 12 / (1 - .09)
    K = BilinearForm(lambda u, v, w: D * ddot((1 - .3) * dd(u) + .3 * eye(trace(dd(u)), 2), dd(v))).assemble(V)
    def load(v, w): x, y = w.x; r = np.hypot(x, y); a = (np.arctan2(y, x) * 8 / pi + .5) % 1 - .5; return DE["axial_attraction_N"] / (16 * .046 * .03) * (abs(r - RMG) < .023) * (abs(a) * pi / 8 * r < .015) * v
    f = LinearForm(load).assemble(V); f *= DE["axial_attraction_N"] / f[V.nodal_dofs[0]].sum(); fix = np.where(pads(*p))[0]; fd = V.get_dofs(elements=lambda x: pads(*x)); held = np.union1d(V.nodal_dofs[0][fix], fd.all()); u = solve(*condense(K, f, D=held)); w = u[V.nodal_dofs[0]]; edge = np.hypot(*p) > RMG - .024; return float(w[edge].max() * 1e3)
sag = dict(rear=disc(lambda x, y: np.hypot(x, y) < .06), front=disc(lambda x, y: np.min([np.hypot(x - .05 * math.cos(a), y - .05 * math.sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], 0) < .0095))
loss = dict(disc_bends_mm=round(max(sag.values()), 3), hub_and_axle_tilt_mm=round(tilt(Mn, [(.045, I34), (.035, I40)]), 2), bearing_play_mm=.15, runout_and_casting_mm=.4); left = GE["running_gap_each_side"] - sum(loss.values()); OUT["air_gap"] = dict(gap_mm=GE["running_gap_each_side"], uses=loss, left_mm=round(left, 2), note="bearing play, runout and casting are ESTIMATES; measure them")
sf("Air gap of the generator", "storm, charging", "gap used by bending, play and errors", sum(loss.values()), GE["running_gap_each_side"], "mm", 1.35)
# ================================================================== 10  head frame, yaw bearing, tail
m_st = DE["copper_kg"] + 2.2; m_head = m_rot + 6. + 22.3 + 4.8 + m_st + 1.8; m_tail = 8.9; lev = .258; Tmax = 1.5 * 3 * q50 * Aproj; OUT["head_mass_kg"] = dict(rotor_with_discs_and_magnets=round(m_rot, 1), hub_and_axle=6., frame_hinge_and_stops=22.3, stator_carrier_and_bolts=4.8, stator=round(m_st, 1), cover_and_cable=1.8, tail=m_tail, total=round(m_head + m_tail, 1))
Fb1 = Mx / lev + BOTH(1) / 2; roll = (max(BRK(2), NORM(2), LOST(2)) + (m_head) * 9.81 * .5 * .17) / lev
sf("Head frame 8 mm, bottom plate", "weight x 2 (shaking)", "bending", 2 * (m_head + m_tail) * 9.81 * .15 / (172 * 64 / 6 * 1e-9) / 1e6, 235, "MPa", 2); sf("Head frame 8 mm, side plate", "brake closes at full speed", "bending", roll * .125 / (177 * 64 / 6 * 1e-9) / 1e6, 235, "MPa", 2)
sf("Axle clamps, 2 x 2 bolts M12 8.8", "storm and lost load together", "sliding", Mx / .11 + BOTH(1) / 2, 2 * 25e3 * .15 * 2, "N", 2, "bolts at 45 N m, friction 0.15"); sf("Clamp bars 60 x 20", "tightening", "bending", 25e3 * .012 / (60 * 20 ** 2 / 6 * 1e-9) / 1e6, 235, "MPa", 1.5)
sf("Yaw slide bush", "storm and lost load together", "pressure", math.hypot(Fb1, roll) / (S["mast"]["d"] * 8), 20, "MPa", 2, "POM-C, 20 MPa is an ESTIMATE; for printed iglidur I150 the maker gives no value")
sf("6 stator studs M8 in tubes 12 x 1.8", "brake closes at full speed", "bending", max(BRK(2), LOST(2)) / .178 / 6 * .0865 / 2 / (pi / 32 * (12 ** 4 - 8.4 ** 4) / 12 * 1e-9) / 1e6, 235, "MPa", 2)
Mt = max(NORM(7), BRK(7), LOST(7), BOTH(7)); Wt = pi / 32 * (.06 ** 4 - .054 ** 4) / .06; sf("Tail boom, aluminum 60 x 3, EN AW-6082 T6", worst(7)[1], "bending at the hinge", Mt / Wt / 1e6, 250, "MPa", 2); sf("Tail hinge bushes 20/23 x 11.5", "same", "pressure", Mt / .1 / 2 / (20 * 11.5), 80, "MPa", 2, "iglidur G, short time"); sf("Tail stop bolts M16 8.8", "same", "shear, two planes", Mt / .1 / (2 * 157), 384, "MPa", 3)
Lv = .475; qv = 1.25 * q50; sf("Vane stiffeners, aluminum angle 25 x 25 x 3", "45 m/s across the vane", "bending", qv * .25 * Lv ** 2 / 2 / .45e-6 / 1e6, 160, "MPa", 1.5)
OUT["tail"] = dict(largest_stop_torque_Nm=round(Mt), largest_vane_force_N=round(worst(6)[0]), boom_moment_Nm=round(Mt), hinge_moment_at_rest_Nm=round(F["weight_moment"] * math.sin(rad(F["hinge_deg"])) * math.sin(rad(F["lowest_deg"])), 1))
# how much does a tail of other weight or a leaning mast change
def vary(**k): p = par(**k); a = steady(BASE, p, 1); b = steady(LATE, p, 0); w = a[:, 7] * a[:, 4]; return dict(largest_steady_shaft_W=round(float(w.max())), at_8_5_m_s_W=round(float(np.interp(8.5, VS, w))), largest_torque_Nm=round(float(a[:, 7].max()), 1), no_load_rpm_worst=round(float(b[:, 4].max() * RPM)))
OUT["tail_sensitivity"] = {"as designed": vary(), "tail 15 % lighter": vary(wm=.85), "tail 15 % heavier": vary(wm=1.15), "mast leans 1 degree, hinge flatter": vary(beta=rad(F["hinge_deg"] - 1)), "mast leans 1 degree, hinge steeper": vary(beta=rad(F["hinge_deg"] + 1)), "yaw bearing easy, 2.5 N m": vary(fr0=2.5), "yaw bearing stiff, 9 N m": vary(fr0=9.), "offset 160 instead of 170 mm": vary(e=.16), "tail stops at 100 instead of 117 degrees": vary(gmax=rad(100), gst=rad(101))}
# ================================================================== 11  short-circuit brake
KB = gen(80.); wo = np.linspace(.3, 140, 1400); lo_x = np.array([.05, .25, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 10, 12, 14]); cqr = np.array([look(BASE, 1, 0., x) if x < 2 else max(rot.run(9., x * 9 / R)[1] / (.5 * RHO * 81 * A * R), look(BASE, 1, 0., x)) for x in lo_x]); Qr = lambda v: np.interp(wo * R / v, lo_x, cqr) * .5 * RHO * v * v * A * R
def holds(v): d = short(wo, KB) - Qr(v); return bool((d[:int(60 / wo[-1] * 1400)] > 0).any())
def stops(v, w0): k = wo <= w0; return bool((short(wo, KB) - Qr(v))[k][wo[k] > 10.5].min() > 0)          # stopped = slower than 100 rpm
vv = np.arange(5, 45.1, .25); v_hold = max(v for v in vv if holds(v)); v_stop = max(v for v in vv if stops(v, headon(v, lambda o: charge(o, KG)[0]))); v_free = max([v for v in vv if stops(v, headon(v, lambda o: 0 * o))] or [0])
def crawl(v): d = short(wo, KB) - Qr(v); i = np.where(d > 0)[0]; return float(wo[i[0]]) if len(i) else float("nan")
tb = {}
for v in (12, 18, 25, VREF): O_ = np.vstack([sim(LATE, par(), *WIND[v, s], 2e-3, np.full(150000, 2), 1., KB, 10)[0] for s in range(1, 7)]); tb[f"{v:g} m/s"] = dict(mean_rpm=round(float(O_[:, 4].mean() * RPM), 1), largest_rpm=round(float(O_[:, 4].max() * RPM)), mean_heat_W=round(float((O_[:, 7] * O_[:, 4]).mean() * R20 / (R20 + RC))))
O_, _ = sim(LATE, par(), np.full(40000, 12.), np.zeros(40000), 1e-3, np.where(np.arange(40000) < 20000, 0, 2), 60., KB, 10); Eb = float((O_[2000:, 7] * O_[2000:, 4]).sum() * .01)
OUT["brake"] = dict(synchronous_inductance_per_phase_mH=round(LS * 1e3, 2), inductance_note="calculated from the coil shape between two steel discs, not measured", short_circuit_torque_Nm={f"{n} rpm": round(float(short(n / RPM, KB)), 1) for n in (25, 50, 100, 200, 300, 500, 800)}, short_circuit_current_A_rms={f"{n} rpm": round(float(KE * n / RPM / math.hypot(KB[4], KB[5] * n / RPM) / 2 ** .5)) for n in (100, 200, 340, 420, 800)}, largest_torque_Nm=round(float(short(wo, KB).max()), 1), at_rpm=round(float(wo[short(wo, KB).argmax()] * RPM)), rotor_facing_the_wind=dict(stops_from_charging_up_to_m_s=float(v_stop), stops_from_full_speed_without_load_up_to_m_s=float(v_free), holds_a_stopped_rotor_up_to_m_s=float(v_hold)),
                    with_furling_tail_turbulent_wind=tb, stop_from_no_load_at_12_m_s=dict(heat_in_coils_and_cable_J=round(Eb), coils_get_warmer_by_K=round(Eb * R20 / (R20 + RC) / (DE["copper_kg"] * 385), 1)))
sf("Short-circuit brake", "closes while charging, tail blocked", "wind speed it can stop", 8.5, v_stop, "m/s", 1.1); sf("Short-circuit brake", "closes at full speed without load, tail works", "wind speed seen after the tail has turned (12 m/s wind)", float(np.interp(12, VS, eff(pw("expected"), VS))), v_free, "m/s", 1.2)
# ================================================================== 12  coil temperature
def coils(heat, amb, v, h_gap, k_res=.3):
    """heat flow: coil to the air gap to the discs to the outside air, and along the resin to the free rim. All film values are ESTIMATES. heat = copper loss at 80 C"""
    ri, ro = GE["stator_active_inner_radius"] / 1e3 - .006, GE["stator_od"] / 2e3; As = 2 * pi * (RD ** 2 - ri ** 2); hd = 10 + 6.2 * v ** .6; Gd = 2 * pi * RD ** 2 * .8 * hd; Gg = As * h_gap; m = math.sqrt(2 * hd / (k_res * .013)); re_ = GE["stator_active_outer_radius"] / 1e3; Gr = 2 * pi * (re_ ** 2 - RD ** 2) * hd + 2 * pi * re_ * math.sqrt(2 * hd * k_res * .013) * math.tanh(m * (ro - re_)); Gs = 1 / (1 / Gg + 1 / Gd) + Gr; T = amb + 40
    for _ in range(60): Pc = heat * Rf(T) / Rf(80.) + DE["eddy_loss_W_at_250rpm"]; T = min(amb + Pc / Gs, 400)
    return dict(coil_C=round(T), heat_W=round(Pc), conductance_W_K=round(Gs, 2), time_constant_min=round((DE["copper_kg"] * 385 + 2.2 * 1300) / Gs / 60))
def copper(T, v, lock): return max(float((2 * Rf(80.) * charge(sim(T, par(), *WIND[v, s], 2e-3, np.ones(150000, np.int64), 20., KG, 10, 0., lock)[0][2500:, 4], KG)[1] ** 2).mean()) for s in range(1, 4))
for v in (10, 15, 20, 22): WIND.update({(v, s): turb(v, 300., seed=s) for s in range(1, 4)})
heat = {n: {f"{v:g} m/s": round(copper(T, v, k)) for v in (8.5, 10, 12, 15, 18, 20, 22, 25)} for n, T, k in (("expected", BASE, False), ("tail turns late", LATE, False), ("tail jammed, rotor always faces the wind", BASE, True))}; hx = {n: max(list(h.values())[:6]) for n, h in heat.items()}; hn = list(hx.values())
both = lambda h, a: {"good cooling": coils(h, a, 10, 55), "middle cooling": coils(h, a, 10, 35), "poor cooling": coils(h, a, 10, 20)}
OUT["coil_temperature"] = dict(copper_loss_W_mean_in_turbulent_wind=heat, limit_C=GE["coil_max_C"], expected_tail_35_C_air=both(hn[0], 35), late_tail_35_C_air=both(hn[1], 35), jammed_tail_up_to_18_m_s_35_C_air=both(heat[list(heat)[2]]["10 m/s"], 35), jammed_tail_20_m_s_20_C_air=both(hn[2], 20),
    two_states=dict(note="A rotor that faces the wind and is held by the battery has two stable speeds above about 11 m/s. From a standstill or in a gust it stays in the slow, stalled one. If the load is connected to a rotor that already runs fast, it can stay in the fast one. So the brake must stop the rotor before a load is connected again.", rows={f"{v} m/s, started at {n}": (lambda O_: dict(rpm=round(float(O_[-200:, 4].mean() * RPM)), torque_Nm=round(float(O_[-200:, 7].mean()), 1), coil_heat_W=round(float((2 * Rf(80.) * charge(O_[-200:, 4], KG)[1] ** 2).mean()))))(sim(BASE, par(), np.full(20000, float(v)), np.zeros(20000), 1e-3, np.ones(20000, np.int64), w0, KG, 10, 0., True)[0]) for v in (10, 12, 15, 18) for n, w0 in (("200 rpm", 21.), ("600 rpm", 63.))}))
CT_ = OUT["coil_temperature"]
for n, k, am in (("expected tail, windiest hours, 35 C air, poor cooling", "expected_tail_35_C_air", 35), ("tail turns late, 35 C air, poor cooling", "late_tail_35_C_air", 35), ("tail jammed, 8 to 18 m/s, 35 C air, poor cooling", "jammed_tail_up_to_18_m_s_35_C_air", 35), ("tail jammed, 20 m/s, 20 C air, poor cooling", "jammed_tail_20_m_s_20_C_air", 20)): sf("Coils", n, "temperature rise", CT_[k]["poor cooling"]["coil_C"] - am, GE["coil_max_C"] - am, "K", 1, "limit 85 C, there the brake closes")
V_ = ramp(8.5, 15., 20., 1., 60.); g_l = sim(BASE, par(), V_, np.zeros(len(V_)), 1e-3, np.ones(len(V_), np.int64), 24., KG, 10, 0., True)[0]; Ic = charge(g_l[:, 4], KG)[1]; OUT["gust_with_jammed_tail"] = dict(what="8.5 to 15 m/s in 1 s, then steady; the rotor cannot turn away, battery connected", highest_torque_Nm=round(float(g_l[1900:, 7].max()), 1), highest_speed_rpm=round(float(g_l[1900:, 4].max() * RPM)), highest_coil_heat_W=round(float((2 * Rf(80.) * Ic[1900:] ** 2).max())), after_30_s=dict(rpm=round(float(g_l[-1, 4] * RPM)), torque_Nm=round(float(g_l[-1, 7]), 1), coil_heat_W=round(float(2 * Rf(80.) * Ic[-1] ** 2))))
print("parts", round(time.time() - t0, 1))
# ================================================================== 13  mast, ropes, anchors, raising
Hh, Hg, Rg = S["hub_height"], S["mast"]["guy_h"], S["mast"]["anchor_r"]; Lr = math.hypot(Hg - .1, Rg); ca_, sa_ = Rg / Lr, (Hg - .1) / Lr; EAr = S["rope"]["E"] * S["rope"]["A"]; pre = 800.; m_all = m_head + m_tail; qm = q50
F50 = 1.5 * 3 * q50 * Aproj + 1.2 * .13 * q50 + 60.                                                       # rotor standing and facing the gust (IEC case H), generator and frame, tail
def mast(d, t, fy, H_, Mtop, qw, guys=((Hg, 1),), two=False, name=""):
    """mast as a beam hinged at the ground, held by ropes; second order. H_ force at the rotor axis, Mtop moment there, qw wind pressure"""
    x = np.unique(np.r_[np.linspace(0, 8.65, 60), Hh, [g[0] for g in guys]]); D, I = ring(d / 1e3, d / 1e3 - 2 * t / 1e3); I = ring(d / 1e3, d / 1e3 - 2 * t / 1e3)[1]; W = 2 * I / (d / 1e3); n = len(x); xm = (x[1:] + x[:-1]) / 2; mm = np.full(n - 1, D * 7850); q = np.full(n - 1, 1.2 * qw * d / 1e3)
    gi = [int(np.argmin(abs(x - g[0]))) for g in guys]; ks = [EAr / math.hypot(g[0], Rg) * (Rg / math.hypot(g[0], Rg)) ** 2 for g in guys]; T = np.zeros(len(guys))
    for _ in range(6):
        down = [(3 * pre + T[j]) * g[0] / math.hypot(g[0], Rg) for j, g in enumerate(guys)]; N = -np.array([m_all * 9.81 * (a < Hh) + sum(v for v, g in zip(down, guys) if a < g[0]) + D * 7850 * 9.81 * (8.65 - a) for a in xm]); K, M_ = beam(x, np.full(n - 1, 210e9 * I), mm, N, tuple(zip(gi, ks))); f = np.r_[1, np.arange(2, 2 * n)]; P_ = nodal(x, q); ih = int(np.argmin(abs(x - Hh))); P_[2 * ih] += H_; P_[2 * ih + 1] += Mtop; u = np.zeros(2 * n); u[f] = np.linalg.solve(K[np.ix_(f, f)], P_[f]); T = np.array([pre + max(0, k * u[2 * j]) / (Rg / math.hypot(g[0], Rg)) for j, k, g in zip(gi, ks, guys)])
    Mb = np.array([210e9 * I * abs((u[2 * i + 3] - u[2 * i + 1]) / (x[i + 1] - x[i])) for i in range(n - 1)]); K0, _ = beam(x, np.full(n - 1, 210e9 * I), mm, 0 * N, tuple(zip(gi, ks))); Kg = K - K0; lam_ = eigh(-Kg[np.ix_(f, f)], K0[np.ix_(f, f)], eigvals_only=True)[-1]; M_[2 * ih, 2 * ih] += m_all; M_[2 * ih + 1, 2 * ih + 1] += 6.; ks2 = [2 * k for k in ks]; K2, _ = beam(x, np.full(n - 1, 210e9 * I), mm, N, tuple(zip(gi, ks2)))
    top = Mb[xm > Hg - .2].max(); s = Mb.max() / W + abs(N).max() / D; return dict(tube=f"{d} x {t}", yield_MPa=fy / 1e6, largest_moment_Nm=round(float(Mb.max())), at_height_m=round(float(xm[Mb.argmax()]), 1), stress_MPa=round(float(s) / 1e6), safety=round(float(fy / s), 2), buckling_factor=round(float(1 / lam_), 1), top_moves_mm=round(float(u[-2]) * 1e3), rope_force_N=round(float(T.max())), foot_force_N=round(float(abs(N).max())), mast_kg=round(D * 7850 * 8.65), frequencies_Hz=[round(float(q), 1) for q in freqs(K2, M_, f, 3)]), Mb, xm
def limit(d, t, fy, H_, Mtop, guys=((Hg, 1),)):
    """all wind loads grow together until the steel yields: safety with the effect of buckling"""
    lo, hi = .2, 6.
    for _ in range(9): m = (lo + hi) / 2; r_, _, _ = mast(d, t, fy, H_ * m, Mtop * m, qm * m, guys); lo, hi = (m, hi) if r_["buckling_factor"] > 1.02 and 0 < r_["stress_MPa"] < fy / 1e6 else (lo, m)
    return round(lo, 2)
MOPT = {}; two = ((Hg, 1), (4., 1))
for n, d, t, fy, g in (("scaffold tube 48.3 x 3.2, 4 ropes (first idea)", 48.3, 3.2, 235e6, two[:1]), ("scaffold tube 48.3 x 3.2, 8 ropes at 7.15 and 4 m", 48.3, 3.2, 235e6, two), ("tube 60.3 x 5, 4 ropes", 60.3, 5., 235e6, two[:1]), ("chosen: tube 76.1 x 3.6, 4 ropes", 76.1, 3.6, 235e6, two[:1]), ("tube 88.9 x 4, 4 ropes", 88.9, 4., 235e6, two[:1])): MOPT[n] = dict(mast(d, t, fy, F50, 0, qm, g)[0], safety=limit(d, t, fy, F50, 0, g)); MOPT[n].update({} if MOPT[n]["buckling_factor"] > 1 else dict(stress_MPa="buckles", largest_moment_Nm=None, top_moves_mm=None))
DM, TM = S["mast"]["d"], S["mast"]["t"]; MN = f"Mast {DM} x {TM}, S235"; c1, Mb1, xm1 = mast(DM, TM, 235e6, F50, 0, qm); c2, Mb2, _ = mast(DM, TM, 235e6, BOTH(1), Mx, qm); c3, _, _ = mast(DM, TM, 235e6, NORM(1) + 150, Mn, qm); s1, s2, s3 = limit(DM, TM, 235e6, F50, 0), limit(DM, TM, 235e6, BOTH(1), Mx), limit(DM, TM, 235e6, NORM(1) + 150, Mn); c1["safety"], c2["safety"], c3["safety"] = s1, s2, s3
unb = .01 * (2 * pi * c1["frequencies_Hz"][1]) ** 2; OUT["mast"] = dict(gust_force_at_the_rotor_axis_N=round(F50), options=MOPT, chosen_with_storm_and_lost_load=c2, chosen_in_storm_charging=c3, speed_range_once_per_turn_Hz=[round(151 / 60, 1), round(low / 60, 1)], speed_range_three_per_turn_Hz=[round(151 / 20, 1), round(low / 20, 1)], resonance=dict(shaft_rpm=round(c1["frequencies_Hz"][1] * 60), unbalance="10 g at the blade tip", shaking_force_N=round(unb, 1), swing_mm=round(.01 / 40 * 25 * 1e3, 1), note="damping 2 % and 40 kg moving mass, ESTIMATE"))
sf(MN, "45 m/s gust, rotor stands and faces the wind", "wind loads until the steel yields, with buckling", 1, s1, "x load", 1.6, "1.6 as recommended for towers with IEC 61400-2 and as in the building codes"); sf(MN, "storm, charging", "wind loads until the steel yields, with buckling", 1, s3, "x load", 1.6); sf(MN, "storm and lost load together", "wind loads until the steel yields, with buckling", 1, s2, "x load", 1.35)
Tr = max(c1["rope_force_N"], c2["rope_force_N"], c3["rope_force_N"]); mast_w0 = c1["mast_kg"] * 9.81 / 8.65; Mj = max(float(m_[abs(xm1 - 2.65) < .4].max()) for m_ in (Mb1, Mb2)) + mast_w0 * 2.65 * (Hg - 2.65) / 2 * 1.5; Wj = pi / 32 * (.0889 ** 4 - .0789 ** 4) / .0889; sf("Mast joint at 2.65 m, outer tube 88.9 x 5", "45 m/s gust and raising added up", "bending", Mj / Wj / 1e6, 235, "MPa", 1.6)
sf("Wire rope 8 mm, 6 x 7", "45 m/s gust", "pull, with rope clips (80 %)", Tr, .8 * S["rope"]["mbf"], "N", 3); sf("Turnbuckle M16, DIN 1480", "45 m/s gust", "pull against the working load", Tr, 1500 * 9.81, "N", 2)
up, side_ = Tr * sa_, Tr * ca_; sf("Anchor, concrete 0.7 x 0.7 x 0.6 m", "45 m/s gust", "lifting force against its own weight", up, .294 * 2350 * 9.81, "N", 1.5, "soil not counted"); sf("Anchor, concrete 0.7 x 0.7 x 0.6 m", "45 m/s gust", "sliding", side_, (.294 * 2350 * 9.81 - up) * .5 + .5 * 18e3 * .6 ** 2 * .7 * 3., "N", 1.5, "friction 0.5 and soil in front, ESTIMATE")
Lgp, Wh = 4.0, m_all * 9.81; mast_w = c1["mast_kg"] * 9.81; Mo = Wh * Hh + mast_w * 4.3; a1 = math.atan2(Lgp, Hg); T1 = Mo / (Hg * math.sin(a1)); a2_ = math.atan2(Lgp, Rg); T2 = Mo / (Rg * math.sin(a2_)); comp = T1 * math.sin(a1) + T2 * math.sin(a2_); I48 = pi / 64 * (.0483 ** 4 - .0419 ** 4); Ncr = pi ** 2 * 210e9 * I48 / Lgp ** 2; Wm = 2 * ring(DM / 1e3, DM / 1e3 - 2 * TM / 1e3)[1] / (DM / 1e3)
OUT["raising"] = dict(gin_pole="scaffold tube 48.3 x 3.2, 4.0 m", rope_mast_to_gin_pole_N=round(T1), winch_rope_N=round(T2), push_in_gin_pole_N=round(comp), side_force_at_the_hinge_N=round(T2 * math.cos(a2_)), mast_moment_at_the_guy_Nm=round(Wh * (Hh - Hg) + mast_w / 8.65 * (8.65 - Hg) ** 2 / 2), note="largest at the start, mast level. The two side ropes must stay tight, their anchors stand exactly in line with the hinge")
sf("Winch rope and hand winch", "mast just leaves the ground", "pull against 500 kg working load", T2, 4905, "N", 1.5); sf("Gin pole 48.3 x 3.2, 4 m", "mast just leaves the ground", "buckling", comp, Ncr, "N", 2.5); sf(MN, "raising", "bending", (Wh * (Hh - Hg) + mast_w / 8.65 * (8.65 - Hg) ** 2 / 2) * 1.5 / Wm / 1e6, 235, "MPa", 1.5, "1.5 for jerks")
OUT["ropes_and_anchors"] = dict(largest_rope_force_N=Tr, pretension_N=pre, anchor_lift_N=round(up), anchor_side_N=round(side_), foot_N=max(c1["foot_force_N"], c2["foot_force_N"]), pull_test_for_other_anchors_N=round(1.5 * Tr / 100) * 100, rope_length_m=round(Lr, 1))
OUT["beyond_the_mainland"] = dict(note="run structure.py 48 for the code value of the North Sea islands. Then these factors are too small: mast 1.57 instead of 1.6, vane stiffeners 1.45 instead of 1.5, and the blades in a storm without load 1.35 instead of 1.5. A mast of S355 and angles 30 x 30 x 3 cure the first two; for the third close the brake or tilt the mast down before a hurricane", islands="not released: the strongest gust measured on Sylt in 30 years is 51 m/s")
OUT["at_52_5_m_s_class_III"] = {k: round(v / (52.5 / V50) ** 2, 2) for k, v in (("blade", CF_C / 1e6 / B["IEC case H, standing still in the 45 m/s gust"]["stress_MPa"]), ("mast", c1["safety"]), ("turnbuckle", 1500 * 9.81 / Tr), ("anchor lift", .294 * 2350 * 9.81 / up))}
OUT["safety_factors"] = SF; OUT["sizes"] = S; OUT["run_time_s"] = round(time.time() - t0, 1)
# ================================================================== 14  second, independent checks of the main results
CHECK = []
def chk(what, method, inputs, result, second, value, unit, note=""): CHECK.append(dict(result_of=what, method=method, input=inputs, result=round(float(result), 3), second_method=second, second_result=round(float(value), 3), unit=unit, difference_percent=round(100 * (float(value) / float(result) - 1), 1), note=note))
q8 = .5 * RHO * 8.5 ** 2; ring_ = rot.run(8.5, o85)
chk("Push of the wind at 8.5 m/s", "blade element model with 12 blade positions, this file", f"8.5 m/s, {o85 * RPM:.0f} rpm", look(BASE, 0, 0., lam85) * q8 * A, "ring model of wind_rotor.py", ring_[2], "N")
chk("Rotor torque at 8.5 m/s", "blade element model with 12 blade positions, this file", f"8.5 m/s, {o85 * RPM:.0f} rpm", look(BASE, 1, 0., lam85) * q8 * A * R, "ring model of wind_rotor.py", ring_[1], "N m")
a_ = np.array([sim(BASE, par(), np.full(15000, v), np.zeros(15000), 2e-3, np.ones(15000, np.int64), 21., KG, 10)[0][-300:, 3].mean() for v in np.arange(5., 9.01, .25)]); v_sim = float(np.interp(2., a_, np.arange(5., 9.01, .25)))
Mh = F["weight_moment"] * math.sin(rad(F["hinge_deg"])) * math.sin(rad(F["lowest_deg"])); lv = (F["boom"] + math.hypot(F["hinge_x"], F["hinge_y"]) * math.cos(rad(F["rest_deg"]))) / F["boom"]; ct_ = look(BASE, 0, 12., 3.9); v_hand = 7.
for _ in range(20): Qh = charge(3.9 * v_hand / R, KG)[0]; v_hand = math.sqrt((Mh * lv + Qh * math.sin(rad(S["tilt"]))) / (.5 * RHO * A * (ct_ * S["offset"] / 1e3 + look(BASE, 2, 12., 3.9) * R)))
chk("Wind at which the tail starts to turn", "time simulation of head, tail and rotor, 2 degrees of tail travel", f"offset {S['offset']:.0f} mm, tail {F['weight_moment']:.0f} N m, hinge {F['hinge_deg']:.0f} degrees", v_sim, "hand balance: push x offset = tail torque x lever, without friction", v_hand, "m/s")
def halved(T, mode, v=32, s=2): V, ph = turb(float(v), 300., dt=1e-3, seed=s); m_ = np.full(len(V), mode); return sim(T, par(), V[::2], ph[::2], 2e-3, m_[::2], 15., KG, 10)[1], sim(T, par(), V, ph, 1e-3, m_, 15., KG, 10)[1]
x1, x2 = halved(LATE, 0); chk("Largest bending of a blade in a storm without load", "time simulation, step 2 ms", "32 m/s mean wind, 300 s, one storm", x1[4], "same storm, step 1 ms", x2[4], "N m")
hb = B["IEC case H, standing still in the 45 m/s gust"]; chk("Blade root bending in the 45 m/s gust", "sum over 104 blade slices", f"1.5 x {q50:.0f} Pa x {Aproj:.3f} m2", hb["root_moment_Nm"], "hand formula, load spread evenly: force x half the length", 1.5 * q50 * Aproj * (1.2 - R0) / 2, "N m", "the blade is narrower outside, so the hand value is higher")
hand = [(.191, .260), (.218, .450), (.197, .661), (.144, .873), (.096, 1.083), (.019, .25), (.215 * .180, .25), (.178 * .385, .3525), (.139 * .565, .4425), (.101 * .54, .595), (.1257 * .53, .765), (1.33 * .08, .2), (.075 * .87, .595)]
chk("Pull of a blade at 1,200 rpm", "sum over 104 blade slices", f"{m_b:.3f} kg", tension(1200 / RPM)[0], "13 parts, each mass x its own radius x speed squared; masses of the printed segments from the CAD model", sum(a * b for a, b in hand) * (1200 / RPM) ** 2, "N")
kb = max(B, key=lambda k: B[k]["stress_MPa"]); ib = int(np.argmin(abs(rm * 1e3 - B[kb]["at_radius_mm"]))); Nb = tension(BOTH(0))[ib]
qg = shape(worst(4, "storm and lost load together")[0] - 0.); Mbk = float((qg[ib:] * (rm[ib:] - rm[ib]) * dl[ib:]).sum()); ot = max(t["od"] for t in S["tubes"] if on(t, rm[ib:ib + 1])[0]); chk("Largest stress in the carbon tubes", "tubes and shell bend together", f"{kb}, radius {B[kb]['at_radius_mm']} mm", B[kb]["stress_MPa"], "tubes alone, bending moment / section modulus + pull / area", (Mbk * 90e9 * ot / 2e3 / EIs[ib] + Nb * 90e9 / EAs[ib]) / 1e6, "MPa", "without the help of the shell, so higher")
dN_ = 1.5 * q50 * ch; Mz = np.array([(dN_[i:] * (rm[i:] - rm[i]) * dl[i:]).sum() for i in range(len(rm))]); slope = np.cumsum(Mz / (EIs + EIsh) * dl); chk("Tip deflection in the 45 m/s gust", "beam elements", "blade standing", hb["tip_deflection_mm"], "double integration of bending moment / stiffness", float((slope * dl).sum()) * 1e3, "mm")
Kb, Mb_ = beam(rb, EIs + EIsh, mb, tension(1e-6)); u_ = np.zeros(2 * len(rb)); u_[FB] = np.linalg.solve(Kb[np.ix_(FB, FB)], nodal(rb, mb * (rm - R0) ** 2)[FB]); chk("Natural frequency of a blade, standing", "beam elements, eigenvalue", "stiffness and mass of tubes, glue and shell", fr["0"][0], "Rayleigh: energy of an assumed bending line", math.sqrt(float(u_ @ Kb @ u_) / float(u_ @ Mb_ @ u_)) / 2 / pi, "Hz")
def plate():
    """round plate held at radius 60 mm, ring load on the magnet circle: closed solution"""
    b_, r_, a_, nu, D = .06, RMG, RD, .3, 210e9 * TD ** 3 / 12 / (1 - .09); k = DE["axial_attraction_N"] / (2 * pi * D); th = lambda r: k * r / 2 * (math.log(r) - .5); dth = lambda r: k / 2 * (math.log(r) + .5)
    M4 = np.array([[b_ / 2, 1 / b_, 0, 0], [r_ / 2, 1 / r_, -r_ / 2, -1 / r_], [(1 + nu) / 2, -(1 - nu) / r_ ** 2, -(1 + nu) / 2, (1 - nu) / r_ ** 2], [0, 0, (1 + nu) / 2, -(1 - nu) / a_ ** 2]]); c = np.linalg.solve(M4, [-th(b_), -th(r_), -(dth(r_) + nu * th(r_) / r_), 0]); r = np.linspace(b_, a_, 4001); t = np.where(r < r_, k * r / 2 * (np.log(r) - .5) + c[0] * r / 2 + c[1] / r, c[2] * r / 2 + c[3] / r); return abs(float(((t[1:] + t[:-1]) / 2 * np.diff(r)).sum())) * 1e3
chk("Bending of the rear disc under the magnets", "thin plate finite elements, 16 magnets", f"{DE['axial_attraction_N']} N, {TD * 1e3:.0f} mm steel", sag["rear"], "closed plate formula, load as a ring", plate(), "mm")
def flux():
    """second way to the inductance: magnetic field of coil 0 with its mirror images (magpylib), summed over the area of every winding"""
    import magpylib as mp
    lw, hc = GE["coil_leg_width"], GE["stator_thickness"] - 2 * GE["stator_skin"]; d, z = lw * np.array([1, 3, 5]) / 6, hc * np.array([-.25, .25]); n = GE["turns"] / 6; D = GE["magnet_face_to_face"] + 20; gmd = .2235 * (lw / 3 + hc / 2); rc_, hr, ht = GE["magnet_center_radius"], GE["coil_hole_radial"] / 2, GE["coil_hole_tangential"] / 2; src = []
    for a in d:
        ri, ro, h = rc_ - hr - a, rc_ + hr + a, (ht + a) / rc_; t = np.linspace(-h, h, 5); xy = np.r_[np.c_[ri * np.cos(t), ri * np.sin(t)], np.c_[ro * np.cos(t[::-1]), ro * np.sin(t[::-1])]]; xy = np.r_[xy, xy[:1]]
        for b in z:
            for i in range(-3, 4): src.append(mp.current.Polyline(current=1., vertices=np.c_[xy, np.full(len(xy), i * D + (b if i % 2 == 0 else -b))] * 1e-3))
    def link(k, m):
        P_, w_, s = [], [], (np.arange(m) + .5) / m
        for a in d:
            ri, ro, h = rc_ - hr - a, rc_ + hr + a, (ht + a) / rc_; rr, tt = np.meshgrid(ri + (ro - ri) * s, -h + 2 * h * s + k * pi / 6)
            for b in z: P_.append(np.c_[(rr * np.cos(tt)).ravel(), (rr * np.sin(tt)).ravel(), np.full(m * m, b + (gmd if k == 0 else 0))] * 1e-3); w_.append((rr * (ro - ri) / m * 2 * h / m).ravel() * 1e-6)
        return abs(float((np.asarray(mp.getB(src, np.vstack(P_), sumup=True))[:, 2] * np.concatenate(w_)).sum())) * n * n * (1 if k == 0 else -1)
    M = [link(0, 40)] + [link(k, 12) for k in (1, 2, 3, 4, 5, 6)]; return 4 * (M[0] + 2 * M[3] + M[6] - M[1] - M[4] - M[5] - M[2]), M[0]
chk("Inductance per phase", "line integral between 6 x 6 loops of every pair of coils (Neumann)", f"{GE['turns']} turns, {GE['magnet_face_to_face'] + 20:.0f} mm between the discs", LS * 1e3, "magnetic field of one coil summed over the area of the windings", flux()[0] * 1e3, "mH")
O1, _ = sim(BASE, par(), np.full(20000, 8.5), np.zeros(20000), 1e-3, np.where(np.arange(20000) < 10000, 1, 2), 24., KB, 1); i0 = 10000; ts = float((O1[i0:, 4] < 100 / RPM).argmax()) * 1e-3; w1 = O1[i0 - 1, 4]; ww = np.linspace(100 / RPM, w1, 400); chk("Time to brake from full charging speed to 100 rpm, 8.5 m/s", "time simulation", f"inertia {J:.2f} kg m2, {w1 * RPM:.0f} rpm", ts, "inertia x speed / (mean brake torque - rotor torque)", J * (w1 - 100 / RPM) / float((short(ww, KB) - look(BASE, 1, 20., 3.) * q8 * A * R).mean()), "s")
ct = OUT["coil_temperature"]["expected_tail_35_C_air"]["middle cooling"]; Ast = 2 * pi * ((GE["stator_od"] / 2e3) ** 2 - .07 ** 2); chk("Coil temperature, windiest hours, 35 C air", "heat network: gap, discs, rim", f"{ct['heat_W']} W", ct["coil_C"], "one surface: heat / (15 W/m2K x both faces of the stator)", 35 + ct["heat_W"] / (15 * Ast), "C", "15 W/m2K is an ESTIMATE for slowly moving air")
chk("Bending of the mast at the ropes, 45 m/s gust", "beam elements with the effect of the weight", f"{F50:.0f} N at 8.5 m", c1["largest_moment_Nm"], "force x lever + wind on the free end", F50 * (Hh - Hg) + 1.2 * q50 * DM / 1e3 * (8.65 - Hg) ** 2 / 2, "N m")
Tq_ = (F50 * Hh + 1.2 * q50 * DM / 1e3 * 8.65 ** 2 / 2) / Hg / ca_ + pre; chk("Rope force, 45 m/s gust", "beam elements", f"ropes at {Hg} m, anchors {Rg:.0f} m away", Tr, "moments around the foot of the mast + pretension", Tq_, "N")
Ncr_ = pi ** 2 * 210e9 * ring(DM / 1e3, DM / 1e3 - 2 * TM / 1e3)[1] / Hg ** 2; chk("Buckling of the mast, factor", "beam elements, eigenvalue", f"tube {DM} x {TM}", c1["buckling_factor"], "Euler: pi2 E I / length2 / force at the foot", Ncr_ / c1["foot_force_N"], "-", "the force acts partly at the top, partly along the mast")
def ray():
    """Rayleigh quotient of the mast with ropes: bending line under its own mass forces, head to one side, tube to the other"""
    x = np.linspace(0, 8.65, 80); D_, I_ = ring(DM / 1e3, DM / 1e3 - 2 * TM / 1e3); g = int(np.argmin(abs(x - Hg))); h = int(np.argmin(abs(x - Hh))); K, M_ = beam(x, np.full(79, 210e9 * I_), np.full(79, D_ * 7850), np.array([-(m_all * 9.81 + 3 * pre * sa_ * (z_ < Hg) + pre * sa_ * (z_ < Hg) + D_ * 7850 * 9.81 * (8.65 - z_)) for z_ in (x[1:] + x[:-1]) / 2]), ((g, 2 * EAr / Lr * ca_ ** 2),)); M_[2 * h, 2 * h] += m_all; M_[2 * h + 1, 2 * h + 1] += 6.; f = np.r_[1, np.arange(2, 160)]; P_ = nodal(x, -np.sin(pi * np.minimum((x[1:] + x[:-1]) / 2 / Hg, 1)) * D_ * 7850); P_[2 * h] += m_all; u = np.zeros(160)
    for _ in range(2): u[f] = np.linalg.solve(K[np.ix_(f, f)], P_[f]); P_ = M_ @ u
    return math.sqrt(float(u @ K @ u) / float(u @ M_ @ u)) / 2 / pi
calm = mast(DM, TM, 235e6, 0., 0, 0.)[0]; chk("First swing of the mast", "beam elements, eigenvalue", f"head {m_all:.0f} kg, ropes 8 mm", calm["frequencies_Hz"][0], "Rayleigh: energy of an assumed bending line", ray(), "Hz")
OUT["checks"] = CHECK; OUT["rotor_inertia_kgm2"] = round(J, 3); OUT["phase_inductance_H"] = round(LS, 7)
wl, wh = float(cur["expected"]["charging"][0, 4] * RPM), float(cur["tail turns late"]["charging"][:, 4].max() * RPM); fr_ = calm["frequencies_Hz"]; crit = sorted([round(f * 60) for f in fr_] + [round(f * 20) for f in fr_]); OUT["mast"].update(calm_frequencies_Hz=fr_, working_range_rpm=[round(wl), round(wh)], speeds_that_shake_the_mast_rpm=crit, nearest_below=max(c for c in crit if c < wl), nearest_above=min([c for c in crit if c > wl]))
sf("Mast, distance of the working speed to resonance", f"{max(c for c in crit if c < wl)} rpm below", "working range from", 1, wl / max(c for c in crit if c < wl), "x", 1.1); sf("Mast, distance of the working speed to resonance", f"{min(c for c in crit if c > wl)} rpm above", "working range up to", 1, min(c for c in crit if c > wl) / wh, "x", 1.1)
# ================================================================== 14  picture and files
def picture():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    C, INK, SUB, GRID = ("#257de0", "#f47230", "#00b894"), "#191919", "#666666", "#e4e4e4"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB}); fig, ax = plt.subplots(1, 3, figsize=(13, 4.4), facecolor="white")
    lines = (("expected, charging", "expected", "charging", C[0], "-"), ("tail turns late, charging", "tail turns late", "charging", C[1], "-"), ("load lost, tail turns late", "tail turns late", "no load", C[2], "--"))
    for a, (t, f, u) in zip(ax, (("Shaft power", lambda b: b[:, 7] * b[:, 4], "W"), ("Speed", lambda b: b[:, 4] * RPM, "rpm"), ("Push of the wind on the rotor", lambda b: b[:, 5], "N"))):
        for n, k, m, c, st in lines:
            if not (u == "W" and m == "no load"): a.plot(VS, f(cur[k][m]), color=c, lw=2, ls=st, label=n, solid_capstyle="round")
        a.set_title(t + ", " + u, loc="left", fontsize=11, color=INK); a.set_xlabel("wind, m/s"); a.set_xlim(3, 45); a.set_ylim(0); a.set_xticks([5, 10, 15, 20, 30, 45]); a.grid(axis="y", color=GRID, lw=.8); a.set_axisbelow(True); [a.spines[q].set_visible(False) for q in ("top", "right", "left")]; a.spines["bottom"].set_color(GRID); a.tick_params(length=0)
    h, l = ax[1].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=10, labelcolor=INK); fig.text(.012, .955, "The tail turns the rotor out of the wind", fontsize=13, color=INK, weight="bold"); fig.text(.012, .905, "Steady wind, simulated. Nothing has been built or measured.", fontsize=10, color=SUB); fig.tight_layout(rect=(0, .08, 1, .89)); fig.savefig(H + "/../images/furling.png", dpi=130); plt.close(fig)
if __name__ == "__main__":
    if V50 == 45: picture()
    for s in SF: s["case"] = s["case"].replace("45 m/s", f"{V50:g} m/s")
    OUT["run_time_s"] = round(time.time() - t0, 1); V50 == 45 and json.dump(OUT, open(H + "/structure.json", "w"), indent=1); print(f"\n{'part':46s}{'case':64s}{'value':>9s}{'limit':>10s} {'unit':8s}{'safety':>6s}{'wanted':>7s}")
    for s in SF: print(f"{s['part'][:45]:46s}{s['case'][:63]:64s}{s['value']:9.1f}{s['limit']:10.1f} {s['unit']:8s}{s['safety']:6.2f}{s['wanted']:7.2f}{'' if s['ok'] else '   NOT ENOUGH'}")
    print(f"\n{'second check':60s}{'result':>11s}{'check':>11s} {'unit':5s}{'diff %':>7s}"); [print(f"{c['result_of'][:59]:60s}{c['result']:11.2f}{c['second_result']:11.2f} {c['unit']:5s}{c['difference_percent']:7.1f}") for c in CHECK]
    print("run time", OUT["run_time_s"], "s")
