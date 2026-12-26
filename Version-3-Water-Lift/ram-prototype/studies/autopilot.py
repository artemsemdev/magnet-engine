"""Autopilot of the ram: a magnet that restarts it without electricity, and a small motor that lifts the four valves when the pond is empty or on command.   [SIM] and [CALC]
Same physics as ram_model.py, checked against it. New here: an air vessel whose pressure rises and falls, nozzles, relief valve, a pond with a limited stream, the starter magnet, the lifting cross and the program of the controller.
Nothing was built. Writes autopilot.json and autopilot.png, about 3 minutes with 3 processes. In parts: `autopilot.py quick` prints the calculations by hand, `machine` the ram, `site` pond and controller, `soft` the hardest cases again with a soft rubber seat, `draw` the picture."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_, H_ + "/../../calculations"]
from ram_model import ram, moving, wave_speed, G, RHO
# the module as it was on December 26, 2026, late state: disc 80 x 12 on 10 mm of rubber, drive pipe 110 x 6.6, knobs at 7, 8, 9 and 10 mm. The numbers are written down here, so this study stays the same when the drawings go on. compare() tells what has changed since
TABLE = tuple(np.array(a) for a in ([0.002, 0.004, 0.006, 0.008, 0.011, 0.015, 0.02], [85.25, 27.43, 16.7, 11.95, 8.3, 5.97, 4.7], [0.866, 0.713, 0.58, 0.488, 0.389, 0.3, 0.222]))      # valve curve from proof/e2_valve.json: opening in m, loss, share of the pressure that shuts the disc
DISC, PIPE_D, WALL, HOLE, STROKE, NV, OWN, WEIGHT, OWN_D = .080, .0968, .0066, .063, .015, 4, .400, 2.4, .218      # m, kg, N; OWN_D: one delivery valve
HOLD, SUP = np.array([.97, 1.27, 1.70, 2.35]), 1.88                # N, knob magnets at gaps of 10, 9, 8 and 7 mm (proof/e3_magnet.json); valve 1 is the one with 10 mm. m of water at the lid for 2 m of drop
AV, AHOLE, APIPE = math.pi * DISC ** 2 / 4, math.pi * HOLE ** 2 / 4, math.pi * PIPE_D ** 2 / 4; DV = np.array([3, .063, .075, .010, moving(.075, OWN_D), 3., 200.])
def compare():
    V = json.load(open(H_ + "/../cad/verification.json")); now = V["one waste valve, moving parts, g"] / 1e3, V["its weight in water, N"], V["one delivery valve, moving parts, g"] / 1e3
    return "same valves as in the CAD model" if now == (OWN, WEIGHT, OWN_D) else f"ATTENTION: the CAD model now has other valves {now} than this study {(OWN, WEIGHT, OWN_D)}"

# ---------- the starter magnet: ring 40/23 x 6 with a disc 20 x 5 of the other direction inside, N42. The same set hangs above it, equal poles face each other ----------
PAIR, TWO, SMALL, PLAIN = [(11.5, 20., 6., 1), (0., 10., 5., -1)], [(11.5, 20., 12., 1), (0., 10., 10., -1)], [(8., 13.5, 10., 1), (0., 7.5, 10., -1)], [(0., 12.5, 10., 1)]          # inner radius, outer radius, thickness in mm, direction. TWO: two layers. SMALL: two layers of 27/16 x 5 and 15 x 5. PLAIN: two discs 25 x 5, one direction
def body(parts, Br):
    """Set of magnets with its face at height 0, the rest below."""
    import magpylib as mp
    return mp.Collection([mp.magnet.CylinderSegment(polarization=(0, 0, s * Br), dimension=(a / 1e3, b / 1e3, t / 1e3, 0, 360), position=(0, 0, -t / 2e3)) if a else mp.magnet.Cylinder(polarization=(0, 0, s * Br), dimension=(b / 500, t / 1e3), position=(0, 0, -t / 2e3)) for a, b, t, s in parts])
def repel(gap, parts=PAIR, Br=1.29):
    """N between two equal sets, gap in mm: field of the first set on the magnetic charges of the second one."""
    m = body(parts, Br); f = 0.
    for a, b, t, s in parts:
        e = np.linspace(a / 1e3, b / 1e3, 41); r = .5 * (e[1:] + e[:-1]); w = 2 * math.pi * r * (e[1] - e[0]) * s * Br / (4e-7 * math.pi)
        for z, q in ((gap, 1), (gap + t, -1)): f += q * (m.getB(np.c_[r, 0 * r, 0 * r + z / 1e3])[:, 2] * w).sum()
    return float(f)
def repel_by_currents(gap, parts=PAIR, Br=1.29, n=40):
    """The same force, second way: field of the first set on the ring currents of the second one."""
    m = body(parts, Br); f = 0.
    for a, b, t, s in parts:
        z = ((np.arange(n) + .5) / n * t + gap) / 1e3
        for rr, side in ((b, 1), (a, -1)):
            if rr: f += side * s * Br / (4e-7 * math.pi) * (t / 1e3 / n) * 2 * math.pi * rr / 1e3 * m.getB(np.c_[0 * z + (rr + side * 1e-6) / 1e3, 0 * z, z])[:, 0].sum()
    return float(f)
def starter(gap, parts=PAIR): x = np.linspace(-(gap - .2) / 1e3, .018, 61); return x, np.array([repel(gap + 1e3 * a, parts) for a in x])      # force over the opening of the valve, m and N
def push(M): return float(np.interp(0., *M))
NONE = (np.zeros(0), np.zeros(0))

# ---------- the lifting cross: crank of a worm gear motor, cord and springs. The crank is loose on the shaft, a pin pushes it. Just past the top the springs throw it over ----------
CRANK, FREE_, KD, UP, HALF, DROP = .016, .0064, 5000., math.radians(170), 4., .05                              # m: radius of the crank, way of the cross before it touches the knobs (3 mm slack of the cord + 3.4 mm gap). N/m: springs, share of one valve (20 N/mm together). Crank parks at 170 degrees. s to lift, s to fall (ESTIMATE)
def cap(turn): return STROKE + FREE_ - CRANK * (1 - math.cos(turn))      # turn 0: cross rests on the cage, 170 degrees: cross up. Result: largest opening the cross allows; below zero the springs press the valve shut

# state s: 0 time, 1 pressure in the chamber, 3 and 4 delivery valve, 5 air in the vessel m³, 6 water level above the lid, 7 cap, 8 push, 9.. sums: 9 waste, 10 delivered, 11 taken, 12 through the nozzles, 13 beats, 15 largest push, 16 and 17 highest and lowest pressure, 18 largest pull of the springs, 19 time of the last beat, 20 relief valve, 21 hit when valve 1 opens, 22 deepest squeeze of its rubber, 23 hit when it shuts
@njit(cache=False)
def _tab(x, xt, yt):
    if x <= xt[0]: return yt[0]
    for i in range(1, len(xt)):
        if x < xt[i]: return yt[i - 1] + (yt[i] - yt[i - 1]) * (x - xt[i - 1]) / (xt[i] - xt[i - 1])
    return yt[-1]
@njit(cache=False)
def _out(y, h, cw, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, dt):
    """Flow out of the chamber at pressure y: through the waste valves, through the delivery valve."""
    un = ud + dt / dm * (RHO * G * (y - h) * dAh - dF - dk * xd)
    if xd <= 0. and un < 0. or xd >= dS and un > 0.: un = 0.
    un = max(min(un, (dS - xd) / dt), -xd / dt); return cw * math.copysign(math.sqrt(abs(y)), y), cd * math.copysign(math.sqrt(abs(y - h)), y - h) + dn * dAd * un
@njit(cache=False)
def _step(q, p, x, u, s, T, c1, p1, vd, vu, P, W, Fm, xt, kt, st, rx, rf, dv, log, every):
    L, d, a, f, k_in, k0, D0, Av, S, m, g0, low, real, hfix, Kn, hz, V0, H0, Ap, Qin, leak, screen, hrel, Crel, Hm, A2, kd, seat = P
    n = len(q) - 1; nv = len(x); A = math.pi * d * d / 4; dx = L / n; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * d * A * A); N = max(int(round(T / dt)), 1); Ah = math.pi * D0 * D0 / 4; c0 = s[7]
    dn, dD0, dDd, dS, dm, dF, dk = dv; dAh, dAd = math.pi * dD0 ** 2 / 4, math.pi * dDd ** 2 / 4; q2 = q.copy(); p2 = p.copy(); share = np.ones(nv); kl = 0
    for it in range(N):
        t = s[0]; yo = s[1]; xd = s[3]; ud = s[4]; H = s[6]; h = hfix if hfix >= 0. else 10.33 * V0 / s[5] - 10.33      # air in the vessel, slow and at constant temperature
        s[7] = c0 + (c1 - c0) * (it + 1) / N; s[8] += max(-vu * dt, min(vd * dt, p1 - s[8]))
        cp = p[:-1] + B * q[:-1] - R * q[:-1] * np.abs(q[:-1]); cm = p[1:] - B * q[1:] + R * q[1:] * np.abs(q[1:])
        for i in range(1, n): p2[i] = .5 * (cp[i - 1] + cm[i]); q2[i] = (p2[i] - cm[i]) / B
        q0 = (H - cm[0]) / B
        if q0 > 0: kk = (1 + k_in + screen) / (2 * G * A * A); q0 = (-B + math.sqrt(B * B + 4 * kk * max(H - cm[0], 0.))) / (2 * kk)
        q2[0] = q0; p2[0] = cm[0] + B * q0; c = cp[n - 1]; area = 0.
        for i in range(nv):
            if x[i] > 1e-6: area += Ah / math.sqrt(kt[0] * (xt[0] / x[i]) ** 2 if x[i] < xt[0] else _tab(x[i], xt, kt))
            share[i] = 1. - (1. - st[0]) * x[i] / xt[0] if x[i] < xt[0] else _tab(x[i], xt, st)
        cw = (A * math.sqrt(2 * G / (k0 + (A / area) ** 2)) if area > 1e-9 else 0.) + .6 * leak * math.sqrt(2 * G)
        cd = dn * dAh * math.sqrt(2 * G / (.55 + 1. + .155 * (dD0 / xd) ** 2)) if xd > 1e-6 else 0.
        lo, hi = -60., max(c, 0.) + max(h, 0.) + 20.
        for _ in range(36):
            y = .5 * (lo + hi); a1, a2 = _out(y, h, cw, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, dt)
            if (c - y) / B > a1 + a2: lo = y
            else: hi = y
        y = max(.5 * (lo + hi), low); qw, qd = _out(y, h, cw, dn, dAh, dAd, dS, dm, dF, dk, xd, ud, cd, dt)
        s[1] = y; p2[n] = y; q2[n] = (c - y) / B; ud += dt / dm * (RHO * G * (y - h) * dAh - dF - dk * xd); xn = xd + ud * dt
        if xn >= dS: xn = dS; ud = min(ud, 0.)
        if xn <= 0.: xn = 0.; ud = max(ud, 0.)
        s[3] = xn; s[4] = ud; pull = 0.
        for i in range(nv):
            F = RHO * G * y * Av * share[i] - W[i] - Fm[i] / (1 + (S - x[i]) / g0) ** 2
            if i == 0 and len(rx) > 0: F -= _tab(x[0], rx, rf)                                 # starter magnet: pushes valve 1 open
            if x[i] > s[7]: k = kd * (x[i] - s[7]); F += k; pull += k                          # cross under the knob: pulls the valve shut through its spring
            if seat > 0. and x[i] < 0. and s[8] <= 0.: F -= -seat * x[i] - .3 * math.sqrt(seat * m) * u[i]      # rubber of the seat
            u[i] -= F / m * dt; xn = x[i] + u[i] * dt; bot = s[8] if i == 0 else 0.
            if xn >= S:
                if i == 0: s[21] = max(s[21], .5 * m * u[i] ** 2)
                xn = S; u[i] = -.2 * u[i] if u[i] > .05 else min(u[i], 0.)
            if i == 0: s[22] = min(s[22], xn); s[23] = max(s[23], .5 * m * u[i] ** 2 * (x[i] > 0. and xn <= 0.))
            if xn <= bot and (seat <= 0. or bot > 0.):
                if bot > 0.: s[15] = max(s[15], F)
                xn = bot; u[i] = max(u[i], 0.)
            x[i] = xn
        s[18] = max(s[18], pull)
        if x[2] > .5 * S: s[14] = 1.                                                               # the sensor sits at knob 3: valve 1 may flutter alone, that is not a beat
        if s[14] > 0. and x[2] < .2 * S: s[14] = 0.; s[13] += 1; s[19] = t
        qn = Kn * math.sqrt(max(h - hz, 0.)); qr = Crel * math.sqrt(max(h, 0.)) * min(max((h - hrel) / 1.5, 0.), 1.)
        if hfix < 0.: s[5] = max(min(s[5] - (real * qd - qn - qr) * dt, V0 * 1.05), V0 * .05)
        if Ap > 0.: s[6] = min(H0, H + (Qin - q2[0]) * dt / (Ap if H > Hm else A2))                # below the pipe mouth the pipe itself runs empty
        s[9] += qw * dt; s[10] += real * qd * dt; s[11] += q2[0] * dt; s[12] += qn * dt; s[20] += qr * dt; s[16] = max(s[16], y); s[17] = min(s[17], y); s[0] = t + dt
        if every > 0 and it % every == 0 and kl < len(log): log[kl, 0] = t; log[kl, 1] = y; log[kl, 2] = h; log[kl, 3] = q2[n] / A; log[kl, 4] = x[0]; log[kl, 5] = x[1:].mean(); kl += 1
        q[:] = q2; p[:] = p2
    return kl
PAR = "L d a f k_in k0 D0 Av S m g0 low real hfix Kn hz V0 H0 Ap Qin leak screen hrel Crel Hm A2 kd seat".split()
class Ram:
    """One module that remembers its state. Unknown values are drawn at random like in proof/e5_module.py. Kn: 0.72 L/s at 9.8 m. hz: height of the nozzles above the lid. air: air in the vessel without pressure, 0.455 m x (257.6 - 19.6 cm² for the dip tube)."""
    def __init__(z, H=SUP, seed=0, n=30, magnet=NONE, start="shut", hold=HOLD, h0=None, air=10.8e-3, closing=1., spread=None, **k):
        r = np.random.default_rng(seed + 1); U = r.uniform; e = 3.2e9 * U(.8, 1.2); S = STROKE * U(.93, 1.07); k0 = U(0., .5); f = U(.015, .02); kin = U(.2, .5); g0 = U(.0035, .006); sp = U(-.1, .1); real = U(.88, 1.04); sh = 1 + (sp if spread is None else spread) * np.linspace(-1, 1, NV)
        v = dict(L=5., d=PIPE_D, a=wave_speed(PIPE_D, WALL, e), f=f, k_in=kin, k0=k0, D0=HOLE, Av=AV, S=S, m=moving(DISC, OWN), g0=g0, low=-3., real=real, hfix=-1., Kn=.23e-3, hz=0., V0=air, H0=H, Ap=0., Qin=0., leak=0., screen=0., hrel=13., Crel=.6 * math.pi / 4 * .025 ** 2 * math.sqrt(2 * G), Hm=H - .30, A2=APIPE / math.sin(math.radians(22)), kd=KD, seat=0.); v.update(k)
        z.P = np.array([float(v[a]) for a in PAR]); z.W = WEIGHT * sh; z.Fm = hold * sh; z.mag = magnet; z.q, z.p, z.x, z.u, z.s = np.zeros(n + 1), np.full(n + 1, H), np.full(NV, S if start == "open" else 0.), np.zeros(NV), np.zeros(25)
        if len(magnet[0]): z.Fm[0] = 0.; z.W[0] += .45                               # the knob of valve 1 carries the starter magnet, 45 g heavier, in place of the holding magnet
        z.s[1] = z.s[6] = H; z.s[5] = air * 10.33 / (10.33 + (.95 * H if h0 is None else h0)); z.s[7] = 1.; z.c1, z.p1, z.vd, z.vu = 1., 0., .05, 9.; z.S = S; z.tab = (TABLE[0], TABLE[1], np.minimum(TABLE[2] * closing, 1.))
    def set(z, **k):
        for a, v in k.items(): z.P[PAR.index(a)] = v
    h = property(lambda z: 10.33 * z.P[PAR.index("V0")] / z.s[5] - 10.33); level = property(lambda z: z.s[6])
    def zero(z):
        for i in (9, 10, 11, 12, 13, 15, 16, 17, 18, 20, 21, 22, 23): z.s[i] = 0.
    def run(z, T, log=0, every=0): g = np.zeros((log, 6)); k = _step(z.q, z.p, z.x, z.u, z.s, T, z.c1, z.p1, z.vd, z.vu, z.P, z.W, z.Fm, *z.tab, *z.mag, DV, g, every); return g[:k]
    def starts(z): z.run(15.); return bool(z.rate(6.)["beats_min"] > 25)
    def rate(z, T): z.zero(); z.run(T); s = z.s; return dict(beats_min=s[13] * 60 / T, takes=s[11] / T * 1e3, nozzles=s[12] / T * 1e3, relief=s[20] / T * 1e3, h=z.h, peak=s[16], hit_open=s[21])

# ---------- the program of the controller ----------
class Controller:
    """RUN: cross down, the ram works alone. WAIT: cross up because no beat was heard. STOP: cross up on command. The motor turns in one direction only, lifting takes 4 s, falling 0.05 s.
    One sensor beside knob 3. It hears the beats, and it feels whether the knob is up. The cross lifts this knob, so every pause also tests the sensor, the motor and the cord."""
    LOOK, FIRST, SHORT, LONGEST, SAVE, BLIND = 30., 300., 120., 3600., 1200., 3600.      # s: silence that counts as a stop, first, shortest and longest pause, shortest pause with a weak battery, time between pauses when the sensor is dead
    def __init__(c): c.state = "RUN"; c.t = c.t0 = 0.; c.pause = c.FIRST; c.fails = c.moves = c.cycles = 0; c.lamp = True; c.blind = False; c.beats0 = 0.
    def go(c, new, beats): c.state = new; c.t0 = c.t; c.moves += 1; c.beats0 = beats; c.cycles += new == "WAIT"
    def step(c, dt, beats, since_beat, knob_up, permit=True, volts=12.8, frost=False):
        """beats: counter. since_beat: s since the last beat. permit: loop of dry contacts, closed = may run."""
        c.t += dt; on = c.t - c.t0
        if volts < 11.5:                                               # almost empty: the last act is to set the ram free
            if c.state == "WAIT": c.go("RUN", beats)
            return
        if c.state != "STOP" and not permit: c.go("STOP", beats)
        elif c.state == "STOP":
            if permit: c.go("RUN", beats)
        elif c.state == "RUN":
            new = beats - c.beats0
            if new > 100: c.blind = False; c.fails = 0; c.lamp = True
            if c.blind and on > c.BLIND: c.go("WAIT", beats)
            elif not c.blind and on > c.LOOK and since_beat > c.LOOK:    # the pause learns the pond: shorter after a good run, twice as long after a bad start
                if new > 100: c.pause = max(.7 * c.pause, c.SHORT)
                else: c.fails += 1; c.pause = min(2 * c.pause, c.LONGEST)
                c.lamp = c.lamp and c.fails < 5; c.go("WAIT", beats)
        else:                                                          # WAIT
            if 15 < on < 30: c.blind = not knob_up; c.lamp = c.lamp and knob_up
            if on > max(min(c.pause, 900. if frost else 1e9), c.SAVE if volts < 12.4 else 0.): c.go("RUN", beats)
def fill(level, m3, H, pond, pipe):
    """New level after this much water ran in or out: below the pipe mouth only the pipe fills, above it the pond."""
    v = (min(level, H - .3)) * pipe + max(level - H + .3, 0.) * pond + m3; full = (H - .3) * pipe
    return max(v, 0.) / pipe if v < full else min(H, H - .3 + (v - full) / pond)
def site(hours, stream=lambda t: 6., pond=2., autopilot=True, magnet=None, permit=lambda t: True, screen=lambda t, up: 0., power=lambda t: True, stuck=lambda t: -1, seed=0, start="shut", dt=1., H=SUP, held=lambda t: False, sensor=True, **k):
    """Pond, ram and controller together. stream in L/s, pond in m², 0.30 m of water above the pipe mouth. held: old idea, one valve is held open. Quiet phases with the cross up are calculated in one step."""
    z = Ram(H=H, seed=seed, magnet=MAG if magnet is None else magnet, start=start, Ap=pond, **k); c = Controller(); turn = 0.; up_since = None; t = 0.; T = hours * 3600; log = []; last = 0.; ran = 0.; w = z.W.copy()
    while t < T:
        up = c.state != "RUN" if autopilot else False; z.set(Qin=stream(t) / 1e3, screen=screen(t, up)); z.W[:] = w; z.p1 = z.S if held(t) else 0.
        if stuck(t) >= 0: z.W[stuck(t)] = 1e7
        d = dt
        if power(t) and up and turn < UP: d = .1; turn = min(turn + UP * d / HALF, UP); up_since = t
        elif power(t) and not up and turn > 0.: d = DROP; turn = 0.     # the crank falls over the top
        z.c1 = cap(turn)
        if up and turn >= UP and z.x.max() <= 0. and t - up_since > 20 and z.s[6] > .2:          # cross up, all shut: only the pond fills
            z.x[:] = 0.; z.u[:] = 0.; d = min(10., T - t); z.s[6] = fill(z.s[6], (stream(t) / 1e3 - z.P[PAR.index("Kn")] * math.sqrt(max(z.s[6], 0.))) * d, H, pond, z.P[PAR.index("A2")]); z.s[5] = z.P[PAR.index("V0")] * 10.33 / (10.33 + .95 * max(z.s[6], 0.)); z.s[0] += d; z.q[:] = 0.; z.p[:] = z.s[6]; z.s[1] = z.s[6]; z.s[3] = z.s[4] = 0.
        else: z.run(d)
        t += d
        if autopilot and power(t): c.step(d, z.s[13] if sensor else 0., z.s[0] - z.s[19] if sensor else t, z.x[2] < .004 if sensor else False, permit(t))
        ran += d * (z.s[0] - z.s[19] < 3. and z.s[13] > 0)
        if t - last >= 5: last = t; log.append((round(t), round(z.level, 3), round(z.h, 2), c.state, int(z.s[13])))
    return dict(running_pct=round(float(100 * ran / t), 1), nozzles_l_s=round(float(z.s[12]) / t * 1e3, 3), taken_l_s=round(float(z.s[11]) / t * 1e3, 2), level_m=round(float(z.level), 2), beats=int(z.s[13]), pauses=c.cycles, half_turns=c.moves, watts=round(SLEEP_W + c.moves * HALF_TURN_J / t, 3) if autopilot else 0., m3_taken_above_what_came=round(float(z.s[11]) - sum(stream(a) for a in range(0, int(t))) / 1e3, 2), lamp="on" if c.lamp else "dark", state=c.state, beating_at_the_end=bool(z.s[0] - z.s[19] < 5 and z.s[13] > 5), open_at_the_end=bool(z.x.max() > .005), largest_pull_n=round(float(z.s[18]))), log

GAP = 4.5; MAG = starter(GAP)                                      # mm of air when valve 1 is shut, for a drop of 2 m. The rubber gives way by up to 1.8 mm in a hit
def par(f): return f[0](**f[1])
def rates(n=12, T0=20., T1=8., **k):
    """n random modules from standstill with an empty vessel: how many run, what they give."""
    o = []
    for sd in range(n): z = Ram(seed=sd, **k); z.run(T0); r = z.rate(T1); o.append([r[a] for a in ("beats_min", "takes", "nozzles", "h", "relief", "peak", "hit_open")])
    o = np.array(o, float); m = np.median(o, 0); return dict(runs=int(((o[:, 0] > 25) & (o[:, 3] > 1.6 * k.get("H", SUP))).sum()), of=n, **{a: round(float(b), 3) for a, b in zip(("beats_min", "takes_l_s", "nozzles_l_s", "pressure_m", "relief_l_s", "peak_m", "hit_open_j"), m)})
def by_hand(H, let_go, n=12, **k):
    """No starter magnet. A hand or a motor pushes valve 1 open, holds it for 1 s and lets go with this speed. How many pushes until the ram runs alone?"""
    out, F, sec = [], 0., []
    for sd in range(n):
        z = Ram(H=H, seed=sd, **k); z.run(5.); quiet = z.s[13] == 0; z.zero(); t0 = z.s[0]; m = 0
        while m < 6:
            m += 1; z.vd, z.vu = .05, let_go; z.p1 = z.S; z.run(z.S / .05 + 1.); z.p1 = 0.; b = z.s[13]; z.run(12.); F = max(F, float(z.s[15]))
            if z.s[13] - b >= 5: break
        else: m = 99
        out.append(m)
    return dict(drop_m=round(H / .94, 2), let_go_m_s=let_go, quiet_before=bool(quiet), after_1_push=sum(a == 1 for a in out), after_2_to_6=sum(1 < a < 99 for a in out), never=sum(a == 99 for a in out), of=n, push_n=round(F))
def first_seconds(seeds=12, H=SUP, **k):
    """Standstill, vessel without pressure, starter magnet: seconds to the first beat and to 90 % of the final pressure."""
    a = []
    for sd in range(seeds):
        z = Ram(H=H, seed=sd, magnet=MAG, **k); g = z.run(30., 20000, 4); i = int(np.argmax(g[:, 1] > 1.2 * H)); j = int(np.argmax(g[:, 2] > .9 * z.h)); a.append((g[i, 0], g[j, 0]))
    a = np.array(a); return dict(first_beat_s=round(float(np.median(a[:, 0])), 2), full_pressure_s=round(float(np.median(a[:, 1])), 1), slowest_s=round(float(a[:, 1].max()), 1))
def after_a_dry_pond(q, magnet, hold=HOLD):
    """The pond was empty, all valves hang open. Now the stream comes back with q L/s. Does the ram start without help?"""
    z = Ram(magnet=MAG if magnet else NONE, start="open", hold=hold, Ap=2., Qin=q / 1e3, seed=1); z.s[6] = .1; z.p[:] = .1; z.s[1] = .1; z.s[5] = z.P[PAR.index("V0")]; z.run(150.); b = z.s[13]; z.run(10.); return dict(stream_l_s=q, starter=magnet, level_m=round(float(z.level), 2), runs=bool(z.s[13] - b > 5))

# ---------- cases for the whole day. t in s ----------
def leaves(t, up, m=[0.]):
    """Screen of 0.3 m². At 300 s leaves cover 98 % of it. They leave after 60 s without suction, that means with the cross up. ESTIMATE: nobody measured this."""
    if t < 5: m[0] = 0.
    m[0] += up; return screen_loss(.02) if t > 300 and m[0] < 60 else screen_loss(1.)
def screen_loss(free, area=.30, share=.33): return (APIPE / (.6 * area * share * free)) ** 2      # in speed heads of the pipe. Sheet with holes of 3 mm every 5 mm: 33 % open
E8 = lambda t: 8.
CASES = {"normal, stream 8 L/s": dict(hours=.5, stream=E8),
    "stream 5 L/s": dict(hours=1., stream=lambda t: 5.), "stream 3 L/s": dict(hours=2., stream=lambda t: 3.), "stream 1.5 L/s": dict(hours=1.5, stream=lambda t: 1.5), "stream 3 L/s, no autopilot": dict(hours=.5, stream=lambda t: 3., autopilot=False),
    "stream dry for 30 min": dict(hours=1.2, stream=lambda t: 0. if 300 < t < 2100 else 8.), "stream dry for 30 min, no autopilot": dict(hours=.8, stream=lambda t: 0. if 300 < t < 2100 else 8., autopilot=False), "stream dry for 30 min, battery of the autopilot dead": dict(hours=.8, stream=lambda t: 0. if 300 < t < 2100 else 8., power=lambda t: t < 200),
    "leaves cover the screen and drift off in the pause": dict(hours=.6, stream=E8, screen=leaves), "leaves stay until a person comes after 1 h": dict(hours=2.2, stream=E8, screen=lambda t, up: screen_loss(.02) if 300 < t < 3900 else screen_loss(1.)),
    "stop on command for 10 min": dict(hours=.6, stream=E8, permit=lambda t: not 300 < t < 900), "old idea: one valve held open for 15 min, stream 6 L/s": dict(hours=.6, stream=lambda t: 6., held=lambda t: 200 < t < 1100, autopilot=False),
    "branch holds valve 3 open for 15 min": dict(hours=1.6, stream=E8, stuck=lambda t: 2 if 300 < t < 1200 else -1), "sensor dead, stream 8 L/s": dict(hours=.6, stream=E8, sensor=False), "sensor dead, stream 3 L/s": dict(hours=1.5, stream=lambda t: 3., sensor=False)}
def case(name): return site(**CASES[name])
def dry_seed(sd): return site(hours=.9, stream=lambda t: 0. if 200 < t < 1100 else 8., seed=sd)[0]["beating_at_the_end"]
def check(H, h, sd):
    """The old model and the new one, same random module, constant pressure behind it."""
    r = np.random.default_rng(sd + 1); U = r.uniform; a = ram(5., PIPE_D, WALL, 3.2e9 * U(.8, 1.2), H, h, 4, DISC, HOLE, .015 * U(.93, 1.07), moving(DISC, OWN), weight=4 * WEIGHT, magnet=4 * HOLD, k0=U(0., .5), f=U(.015, .02), k_in=U(.2, .5), n=30, low=-3., g0=U(.0035, .006), table=TABLE, dv=tuple(DV), spread=U(-.1, .1), T=24.)
    z = Ram(H=H, seed=sd, hfix=h, start="open", real=1.); z.run(8.); z.zero(); z.run(16.); s = z.s; return dict(drop_m=round(H / .94, 2), pressure_m=h, seed=sd, ram_model=[round(float(a["drive_l_s"]), 3), round(float(a["delivered_l_s"]), 4), round(float(a["beats_min"]), 1)], here=[round((s[9] + s[10]) / 16e-3, 3), round(s[10] / 16e-3, 4), round(s[13] / 16 * 60, 1)])

# ---------- calculations by hand ----------
RATED, STALL, TURN_S, MOTOR_W, RELAY_W, SLEEP_W, FULL_WH, SELF_WH = 1.67, 3.43, 4., 5.2, 1.6, .016, 86. * .7, .09      # Nm (17 and 35 kg cm, seller), s for half a turn, W (ESTIMATE: 1.31 W at the crank, 25 %), W, W, Wh we use of a battery of 7.2 Ah, Wh a day lost by the battery itself
HALF_TURN_J = (MOTOR_W + RELAY_W) * TURN_S
def watts(half_turns, hours): return SLEEP_W + half_turns * HALF_TURN_J / (hours * 3600)
def days(cycles_a_day): return FULL_WH / (SLEEP_W * 24 + SELF_WH + 2 * cycles_a_day * HALF_TURN_J / 3600)
PARTS = [("2 ring magnets 40/23 x 6, N42 (R-40-23-06-N)", 17.74, "shop"), ("2 disc magnets 20 x 5, N42 (S-20-05-N)", 5.24, "shop"), ("2 flat bars of aluminum 80 x 8 x 330 mm on 4 longer rods M16, rod M8 for the fixed magnets", 16., "ESTIMATE"), ("2 printed cups for the magnets, epoxy, 2 rubber rings 3 mm more for valve 1", 3., "ESTIMATE"),
    ("Aluminum sheet 200 x 200 x 3 mm for the lifting cross", 8., "ESTIMATE"), ("Worm gear motor 12 V, 10 rpm", 20., "8.29 USD in the shop, freight ESTIMATE"), ("Crank, cord, 4 springs of 5 N/mm, soft spring and longer screw M6 that press the cross down", 12., "ESTIMATE"),
    ("Reed contacts, 10 pieces, 3 needed", 3.32, "shop"), ("Controller board Nano V4", 7.90, "shop"), ("2 car relays 12 V", 5.78, "shop"), ("Lead battery 12 V, 7.2 Ah", 16.99, "shop"), ("Box IP65", 12.49, "shop"), ("Fuse holder", 1.99, "shop"), ("Transistors, diodes, regulator, cable, glands, fuse", 10., "ESTIMATE"), ("Cover box against splash and frost", 10., "ESTIMATE")]
def hand():
    import magpylib as mp
    st = RHO * G * AV; F = {g: round(repel(g), 1) for g in (2., 2.5, 3., 3.5, 4., 4.5, 5., 6.)}; x, f = MAG; th = np.linspace(0, math.pi, 1801); pull = 4 * KD * np.maximum(CRANK * (1 - np.cos(th)) - STROKE - FREE_, 0.); tq = pull * CRANK * np.sin(th)
    ring = mp.magnet.CylinderSegment(polarization=(0, 0, 1.29), dimension=(.008, .0135, .005, 0, 360)); at = lambda r, z: round(1e3 * abs(float(np.mean([ring.getB((r, 0, z + a))[2] for a in np.linspace(-.007, .007, 15)]))), 1)      # along the rod, middle of a glass tube of 14 mm
    ice = lambda s, cold=10.: 917 * 334e3 * (s * s / (2 * 2.2) + s / 15) / cold / 3600; full = HOLD[3] + WEIGHT; share = float(TABLE[2][list(TABLE[0]).index(max(TABLE[0][TABLE[0] <= .0152]))])
    return dict(water_holds_one_shut_valve_n={f"{d} m": round(st * .94 * d, 1) for d in (1.5, 2., 2.5, 3., 4.)}, starter_n_by_gap_mm=F, same_force_from_ring_currents_n={g: round(repel_by_currents(g), 1) for g in (2., 4.5, 6.)}, two_layers_n_by_gap_mm={g: round(repel(g, TWO), 1) for g in (3., 3.6, 4., 4.8)}, plain_discs_n_by_opening_mm={i: round(repel(1.5 + i, PLAIN), 1) for i in (0, 5, 15)}, starter_n_by_opening_mm={i: round(float(np.interp(i / 1e3, x, f)), 1) for i in (0, 2, 5, 10, 15)}, starter_to_water_at_2m=round(F[GAP] / (st * SUP), 2), starter_energy_over_the_stroke_j=round(float(np.trapezoid(f[(x >= 0) & (x <= .015)], x[(x >= 0) & (x <= .015)])), 2), sideways_n_per_mm_off_center=round((F[4.] - F[5.]) / 2, 1),
        cross=dict(crank_mm=1e3 * CRANK, travel_mm=2e3 * CRANK, slack_and_gap_mm=1e3 * FREE_, springs_stretch_mm=round(1e3 * (2 * CRANK - STROKE - FREE_), 1), pull_at_the_top_n=round(float(pull[-1])), largest_torque_nm=round(float(tq.max()), 2), torque_when_parked_nm=round(float(np.interp(UP, th, tq)), 2), free_fall_of_the_cross_ms=round(1e3 * math.sqrt(2 * (STROKE + FREE_) * .10 / 16.)), motor_rated_and_stall_nm=[RATED, STALL], share_of_stall=round(float(tq.max()) / STALL, 2), half_turn_j=round(HALF_TURN_J, 1), pull_on_valve_1_n=round(float(pull[-1]) / 4)),
        water_jets=dict(rise_mm=round(1e3 * (2. * APIPE / (4 * AHOLE)) ** 2 / (2 * G)), cross_above_the_lid_mm=105),      # 2.0 m/s in the pipe when the valves shut
        stop_of_valve_1=dict(rubber_n_per_mm={"8 mm": 769, "14 mm": round(1 / (1 / 769 + 2 / 1170))}, force_n={k: round(math.sqrt(2 * c * 1e3 * e)) for k, c, e in (("normal valve, 0.20 J, 8 mm of rubber", 769, .20), ("valve 1, 0.80 J, 8 mm", 769, .80), ("valve 1, 0.80 J, 14 mm", 1 / (1 / 769 + 2 / 1170), .80))}, cage_mpa_per_n=round(25 / 3 / 1800, 5), cage_allowed_mpa="4, ESTIMATE of long_life.md"),      # 769 N/mm: from 0.25 J = 620 N in long_life.json. 1170: ring of 3 mm, 24/15, fast hit, ESTIMATE
        battery=dict(used_wh=round(FULL_WH, 1), days_normal=round(days(0)), days_with_10_stops_a_day=round(days(10)), days_with_65_pauses_a_day=round(days(65)), days_with_250_pauses_a_day=round(days(250)), watts_with_250_pauses_a_day=round(watts(500, 24), 3)),
        sensor_mt=dict(at_26_mm_from_the_rod=dict(shut=at(.026, 0.), open=at(.026, -.015))), beats_a_year_million=round(75. * 525600 / 1e6, 1), ice_h_at_minus_10={f"{s} mm": round(ice(s / 1e3), 1) for s in (.4, 5, 10)},
        dry_pond=dict(closing_force_share=round(share, 3), water_above_the_lid_m={k: round(float(v / (share * RHO * G * AV)), 2) for k, v in (("with holding magnets", full), ("without", WEIGHT))}),
        screen=dict(water_speed_m_s=round(.0058 / .30, 3), loss_clean=round(screen_loss(1.), 3), loss_98_pct_covered=round(screen_loss(.02), 1)), stopped_flow_to_the_nozzles_l_s=round(.23 * math.sqrt(.94 * SUP), 2), parts_eur=[dict(part=p, eur=e, price=w) for p, e, w in PARTS], sum_eur=round(sum(e for _, e, _ in PARTS), 2), step_1_magnet_only_eur=round(sum(e for _, e, _ in PARTS[:4]), 2))

def let_down(sd, H, closing, name, gap, L=5., K=.23, fall=DROP, **k):
    """Cross up, all shut, then it goes down in this time: 0.05 s with the loose crank, 4 s with a plain one. Does the ram start, or does valve 1 work alone?"""
    z = Ram(seed=sd, magnet=starter(gap, SETS[name]), H=H, closing=closing, L=L, Kn=K * 1e-3, **k); z.c1 = cap(UP); z.s[7] = cap(UP); z.run(3.)
    m = max(round(fall / .05), 1)
    for i in range(m): z.c1 = cap(UP * (1 - (i + 1) / m)); z.run(fall / m)
    z.run(12.); z.zero(); z.run(6.); return bool(z.s[13] >= 3), float(z.s[11]) / 6e-3, float(z.s[12]) / 6e-3
def squeeze(a):
    """How far does the rubber of valve 1 give way? Seat 1.75 MN/m as in ram_model.py, finer steps."""
    drop, gap, n, sd = a; L, K = SITE[drop]; z = Ram(seed=sd, n=60, seat=1.75e6, magnet=starter(gap, SETS[n]) if n else NONE, H=.94 * drop, L=L, Kn=K * 1e-3, start="shut" if n else "open"); z.run(12.); q = z.rate(8.); return q["beats_min"] > 25, -1e3 * float(z.s[22]), float(z.s[23]), float(z.s[21])
def squeeze_all(drop, gap, n): a = np.array([squeeze((drop, gap, n, sd)) for sd in range(6)], float); return dict(magnet=n or "none", drop_m=drop, gap_mm=gap, runs=int(a[:, 0].sum()), of=6, deepest_mm=round(a[:, 1].max(), 2), hit_when_shut_j=round(a[:, 2].max(), 2), hit_when_open_j=round(a[:, 3].max(), 2))
# ---------- run ----------
def spring(F, way): x = np.linspace(0, .018, 37); return x, np.maximum(F * (1 - x / way), 0.)
SOFT = dict(seat=1.75e6, n=60)                                     # the soft rubber seat of proof/e5_module.py, slower to calculate
def soft_start(gap, closing, H, fall): return dict(gap_mm=gap, closing_force_times=closing, water_above_lid_m=H, down_in_s=fall, from_standstill=sum(Ram(seed=s, magnet=starter(gap), H=H, closing=closing, **SOFT).starts() for s in range(6)), after_the_cross=sum(let_down(s, H, closing, ONE, gap, fall=fall, **SOFT)[0] for s in range(6)), of=6)
def soft_case(name, hours): return name, site(**{**CASES[name], "hours": hours}, **SOFT)[0]
def soft(ex):
    a = [ex.submit(soft_start, g, c, H, T) for g, T in ((4.5, HALF), (5., HALF), (4.5, .5), (4.5, .2), (4.5, .1), (4.5, DROP), (5., DROP)) for c in (1., .85) for H in (1.6, 1.88)]; b = [ex.submit(soft_case, n, h) for n, h in (("stream 3 L/s", 1.), ("stream dry for 30 min", 1.2), ("stop on command for 10 min", .5))]
    a, b = [x.result() for x in a], dict(x.result() for x in b); [print(x) for x in a]; [print(k, v) for k, v in b.items()]; write(soft_seat=dict(starts=a, site=b))
SITE = {1.: (3.7, .23), 1.5: (3.7, .23), 2.: (5., .23), 2.3: (5., .23), 3.: (7.7, .40), 4.: (10.4, .585)}      # drop: length of the drive pipe in m, size of the nozzles for 9.8 m (proof/e5_module.py)
SETS = {"ring 40/23 x 6 + disc 20 x 5": PAIR, "the same, two layers": TWO, "ring 27/16 x 10 + disc 15 x 10": SMALL, "two discs 25 x 5": PLAIN}; ONE, DOUBLE, ROLL, DISCS = SETS
WINDOW = [(2., g, c, ONE) for g in (3.5, 4., 4.5, 5., 6.) for c in (1., .85)] + [(1.5, 5.7, c, ONE) for c in (1., .85)] + [(3., 4.8, c, DOUBLE) for c in (1., .85)] + [(4., 3.6, c, DOUBLE) for c in (1., .85)] + [(2., 2.5, .85, ROLL), (2., 1.5, .85, DISCS)]
def window(a):
    """Standstill with an empty vessel: how many of 8 random modules run? Then the cross goes up and is lowered again, at three water levels: how many start again?"""
    drop, gap, closing, n = a; M = starter(gap, SETS[n]); L, K = SITE[drop]; H = .94 * drop; r = rates(n=8, T0=15., magnet=M, H=H, closing=closing, L=L, Kn=K * 1e-3)
    return dict(magnet=n, drop_m=drop, gap_mm=gap, closing_force_times=closing, push_n=round(push(M)), push_to_water=round(push(M) / (RHO * G * H * AV), 2), **r, after_the_cross_of_6={f"{100 * w:.0f} % of the water level": sum(let_down(s, w * H, closing, n, gap, L, K)[0] for s in range(6)) for w in (.85, .92, 1.)})
FAULTS = {"healthy": {}, "one nozzle blocked": dict(Kn=.115e-3), "both nozzles blocked": dict(Kn=0.), "hose burst, nozzle area 3 times": dict(Kn=.69e-3), "air vessel has lost air, 3 L left": dict(air=3e-3), "air vessel has lost air, 1 L left": dict(air=1e-3), "stone: 1 cm² stay open": dict(leak=1e-4), "stone: 3 cm² stay open": dict(leak=3e-4), "pond low: 1.0 m in place of 1.88 m": dict(H=1.), **{f"screen {round(100 - 100 * f)} % covered": dict(screen=screen_loss(f)) for f in (.1, .05, .03)}}
def fault(n): return n, rates(n=8, T0=40. if "both" in n else 15., magnet=MAG, **FAULTS[n])
def todo(a): return a[0](*a[1], **(a[2] if len(a) > 2 else {}))
def restart_line(): z = Ram(seed=0, magnet=MAG); z.s[5] = z.P[PAR.index("V0")] * 10.33 / (10.33 + .95 * SUP); return z.run(8., 14000, 2)
def write(**k):
    f = H_ + "/autopilot.json"; d = json.load(open(f)) if os.path.exists(f) else {}; d.update(evidence="[SIM] and [CALC], nothing was built or measured", **k); json.dump(d, open(f, "w"), indent=1, default=float); return d
def machine(ex):
    o = {}; F = ex.submit; c = [F(check, H, p, s) for H, p in ((SUP, 9.8), (3.76, 9.8), (SUP, 4.)) for s in (0, 1)]; p = [F(by_hand, .94 * d, v, 8) for d in (1., 1.5, 2., 3., 4.) for v in (.015, .03, .3)]; w = [F(window, a) for a in WINDOW]; f = [F(fault, n) for n in FAULTS]
    e = [F(rates, magnet=MAG), F(rates, start="open"), F(rates), F(first_seconds)]; q = [F(after_a_dry_pond, l, m) for l in (4., 6., 8., 10., 14.) for m in (True, False)]; sq = [F(squeeze_all, *a) for a in ((2., GAP, ONE), (2., 0, None), (3., 4.8, DOUBLE), (4., 3.6, DOUBLE))]; st = [F(rates, n=8, magnet=spring(N, .012), H=H) for H, N in ((SUP, 108.), (3.76, 215.))]
    o["check_against_ram_model"] = [x.result() for x in c]; o["pushed_open_by_hand_or_motor"] = [x.result() for x in p]; o["starter_window"] = [x.result() for x in w]; o["faults_with_starter"] = dict(x.result() for x in f)
    o["with_and_without_starter"] = dict(zip(("with", "without, all valves open at the start", "without, all valves shut at the start"), (x.result() for x in e[:3]))); o["restart_from_an_empty_vessel"] = e[3].result(); o["stream_comes_back_after_a_dry_pond"] = [x.result() for x in q]; o["rubber_of_valve_1"] = [x.result() for x in sq]; o["steel_spring_in_place_of_magnet"] = {"2 m, 108 N": st[0].result(), "4 m, 215 N": st[1].result()}
    for k, v in o.items(): print("\n" + k); [print("  ", x) for x in (v if isinstance(v, list) else v.items())]
    write(**o)
def day(ex):
    n = list(CASES); r = list(ex.map(case, n)); s = list(ex.map(dry_seed, range(6))); [print(f"{a}: {b[0]}") for a, b in zip(n, r)]; print("restart after a dry pond, 6 random modules:", s)
    write(site={a: b[0] for a, b in zip(n, r)}, restart_after_a_dry_pond_random_modules=dict(tried=len(s), beating_again=sum(s)), level_lines={a: b[1] for a, b in zip(n, r) if a.startswith("stream 3") or a.startswith("stream dry for 30 min, no") or a == "stream dry for 30 min"})
# ---------- picture ----------
def draw(d):
    import charts as C
    from matplotlib.patches import Rectangle as R, Circle, FancyArrowPatch as Arrow
    plt = C.plt; f = plt.figure(figsize=(13, 8), dpi=130); f.text(.03, .945, "The ram restarts itself with two magnets. A small motor helps only when the pond ran dry", fontsize=16, weight="bold"); f.text(.03, .908, "Drawing not to scale. Curves: simulation at 2 m of drop. Nothing was built", fontsize=11.5, color=C.MUT)
    a = f.add_axes([.02, .05, .50, .83]); a.set(xlim=(-205, 250), ylim=(-62, 268), aspect="equal"); a.axis("off"); box = lambda x, y, w, h, c, z=3, e=C.INK, lw=.8: a.add_patch(R((x, y), w, h, fc=c, ec=e, lw=lw, zorder=z))
    STEEL, PLA, RUB_, ALU = "#c9ced6", "#f4b183", "#4b515a", "#bcd6f7"
    a.add_patch(R((-120, -55), 240, 58, fc="#dbeafe", ec="none", zorder=0)); [box(x, 5, w, 15, STEEL) for x, w in ((-185, 85.5), (-36.5, 73), (99.5, 85.5))]; [box(x - 5, -20, 10, 235, STEEL, 1) for x in (-165, 165)]                # lid and rods
    for x, one in ((-68, True), (68, False)):                          # all valves shut: the standstill
        box(x - 37.5, 0, 75, 5, RUB_); box(x - 37.5, -10, 75, 10, "white"); box(x - 5, 5, 10, 112, "#e6e9ee", 2); box(x - 17, 60, 34, 25, PLA); box(x - 18, 108, 36, 20, PLA)
        if one: box(x - 12.5, 128, 25, 14, C.ORANGE); box(x - 12.5, 152, 25, 14, C.ORANGE); box(x - 4, 166, 8, 46, STEEL, 2); a.add_patch(Arrow((x + 22, 164), (x + 22, 131), arrowstyle="-|>", mutation_scale=16, color=C.ORANGE, lw=2.2))
        else: box(x - 13, 108, 26, 6, RUB_, 4)
    box(-108, 88, 216, 5, ALU, 5, C.BLUE, 1.4); [a.plot([x, x * .1], [93, 176], color=C.BLUE, lw=1.4, zorder=4) for x in (-28, 28)]; box(-185, 192, 370, 11, STEEL, 3); a.add_patch(Circle((0, 214), 19, fc="white", ec=C.BLUE, lw=1.8, zorder=6)); a.plot([0, 0], [176, 200], color=C.BLUE, lw=1.4, zorder=4); a.plot([0, 0], [200, 214], color=C.BLUE, lw=4, zorder=7); a.scatter([0], [214], s=26, color=C.BLUE, zorder=8)
    box(95, 106, 8, 18, "#00a884"); a.plot([103, 128, 128], [115, 115, 222], color="#00a884", lw=1.3); box(108, 222, 66, 26, "white", 5, "#00a884"); a.text(141, 235, "controller", ha="center", va="center", fontsize=9.5, zorder=6)
    T = lambda x, y, t, c=C.INK, **k: a.text(x, y, t, fontsize=9.8, color=c, va="center", **k)
    T(-150, 160, "Two equal poles,\n4.5 mm of air:\n111 N push\nvalve 1 open.\nThe water holds\nit with 93 N", C.ORANGE); T(-185, 224, "bars on longer lid rods", C.MUT); T(-50, 252, "Worm motor lifts the cross in 4 s.\nPast the top it falls in 0.05 s", C.BLUE); T(0, 70, "Lifting cross,\nnow down: it\ntouches no knob", C.BLUE, ha="center"); T(178, 115, "reed contact\ncounts beats", "#00a884"); T(-181, 12.5, "lid"); T(0, -34, "Water in the chamber presses all four valves shut:\nwithout help a ram stays like this for ever", ha="center"); T(-68, -5, "valve 1", ha="center", zorder=9); T(68, -5, "valve 3", ha="center", zorder=9)
    def ax(p, t):
        b = f.add_axes(p); [b.spines[k].set_visible(False) for k in ("top", "right", "left")]; b.spines["bottom"].set_color("#b8bec6"); b.grid(axis="y", color=C.GRID, lw=1); b.set_axisbelow(True); b.tick_params(length=0); b.set_title(t, loc="left", fontsize=12.5, weight="bold", pad=10); return b
    g = restart_line(); b = ax([.60, .565, .37, .28], "Restart from a standstill with an empty vessel"); b.plot(g[:, 0], np.maximum(g[:, 1], -1), color=C.GRAY, lw=1.1); b.plot(g[:, 0], g[:, 2], color=C.BLUE, lw=2.6); b.set(xlim=(0, 8), ylim=(-1.5, 17), xlabel="seconds", ylabel="pressure, m of water"); b.text(6.15, 6.6, "air vessel", color=C.BLUE, weight="bold"); b.text(4.6, 15.3, "chamber under the valves", color=C.MUT, fontsize=10.5)
    b = ax([.60, .11, .37, .30], "Stream 3 L/s, the ram takes 5.4. Water level above the lid"); L = d["level_lines"]; u = np.array([(x[0] / 60, x[1]) for x in L["stream 3 L/s"]]); v = np.array([(x[0] / 60, x[1]) for x in L["stream 3 L/s, no autopilot"]]); u = u[u[:, 0] <= 30]; b.plot(u[:, 0], u[:, 1], color=C.BLUE, lw=2); b.plot(v[:, 0], v[:, 1], color=C.ORANGE, lw=2); b.axhline(1.58, color=C.GRAY, lw=1, ls=(0, (4, 3))); b.set(xlim=(0, 30), ylim=(0, 2.35), xlabel="minutes", ylabel="m")
    b.text(12.5, 2.1, "with autopilot: runs, waits, runs again", color=C.BLUE, weight="bold", fontsize=10.5); b.text(4.4, .22, "without: valves hang open, stopped for good", color=C.ORANGE, weight="bold", fontsize=10.5, bbox=dict(fc="white", ec="none", pad=2), zorder=6); b.text(15.3, 1.40, "pipe mouth", color=C.MUT, fontsize=10, ha="center"); f.savefig(H_ + "/autopilot.png"); plt.close(f)
if __name__ == "__main__":
    do = sys.argv[1:] or ["quick", "machine", "site", "soft", "draw"]
    if "quick" in do: h = hand(); print(json.dumps(h, indent=1)); write(by_hand=h)
    if {"machine", "site", "soft"} & set(do):
        with ProcessPoolExecutor(3) as ex:
            if "machine" in do: machine(ex)
            if "site" in do: day(ex)
            if "soft" in do: soft(ex)
    if "draw" in do: draw(json.load(open(H_ + "/autopilot.json")))
