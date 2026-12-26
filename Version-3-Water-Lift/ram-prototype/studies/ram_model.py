"""Hydraulic ram: pressure waves in the drive pipe, every waste valve disc and the delivery valve have their own motion.   [SIM]
Heads in m above the water below the ram. It grew out of innovations/ram_valves.py, which was checked against two measured rams. New here:
- loss of the open waste valve from the handbook of Idelchik or from the flow simulation proof/e2_valve.py,
- the water closes a disc only with a part of (pressure x area), also from the flow simulation,
- a delivery valve made of small discs with springs, instead of two assumed numbers."""
import math
import numpy as np
from numba import njit
G, RHO = 9.81, 1000.

def wave_speed(d, wall, e_mod): return math.sqrt(2.1e9 / RHO) / math.sqrt(1 + 2.1e9 / e_mod * d / wall)      # m/s, water in an elastic pipe
def moving(disc, own): return own + 8 / 3 * RHO * (disc / 2) ** 3                                            # kg: the disc and the water that moves with it

@njit(cache=False)
def _tab(x, xt, yt):
    if x <= xt[0]: return yt[0]
    for i in range(1, len(xt)):
        if x < xt[i]: return yt[i - 1] + (yt[i] - yt[i - 1]) * (x - xt[i - 1]) / (xt[i] - xt[i - 1])
    return yt[-1]

@njit(cache=False)
def _flows(y, h, cw, area, Av, share, W, Fm, g0, S, x, u, m, dt, disp, km, A, vb, C, yo, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, seat, kx, kf_):
    """Flow out of the chamber at pressure y: through the open waste valves, pushed by their discs, through the delivery valve, into the soft rubber. Also the new speeds of the discs are part of it (solved together, otherwise the calculation shakes)."""
    qw = cw * math.copysign(math.sqrt(abs(y)), y)
    if disp > 0:
        for i in range(len(x)):
            un = u[i] - dt / m[i] * (RHO * G * y * Av * share[i] - W[i] - Fm[i] / (1 + (S - x[i]) / g0) ** 2)
            if i == 0 and len(kx): un += dt / m[i] * _tab(x[i], kx, kf_)
            if seat > 0. and x[i] < 0.: un += dt / m[i] * (-seat * x[i] - .3 * math.sqrt(seat * m[i]) * u[i])      # the rubber of the seat pushes back and eats energy
            if seat <= 0. and x[i] <= 0. and un < 0. or x[i] >= S and un > 0.: un = 0.
            un = min(un, (S - x[i]) / dt); un = un if seat > 0. else max(un, -x[i] / dt); qw -= disp * Av * un
    if dn == 0: qd = A * (y - h) / km if (y > h or vb > 0.) else 0.
    else:
        un = ud + dt / dm * (RHO * G * (y - h) * dAh - dF - dk * xd)
        if xd <= 0. and un < 0. or xd >= dS and un > 0.: un = 0.
        un = max(min(un, (dS - xd) / dt), -xd / dt); qd = cd * math.copysign(math.sqrt(abs(y - h)), y - h) + dn * dAd * un
    return qw, qd, (C * (max(y, 0.) - max(yo, 0.)) / dt if area <= 1e-9 else 0.)

