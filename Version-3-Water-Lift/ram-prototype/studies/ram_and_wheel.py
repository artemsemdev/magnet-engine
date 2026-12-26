"""Can a ram push a wheel, and does it help? Waste water on a wheel, shared drop, pulsed jets, a wheel that is the valve, a ram with crank or freewheel, and the plain slow wheel as yardstick.   [SIM]
Writes ram_and_wheel.json and ram_and_wheel.png, about 70 s with two processes. Heads in m of water above the lower water."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
from scipy.optimize import differential_evolution
H_ = os.path.dirname(os.path.abspath(__file__)); V3 = H_ + "/../.."; sys.dont_write_bytecode = True; sys.path[:0] = [V3 + "/innovations", V3 + "/calculations"]
import magnet_ram as M
from ram_valves import ram, wave_speed, G, RHO
from house_gain import gain
DROP, NET, S100 = 2., 1.88, 117.4                                  # m; m after screen and pipe; W at the generator shaft for 100 W of DC
D200, W200, PVC = .1876, .0062, 3.2e9; BELT, CHAIN, MECH = .95, .96, .10      # toothed belt as in step 7; chain on the rim of the slow wheel, ESTIMATE (a spur gear of 1913 lost 2.5 to 3 %); friction of piston and crank as share of the work, ESTIMATE
JET2SHAFT = S100 / (G * 2.10 * 8.8)                                # nozzle wheel of version 1: water in front of the nozzle -> shaft
RIM = 6.2                                                          # m/s, rim speed that wheel needs

# ---------- 1. pipe with a machine at its end ----------
@njit(cache=False)
def cycle(L, d, H, a, f, k_in, k0, Aw, qp, leak, h, km, An, low, T, ncyc, n, v0, rec):
    """Pressure waves in the pipe. The machine repeats itself every T seconds: Aw = Cd x opening of the waste port, qp = m3/s that a piston takes (negative: gives back). leak: Cd x gap area.
    h, km: vessel behind a delivery valve (km < 0: none). An: Cd x nozzle behind a check valve (0: none). Returns W: inlet, friction, entrance, waste, leak, piston net, vessel, delivery valve, jets, piston strokes that push; then m3/s."""
    A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); N = int(ncyc * T / dt); skip = N // 2; m = len(Aw); q = np.full(n + 1, v0 * A); p = np.full(n + 1, H); q2 = q.copy(); p2 = p.copy(); cp = np.empty(n); cm = np.empty(n)
    E = np.zeros(11); out = np.zeros((max(rec, 1), 7)); tm = 0.; top, bot = -1e9, 1e9
    for s in range(N):
        t = (s * dt / T) % 1. * m; i0 = int(t) % m; w = t - int(t); aw = Aw[i0] * (1 - w) + Aw[(i0 + 1) % m] * w; Q = qp[i0] * (1 - w) + qp[(i0 + 1) % m] * w; fr = 0.
        for i in range(n): cp[i] = p[i] + B * q[i] - R * q[i] * abs(q[i]); cm[i] = p[i + 1] - B * q[i + 1] + R * q[i + 1] * abs(q[i + 1]); fr += R * (abs(q[i]) ** 3 + abs(q[i + 1]) ** 3) / 2
        for i in range(1, n): p2[i] = .5 * (cp[i - 1] + cm[i]); q2[i] = (p2[i] - cm[i]) / B
        q0 = (H - cm[0]) / B
        if q0 > 0: kk = (1 + k_in) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm[0], 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm[0] + B * q0; c = cp[n - 1]; cw = A * math.sqrt(2 * G / (k0 + (A / aw) ** 2)) if aw > 1e-9 else 0.; cl = leak * math.sqrt(2 * G); k = cw + cl; r = c - B * Q
        y = math.copysign(1, r) * ((-k * B + math.sqrt(k * k * B * B + 4 * abs(r))) / 2) ** 2; qd = qn = 0.
        if km >= 0 and y > h:
            lo, hi = h, max(r, h)
            for _ in range(45):
                y = .5 * (lo + hi)
                if (r - y) / B > k * math.sqrt(y) + A * (y - h) / km: lo = y
                else: hi = y
            qd = A * (y - h) / km
        if An > 0 and y > 0: kn = An * math.sqrt(2 * G); kt = k + kn; y = ((-kt * B + math.sqrt(kt * kt * B * B + 4 * max(r, 0.))) / 2) ** 2; qn = kn * math.sqrt(y)
        y = max(y, low); p2[n] = y; q2[n] = (c - y) / B; sg = math.copysign(math.sqrt(abs(y)), y); qw = cw * sg                      # low: a small air valve opens
        if s >= skip:
            g = RHO * G * dt; tm += dt; top = max(top, y); bot = min(bot, y)
            E[0] += g * H * q2[0]; E[1] += g * fr; E[2] += g * (H - p2[0]) * q2[0]; E[3] += g * y * qw; E[4] += g * y * cl * sg; E[5] += g * y * Q; E[6] += g * h * qd; E[7] += g * (y - h) * qd; E[8] += g * y * qn; E[9] += max(g * y * Q, 0.); E[10] += dt * q2[0]
        if rec > 0 and s >= N - rec: j = s - N + rec; out[j, 0] = s * dt; out[j, 1] = y; out[j, 2] = q2[n] / A; out[j, 3] = aw; out[j, 4] = Q; out[j, 5] = qw; out[j, 6] = qn
        q, q2 = q2, q; p, p2 = p2, p
    return E / tm, top, bot, dt, out
m_ = 400; PH = np.arange(m_) / m_; A200 = math.pi * D200 ** 2 / 4; AW = wave_speed(D200, W200, PVC)
def port(o, c, r=.08): w = (c - o) % 1.; y = (PH - o) % 1.; return np.clip(np.minimum(y / r, (w - y) / r), 0, 1) * (y < w)      # opens at o, shut at c, both as share of one turn; r: time for the way
def run(kind, x, gap=0., n=20, rec=0, H=NET, a=None, r=.08, k0=1., pipe=(D200, W200)):
    """crank: x = pipe length, seconds per turn, stroke volume, port opens, port shut, port area / pipe area. vessel: no stroke volume. jets: nozzle area last. disc: all water leaves through one port, x = length, seconds, open share, ramp, area."""
    L, T = x[0], x[1]; z = np.zeros(m_); d = pipe[0]; A = math.pi * d * d / 4; a = a or wave_speed(d, pipe[1], PVC); q = lambda Aw, qp, h, km, An, k: cycle(L, d, H, a, .017, .2, k, Aw, qp, .6 * gap, h, km, An, -3., T, 24., n, .5, rec)
    if kind == "crank": return q(x[5] * A * port(x[3], x[4], r), x[2] * math.pi / T * np.sin(2 * math.pi * PH), 0., -1., 0., k0)
    if kind == "vessel": return q(x[4] * A * port(x[2], x[3], r), z, M.LIFT, 1.5, 0., k0)
    if kind == "jets": return q(x[4] * A * port(x[2], x[3], r), z, 0., -1., x[5], k0)
    return q(x[4] * A * np.clip(np.minimum(PH / x[3], (x[2] - PH) / x[3]), 0, 1) * (PH < x[2]), z, 0., -1., 0., .2)
def last_turn(kind, x, **k): return run(kind, x, rec=int(x[1] / run(kind, x, **k)[3]), **k)
def captured(y, q, u, share=1.):
    """Share of the jet energy that a loss-free wheel with the steady rim speed u can take. Water slower than the wheel gives nothing (a kind assumption)."""
    c = np.sqrt(2 * G * np.maximum(y * share, 0)); q = np.maximum(q, 0); return float((np.where(c > u, 2 * u * (c - u), 0) * q).sum() / max((.5 * c * c * q).sum(), 1e-9))
def shaft(E): return E[9] * (1 - MECH) - (E[9] - E[5]) * (1 + MECH)                                      # friction on both strokes
def useful(kind, x, gap=0., n=20, **k):
    if kind == "crank": r = run(kind, x, gap, n, **k); return shaft(r[0]), r
    if kind == "vessel": r = run(kind, x, gap, n, **k); return r[0][6], r
    r = last_turn(kind, x, gap=gap, n=n, **k); o = r[4]
    if kind == "jets": return r[0][8] * captured(o[:, 1], o[:, 6], RIM), r
    c2 = (A200 / np.maximum(o[:, 3], 1e-9)) ** 2; return r[0][3] * captured(o[:, 1], o[:, 5], RIM, c2 / (.2 + c2)), r
NEED = dict(crank=S100 / BELT, vessel=2.10 * M.LIFT * G, jets=S100 / JET2SHAFT, disc=S100 / JET2SHAFT)      # W that must arrive for 100 W of DC
BOX = dict(crank=[(.65, 2.), (.001, .02), (.35, .7), (.05, .45), (.5, 1.2)], vessel=[(.5, 2.5), (0, 1), (0, 1), (.4, 1.2)], jets=[(.5, 2.5), (0, 1), (0, 1), (.4, 1.2), (.0003, .006)], disc=[(.1, 2.5), (.2, .98), (.02, .45), (.1, 1.2)])
def best(a):
    """Search for the settings that need the least water for 100 W."""
    kind, L, gap, it, pipe, P = (*a, (D200, W200), None)[:6] if len(a) == 4 else a; P = P or NEED[kind]; Ls = [(L - 1e-6, L)] if L else [(2., 12.)]
    def f(x):
        w, r = useful(kind, x, gap, pipe=pipe); E = r[0]; return 0. if E[0] < 1 else -(w / E[0] - max(0, P - w) / P - .5 * max(0, w - 1.08 * P) / P)
    x = differential_evolution(f, Ls + (BOX[kind] if P > 60 else [(.65, 2.), (.0003, .006), (.35, .7), (.05, .45), (.5, 1.2)]), maxiter=it, popsize=9, seed=1, tol=1e-7, polish=False).x; w, r = useful(kind, x, gap, n=30, pipe=pipe); E = r[0]
    return dict(kind=kind, gap_mm=gap / .9 * 1e3, x=[round(float(v), 5) for v in x], share=w / E[0], indicated=E[5] / E[0], drive_l_s=E[10] * 1e3, water_l_s=P / (w / E[0] * RHO * G * NET) * 1e3, beats_min=60 / x[1], peak_m=r[1], low_m=r[2], losses=dict(friction=E[1] / E[0], entrance=E[2] / E[0], waste=E[3] / E[0], leak=E[4] / E[0], delivery_valve=E[7] / E[0]), balance=float((E[1:9].sum()) / E[0]))

@njit(cache=False)
def freewheel(L, d, H, a, f, k_in, k0, Aw, Ap, ub, Fs, mp, mu, T, ncyc, n, low):
    """Piston Ap pushes a freewheel whose rim runs at ub; the spring Fs brings it back; mu: friction as share of the water force."""
    A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); N = int(ncyc * T / dt); m = len(Aw); q = np.full(n + 1, .3 * A); p = np.full(n + 1, H); q2 = q.copy(); p2 = p.copy(); up = xp = 0.; E = np.zeros(3); tm = top = far = push = 0.
    for s in range(N):
        t = (s * dt / T) % 1. * m; i0 = int(t) % m; w = t - int(t); aw = Aw[i0] * (1 - w) + Aw[(i0 + 1) % m] * w
        for i in range(1, n): u_ = p[i - 1] + B * q[i - 1] - R * q[i - 1] * abs(q[i - 1]); d_ = p[i + 1] - B * q[i + 1] + R * q[i + 1] * abs(q[i + 1]); p2[i] = .5 * (u_ + d_); q2[i] = (p2[i] - d_) / B
        cm = p[1] - B * q[1] + R * q[1] * abs(q[1]); q0 = (H - cm) / B
        if q0 > 0: kk = (1 + k_in) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm, 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm + B * q0; c = p[n - 1] + B * q[n - 1] - R * q[n - 1] * abs(q[n - 1]); k = A * math.sqrt(2 * G / (k0 + (A / aw) ** 2)) if aw > 1e-9 else 0.
        c1 = RHO * G * Ap * (1 - mu * (1 if up >= 0 else -1)) * dt / mp; c0 = up - Fs * dt / mp; F = 0.; den = 1 + B * Ap * c1; r = (c - B * Ap * c0) / den; kb = k * B / den; y = math.copysign(1, r) * ((-kb + math.sqrt(kb * kb + 4 * abs(r))) / 2) ** 2; v = c0 + c1 * y; stop = xp <= 0 and v < 0
        if v > ub or stop:
            v2 = 0. if stop else ub; r = c - B * Ap * v2; y = math.copysign(1, r) * ((-k * B + math.sqrt(k * k * B * B + 4 * abs(r))) / 2) ** 2
            if not stop: F = max((c0 + c1 * y - ub) * mp / dt, 0.)
            v = v2
        y = max(y, low); up = v; xp = max(xp + v * dt, 0.); p2[n] = y; q2[n] = (c - y) / B
        if s >= N // 2: tm += dt; E[0] += RHO * G * H * q2[0] * dt; E[1] += F * ub * dt; E[2] += q2[0] * dt; top = max(top, y); far = max(far, xp); push = max(push, F)
        q, q2 = q2, q; p, p2 = p2, p
    return E / tm, top, far, push
def best_freewheel(limit):
    P = S100 / BELT / .95; g = lambda x: freewheel(x[0], D200, NET, AW, .017, .2, 1., x[4] * A200 * port(x[2], x[3]), x[5] * A200, x[6], x[7], 8., .05, x[1], 24., 20, -3.)
    def f(x): E, top, far, push = g(x); return 0. if E[0] < 1 else -(E[1] / E[0] - 1.5 * max(0, P - E[1]) / P - .03 * max(0, top - limit) - 2 * max(0, far - .25))
    r = differential_evolution(f, [(3, 12), (.6, 1.5), (.3, .7), (.05, .35), (.6, 1.2), (.3, 2.), (.1, 1.5), (5, 400)], maxiter=40, popsize=8, seed=2, polish=False, x0=[11.98, .604, .662, .146, 1.13, 1.99, .158, 53.8]); E, top, far, push = g(r.x)
    return dict(kind="freewheel", share=E[1] / E[0] * .95, water_l_s=P / (E[1] / E[0] * RHO * G * NET) * 1e3, beats_min=60 / r.x[1], peak_m=top, stroke_mm=far * 1e3, push_n=push, rim_m_s=r.x[6], piston_mm=math.sqrt(4 * r.x[5] * A200 / math.pi) * 1e3)

def check_wall():
    """Exact case: a water column of 1.5 m/s without friction meets a wall that gives way at the speed x v. In one there-and-back of the wave the wall gets the share 4x(1-x) of its energy: all of it at x = 1/2."""
    L, v, T = 10., 1.5, 20 / AW; out = []
    for x in (.25, .5, .75): o = cycle(L, D200, 0., AW, 0., 0., 1., np.zeros(400), np.full(400, x * v * A200), 0., 0., -1., 0., -1e9, T, 1., 200, v, 400)[4]; out.append(dict(wall_speed_share=x, simulated=round(float(RHO * G * (o[:, 1] * o[:, 4]).sum() * L / 200 / AW / (.5 * RHO * A200 * L * v * v)), 3), exact=4 * x * (1 - x)))
    return out

# ---------- 2. one beat of the magnet ram ----------
def beat(Vb):
    k = dict(M.BASE, Vb=Vb, spread=.15); F = 92.7; n = 60; dt = M.LEN / n / AW; s, o = ram(M.LEN, D200, W200, PVC, NET, M.LIFT, **M.variant("many", F, {}), rec=int(12 / dt), **k); x = o[:, 3]; e = np.flatnonzero((x[1:] <= 0) & (x[:-1] > 0)); a, b = e[0] + 1, e[-1] + 1; o = o[a:b]; beats = len(e) - 1; T = len(o) * dt / beats
    y, qw, qd = o[:, 1], o[:, 4], o[:, 5]; Q = float((qw + qd).mean()); W = RHO * G * Q * NET; area = .55 * math.pi * M.NEW["disc"] * o[:, 3] * M.NEW["valves"]; c2 = (A200 / np.maximum(area, 1e-9)) ** 2; ring = c2 / (1 + c2); waste = float((y * qw).mean()) * RHO * G; moving = float((y * qw * ring).mean()) * RHO * G
    use = float((M.LIFT * qd).mean()) * RHO * G; valve = float(((y - M.LIFT) * qd).mean()) * RHO * G; mean = float(np.interp(.5, np.cumsum(np.maximum(qw * y, 0)) / np.maximum(qw * y, 0).sum(), np.arange(len(qw)) / len(qw)))
    v = float((np.sqrt(2 * G * np.maximum(y * ring, 0)) * np.maximum(qw, 0)).sum() / np.maximum(qw, 0).sum())
    one = o[-int(round(T / dt)):]; xs = np.interp(np.arange(m_) / m_, np.arange(len(one)) / len(one), one[:, 3]); r = cycle(M.LEN, D200, NET, AW, .015, .2, 1., .55 * math.pi * M.NEW["disc"] * M.NEW["valves"] * xs, np.zeros(m_), 0., M.LIFT, 1.5, 0., -3., T, 24., 60, .5, 0)[0]
    return dict(drive_l_s=round(Q * 1e3, 1), water_power_w=round(W), beats_min=round(60 / T, 1), shares=dict(pressed_up=round(use / W, 3), waste_box_and_valves=round((waste - moving) / W, 3), still_moving_when_it_leaves=round(moving / W, 3), delivery_valve=round(valve / W, 3), pipe_inlet_and_elastic=round(1 - (use + waste + valve) / W, 3)), waste_water_share=round(float(qw.mean()) / Q, 3), leaving_speed_m_s=round(v, 2),
                leaving_w=round(moving), wheel_behind_it_dc_w=round(moving * .6 * BELT * 100 / S100, 1), hits_not_in_this_balance_w_at_most=round(M.NEW["valves"] * (s["hit_j"] + s["hit_open_j"]) / T)), dict(this_program=round(float(r[6] / r[0]), 3), ram_valves=round(use / W, 3))

# ---------- 3. the slow wheel ----------
@njit(cache=False)
def clip(px, py, n, nx, ny, cc):
    """Area and x of the center of the part of a polygon below a water surface."""
    qx = np.empty(2 * n + 2); qy = np.empty(2 * n + 2); k = 0
    for i in range(n):
        j = (i + 1) % n; a = nx * px[i] + ny * py[i] - cc; b = nx * px[j] + ny * py[j] - cc
        if a <= 0: qx[k] = px[i]; qy[k] = py[i]; k += 1
        if a * b < 0: t = a / (a - b); qx[k] = px[i] + t * (px[j] - px[i]); qy[k] = py[i] + t * (py[j] - py[i]); k += 1
    S = X = 0.
    for i in range(k): j = (i + 1) % k; c = qx[i] * qy[j] - qx[j] * qy[i]; S += c; X += (qx[i] + qx[j]) * c
    return (abs(S) / 2, X / (3 * S)) if abs(S) > 1e-12 else (0., 0.)
@njit(cache=False)
def overshot(R, d, b, nb, lag, radial, Q, om, v, enter, wall, H):
    """Follows one bucket down the wheel. It keeps the water that stays below its lip, in the turning wheel; the rest falls out and is lost. enter: rad behind the crown; lag: rad, how far the lip lies behind the root of the bucket floor. v: speed of the water at the rim.
    Returns the shares of Q g H from weight and from the push of the jet, and how full the bucket is."""
    Ri, Rm, dp, m = R - d, R - d + radial * d, 2 * math.pi / nb, 6; A = np.empty(40); r = np.empty(40); k = 0
    for a_, r_ in ((0., Ri), (0., Rm), (-lag, R)): A[k] = a_; r[k] = r_; k += 1
    for i in range(1, m + 1): A[k] = -lag - dp * i / m; r[k] = R; k += 1
    A[k] = -dp; r[k] = Rm; k += 1
    for i in range(m): A[k] = -dp + dp * i / m; r[k] = Ri; k += 1
    vol = Q / b / (nb * om / (2 * math.pi)); held = vol; T = 0.; dth = math.pi / 180; solid = 1 - wall * nb / (2 * math.pi * R); px = np.empty(k); py = np.empty(k); fill = 0.
    for i in range(int((math.pi * 1.15 - enter) / dth)):
        th = enter + i * dth
        for j in range(k): px[j] = r[j] * math.sin(th + A[j]); py[j] = r[j] * math.cos(th + A[j])
        gx = om * om * (R - d / 2) * math.sin(th); gy = -G + om * om * (R - d / 2) * math.cos(th); g = math.hypot(gx, gy); nx, ny = -gx / g, -gy / g; cc = nx * px[2] + ny * py[2]; cap = clip(px, py, k, nx, ny, cc)[0] * solid
        if i == 0: fill = vol / max(cap, 1e-9)
        held = min(held, cap)
        if held <= 1e-9: break
        lo, hi = cc - 3 * d, cc; cx = 0.
        for _ in range(26):
            mid = .5 * (lo + hi); s, cx = clip(px, py, k, nx, ny, mid)
            if s * solid < held: lo = mid
            else: hi = mid
        T += held * cx * dth
    u = om * R; W = RHO * G * Q * H; return RHO * G * b * T * nb / (2 * math.pi) * om / W, RHO * Q * u * (v - u) / W, fill
W3 = dict(D=1.50, depth=.10, width=.25, buckets=24, lag=.26, radial=.40, over=.28, clear=.10, rpm=22.); ETA = dict(cautious=.55, base=.70, hopeful=.80)      # base: the model gives 0.72, less 2 points for leaks; cautious: small home-made wheels of others; ESTIMATES
def slow(Q, rpm, D=W3["D"], H=NET, width=W3["width"], parts=False):
    r = overshot(D / 2, W3["depth"], width, round(W3["buckets"] * D / 1.5), W3["lag"] * 1.5 / D, W3["radial"], Q, rpm * math.pi / 30, .95 * math.sqrt(2 * G * W3["over"]), math.radians(8), .002, H); return r if parts else r[0] + r[1]
WISCONSIN = {197: [(23, 52), (29.5, 65), (33.5, 71), (39, 79), (41, 81.5), (48.5, 86.5), (52, 85.5), (60.5, 86.5), (68.5, 83.5), (74.5, 79), (86.5, 51), (93.5, 34)], 62: [(26, 90.5), (27.5, 91), (29, 91.5), (31, 91.5), (32.5, 91), (37, 90.5), (43.5, 90), (48, 90), (63, 80), (75.5, 61.5), (88, 17.5)]}      # wheel of 3.05 m, L/s: (speed as printed, probably of the geared shaft, percent), read from the chart in the Fitz catalog
def check_wheel():
    out = dict(limit_thin_slow_empty_wheel=round(overshot(1., .004, .5, 300, .03, .3, 2e-6, .05, 1e-3, 0., 0., 2.)[0], 3), wisconsin=[]); R = 1.524
    for q, pts in WISCONSIN.items():
        n = np.arange(2, 34, .5); e = np.array([sum(overshot(R, .25, .61, 36, .30, .35, q / 1e3, x * math.pi / 30, .98 * math.sqrt(2 * G * .45), math.radians(4), .003, 2 * R + .48)[:2]) for x in n]); z = float(n[e > 0][-1]); zm = {197: 100., 62: 90.}[q]
        pm = np.array(pts, float); gap = np.interp(pm[:, 0] / zm, n / z, e / e.max()) - pm[:, 1] / pm[:, 1].max(); out["wisconsin"].append(dict(water_l_s=q, best_measured=round(float(pm[:, 1].max()) / 100, 3), best_model=round(float(e.max()), 3), best_speed_share_of_free_run_measured=round(float(pm[pm[:, 1].argmax(), 0] / zm), 2), best_speed_model=round(float(n[e.argmax()] / z), 2), shape_mean_gap=round(float(np.abs(gap).mean()), 3), shape_largest_gap=round(float(np.abs(gap).max()), 3)))
    return out
def wheel_sizes():
    base = slow(.010, W3["rpm"]); T = []
    for drop in (1.5, 2., 2.5, 3., 4.):
        net = drop * .94; D = round(net - W3["over"] - W3["clear"], 2); u = W3["rpm"] * W3["D"]; rpm = u / D; need = S100 / BELT / CHAIN; q = .010 * 1.88 / net
        for _ in range(4): eff = slow(q, rpm, D, net, max(W3["width"] * q / .010, .08)) / base * ETA["base"]; q = need / (eff * RHO * G * net)
        T.append(dict(drop_m=drop, water_l_s=round(q * 1e3, 1), water_cautious=round(q * 1e3 * ETA["base"] / ETA["cautious"], 1), water_hopeful=round(q * 1e3 * ETA["base"] / ETA["hopeful"], 1), diameter_m=D, width_mm=round(max(W3["width"] * q / .010, .08) * 1e3), rpm=round(rpm, 1), torque_nm=round(need / (rpm * math.pi / 30)), step_up=round(865 / rpm)))
    return T

# ---------- 4. shared drop ----------
def ram_at(a):
    q, s = a; rest = NET * (1 - s); r = M.tune(("many", None, q, dict(M.BASE, spread=.15, n=30, T=25, H=NET * s, h=M.LIFT - rest))); return r["delivered_l_s"] * JET2SHAFT * G * 8.8 if r else 0.
def share_table(q, rams, S):
    dc = lambda w: float(np.interp(w, [0, 47.5, 81.9, 117.4], [0, 40, 70, 100])) if w <= S100 else 100 + (w - S100) * 30 / 35.5
    plain = lambda rest, k: RHO * G * q / 1e3 * max(rest - (.2 if k == "small" else .12), 0) * (.396 * BELT if k == "small" else ETA["base"] * NET / (NET - .12) * BELT * CHAIN)      # fixed losses of drop: air below the wheel, half the wheel, inlet
    return [dict(ram_share_of_drop=s, small_wheel_w=round(dc(r + plain(NET * (1 - s), "small"))), slow_wheel_w=round(dc(r + plain(NET * (1 - s), "slow")))) for s, r in zip(S, rams)]

# ---------- 5. money ----------
GEN = 1515.                                                        # generator, box and delivery of version 1 without its water drive, from the concept
SLOW_PARTS = dict(two_side_discs_film_faced_plywood=180, buckets_printed_asa_6kg=150, drum_sheet_aluminum=70, shaft_30mm_and_hubs=110, two_pillow_bearings=90, chain_08b_5m=59, sprocket_second_shaft_bearings=90, toothed_belt_and_pulleys=80, frame_and_two_footings=150, channel_6m_and_coarse_screen=200, flap_that_tips_the_channel_away=60, cover_and_guard=110, bolts_paint_seals=45)      # chain 59.32 and bearing 45.26 EUR: search results; the rest ESTIMATE
CRANK_PARTS = dict(pipe_200mm_5m=242, freight=100, steel_box=250, waste_flap_cam_rods=130, cylinder_piston_seals=180, crank_shaft_bearings=160, flywheel=60, toothed_belt_and_pulleys=80, concrete_anchor=60, inlet_and_screen=260, frame_guard_bolts=100)      # pipe price as in magnet_ram.py; the rest ESTIMATE
UPKEEP = dict(slow=50, crank=130, small=40, ram=60)                # EUR a year, ESTIMATE; crank: a set of seals and flap rubber every year
BUILD = dict(base=.70, best=.95, worst=.45)                         # share of the calculated work that a home-made ram with a crank may reach. ESTIMATE: nobody has measured one of this size
def dc_of(w): return min(float(np.interp(w, [0, 47.5, 81.9, 117.4, 122.2], [0, 40, 70, 100, 104])), 104.)
KWH = {}
def money(eur, watts, up): w = round(watts); k = KWH.setdefault(w, gain(w)); left = k * .33 - up; return dict(eur=round(eur), watts=w, kwh_a=round(k), eur_per_yearly_kwh=round(eur / k, 1), payback_y=round(eur / left) if left > 0 else None)
def dice(slow_eur, crank_share, n=200000):
    """Every uncertain number drawn at random. Ranges for the small wheel and the generator as in economics.py, for the magnet ram as in magnet_ram.json. Price with 15 years of spare parts."""
    r = np.random.default_rng(1); U = lambda a, b: r.uniform(a, b, n); out = {}
    for q in (6, 10, 15, 19):
        gen = U(.82, .87); p = 9.81 * q; W = dict(slow=p * NET * U(.45, .80) * U(.87, .95) * gen, small=p * U(1.60, 1.75) * U(.30, .55) * U(.92, .97) * gen, ram=p * NET * U(.54, .78) * U(.50, .75) * gen * .96, crank=p * NET * crank_share * U(BUILD["worst"], BUILD["best"]) * U(.92, .97) * gen); W = {k: np.minimum(v, 104) for k, v in W.items()}
        C = dict(slow=GEN * U(.9, 1.15) + (slow_eur - GEN) * U(.75, 1.5), small=2205 * U(.85, 1.40), ram=M.GEN_EUR * U(.9, 1.15) + (M.COST - M.GEN_EUR) * U(.75, 1.5), crank=GEN * U(.9, 1.15) + sum(CRANK_PARTS.values()) * U(.75, 1.6))
        E = {k: (C[k] + 15 * UPKEEP[k] * U(.6, 1.6)) / W[k] for k in W}; out[f"{q} L/s"] = dict(median_w={k: round(float(np.median(v))) for k, v in W.items()}, slow_wheel_gives_most_power_pct=round(100 * float(np.mean((W["slow"] >= W["small"]) & (W["slow"] >= W["ram"]) & (W["slow"] >= W["crank"])))), cheapest_per_watt_pct={k: round(100 * float(np.mean(np.all([E[k] <= E[j] for j in E], axis=0)))) for k in E})
    return out

def torque(x):
    """Torque of the crank over one turn, for 1 to 4 pipes that follow each other."""
    r = last_turn("crank", x, n=30); o = r[4]; T = x[1]; tq = RHO * G * o[:, 1] * o[:, 4] / (2 * math.pi / T); s = np.interp(np.arange(720) / 720, (o[:, 0] / T) % 1, tq, period=1.); out = []
    for k in (1, 2, 3, 4): t = sum(np.roll(s, 720 * i // k) for i in range(k)) / k; e = np.cumsum(t - t.mean()) * 2 * math.pi / 720; out.append(dict(pipes=k, highest_over_mean=round(float(t.max() / t.mean()), 1), flywheel_must_even_out_j=round(float(e.max() - e.min())), flywheel_kg_300mm_on_generator_shaft=round(float((e.max() - e.min()) / (.10 * 90.6 ** 2) / (.5 * .15 ** 2)), 1)))
    return out

def draw(d):
    import charts as C
    from matplotlib.patches import Circle, Polygon, Rectangle, FancyArrowPatch
    plt = C.plt; f = plt.figure(figsize=(13, 10.4), dpi=120); f.text(.025, .967, "A ram can push a wheel. A slow wheel without a ram does the same with less trouble", fontsize=16.5, weight="bold"); f.text(.025, .943, "2 m of drop, simulation and calculation, nothing was built", fontsize=11.5, color=C.MUT)
    def ax(box, title, grid):
        a = f.add_axes(box); a.set_title(title, loc="left", fontsize=12.5, weight="bold", color=C.INK, pad=10); [a.spines[k].set_visible(False) for k in ("top", "right", "left")]; a.spines["bottom"].set_color("#b8bec6"); a.grid(axis=grid, color=C.GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); return a
    a = ax([.215, .565, .27, .325], "Water for 100 W, liters per second", "x"); L = d["water_for_100_w"]
    for i, x in enumerate(L):
        c = {"wheel": C.BLUE, "ram": C.ORANGE, "today": C.GRAY}[x["group"]]; a.barh(-i, x["l_s"], .56, color=c); a.text(max(x.get("to", 0), x["l_s"]) + .6, -i, f"{x['l_s']:.0f}", va="center", weight="bold" if x["group"] == "wheel" else "normal")
        if "from" in x: a.plot([x["from"], x["to"]], [-i, -i], color=C.INK, lw=1.4); [a.plot([v, v], [-i - .12, -i + .12], color=C.INK, lw=1.4) for v in (x["from"], x["to"])]
    a.set_yticks([-i for i in range(len(L))], [x["name"] for x in L], color=C.INK, fontsize=10.5); a.set(xlim=(0, 27))
    b = ax([.60, .565, .375, .325], "10 L/s: who gets how much of the drop?", "y"); t = d["shared_drop"]["10 L/s"]; X = [100 * r["ram_share_of_drop"] for r in t]
    b.plot(X, [r["slow_wheel_w"] for r in t], color=C.BLUE, lw=2.4, marker="o", ms=5); b.plot(X, [r["small_wheel_w"] for r in t], color=C.GRAY, lw=2.4, marker="o", ms=5); b.text(4, 104, "rest on the slow wheel", color=C.BLUE, fontsize=11); b.text(3, 34, "rest on the small wheel of step 7", color=C.MUT, fontsize=11); b.set(xlim=(0, 102), ylim=(0, 115), xlabel="percent of the drop used by the magnet ram", ylabel="watts into the battery")
    c = ax([.215, .075, .27, .345], "Where the energy of one ram beat goes", "x"); s = d["beat"]["shares"]; N = dict(pressed_up="Pressed up: useful", waste_box_and_valves="Lost in box and\nwaste valves", still_moving_when_it_leaves="Still moving when\nit runs away", delivery_valve="Lost in the\ndelivery valve", pipe_inlet_and_elastic="Lost in pipe, inlet\nand rubber")
    for i, (k, v) in enumerate(s.items()): c.barh(-i, 100 * v, .56, color=C.ORANGE if i == 0 else C.BLUE if i == 2 else C.GRAY); c.text(100 * v + 1.5, -i, f"{100 * v:.0f} %", va="center")
    c.set_yticks([-i for i in range(len(s))], [N[k] for k in s], color=C.INK, fontsize=10.5); c.set(xlim=(0, 90), xlabel="percent of the water energy")
    e = f.add_axes([.53, .045, .455, .40]); e.set(xlim=(-1.45, 1.75), ylim=(-1.12, 1.30)); e.set_aspect("equal"); e.axis("off"); e.text(-1.43, 1.2, "The slow wheel, to scale", fontsize=12.5, weight="bold")
    R, dp, nb, W, WL, ST = W3["D"] / 2, W3["depth"], W3["buckets"], "#cfe4fb", "#257de0", "#6b7480"; e.add_patch(Rectangle((-1.45, -R - .22), 3.2, .12, color=W)); e.plot([-1.45, 1.75], [-R - .10] * 2, color=WL, lw=1.4)
    e.add_patch(Polygon([(-1.45, R + .02), (.05, R + .02), (.05, R + .045), (-1.45, R + .045)], color=ST)); e.add_patch(Polygon([(-1.45, R + .045), (-1.45, R + .30), (-.55, R + .28), (-.25, R + .16), (.05, R + .10), (.05, R + .045)], color=W)); e.plot([-1.45, -.55, -.25, .05], [R + .30, R + .28, R + .16, R + .10], color=WL, lw=1.4)
    pt = lambda r, t: (r * math.sin(t), r * math.cos(t))
    for i in range(nb):
        t = 2 * math.pi * i / nb + .12; P = [pt(R - dp, t), pt(R - dp + W3["radial"] * dp, t), pt(R, t - W3["lag"])]
        if .15 < t < 2.75:
            y = P[2][1]; Z = [P[0], P[1], P[2]] + [pt(R - dp + .02, t - x) for x in (.24, .16, .08)]; Z = [(x, min(q, y)) for x, q in Z]; e.add_patch(Polygon(Z, color="#8fc0f5", zorder=2))
        e.plot([q[0] for q in P], [q[1] for q in P], color=C.INK, lw=1.7, zorder=4)
    for r, w, cc in ((R, 1.1, C.INK), (R - dp, 1.6, C.INK), (.647, 2.6, C.ORANGE)): e.add_patch(Circle((0, 0), r, fill=False, ec=cc, lw=w, zorder=5, ls="-" if cc != C.ORANGE else (0, (1, .6))))
    for i in range(6): p = pt(R - dp, i * math.pi / 3 + .3); e.plot([0, p[0]], [0, p[1]], color="#c4cad2", lw=5, zorder=1, solid_capstyle="butt")
    e.add_patch(Circle((0, 0), .05, color=ST, zorder=6)); e.add_patch(Circle((-.647 - .034, 0), .034, color=C.ORANGE, zorder=7)); e.add_patch(FancyArrowPatch(pt(.40, .5), pt(.40, 1.7), connectionstyle="arc3,rad=-.32", arrowstyle="-|>", mutation_scale=16, color=WL, lw=2))
    e.text(-1.42, .22, "Chain laid around\nthe wheel, a small\nsprocket on it:\n22 -> 440 rpm", fontsize=9.6, color=C.ORANGE, va="center"); e.text(-1.42, -.42, "Then a toothed\nbelt: 865 rpm", fontsize=9.6, color=C.MUT, va="center"); e.annotate("", (1.12, R + .28), (1.12, -R - .10), arrowprops=dict(arrowstyle="<->", color=C.MUT, lw=1.2)); e.plot([-.55, 1.2], [R + .28] * 2, color=C.MUT, lw=.7, ls=":"); e.text(1.16, .15, "1.88 m", fontsize=10.5, weight="bold"); e.text(1.16, -.10, "wheel 1.50 m\n24 buckets\n250 mm wide", fontsize=9.6, color=C.MUT, va="center"); e.text(-.95, R + .345, "10 L/s", fontsize=10.5, color=WL, weight="bold")
    f.savefig(H_ + "/ram_and_wheel.png"); plt.close(f)

def R3(x): return {k: R3(v) for k, v in x.items()} if isinstance(x, dict) else [R3(v) for v in x] if isinstance(x, (list, tuple)) else round(float(x), 4) if isinstance(x, (float, np.floating)) else x
if __name__ == "__main__":
    wall = check_wall(); b = beat(M.BACK)[0]; cross = beat(0.)[1]; cw = check_wheel(); print("moving wall", wall); print("same ram in both programs", cross); print("beat", b); print("wheel checks", cw)
    S = (0., .25, .4, .55, .7, .85, 1.); jobs = [("vessel", 0, 0., 40), ("jets", 0, 0., 30), ("disc", 0, 0., 30), ("crank", 10., 0., 45), ("crank", 5., 0., 45), ("crank", 5., .9e-4, 45), ("crank", 5., 2.7e-4, 45), ("crank", 5., 4.5e-4, 45), ("crank", 5., 9e-4, 45), ("crank", 5., 0., 45, (.0994, .0053), 42.)]
    with ProcessPoolExecutor(2) as ex: fw = ex.submit(best_freewheel, 15.); share = {q: ex.map(ram_at, [(q, s) for s in S[1:]]) for q in (10.,)}; res = list(ex.map(best, jobs)); share = {f"{q:.0f} L/s": share_table(q, [0.] + list(r), S) for q, r in share.items()}; fw = fw.result()
    for r in res + [fw]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "losses"})
    vessel, jets, disc, c10, c5 = res[:5]; gaps = [dict(gap_mm=round(r["gap_mm"], 1), water_l_s=round(r["water_l_s"], 1), leak=round(r["losses"]["leak"], 3), share=round(r["share"], 3)) for r in res[4:9]]; x = c5["x"]; piston = .20; stroke = x[2] / (math.pi * piston ** 2 / 4); w0 = c5["water_l_s"]
    def off(**k): e = dict(k); xx = list(x); xx[4] += e.pop("late", 0.); xx[3] += e.pop("late_open", 0.); xx[1] /= e.pop("speed", 1.); w, r = useful("crank", xx, n=30, **e); return dict(share=round(w / r[0][0], 3), shaft_w=round(w))
    sens = {"as designed": off(), "valve shuts 15 degrees late": off(late=15 / 360), "valve shuts 15 degrees early": off(late=-15 / 360), "runs 15 % slower": off(speed=.85), "runs 15 % faster": off(speed=1.15), "drop 25 % smaller": off(H=NET * .75), "valve moves half as fast": off(r=.16), "air in the water, wave 200 m/s": off(a=200.), "twice the loss in the box": off(k0=2.)}; tq = torque(x)
    crank = dict(pipe_mm=[200, 6.2], pipe_length_m=5., rpm=round(60 / x[1]), stroke_volume_l=round(x[2] * 1e3, 2), piston_mm=piston * 1e3, stroke_mm=round(stroke * 1e3), port_opens_deg=round(x[3] * 360), port_shut_deg=round(x[4] * 360), port_opening_cm2=round(x[5] * A200 * 1e4 / .6), peak_bar=round(c5["peak_m"] * G / 100, 2), push_on_piston_n=round(c5["peak_m"] * RHO * G * math.pi * piston ** 2 / 4), strokes_a_year_million=round(60 / x[1] * 525600 / 1e6), piston_way_km_a_year=round(2 * stroke * 60 / x[1] * 525600 / 1e3), belt=round(865 * x[1] / 60, 1), torque=tq, sensitivity=sens); small = res[9]; y = small["x"]; crank["test_piece"] = dict(pipe_mm=[110, 5.3], pipe_length_m=5., drive_l_s=round(small["drive_l_s"], 1), rpm=round(60 / y[1]), piston_mm=125, stroke_mm=round(y[2] / (math.pi * .125 ** 2 / 4) * 1e3), port_opens_deg=round(y[3] * 360), port_shut_deg=round(y[4] * 360), port_opening_cm2=round(y[5] * math.pi * .0994 ** 2 / 4 * 1e4 / .6), peak_m=round(small["peak_m"], 1), shaft_w=round(small["share"] * small["drive_l_s"] * G * NET), share=round(small["share"], 2)); print("crank ram", crank)
    fr = float(next(n for n in np.arange(60, 20, -.25) if slow(.010, n) > 0)); need = S100 / BELT / CHAIN; om = W3["rpm"] * math.pi / 30; g_, k_, fill = slow(.010, W3["rpm"], parts=True); sizes = wheel_sizes(); q_slow = {k: need / (v * RHO * G * NET) * 1e3 for k, v in ETA.items()}
    wheel = dict(W3, model_efficiency={f"{q} L/s": round(slow(q / 1e3, W3["rpm"]), 3) for q in (3, 5, 8, 10, 13, 16)}, from_weight=round(g_, 3), from_jet=round(k_, 3), bucket_fill=round(fill, 2), lip_opening_mm=round(1e3 * math.pi * 1.5 / 24 * math.sin(math.atan(.6 * .10 / (.26 * .75)))), free_running_rpm=fr, generator_free_running_rpm=round(865 * fr / W3["rpm"]), torque_nm=round(need / om), rim_speed_m_s=round(om * .75, 2), chain="08B-1, 320 links, pitch circle 1293.6 mm", sprocket_teeth=16, second_shaft_rpm=round(W3["rpm"] * 20), belt=round(865 / W3["rpm"] / 20, 2), pull_on_chain_n=round(need / om / .6468), water_on_wheel_kg=round(10 / (om * .75) * math.pi * .7 * .9), water_l_s=q_slow, efficiency_used=ETA, other_drops=sizes, equal_to_step_7_at_efficiency=round(need / (18.9 * G * NET), 2), equal_to_new_ram_at_efficiency=round(need / (16. * G * NET), 2)); print("slow wheel", wheel)
    slow_eur, crank_eur = GEN + sum(SLOW_PARTS.values()), GEN + sum(CRANK_PARTS.values()); lw = []
    for q in (6, 8, 10, 12, 15, 19): lw.append(dict(water_l_s=q, slow_wheel=money(slow_eur, dc_of(S100 * q / q_slow["base"]), UPKEEP["slow"]), slow_wheel_cautious=money(slow_eur, dc_of(S100 * q / q_slow["cautious"]), UPKEEP["slow"]), ram_with_crank=money(crank_eur, dc_of(S100 * q * BUILD["base"] / w0), UPKEEP["crank"]), new_ram=money(M.COST, dc_of(S100 * q / 16.), UPKEEP["ram"]), wheel_step_7=money(2205, dc_of(S100 * q / 18.9), UPKEEP["small"]), wheel_step_7_at_31_pct=money(2205, dc_of(S100 * q / 24.1), UPKEEP["small"]))); print("  ", lw[-1])
    both = money(M.COST - M.GEN_EUR + slow_eur + 80, 100, 100); dd = dice(slow_eur, c5["share"]); print("dice", dd); print("costs", slow_eur, crank_eur, "both", both)
    bars = [dict(name="Small wheel of step 7", l_s=18.9, group="today"), dict(name="Magnet ram + nozzles", l_s=16., group="ram", **{"from": 14., "to": 20.}), dict(name="Valve moved by the shaft", l_s=vessel["water_l_s"], group="ram", **{"from": vessel["water_l_s"], "to": 16.}), dict(name="Pulsed jets, no vessel", l_s=jets["water_l_s"], group="ram", **{"from": jets["water_l_s"], "to": jets["water_l_s"] / .75}), dict(name="Ram pushes a crank", l_s=w0 / BUILD["base"], group="ram", **{"from": w0 / BUILD["best"], "to": w0 / BUILD["worst"]}), dict(name="Slow wheel, no ram", l_s=q_slow["base"], group="wheel", **{"from": q_slow["hopeful"], "to": q_slow["cautious"]})]
    out = R3(dict(evidence="[SIM] and [CALC], prices mostly ESTIMATE, nothing was built", checks=dict(moving_wall=wall, same_ram_in_two_programs=cross, energy_adds_up_to={f"{r['kind']} {r['x'][0]:.0f} m, gap {r['gap_mm']:.1f} mm": r["balance"] for r in res}, overshot=cw), beat=b, shared_drop=share, searched=res + [fw], leaks=gaps, small_ram_beside_the_wheel=dict(lifted_l_day=1000, height_m=20, efficiency=.60, drive_l_s=round(1000 / 86400 * 20 / (NET * .60), 2)), ram_with_crank=crank, slow_wheel=wheel, water_for_100_w=bars, parts_eur=dict(generator=GEN, slow_wheel=SLOW_PARTS, ram_with_crank=CRANK_PARTS), little_water=lw, ram_and_slow_wheel_both=both, dice=dd))
    json.dump(out, open(H_ + "/ram_and_wheel.json", "w"), indent=1); draw(out)
