"""A stream with a small drop: lift the water with rams and use the machine of version 1, or turn the same generator with a wide printed wheel?   [CALC]
Generator model and working points of version 1 (stream_map.json, system_sim.py). Writes low_drop.json, about 5 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H + "/../.."; sys.dont_write_bytecode = True; sys.path[:0] = [H, R + "/Magnetic-Generator/05-Simulations"]
import stream_map as M; S = M.S; G = 9.81
ETA_WHEEL = dict(measured=.396, hoped=.50)            # share of the water power on the shaft. Measured: printed 100 mm cross-flow wheel at 2.3 m, torque and speed measured (Jurnal Polimesin 22-6, 2024). Hoped: ESTIMATE, better nozzle
LOSS, CLEAR = .06, .10                                # share of the drop lost in screen, pipe and inlet; m of air below the wheel: ESTIMATE
RIM = .386                                            # rim speed / speed of the free jet at the best point, from the same test (495 rpm); textbooks say about .46
RUNAWAY = 2.0                                         # free-running speed / best speed: torque line of the same test carried on to zero, 0.65 kgf at 495 rpm and 0.27 at 787 rpm -> 994 rpm
JET = .070                                            # thickness of the water sheet / wheel diameter, as in the same test: 3.67 L/s on a wheel 80 mm wide
MAX_RPM, BELT = 1814, .95                             # magnet cages of version 1; toothed belt, ESTIMATE
V1 = json.load(open(R + "/Magnetic-Generator/05-Simulations/stream_map.json")); POINTS = {p["dc_w"]: p for p in V1["operating"]}      # 40, 70 and 100 W with the winding of version 1
def net_head(drop, d): return drop * (1 - LOSS) - CLEAR - d / 2
def speed(net, d): return 60 / (math.pi * d) * RIM * math.sqrt(2 * G * net)
def width(q, net, d): return q / (.97 * math.sqrt(2 * G * net) * JET * d)

def belt_machine(drop, k, dc=100, d=.200):
    """Wheel of 200 mm, toothed belt, generator of version 1 unchanged."""
    p = POINTS[dc]; net = net_head(drop, d); n = speed(net, d); shaft = p["shaft_w"] / BELT; q = shaft / ETA_WHEEL[k] / (1000 * G * net); free = p["rpm"] * RUNAWAY
    return dict(drop_m=drop, wheel_eff=k, dc_w=dc, wheel_mm=round(d * 1000), wheel_rpm=round(n), belt_ratio=round(p["rpm"] / n, 1), generator_rpm=p["rpm"], water_l_s=round(q * 1000, 1), wheel_width_mm=round(width(q, net, d) * 1000), nozzle_gap_mm=round(JET * d * 1000, 1), wheel_torque_nm=round(shaft / (n * math.pi / 30), 1), free_running_rpm=round(free), magnets_ok=free <= MAX_RPM, open_v_worst=round(float(volt(24, free)), 1), volts=p["volts"], coil_35c=p["coil_35c"], water_to_dc=round(dc / (q * 1000 * G * drop), 3))
def volt(turns, rpm): return math.sqrt(3) * S.KE * turns / 38 * S.BR_T(-10.) * S.W(rpm) * 1.32 / 1.28 * 1.021      # strongest magnets, disc spacing 0.3 mm too small, no load

def direct_machine(a):
    """For comparison: wheel of 80 mm on the generator shaft, new winding, no belt."""
    drop, d = a; net = net_head(drop, d); n = speed(net, d); best = None
    for turns in range(16, 90):
        v = float(volt(turns, n * RUNAWAY))
        if v > 57. or n * RUNAWAY > MAX_RPM: break    # the Anker input allows 60 V
        M.wind(turns, 240 // turns); lo, hi = 10., 126.
        while hi - lo > .5: p = (lo + hi) / 2; s = S.steady(n, p, Ta=35.); lo, hi = (p, hi) if s.get("reachable") and s["T_coil"] <= 65 else (lo, p)
        p = math.floor(lo); s = S.steady(n, p, Ta=35.)
        if s.get("reachable") and s["v_dc"] >= 16. and (best is None or p > best["dc_w"]):
            q = p / s["efficiency"] / ETA_WHEEL["measured"] / (1000 * G * net); best = dict(drop_m=drop, wheel_mm=round(d * 1000), rpm=round(n), turns=turns, dc_w=p, open_v_worst=round(v, 1), water_l_s=round(q * 1000, 1), wheel_width_mm=round(width(q, net, d) * 1000), nozzle_gap_mm=round(JET * d * 1000, 1))
    return best

# 4-inch ram measured in 1941 at 2.74 m of supply head, two valve settings: (delivery head / supply head, water pumped / water wasted), drive water in L/s
RAMS = dict(gentle=([(2.7, .4244), (3.7, .2715), (4.8, .1986), (6.9, .1255), (9.2, .0880), (12.6, .0568), (16.6, .0355)], 2.45), strong=([(2.6, .3575), (3.7, .2432), (4.8, .1811), (7.0, .1150), (9.2, .0852), (12.6, .0592)], 3.85))
MAKER = .54                                           # useful efficiency at 2 m of drop and 10 m of lift in the sizing table of the maker Green & Carter: 1,218 L/min for 2.2 L/s
def ram_route(drop, kind):
    """Rams press water straight into the nozzles of version 1. No tower: 9.3 m of pressure at the ram are enough for 8.8 m at the nozzle."""
    h, q_gen = 9.3, POINTS[100]["water_l_s"]; sup = drop * (1 - LOSS); r = h / sup; T, one = RAMS[kind]; share = float(np.interp(r, [x[0] for x in T], [x[1] for x in T])); drive = q_gen * (1 + 1 / share)
    return dict(drop_m=drop, setting=kind, ratio=round(r, 1), drive_l_s=round(drive, 1), ram_eff=round(q_gen * h / (drive * sup), 2), rams_4_inch=round(drive / (one * math.sqrt(sup / 2.74)), 1), dc_w=100, water_to_dc=round(100 / (drive * G * drop), 3), water_to_dc_maker_table=round(100 / (q_gen * G * h) * MAKER, 3) if drop == 2. else None)

if __name__ == "__main__":
    print("check of the speed formula, 100 mm wheel at 2.3 m:", round(speed(2.3, .1)), "rpm, measured 495"); D = (1.5, 2., 2.5, 3., 4.)
    rams = [ram_route(d, k) for d in D for k in RAMS]; wheels = [belt_machine(d, k) for d in D for k in ETA_WHEEL]; part = [belt_machine(d, "measured", w) for d in D for w in (40, 70)]
    with ProcessPoolExecutor(4) as pool: direct = [x for x in pool.map(direct_machine, [(d, .08) for d in D]) if x]
    for t, L in (("\nA. Rams and the generator of version 1", rams), ("\nB. Wheel of 200 mm with toothed belt, generator of version 1", wheels), ("\nB at less water", part), ("\nC. Wheel of 80 mm on the shaft, new winding, no belt", direct)):
        print(t)
        for x in L: print("  ", x)
    json.dump(dict(rams=rams, wheels=wheels, less_water=part, direct=direct, wheel_efficiency=ETA_WHEEL), open(H + "/low_drop.json", "w"), indent=1)