@njit(cache=False)
def _run(L, d, H, h, a, f, k_in, k0, D0, Av, S, m, W, Fm, g0, km, Vb, C, low, T, n, start, rec, xt, kt, st, disp, dv, leak, seat, kx, kf_):
    A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); N = int(T / dt); nv = len(W); skip = N // 3; Ah = math.pi * D0 * D0 / 4
    dn, dD0, dDd, dS, dm, dF, dk = dv; dAh, dAd = math.pi * dD0 ** 2 / 4, math.pi * dDd ** 2 / 4; xd = ud = 0.
    q, p = np.zeros(n + 1), np.full(n + 1, H); q2, p2 = q.copy(), p.copy(); x = np.zeros(nv); x[:start] = S; u = np.zeros(nv); share = np.ones(nv)
    vb = 0.; yo = H; waste = deliv = tm = back = 0.; pmax, pmin = -1e9, 1e9; beats = 0; busy = False; t0 = 0.; tsum = 0.; ncl = 0; hit_open = vmax = uhit = dhit = 0.; hits = np.zeros(nv); out = np.zeros((max(rec, 1), 7)); en = np.zeros(7); kf = f * dx / (2 * G * d * A * A)      # en: pond, entrance, pipe friction, waste valves, delivery valve, useful, stored at the start and the end
    for s in range(N):
        cp = p[:-1] + B * q[:-1] - R * q[:-1] * np.abs(q[:-1]); cm = p[1:] - B * q[1:] + R * q[1:] * np.abs(q[1:])
        for i in range(1, n): p2[i] = .5 * (cp[i - 1] + cm[i]); q2[i] = (p2[i] - cm[i]) / B
        q0 = (H - cm[0]) / B                                                                   # inlet from a pond, entrance loss only for inflow
        if q0 > 0: kk = (1 + k_in) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm[0], 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm[0] + B * q0; c = cp[n - 1]; area = 0.
        for i in range(nv):
            if x[i] > 1e-6: area += Ah / math.sqrt(1.55 + .155 * (D0 / x[i]) ** 2 if len(xt) == 0 else kt[0] * (xt[0] / x[i]) ** 2 if x[i] < xt[0] else _tab(x[i], xt, kt))      # hole, turn around the disc, leaving speed
            share[i] = 1. if len(xt) == 0 else 1. - (1. - st[0]) * x[i] / xt[0] if x[i] < xt[0] else _tab(x[i], xt, st)
        cw = A * math.sqrt(2 * G / (k0 + (A / area) ** 2)) if area > 1e-9 else 0.             # waste valves: loss of the box and of the ring gaps
        cw += .6 * leak * math.sqrt(2 * G)                                                      # a gap that never shuts, for example a stone under a disc
        cd = dn * dAh * math.sqrt(2 * G / (.55 + 1. + .155 * (dD0 / xd) ** 2)) if dn > 0 and xd > 1e-6 else 0.      # delivery valve: hole, ring gap, leaving speed
        lo, hi = -60., max(c, 0.) + h + 20.
        for _ in range(45):
            y = .5 * (lo + hi); a1, a2, a3 = _flows(y, h, cw, area, Av, share, W, Fm, g0, S, x, u, m, dt, disp, km, A, vb, C, yo, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, seat, kx, kf_)
            if (c - y) / B > a1 + a2 + a3: lo = y
            else: hi = y
        y = max(.5 * (lo + hi), low); qw, qd, _ = _flows(y, h, cw, area, Av, share, W, Fm, g0, S, x, u, m, dt, disp, km, A, vb, C, yo, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, seat, kx, kf_)
        yo = y; p2[n] = y; q2[n] = (c - y) / B
        if dn == 0: vb = min(max(vb + qd * dt, 0.), Vb)                                          # simple delivery valve: after the push it lets the volume Vb flow back before it is shut
        else:
            ud += dt / dm * (RHO * G * (y - h) * dAh - dF - dk * xd); xn = xd + ud * dt
            if xn >= dS: xn = dS; ud = min(ud, 0.)
            if xn <= 0.: dhit = max(dhit, -ud); xn = 0.; ud = max(ud, 0.)
            xd = xn
        for i in range(nv):                                                                     # discs: the pressure difference pushes them shut
            F = RHO * G * y * Av * share[i] - W[i] - Fm[i] / (1 + (S - x[i]) / g0) ** 2
            if i == 0 and len(kx): F -= _tab(x[i], kx, kf_)
            if seat > 0. and x[i] < 0.: F -= -seat * x[i] - .3 * math.sqrt(seat * m[i]) * u[i]
            u[i] -= F / m[i] * dt; xn = x[i] + u[i] * dt
            if xn >= S: hit_open = max(hit_open, .5 * m[i] * u[i] ** 2 * (s >= skip)); xn = S; u[i] = -.2 * u[i] if abs(u[i]) > .05 else 0.
            if xn <= 0. and (seat <= 0. or x[i] > 0.):
                if s >= skip: hits[i] = max(hits[i], .5 * m[i] * u[i] ** 2); uhit = max(uhit, -u[i])
                if seat <= 0.: xn = 0.; u[i] = max(u[i], 0.)
            x[i] = xn
        open_share = np.maximum(x, 0.).sum() / (nv * S)
        if open_share >= (.9999 if nv == 1 else .985): busy = True; t0 = s * dt                                           # closing time: from the last moment fully open to all shut
        if busy and open_share <= 0.:
            busy = False
            if s >= skip: beats += 1; tsum += s * dt - t0; ncl += 1
        if s >= skip:
            waste += qw * dt; deliv += qd * dt; tm += dt; pmax = max(pmax, y); pmin = min(pmin, y); vmax = max(vmax, q2[n] / A); back -= min(qd, 0.) * dt
            en[0] += H * q2[0] * dt; en[1] += (H - p2[0]) * q2[0] * dt; en[3] += y * qw * dt; en[4] += (y - h) * qd * dt; en[5] += h * qd * dt      # energy, m of water x m³
            for i in range(n + 1): en[2] += kf * abs(q2[i]) ** 3 * dt * (.5 if i == 0 or i == n else 1.)
        if rec > 0 and s >= N - rec: j = s - N + rec; out[j, 0] = s * dt; out[j, 1] = y; out[j, 2] = q2[n] / A; out[j, 3] = x.mean(); out[j, 4] = qw; out[j, 5] = qd; out[j, 6] = xd
        if s == skip or s == N - 1:
            e = 0.
            for i in range(n + 1): e += (q2[i] ** 2 / (2 * G * A) + p2[i] ** 2 * G * A / (2 * a * a)) * dx * (.5 if i == 0 or i == n else 1.)
            en[6] += e if s == N - 1 else -e
        q, q2 = q2, q; p, p2 = p2, p
    return waste / tm, deliv / tm, beats / tm * 60, pmax, pmin, tsum / max(ncl, 1), hits, hit_open, vmax, out, en, uhit, dhit, back / max(beats, 1)

