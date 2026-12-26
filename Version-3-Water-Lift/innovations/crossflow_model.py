"""Strip model of a cross-flow wheel, used by crossflow_nozzle.py and by the test rig. What it does and how far it can be trusted: see crossflow_nozzle.py.   [SIM]"""
import math
import numpy as np
from numba import njit

G, RHO, NU = 9.81, 1000., 1.2e-6
CG, CE, KEDGE, MIX, KSH, FILL = .15, 1.0, .5, .25, .5, .8
rad, deg = math.radians, math.degrees


@njit
def friction(w, h, W, eps):
    """Darcy friction factor / hydraulic diameter of a water film of thickness h on a blade of width W"""
    Dh = 4 * h * W / (W + 2 * h); Re = max(w * Dh / NU, 500.)
    return max((-1.8 * math.log10((eps / Dh / 3.7) ** 1.11 + 6.9 / Re)) ** -2, 64 / Re) / Dh


@njit
def blade_row(w2, r0, r1, psi, om, sg, rb, d2, flux, W, eps, p, grav, free, pitch, t, fk):
    """Follows one strip along the round blade from radius r0 to r1 (sg = +1 inward, -1 outward).
    Returns relative speed squared, place, heat, height gained by the turning of the wheel."""
    n = 14; dr = (r1 - r0) / n; r = r0; heat = zrot = 0.
    for k in range(n):
        rm = r + dr / 2; cb = min(.995, max(-.995, (rm * rm + rb * rb - d2) / (2 * rm * rb))); sb = math.sqrt(1 - cb * cb); ds = abs(dr) / sb
        full = flux / max(1e-4, pitch * rm * sb - t); w = math.sqrt(max(w2, .25 * full * full, 1e-3))      # a full passage cannot flow slower than its water
        lost = fk * friction(w, min(flux / w, free), W, eps) * ds * w * w; rel = sg * cb / rm * ds; rot = om * ds / w
        z0, z1, z2 = r * math.sin(psi), (r + dr) * math.sin(psi + rel), (r + dr) * math.sin(psi + rel + rot)
        w2 += om * om * ((r + dr) ** 2 - r * r) - lost + 2 * p / n / RHO - 2 * G * (z1 - z0) * grav
        heat += lost / 2; zrot += (z2 - z1) * grav; psi += rel + rot; r += dr
    return w2, psi, heat, zrot


