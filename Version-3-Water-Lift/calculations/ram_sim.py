"""Hydraulic ram in the time domain: pressure waves in the drive pipe, method of characteristics.   [SIM]
The ram lifts a small part of a stream with the force of the rest, without electricity. ram() is used by low_drop.py; check_ram.py compares it with measured rams."""
import math
import numpy as np
from numba import njit
G = 9.81

def wave_speed(d, wall, e_mod): return math.sqrt(2.1e9 / 1000) / math.sqrt(1 + 2.1e9 / e_mod * d / wall)      # water in an elastic pipe, m/s

@njit(cache=False)
def _run(L, d, H, h, a, f, k_in, aw, km, v_close, t_close, t_open, h_open, T, n):
    A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); steps = int(T / dt)
    q, p = np.zeros(n + 1), np.full(n + 1, H); q2, p2 = q.copy(), p.copy(); tau, state = 1., 0      # state 0 open, 1 closing, 2 closed, 3 opening
    vw = vd = 0.; beats = 0; pmax = 0.; skip = steps // 3; was = 0; tm = 0.; tv = 0.
    for s in range(steps):
        cp = p[:-1] + B * q[:-1] - R * q[:-1] * np.abs(q[:-1]); cm = p[1:] - B * q[1:] + R * q[1:] * np.abs(q[1:])
        for i in range(1, n): p2[i] = .5 * (cp[i - 1] + cm[i]); q2[i] = (p2[i] - cm[i]) / B
        # inlet: tank with constant level, entrance loss only for inflow
        q0 = (H - cm[0]) / B
        if q0 > 0: kk = (1 + k_in) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm[0], 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm[0] + B * q0
        # ram end: waste valve to the open air, delivery valve into the air chamber with the constant pressure h
        c = cp[n - 1]; cw = tau * aw * math.sqrt(2 * G); lo, hi = -10., max(c, 0.) + h + 10.
        for _ in range(60):
            m = .5 * (lo + hi); out = cw * math.copysign(math.sqrt(abs(m)), m) + (A * (m - h) / km if m > h else 0.)
            if (c - m) / B > out: lo = m
            else: hi = m
        m = .5 * (lo + hi); p2[n] = m; q2[n] = (c - m) / B; qw = cw * math.copysign(math.sqrt(abs(m)), m); qd = A * (m - h) / km if m > h else 0.
        if state == 0 and q2[n] / A >= v_close: state, tv = 1, 0.
        if state == 1:
            tv += dt; tau = 1 - (tv / t_close) ** 2      # the valve disc starts at rest and is accelerated by the water
            if tau <= 0: tau, state = 0., 2; beats += s >= skip
        elif state == 2 and m < h_open and qd == 0.: state = 3
        if state == 3:
            tau += dt / t_open
            if tau >= 1: tau, state = 1., 0
        if s >= skip: vw += qw * dt; vd += qd * dt; tm += dt; pmax = max(pmax, m)
        q, q2 = q2, q; p, p2 = p2, p
    return vw / tm, vd / tm, beats / tm * 60, pmax

def ram(L, d, H, h, v_close, wall=.003, e_mod=2.0e11, f=.02, k_in=.5, k_waste=10.7, km=1.49, t_close=.10, t_open=.10, h_open=None, T=None, n=30):
    """L, d: drive pipe in m; H: supply head, h: delivery head, both above the waste valve, m; v_close: water speed in the drive pipe at which the waste valve starts to shut, m/s.
    k_waste: loss of the open waste valve in velocity heads of the drive pipe; km: loss of the delivery valve, m per m/s of drive pipe speed. Defaults: 4-inch ram measured by Lansford and Dugan, 1941."""
    A = math.pi * d * d / 4; a = wave_speed(d, wall, e_mod); aw = A / math.sqrt(k_waste); v_end = math.sqrt(2 * G * H / (k_waste + 1 + k_in + f * L / d)); period = L / (G * H) * v_close * 2 + .5
    if v_close >= .97 * v_end: return None            # the water never gets fast enough to shut the valve
    qw, qd, bpm, pmax = _run(L, d, H, h, a, f, k_in, aw, km, v_close, t_close, t_open, .5 * H if h_open is None else h_open, T or 40 * period, n)
    q = qw + qd; return dict(drive_l_s=q * 1000, waste_l_s=qw * 1000, delivered_l_s=qd * 1000, beats_min=bpm, eff_useful=qd * h / (q * H) if q > 0 else 0., eff_rankine=qd * (h - H) / (qw * H) if qw > 0 else 0., peak_bar=pmax * G / 100, wave_speed=a)

if __name__ == "__main__":
    r3 = lambda r: {k: round(v, 3) for k, v in r.items()}
    print("Drive pipe 100 mm steel, 12 m, supply head 2 m, delivery head 11 m")
    for v in (.3, .5, .7, .9, 1.1): print(v, r3(ram(12., .10, 2., 11., v)))
    print("fewer and more pipe sections:", r3(ram(12., .10, 2., 11., .7, n=15)), r3(ram(12., .10, 2., 11., .7, n=90)))