def ram(L, d, wall, e_mod, H, h, valves, disc, hole, S, m, weight=0., magnet=0., g0=.005, Av=None, f=.015, k_in=.2, k0=.8, km=1.5, Vb=0., C=0., low=-9.5, T=40., n=30, spread=0., start=None, rec=0, table=None, disp=0., dv=None, leak=0., stuck=0, seat=0., starter=None):
    """L, d, wall, e_mod: drive pipe. H: drop at the pipe, h: pressure behind the ram, both in m. valves, disc, hole, S, m: number, size, hole, stroke and moving mass of the waste discs. m and weight may also be lists, one number for each valve.
    weight, magnet: total holding force of all discs, N. spread: difference between the strongest and the weakest disc / 2, as a share. low: lowest pressure in m; near -10 water boils.
    table: openings in m, loss of the valve (in speed heads of the hole), share of the pressure that closes the disc. disp: 1 = the moving discs push water; this refinement made the agreement with measured rams worse (proof/e2b), so it is off. leak: m² that never shut. stuck: so many discs are held open. seat: stiffness of the rubber under one disc in N/m; 0 = the disc stops dead. starter: openings in m and forces in N of a magnet that pushes the first valve open.
    dv: delivery valve (number of discs, hole, disc, stroke, moving mass, spring force when shut in N, spring rate in N/m); without it km (m per m/s) and Vb (m³ that flow back) are used."""
    s = 1 + spread * np.linspace(-1, 1, valves) if valves > 1 else np.ones(1)
    w = np.ones(valves) * weight / (valves if np.ndim(weight) == 0 else 1) * s; w[:stuck] = 1e7      # numbers for each valve may be given instead of one sum
    r = _run(L, d, H, h, wave_speed(d, wall, e_mod), f, k_in, k0, hole, Av or math.pi * disc ** 2 / 4, S, np.ones(valves) * m, w, magnet / valves * s, g0, km, Vb, C, low, T, n, valves if start is None else start, rec, *(np.array(t, float) for t in (table or ([], [], []))), disp, tuple(float(v) for v in (dv or (0, .03, .03, .01, 1., 0., 0.))), leak, seat, *(np.array(t, float) for t in (starter or ([], []))))
    q = r[0] + r[1]; o = dict(drive_l_s=q * 1e3, delivered_l_s=r[1] * 1e3, eff=r[1] * h / (q * H) if q > 0 else 0., eff_rankine=r[1] * (h - H) / (r[0] * H) if r[0] > 0 else 0., beats_min=r[2], close_s=r[5], hit_j=float(r[6].max()), hits_j=r[6], hit_open_j=r[7], peak_m=r[3], low_m=r[4], v_max=r[8], energy=r[10], hit_m_s=r[11], delivery_hit_m_s=r[12], back_ml=r[13] * 1e6)
    return (o, r[9]) if rec else o
