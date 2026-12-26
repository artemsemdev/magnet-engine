"""What the instruments of the test rig should show, and whether pump, brake, scale and shaft are strong enough.   [CALC], [SIM]
    ../../Magnetic-Generator/.venv/bin/python -B expected.py
Writes expected.json, about 15 s. Wheel models: innovations/crossflow_model.py and innovations/turgo.py. Nothing has been built or tested."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../innovations"]
import crossflow_model as X
import turgo as TG
G = 9.81; R = {}
HEAD, LEVER, BORE = 2.0, .110, .069                                   # m of water in front of the nozzle; shaft to scale; bore at the pressure tap
def w(n): return n * math.pi / 30
def speed_head(q): return (q / 1000 / (math.pi / 4 * BORE ** 2)) ** 2 / 2 / G
def show(k, v): R[k] = v; print(k, json.dumps(v))
def point(q, eta, n, head=HEAD, up=0.):                               # up: nozzle this far below the shaft; the tape measure always starts at the shaft
    p = 9.81 * head * q * eta; t = p / w(n)
    return dict(water_l_s=round(q, 2), efficiency=round(eta, 3), rpm=round(n), shaft_w=round(p, 1), torque_nm=round(t, 2), scale_g=round(1000 * t / G / LEVER), seconds_for_60_kg=round(60 / q, 1), tube_mm=round(1000 * (head - speed_head(q) - up)))

# ---------------------------------------------------------------- A: the published test, carried over to 2.00 m. Water and speed go with the root of the head
A40, A31 = "A, 40 %: the old test counted the full head", "A, 31 %: it left out the speed of the water"
q0, n0, e0, h0 = 220 / 60, 495, .396, 2.3; v0 = 3.095 * 220 / 190; h1 = h0 + v0 ** 2 / 2 / G          # speed in the inlet pipe: its own simulation gives 3.095 m/s at 190 L/min
show(A40, point(q0 * math.sqrt(HEAD / h0), e0, n0 * math.sqrt(HEAD / h0)))
show(A31, point(q0 * math.sqrt(HEAD / h1), e0 * h0 / h1, n0 * math.sqrt(HEAD / h1)))
show("A, inlet pipe of the old test", dict(speed_m_s=round(v0, 2), speed_head_m=round(v0 ** 2 / 2 / G, 2), bore_mm_from_water_and_speed=round(1000 * math.sqrt(q0 / 1000 / v0 * 4 / math.pi), 1)))

# ---------------------------------------------------------------- B: strip model. The nozzle now comes in horizontally (it starts at 90 degrees, not at 50)
FRICTION = .03                                                        # shaft bearings, Nm: ESTIMATE, to be measured with a weight on a thread
b = dict(H=HEAD, R1=.05, m=.68, N=24, t=.0015, b1=X.rad(33), eps=1e-4, ds=.012, gap=.0005, S=.0225, W=.025, arc=X.rad(90), psi0=X.rad(90))
raw, nb, _ = X.best(**b); qb = X.run(nb, **b)[1] * 1000
def loss(q): return FRICTION * w(nb) / (G * HEAD * q)
show("B, model (upper limit)", point(qb, raw - loss(qb), nb))
show("B, start of the nozzle at 90 instead of 50 degrees changes, points", round(100 * (raw - X.best(**(b | dict(psi0=X.rad(50))))[0]), 1))
for k, e in (("hoped, 59 %", .59), ("cautious, 46 %", .46)): show("B, " + k, point(qb, e, nb))        # 63 and 50 % for the large wheel, minus 4 points for the half size
show("B, efficiency in the model if the gap at the wheel is", {f"{g} mm": round(X.best(**(b | dict(gap=g / 1000)))[0] - loss(qb), 3) for g in (.3, .5, .8, 1.)})
show("B, efficiency in the model if the nozzle turns this share of the head into speed", {f"{100 * f:.0f} %": round(X.best(**(b | dict(phi2=f)))[0] - loss(qb), 3) for f in (.71, .80, .90, .95)})

# ---------------------------------------------------------------- C: Turgo model with the two corrections of the study
T = json.load(open(H + "/../innovations/turgo.json")); crowd = T["shapes"]["6.00"]["crowding"]; printed = float(T["cases"]["cautious"].split("x ")[1][:4])
d, D = .030, .180; v = TG.CV * math.sqrt(2 * G * HEAD); xs = np.linspace(.2, 1.1, 46); shape = dict(h=.048, b=.057, t=.003); qc = math.pi / 4 * d * d * v * 1000
stand = TG.wheel(D, d, 11, v, xs, **shape); lie = TG.wheel(D, d, 11, v, xs, g=1e-6, **shape); i = int(lie.argmax()); K = crowd * TG.CV ** 2
def nc(x): return float(60 * x * v / math.pi / D)
for k, f in (("hoped", 1.), ("cautious", printed)): show(f"C, {k}", point(qc, float(lie[i]) * K * f, nc(xs[i]), up=.09))
show("C, points that a wheel with a standing shaft gains, because the water also falls through it", round(100 * float(stand.max() - lie.max()) * K, 1))
flat = xs[lie > lie.max() - .012]; show("C, only one point is lost between these speeds, rpm", [round(nc(flat.min())), round(nc(flat.max()))])

# ---------------------------------------------------------------- magnetic brake: twelve magnets of version 1, aluminum disc
def brake(n, sigma, pairs=6, dia=.025, h=.007, Br=1.28, gap=.0108, t=.004, pitch=.027, r=.080, N=512, L=.4):
    """Torque in Nm. Thin plate at low speed: P = sigma t v^2 * sum |B_k|^2 kx^2 / k^2. The disc is unrolled, its edge is left out."""
    x = (np.arange(N) - N / 2) * L / N; xx, yy = np.meshgrid(x, x, indexing="ij"); M = sum((-1) ** j * (np.hypot(xx - (j - (pairs - 1) / 2) * pitch, yy) < dia / 2) for j in range(pairs)).astype(float)
    k = 2 * math.pi * np.fft.fftfreq(N, L / N); kx, ky = np.meshgrid(k, k, indexing="ij"); q = np.hypot(kx, ky); q[0, 0] = 1e-9; F0 = np.fft.fft2(M) * Br / 2 * (1 - np.exp(-q * h)); s = 0.
    for z in np.linspace(-t / 2, t / 2, 5): s += (np.abs(F0 * (np.exp(-q * (gap / 2 + z)) + np.exp(-q * (gap / 2 - z)))) ** 2 * kx ** 2 / q ** 2).sum() / N ** 2 * (L / N) ** 2 / 5
    return float(sigma * t * w(n) * r * s * r)
SIG = {"EN AW-6082": 2.6e7, "EN AW-5754": 1.9e7}                       # conductivity in S/m, usual values: ESTIMATE
low = float(lie[np.argmin(abs(xs - .6 * xs[i]))]) * K * G * HEAD * qc / w(nc(.6 * xs[i]))
need = {"A": (.72 / .65 * R[A40]["torque_nm"], .8 * R[A40]["rpm"]), "B": (1.25 * R["B, model (upper limit)"]["torque_nm"], .6 * nb), "C": (low, nc(.6 * xs[i]))}
show("brake, torque in Nm with all magnets over the disc", {k: {f"{n} rpm": round(brake(n, s), 1) for n in (200, 340, 500)} for k, s in SIG.items()})
show("brake, highest torque needed and how many times stronger the brake is", {k: dict(nm=round(t, 2), at_rpm=round(n), times_6082=round(brake(n, SIG["EN AW-6082"]) / t, 1), times_5754=round(brake(n, SIG["EN AW-5754"]) / t, 1)) for k, (t, n) in need.items()})
def pull(pairs=6, dia=.025, h=.007, Br=1.28, gap=.0108, pitch=.027, N=512, L=.4):
    """Pull between the two rows of magnets in N, from the field in the middle of the gap."""
    x = (np.arange(N) - N / 2) * L / N; xx, yy = np.meshgrid(x, x, indexing="ij"); M = sum((-1) ** j * (np.hypot(xx - (j - (pairs - 1) / 2) * pitch, yy) < dia / 2) for j in range(pairs)).astype(float)
    k = 2 * math.pi * np.fft.fftfreq(N, L / N); q = np.hypot(*np.meshgrid(k, k, indexing="ij")); B = np.fft.ifft2(np.fft.fft2(M) * Br * (1 - np.exp(-q * h)) * np.exp(-q * gap / 2)).real; return float((B ** 2).sum() * (L / N) ** 2 / 2 / (4e-7 * math.pi))
f = pull(); show("magnet holders: pull between them, N, and how far each one bends at its edge, mm (printed plate, a third of the full stiffness)", [round(f), round(f * 50 ** 2 * (3 * 71 - 50) / 6 / 1800 / (156 * 18 ** 3 / 12 / 3), 2)])
def heat(p, n, r=.1, mass=.337):
    h = .35 * .026 / r * math.sqrt(w(n) * r * r / 1.6e-5) + 3; a = 2 * math.pi * r * r; tau = mass * 900 / h / a      # smooth flow along a turning disc, a little radiation
    return dict(after_2_min=round(p / h / a * (1 - math.exp(-120 / tau))), after_10_min=round(p / h / a * (1 - math.exp(-600 / tau))))
show("brake disc, warmer than the air by, C, without a fan", {k: heat(R[a]["shaft_w"], R[a]["rpm"]) for k, a in (("A", A40), ("B", "B, model (upper limit)"), ("C", "C, hoped"))})

# ---------------------------------------------------------------- water: height of the overflow, pumps
def on_the_way(q): return (.5 + .3 + .025 * 1.5 / .075) * (q / 1000 / (math.pi / 4 * .075 ** 2)) ** 2 / 2 / G      # inlet, bends and 1.5 m of 75 mm hose between overflow pipe and tap
show("overflow edge above the shaft, m, so that 2.00 m arrive", {k: round(HEAD + on_the_way(q) - (.09 if k == "C" else 0.), 2) for k, q in (("A", 3.42), ("B", qb), ("C", qc))})
LIFT, SPARE = 1.05 + 2.10 - .30, .4                                   # shaft 1.05 m above the floor, overflow edge up to 2.10 m above it, water in the tub 0.30 m deep; L/s that run over
def pump_head(q): return LIFT + (1.5 + .025 * 3 / .040) * (q / 1000 / (math.pi / 4 * .040 ** 2)) ** 2 / 2 / G      # 40 mm hose, 3 m
show("each of the two pumps must bring, L/s and m", {k: [round((q + SPARE) / 2, 1), round(pump_head((q + SPARE) / 2), 1)] for k, q in (("A", 3.42), ("B", qb), ("C", qc))})
show("a pump labelled 16 m3/h and 8 m still lifts at the flow for C, m (straight line between the two values, careful)", round(8. * (1 - (qc + SPARE) / 2 * 3.6 / 16.), 1))

# ---------------------------------------------------------------- strength and stiffness
E_, I_ = 195e9, math.pi / 64 * .012 ** 4
def bend(f, a, L=.092): return f * a * a * (L + a) / 3 / E_ / I_
vj = math.sqrt(2 * G * HEAD); force = {"A": 3.42 * vj * 1.9, "B": qb * vj * 1.9, "C": qc * v * 1.9}; arm = {"A": .097, "B": .097, "C": .119}
show("shaft: push of the water on a blocked wheel, N, and how far the wheel moves, mm", {k: [round(force[k]), round(1000 * bend(force[k], arm[k]), 2)] for k in "ABC"})
show("torque of a blocked wheel C, Nm", round(force["C"] * D / 2, 1))
show("push that wants to pull the pipe off the nozzle, N", round(1000 * G * HEAD * math.pi / 4 * .075 ** 2))
show("bending stress in blade C without its ring, running, MPa", round(TG.strength(dict(jet_mm=30, jet_speed=v, water_l_s=qc, jets=1, wheel_height_mm=48, rpm=nc(xs[i])), T_blade=.003)["stress_free_blade_mpa"], 1))
show("friction by hand: grams on a thread at the rim of the brake disc for 0.01 and 0.03 Nm", [round(1000 * t / G / .1) for t in (.01, .03)])

# ---------------------------------------------------------------- how exact is the result
def error(q, scale, kg=60.):
    weighing = math.hypot(.2 / (kg / q), .3 / kg) / math.sqrt(3)      # 0.2 s and 0.3 kg, three repeats
    return round(100 * math.sqrt(weighing ** 2 + (.005 / HEAD) ** 2 + (3 / scale) ** 2 + (.5 / 110) ** 2 + .0035 ** 2 + .003 ** 2), 1)      # tube 5 mm, scale 3 g, lever 0.5 mm, lever 0.3 degrees off level, speed 0.3 %
show("reading errors together, % of the value (three weighings)", {k: error(R[a]["water_l_s"], R[a]["scale_g"]) for k, a in (("A", A40), ("B", "B, cautious, 46 %"), ("C", "C, cautious"))})
json.dump(dict(evidence="[CALC] and [SIM]; nothing has been built or tested", head_m=HEAD, **R), open(H + "/expected.json", "w"), indent=1)