@njit
def wheel(rpm, H, mouth, R1, m, N, t, b1, b2, S, W, arc, dal, psi0, gap, phi2, eps, ds, kedge, mix, ksh, grav, fill, cg, wide, ce, fk, out):
    """H: head at the wheel center (mouth=1: at the nozzle mouth), m. S: nozzle throat, arc: nozzle wrap, dal: spread of the entry angle along the arc,
    phi2: share of the head the nozzle turns into speed energy. Returns efficiency on H, water in m3/s; out: loss shares."""
    ns = 30; om = rpm * math.pi / 30; U1 = om * R1; R2 = m * R1; U2 = om * R2
    pitch = 2 * math.pi / N; s1 = pitch * R1; s2 = pitch * R2
    b1c, b1s, b2c, b2s = math.cos(b1), math.sin(b1), math.cos(b2), math.sin(b2)
    rb = (R1 * R1 - R2 * R2) / (2 * (R1 * b1c - R2 * b2c)); d2 = R1 * R1 + rb * rb - 2 * R1 * rb * b1c      # blade radius, blade center
    kg = min(.6, cg * (s1 / ((R1 - R2) / math.sin((b1 + b2) / 2))) ** 2)
    x = (np.arange(ns) + .5) / ns; al = np.maximum(.02, math.asin(min(.95, S / (R1 * arc))) * (1 + dal * (1 - 2 * x)))
    ps = psi0 + arc * x; q = np.sin(al); area = q.sum() * R1 * arc / ns; q = q / q.sum()
    zm = (q * np.sin(ps)).sum() * R1 * grav; Hc = H + (zm if mouth else 0.)
    cx2, cy2, p2, wf, heat1, ex1 = np.zeros(ns), np.zeros(ns), np.zeros(ns), np.zeros(ns), np.zeros(ns), np.zeros(ns)
    lo, hi, p = 0., RHO * G * H * .95, 0.; L = np.zeros(9); EN = P = Vm = Qw = cross = fr = 0.
    thx = arc + pitch / 2                                                  # passages empty a little longer than they fill
    pocket = om * (R1 * R1 - R2 * R2) / 2 * (1 - t / (s1 * b1s)) * fill      # water the pockets can carry away
    for it in range(26):                                                   # find the pressure in front of the wheel
        if it: p = (lo + hi) / 2
        cap = P = EN = 0.; L[:] = 0.
        for i in range(ns):
            v2 = max(.01, 2 * G * Hc * phi2 - 2 * G * R1 * math.sin(ps[i]) * grav - 2 * p / RHO); V = math.sqrt(v2)
            cu, cr = V * math.cos(al[i]), V * math.sin(al[i]); wu = cu - U1; w = math.hypot(wu, cr); bf = math.atan2(cr, wu)
            e = min(1., t / (s1 * math.sin(bf))) * kedge; c = max(0., math.cos(bf - b1)); wf[i] = w * w * (1 - e) * c * c * (1 - kg)
            L[1] += q[i] * w * w * e / 2; L[2] += q[i] * (w * w * (1 - e) - wf[i]) / 2
            w2, pp, heat1[i], zr = blade_row(wf[i], R1, R2, ps[i], om, 1., rb, d2, cr * s1, W, eps, p, grav, max(1e-4, s2 * b2s - t), pitch, t, fk)
            EN += q[i] * (v2 / 2 + p / RHO + G * R1 * math.sin(ps[i]) * grav); P += q[i] * U1 * cu; p2[i] = 99.; cx2[i] = cy2[i] = 0.
            if w2 <= 0: continue                                           # cannot climb inward
            wb = math.sqrt(w2); cu2, cr2 = U2 + wb * b2c, wb * b2s; ex1[i] = -U2 * cu2 - G * zr; p2[i] = pp; sn, co = math.sin(pp), math.cos(pp)
            cx2[i], cy2[i] = -cr2 * co - cu2 * sn, -cr2 * sn + cu2 * co; cap += wb * (b2s - t / s2) * q[i]
        ok = p2 < 90; fr = (q * ok).sum(); Vm = math.sqrt(max(.01, 2 * G * Hc * phi2 - 2 * G * zm - 2 * p / RHO)); Qw = Vm * area
        cross = min(Qw * fr, cap / max(fr, 1e-9) * R2 * thx * (1 + (wide - 1) / 2)) if fr > 0 else 0.; good = Qw - cross <= pocket
        if it == 0 and good: break
        if it: lo, hi = (lo, p) if good else (p, hi)
        if hi - lo < 5.: break
    fc = min(cross / max(Qw * fr, 1e-12), max(0., 1 - ce * pitch / arc)) if fr > 0 else 0.
    mx, my = (cx2 * q * ok).sum() / max(fr, 1e-9), (cy2 * q * ok).sum() / max(fr, 1e-9)
    for i in range(ns):
        kc = fc if ok[i] else 0.; k0 = q[i] * (1 - kc); k1 = q[i] * kc
        if k0 > 0:                                                         # pocket water: its relative speed is lost, the wheel throws it out
            w42 = min(wf[i] + 2 * p / RHO, om * om * (R1 * R1 - R2 * R2) / 2) * .9; wo = math.sqrt(w42); c4u, c4r = U1 - wo * b1c, wo * b1s
            P -= k0 * U1 * c4u; L[7] += k0 * (c4u ** 2 + c4r ** 2) / 2; EN -= k0 * G * R1 * math.sin(ps[i]) * grav; L[6] += k0 * (wf[i] / 2 + p / RHO - w42 / 2)
        if k1 <= 0: continue
        P += k1 * ex1[i]; L[3] += k1 * heat1[i]; cx, cy = cx2[i] * (1 - mix) + mx * mix, cy2[i] * (1 - mix) + my * mix
        L[4] += k1 * (cx2[i] ** 2 + cy2[i] ** 2 - cx * cx - cy * cy) / 2
        x0, y0, cc = R2 * math.cos(p2[i]), R2 * math.sin(p2[i]), cx * cx + cy * cy
        if abs(x0 * cy - y0 * cx) / math.sqrt(cc) < ds / 2:                # hits the shaft
            L[4] += k1 * cc * ksh / 2; f = math.sqrt(1 - ksh); cx *= f; cy *= f; cc *= 1 - ksh
        tt = max(0., -2 * (x0 * cx + y0 * cy) / cc); x3, y3 = x0 + cx * tt, y0 + cy * tt; p3 = math.atan2(y3, x3)
        f = math.sqrt(max(.05, 1 + 2 * G * (y0 - y3) * grav / cc)); cx *= f; cy *= f
        sn, co = math.sin(p3), math.cos(p3); cu, cr = -cx * sn + cy * co, cx * co + cy * sn; wu = cu - U2; w = math.hypot(wu, cr)
        e = min(1., t / (s2 * max(.05, cr / w))) * kedge if cr > 0 else 1.
        c = max(0., (-wu * b2c + cr * b2s) / w); w3 = w * w * (1 - e) * c * c * (1 - kg); L[5] += k1 * (w * w - w3) / 2; P += k1 * U2 * cu
        w42, p4, heat, zr = blade_row(w3, R2, R1, p3, om, -1., rb, d2, Qw / (R1 * thx) * s1, W, eps, 0., grav, max(1e-4, s1 * b1s - t), pitch, t, fk)
        wo = math.sqrt(max(0., w42)); c4u, c4r = U1 - wo * b1c, wo * b1s
        L[3] += k1 * heat; P += k1 * (-U1 * c4u - G * zr); L[7] += k1 * (c4u ** 2 + c4r ** 2) / 2; EN -= k1 * G * R1 * math.sin(p4) * grav
    leak = min(.6, gap / S * math.sqrt(1 + 2 * p / RHO / (Vm * Vm))); e0 = G * H
    out[1:8] = L[1:8] / e0 * (1 - leak); out[8] = leak * P / e0 + leak * L[1:8].sum() / e0
    out[9] = p / (RHO * e0); out[10] = fc * fr; out[11] = (EN - P - L[1:8].sum()) / e0; out[12] = EN / e0
    return P * (1 - leak) / e0, Qw * W


