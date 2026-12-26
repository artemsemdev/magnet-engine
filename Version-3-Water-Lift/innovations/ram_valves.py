"""Hydraulic ram with a moving waste valve: pressure waves in the drive pipe, every valve disc has its own motion.   [SIM]
Heads in m above the water below the ram. Heads and flows at the ram; used by magnet_ram.py. Checked there against two measured rams."""
import math
import numpy as np
from numba import njit
G, RHO = 9.81, 1000.

def wave_speed(d, wall, e_mod): return math.sqrt(2.1e9 / RHO) / math.sqrt(1 + 2.1e9 / e_mod * d / wall)      # m/s, water in an elastic pipe

@njit(cache=False)
def _run(L, d, H, h, a, f, k_in, k0, slot, Av, S, m, W, Fm, g0, km, Vb, C, low, T, n, start, rec):
    """slot: Cd x rim of one disc, m. Av, S, m: area, stroke, mass of one disc. W[i], Fm[i]: weight and magnet that hold disc i open. start: how many discs are open at the beginning."""
    A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); N = int(T / dt); nv = len(W); skip = N // 3
    q, p = np.zeros(n + 1), np.full(n + 1, H); q2, p2 = q.copy(), p.copy(); x = np.zeros(nv); x[:start] = S; u = np.zeros(nv); shut = x <= 0.
    vb = 0.; yo = H; waste = deliv = tm = 0.; pmax, pmin = -1e9, 1e9; beats = 0; busy = False; t0 = 0.; tsum = 0.; ncl = 0; hit = hit_open = vmax = 0.; out = np.zeros((max(rec, 1), 6))
    for s in range(N):
        cp = p[:-1] + B * q[:-1] - R * q[:-1] * np.abs(q[:-1]); cm = p[1:] - B * q[1:] + R * q[1:] * np.abs(q[1:])
        for i in range(1, n): p2[i] = .5 * (cp[i - 1] + cm[i]); q2[i] = (p2[i] - cm[i]) / B
        q0 = (H - cm[0]) / B                                                                   # inlet from a pond, entrance loss only for inflow
        if q0 > 0: kk = (1 + k_in) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm[0], 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm[0] + B * q0; c = cp[n - 1]; area = slot * x.sum()
        cw = A * math.sqrt(2 * G / (k0 + (A / area) ** 2)) if area > 1e-9 else 0.             # waste valves: loss of the box and of the ring gaps
        lo, hi = -60., max(c, 0.) + h + 20.
        for _ in range(50):
            y = .5 * (lo + hi); o = cw * math.copysign(math.sqrt(abs(y)), y)
            if y > h or vb > 0.: o += A * (y - h) / km                                         # delivery valve; after the push it lets the volume Vb flow back before it is shut
            if area <= 1e-9: o += C * (max(y, 0.) - max(yo, 0.)) / dt                           # soft rubber of the shut waste valves
            if (c - y) / B > o: lo = y
            else: hi = y
        y = max(.5 * (lo + hi), low); yo = y; p2[n] = y; q2[n] = (c - y) / B; qw = cw * math.copysign(math.sqrt(abs(y)), y); qd = A * (y - h) / km if (y > h or vb > 0.) else 0.; vb = min(max(vb + qd * dt, 0.), Vb)
        for i in range(nv):                                                                     # discs: the pressure difference pushes them shut
            F = RHO * G * y * Av - W[i] - Fm[i] / (1 + (S - x[i]) / g0) ** 2; u[i] -= F / m * dt; xn = x[i] + u[i] * dt
            if xn >= S: hit_open = max(hit_open, .5 * m * u[i] ** 2); xn = S; u[i] = -.2 * u[i] if abs(u[i]) > .05 else 0.
            if xn <= 0.: hit = max(hit, .5 * m * u[i] ** 2); xn = 0.; u[i] = max(u[i], 0.)
            x[i] = xn
        open_share = x.sum() / (nv * S)
        if open_share >= (.9999 if nv == 1 else .985): busy = True; t0 = s * dt                                           # closing time: from the last moment fully open to all shut
        if busy and open_share <= 0.:
            busy = False
            if s >= skip: beats += 1; tsum += s * dt - t0; ncl += 1
        if s >= skip: waste += qw * dt; deliv += qd * dt; tm += dt; pmax = max(pmax, y); pmin = min(pmin, y); vmax = max(vmax, q2[n] / A)
        if rec > 0 and s >= N - rec: j = s - N + rec; out[j, 0] = s * dt; out[j, 1] = y; out[j, 2] = q2[n] / A; out[j, 3] = x.mean(); out[j, 4] = qw; out[j, 5] = qd
        q, q2 = q2, q; p, p2 = p2, p
    return waste / tm, deliv / tm, beats / tm * 60, pmax, pmin, tsum / max(ncl, 1), hit, hit_open, vmax, out

def ram(L, d, wall, e_mod, H, h, valves, disc, S, m, weight=0., magnet=0., g0=.005, Av=None, f=.015, k_in=.2, k0=1., cd=.55, km=1.5, Vb=0., C=0., low=-9.5, T=40., n=30, spread=0., start=None, rec=0):
    """weight, magnet: total holding force of all discs, N. spread: difference between the strongest and the weakest disc / 2, as a share. low: lowest pressure in m; near -10 water boils."""
    s = 1 + spread * np.linspace(-1, 1, valves) if valves > 1 else np.ones(1)
    r = _run(L, d, H, h, wave_speed(d, wall, e_mod), f, k_in, k0, cd * math.pi * disc, Av or math.pi * disc ** 2 / 4, S, m, weight / valves * s, magnet / valves * s, g0, km, Vb, C, low, T, n, valves if start is None else start, rec)
    q = r[0] + r[1]; o = dict(drive_l_s=q * 1e3, delivered_l_s=r[1] * 1e3, eff=r[1] * h / (q * H) if q > 0 else 0., eff_rankine=r[1] * (h - H) / (r[0] * H) if r[0] > 0 else 0., beats_min=r[2], close_s=r[5], hit_j=r[6], hit_open_j=r[7], peak_m=r[3], low_m=r[4], v_max=r[8])
    return (o, r[9]) if rec else o
def moving(disc, own): return own + 8 / 3 * RHO * (disc / 2) ** 3      # kg: the disc and the water that moves with it
