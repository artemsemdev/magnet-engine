"""An artificial stream: a pond, several rams, a tank at 10 m, pipes down, generators. Does it run in a circle, what is missing, and which version works?   [CALC] and [SIM], nothing was built, prices partly ESTIMATE
1 the circle with 1 to 20 rams   2 perfect parts and random designs   3 what is missing   4 pipes: angle and size   5 one or several generators   6 the version with a stream   7 the supply pipe along a slope
Uses the ram results of ram-prototype/proof/e5_module.json and the generator and money model of ram-prototype/studies/cheaper.py. Writes plant.json, about 10 s.
Power in parts 1, 3 and 5 is at the generator box, without friction in the pipes to and from the tank. Part 6 also counts the cable to the battery."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../ram-prototype/studies", H + "/../ram-prototype/proof"]
import cheaper as K
import e6_money as M
os.chdir(H); G, UP, DROP = 9.81, 9.8, 4.                             # tank or pressure 9.8 m above the rams, pond 4 m above the rams: the best drop that was calculated
RAM = {d["drop_m"]: (d["stream_l_s"][1], d["delivers_l_s"][1]) for d in K.E5["drops"]}; TAKES, GIVES = RAM[DROP]
OUT = dict(evidence="[CALC] and [SIM], nothing was built, prices partly ESTIMATE", tank_m=UP, pond_m=DROP, one_ram=dict(takes_l_s=TAKES, lifts_l_s=GIVES, runs_out_l_s=round(TAKES - GIVES, 2)))
def say(*a): print(*a, flush=True)
def generator(q, h, nozzles=2):
    """Watts into the battery from q L/s that fall h m. The winding is chosen for this height: at most 55 V without load."""
    head = K.net(h, q, nozzles, True); t = int(55. / K.v_open(K.machine(1, 1), K.free(h * K.RELIEF / 9.8 - .5))) if h != UP else 22
    r = K.run(K.machine(t, max(1, 220 // t)), K.RUNNER * q * G * head, K.free(head)); return round(r["dc"], 1) if r else 0.
def loss(q, d_mm, length, rough=.01):
    """m of height lost in a straight pipe, Darcy with Swamee-Jain"""
    d = d_mm / 1000; v = q / 1000 / (math.pi * d * d / 4); re = v * d / 1.1e-6; f = 64 / re if re < 2300 else .25 / math.log10(rough / 1000 / d / 3.7 + 5.74 / re ** .9) ** 2; return f * length / d * v * v / 2 / G
def circle(n, m3, ram=None, gen=None, back=False, dt=.05):
    """Water book of the circle, step by step. ram, gen: share of the energy that passes, None: the real parts. back: the generators stand at the pond, their water runs back into it. If not: they stand at the bottom, more height, but the water is gone."""
    q_in = n * TAKES / 1000; q_up = n * GIVES / 1000 if ram is None else ram * q_in * DROP / UP; fall = UP - DROP if back else UP
    share = gen if gen is not None else generator(GIVES, fall) / (GIVES * G * fall); pond, tank, gone, t, e, rounds = m3, 0., 0., 0., 0., 0.; start = m3 * 1000 * G * DROP
    while pond > 1e-9 and t < 36000:
        a = min(pond, q_in * dt); u = a * q_up / q_in; pond += -a; gone += a - u; e += u * 1000 * G * fall * share; rounds += u
        if back: pond += u
        else: gone += u
        t += dt
        if pond < 1e-4 * m3: break
    return dict(rams=n, water_m3=m3, generators_stand="at the pond, water runs back" if back else "at the bottom", runs_s=round(t, 1), into_battery_wh=round(e / 3600, 2), was_in_the_pond_wh=round(start / 3600, 2), water_book_error_m3=round(pond + gone - m3, 9))
say("1  THE CIRCLE"); OUT["circle"] = [circle(n, v, back=b) for b in (False, True) for n, v in ((1, 1.), (1, 10.), (3, 10.), (10, 10.), (10, 100.))]
for c in OUT["circle"]: say("  ", c)
left = GIVES / TAKES; OUT["rounds_l"] = [round(100 * left ** i, 1) for i in range(5)]; say("   of 100 L are left after each round:", OUT["rounds_l"])

say("2  PERFECT PARTS AND RANDOM DESIGNS"); OUT["perfect"] = circle(1, 1., ram=1., gen=1.); say("  ", OUT["perfect"])
def book(h, up, stages, eta_ram, eta_gen, place, eta_pump):
    """1 kg from the pond at h. Each stage of rams lifts a part to its height. The lifted water falls through a wheel at the height `place`, below or above the pond; everything that lies below the pond is pumped back up with the generated energy. Returns made / needed, counted by mass and height only."""
    m, z, below = 1., h, []; heights = np.linspace(h, up, stages + 1)[1:]
    for x in heights: u = m * eta_ram * z / x; below.append((m - u, 0.)); m, z = u, x      # the waste water leaves at the rams, height 0
    made = m * G * (z - place) * eta_gen; below.append((m, place)); need = sum(a * G * max(h - b, 0.) for a, b in below) / eta_pump; return made / need
rng = np.random.default_rng(1); N = 200000; best = dict(any_losses=0., perfect_parts=0.)
for i in range(N):
    h = rng.uniform(.5, 15); up = h * rng.uniform(1.05, 20); k = int(rng.integers(1, 5)); p = rng.uniform(0, up); e = rng.uniform(.3, .95, 3)
    best["any_losses"] = max(best["any_losses"], book(h, up, k, *e[:2], p, e[2])); best["perfect_parts"] = max(best["perfect_parts"], book(h, up, k, 1., 1., p, 1.))
real = book(DROP, UP, 1, GIVES * UP / TAKES / DROP, generator(GIVES, UP) / (GIVES * G * UP), 0., .45); OUT["random_designs"] = dict(draws=N, parts_with_losses="each 30 to 95 %", needed="more than 1", best_made_by_needed={k: round(v, 4) for k, v in best.items()}, our_parts_with_a_pump_of_45_pct=round(real, 3)); say("  ", OUT["random_designs"])

say("3  WHAT IS MISSING, one ram"); PUMP = .45                          # small pump, electricity to lifted water, ESTIMATE
a, b = generator(GIVES, UP), generator(GIVES, UP - DROP); OUT["missing"] = [dict(generators_stand="at the bottom", generator_w=a, water_to_bring_back_l_s=TAKES, w_perfect_pump=round(TAKES * G * DROP), w_real_pump=round(TAKES * G * DROP / PUMP)), dict(generators_stand="at the pond", generator_w=b, water_to_bring_back_l_s=round(TAKES - GIVES, 2), w_perfect_pump=round((TAKES - GIVES) * G * DROP), w_real_pump=round((TAKES - GIVES) * G * DROP / PUMP))]
for x in OUT["missing"]: say("  ", x)
OUT["tank"] = dict(one_m3_at_tank_height_wh=round(1000 * G * UP / 3600, 1), into_battery_wh=round(1000 * G * UP / 3600 * a / (GIVES * G * UP), 1), m3_for_100_w_and_12_h=round(1200 / (1000 * G * UP / 3600 * a / (GIVES * G * UP)))); say("   tank:", OUT["tank"])

say("4  PIPES DOWN, water of one ram"); T = []
for name, d in (("40 x 3.7", 32.6), ("50 x 4.6", 40.8), ("63 x 5.8", 51.4)):
    for deg in (90, 60, 45, 30, 15, 5):
        L = UP / math.sin(math.radians(deg)); T.append(dict(pipe_mm=name, angle_deg=deg, length_m=round(L, 1), lost_m=round(loss(GIVES, d, L), 2), left_m=round(UP - loss(GIVES, d, L), 2)))
OUT["pipe_down"] = T; [say("  ", x) for x in T]

say("5  ONE OR SEVERAL GENERATORS, water of one ram"); OUT["generators"] = [dict(how="one", w=a)] + [dict(how=f"{k} side by side, each gets 1/{k} of the water", w=round(k * generator(GIVES / k, UP, 1 if GIVES / k <= 1.1 else 2), 1)) for k in (2, 3)] + [dict(how=f"{k} one below the other, each gets 1/{k} of the height", w=round(k * generator(GIVES, UP / k), 1)) for k in (2, 3)]
OUT["generators_note"] = "One below the other: every machine loses 0.5 m between nozzle and water below. This is most of the difference"
[say("  ", x) for x in OUT["generators"]]

say("6  WITH A STREAM"); W = []
for h, n in ((2., 1), (3., 1), (4., 1), (4., 2)):
    s = M.system(h, n); w = K.wheel(h, n * RAM[h][0], cut=True, full=True); W.append(dict(drop_m=h, rams=n, stream_l_s=s["stream_l_s"], lifted_l_s=s["to_nozzles_l_s"], watts=s["watts"], generators=1, cooled=s["watts"] > 104, eur=s["eur"], kwh_a=s["kwh_a"], payback_y=s["payback_y"], wheel_same_water=dict(watts=w["watts"], eur=w["eur"], kwh_a=w["kwh_a"], payback_y=w["payback_y"]))); say("  ", W[-1])
OUT["with_a_stream"] = W

say("7  SUPPLY PIPE ALONG A SLOPE, 4 m of drop at its end"); S = []
for n in (1, 2):
    for slope in (2, 3, 5, 10):
        for name, d in (("DN 110", 103.6), ("DN 125", 118.6), ("DN 160", 152.), ("DN 200", 190.2), ("DN 250", 237.6)):
            L = 0.
            for _ in range(60): L = (DROP + loss(n * TAKES, d, L, .1) * 1.2 + .1) / (slope / 100)       # 20 % more for bends, 0.1 m for the screen
            if L < 1e4 and loss(n * TAKES, d, L, .1) * 1.2 <= .5: S.append(dict(rams=n, slope_pct=slope, pipe=name, length_m=round(L), lost_m=round(loss(n * TAKES, d, L, .1) * 1.2 + .1, 2), speed_m_s=round(n * TAKES / 1000 / (math.pi * (d / 1000) ** 2 / 4), 2))); say("  ", S[-1]); break
OUT["supply_pipe"] = S
json.dump(OUT, open("plant.json", "w"), indent=1)