KEYS = "H mouth R1 m N t b1 b2 S W arc dal psi0 gap phi2 eps ds kedge mix ksh grav fill cg wide ce fk".split()
# one set of assumptions for all machines; gap and nozzle quality are not published and are assumed
BASE = dict(mouth=0, t=.003, b1=rad(30), b2=rad(90), dal=0., psi0=rad(50), gap=.0015, phi2=.95, eps=2e-5, ds=0., kedge=KEDGE, mix=MIX, ksh=KSH, grav=1., fill=FILL, cg=CG, wide=1., ce=CE, fk=1.)

def run(rpm, **k):
    c = BASE | k; o = np.zeros(14)
    e, Q = wheel(float(rpm), *[int(c[x]) if x in ("mouth", "N") else float(c[x]) for x in KEYS], o)
    return e, Q, o

def jet_rpm(c): return math.sqrt(2 * G * c["H"]) / c["R1"] * 30 / math.pi

def best(**c):
    """Efficiency, rpm and rim speed / jet speed at the best point"""
    u = float(max(np.arange(.24, .80, .01), key=lambda x: run(jet_rpm(c) * x, **c)[0])); n = jet_rpm(c) * u
    return run(n, **c)[0], n, u

def free_run(c, n):
    """Speed without load, rpm"""
    lo, hi = n, 3.5 * n
    while hi - lo > 1:
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if run(mid, **c)[0] > 0 else (lo, mid)
    return lo
